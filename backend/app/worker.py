"""Durable import worker: leased jobs, bounded retries, transactional game writes."""
import hashlib
import json
import logging
import re
import time
from datetime import date, datetime, time as daytime, timedelta, timezone
from urllib.parse import urlparse

import httpx

from sqlalchemy import and_, delete, or_, select, update

from .db import Archive, Database, Game, Job, Move, Profile, ProviderLease, identifier
from .pgn import parse_pgn
from .openings import assign_game
from .analysis import enqueue, invalidate, source_hash
from .provider import ChessCom, ProviderError

LEASE_SECONDS = 60
ACTIVE = ("queued", "running", "retry_wait")
logger = logging.getLogger(__name__)


class LeaseLost(Exception):
    pass


def claim(db):
    now, token = time.time(), identifier()
    with db.transaction() as s:
        leased = s.execute(update(ProviderLease).where(
            ProviderLease.name == "chess.com", ProviderLease.expires_at <= now,
        ).values(token=token, expires_at=now + LEASE_SECONDS)).rowcount
        if not leased:
            return None
        job = s.scalar(select(Job).where(or_(
            and_(Job.state.in_(("queued", "retry_wait")), Job.available_at <= now),
            and_(Job.state == "running", Job.lease_until <= now),
        )).order_by(Job.created_at).limit(1).with_for_update(skip_locked=True))
        if job is None:
            s.execute(update(ProviderLease).where(ProviderLease.token == token).values(expires_at=0, token=None))
            return None
        job.state, job.lease_token, job.lease_until = "running", token, now + LEASE_SECONDS
        job.attempts += 1
        job.processed, job.parse_errors = 0, 0
        return job.id, token


def owned_job(s, job_id, token):
    now = time.time()
    job = s.scalar(select(Job).where(Job.id == job_id).with_for_update())
    lease = s.get(ProviderLease, "chess.com")
    if (job is None or job.state != "running" or job.lease_token != token or job.lease_until <= now
            or lease.token != token or lease.expires_at <= now or job.profile_id is None):
        raise LeaseLost()
    if s.get(Profile, job.profile_id) is None:
        raise LeaseLost()
    job.lease_until = now + LEASE_SECONDS
    s.execute(update(ProviderLease).where(ProviderLease.token == token).values(expires_at=now + LEASE_SECONDS))
    return job


def cache_lifetime(headers):
    control = headers.get("Cache-Control", "")
    if "no-store" in control or "no-cache" in control:
        return 0
    match = re.search(r"(?:^|,)\s*max-age=(\d+)", control)
    age = headers.get("Age", "0")
    return max(0, min(int(match.group(1)), 86400) - (int(age) if age.isdigit() else 0)) if match else 0


def cached_get(db, provider, job_id, token, profile_id, path):
    with db.transaction() as s:
        owned_job(s, job_id, token)
        snapshot = s.scalar(select(Archive).where(Archive.profile_id == profile_id, Archive.url == path))
        if snapshot and snapshot.expires_at > time.time():
            return snapshot.payload
        validators = {}
        if snapshot:
            if snapshot.etag:
                validators["If-None-Match"] = snapshot.etag
            if snapshot.last_modified:
                validators["If-Modified-Since"] = snapshot.last_modified
    payload, headers = provider.get(path, validators)
    with db.transaction() as s:
        owned_job(s, job_id, token)
        snapshot = s.scalar(select(Archive).where(Archive.profile_id == profile_id, Archive.url == path))
        if payload is None:
            if snapshot is None:
                raise ProviderError("invalid_response", "Archivcache fehlt für eine unveränderte Antwort.", True)
            payload = snapshot.payload
        if snapshot is None:
            snapshot = Archive(profile_id=profile_id, url=path)
            s.add(snapshot)
        if "no-store" not in headers.get("Cache-Control", ""):
            snapshot.payload = payload
            snapshot.raw_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
            snapshot.etag = headers.get("ETag", snapshot.etag)
            snapshot.last_modified = headers.get("Last-Modified", snapshot.last_modified)
            snapshot.cache_control = headers.get("Cache-Control", snapshot.cache_control)
            snapshot.fetched_at = time.time()
            effective = httpx.Headers(headers)
            if "cache-control" not in effective and snapshot.cache_control:
                effective["Cache-Control"] = snapshot.cache_control
            snapshot.expires_at = time.time() + cache_lifetime(effective)
        else:
            s.expunge(snapshot) if snapshot in s.new else s.delete(snapshot)
    return payload


def game_identity(raw):
    if raw.get("uuid"):
        return "uuid:" + str(raw["uuid"])[:100], "provider_id"
    url = raw.get("url", "") or ""
    if not isinstance(url, str):
        url = ""
    match = re.fullmatch(r"https://(?:www\.)?chess\.com/game/(live|daily)/(\d+)/?(?:\?[^#]*)?", url)
    if match:
        return "url:" + match.group(1) + ":" + match.group(2), "url"
    fields = {key: raw.get(key) for key in ("pgn", "white", "black", "end_time", "time_control")}
    return "sha256:" + hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest(), "fingerprint"


def game_data(raw, username, start, end):
    if not isinstance(raw, dict) or raw.get("rules") != "chess" or raw.get("time_class") not in ("blitz", "rapid"):
        return None
    ended = raw.get("end_time")
    if not isinstance(ended, int) or not start <= ended < end:
        return None
    white, black = raw.get("white"), raw.get("black")
    if not isinstance(white, dict) or not isinstance(black, dict):
        return None
    wn, bn = white.get("username"), black.get("username")
    if not isinstance(wn, str) or not isinstance(bn, str) or username not in (wn.casefold(), bn.casefold()):
        return None
    wr, br = white.get("result"), black.get("result")
    draws = {"agreed", "repetition", "stalemate", "insufficient", "50move", "timevsinsufficient"}
    losses = {"checkmated", "timeout", "resigned", "abandoned", "lose", "bughousepartnerlose"}
    if wr == "win" and br in losses:
        result = "1-0"
    elif br == "win" and wr in losses:
        result = "0-1"
    elif wr in draws and br in draws:
        result = "1/2-1/2"
    else:
        return None
    pgn = raw.get("pgn", "")
    if not isinstance(pgn, str):
        pgn = ""
    key, source = game_identity(raw)
    color = "white" if wn.casefold() == username else "black"
    rating = (white if color == "white" else black).get("rating")
    url = raw.get("url", "")
    safe_url = url if isinstance(url, str) and re.fullmatch(r"https://(?:www\.)?chess\.com/game/(?:live|daily)/\d+/?", url) else None
    return dict(provider_game_id=key, identity_source=source, url=safe_url, pgn=pgn,
                white=wn, black=bn, color=color, result=result, ended_at=ended,
                time_class=raw["time_class"], time_control=str(raw.get("time_control", "?"))[:50],
                rating=rating if isinstance(rating, int) else None)


def import_job(db, provider, job_id, token):
    with db.transaction() as s:
        job = owned_job(s, job_id, token)
        profile = s.get(Profile, job.profile_id)
        username, profile_id, user_id = profile.username, profile.id, profile.user_id
        start = datetime.combine(date.fromisoformat(job.start_date), daytime.min, timezone.utc).timestamp()
        end = datetime.combine(date.fromisoformat(job.end_date) + timedelta(days=1), daytime.min, timezone.utc).timestamp()
        first_month, last_month = job.start_date[:7], job.end_date[:7]
    # Validate public existence inside the durable job, so 404/429 are observable in UI.
    provider.get(f"/player/{username}")
    archive_list = cached_get(db, provider, job_id, token, profile_id, f"/player/{username}/games/archives")
    if not isinstance(archive_list.get("archives"), list):
        raise ProviderError("invalid_response", "Chess.com lieferte keine gültige Archivliste.")
    paths = set()
    for url in archive_list["archives"]:
        if not isinstance(url, str):
            continue
        parsed = urlparse(url)
        match = re.fullmatch(rf"/pub/player/{re.escape(username)}/games/(\d{{4}})/(0[1-9]|1[0-2])", parsed.path)
        if parsed.scheme == "https" and parsed.netloc == "api.chess.com" and match:
            month = f"{match[1]}-{match[2]}"
            if first_month <= month <= last_month:
                paths.add(parsed.path.removeprefix("/pub"))
    seen = set()
    for path in sorted(paths, reverse=True):
        payload = cached_get(db, provider, job_id, token, profile_id, path)
        games = payload.get("games")
        if not isinstance(games, list):
            raise ProviderError("invalid_response", "Ein Monatsarchiv enthält keine gültige Partienliste.")
        candidates = [data for raw in games if (data := game_data(raw, username, start, end)) is not None]
        candidates.sort(key=lambda g: (g["ended_at"], g["provider_game_id"]), reverse=True)
        for data in candidates:
            if data["provider_game_id"] in seen:
                continue
            seen.add(data["provider_game_id"])
            initial, moves, error = parse_pgn(data["pgn"], data["white"], data["black"], data["result"])
            with db.transaction() as s:
                job = owned_job(s, job_id, token)
                existing = s.scalar(select(Game).where(Game.user_id == user_id, Game.provider == "chess.com", Game.provider_game_id == data["provider_game_id"]).with_for_update())
                previous_source = source_hash(existing) if existing else None
                if existing is None:
                    existing = Game(user_id=user_id, profile_id=profile_id, **data,
                                    initial_fen=initial, parse_status="error" if error else "ok", parse_error=error)
                    s.add(existing)
                    s.flush()
                    s.add_all(Move(game_id=existing.id, **move) for move in moves)
                    job.imported += 1
                elif any(getattr(existing, key) != value for key, value in data.items()):
                    # Preserve identity while applying corrected upstream PGN/metadata.
                    s.execute(delete(Move).where(Move.game_id == existing.id))
                    for key, value in data.items():
                        setattr(existing, key, value)
                    existing.initial_fen = initial
                    existing.parse_status, existing.parse_error = "error" if error else "ok", error
                    s.add_all(Move(game_id=existing.id, **move) for move in moves)
                assign_game(s, existing, initial, moves)
                if previous_source is not None and previous_source != source_hash(existing):
                    invalidate(s, existing)
                if existing.parse_status == "ok":
                    enqueue(s, existing)
                else:
                    existing.analysis_status = "unavailable"
                job.processed += 1
                job.parse_errors += int(existing.parse_status == "error")
            if len(seen) >= 50:
                break
        if len(seen) >= 50:
            break
    with db.transaction() as s:
        job = owned_job(s, job_id, token)
        job.state, job.finished_at = "succeeded", time.time()
        job.error_code = None
        job.message = f"{job.processed} Partien geprüft, {job.imported} neu importiert."
        s.get(Profile, profile_id).last_sync_at = time.time()


def work_once(db, provider):
    reservation = claim(db)
    if reservation is None:
        return False
    job_id, token = reservation
    try:
        import_job(db, provider, job_id, token)
    except LeaseLost:
        pass
    except Exception as error:
        if not isinstance(error, ProviderError):
            # Never log exception strings containing upstream PGN or credentials.
            logger.error("import_failure job_id=%s exception_type=%s", job_id, type(error).__name__)
            error = ProviderError("import_failed", "Der Import konnte nicht abgeschlossen werden.", True)
        try:
            with db.transaction() as s:
                job = owned_job(s, job_id, token)
                job.error_code, job.message = error.code, error.message
                if error.retryable and job.attempts < 3:
                    delay = max(error.retry_after, 2 ** job.attempts)
                    job.state, job.available_at = "retry_wait", time.time() + delay
                    job.message += f" Neuer Versuch in {int(delay)} Sekunden (maximal 3 Versuche)."
                else:
                    job.state, job.finished_at = "failed", time.time()
        except LeaseLost:
            pass
    finally:
        with db.transaction() as s:
            s.execute(update(ProviderLease).where(ProviderLease.token == token).values(expires_at=0, token=None))
    return True


def main():
    db, provider = Database(), ChessCom()
    try:
        while True:
            if not work_once(db, provider):
                time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        provider.close()


if __name__ == "__main__":
    main()
