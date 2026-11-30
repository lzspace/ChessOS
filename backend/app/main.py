import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import threading
import time
from datetime import date, datetime, time as daytime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import and_, delete, or_, select
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from .db import AnalysisRun, Database, Game, Idempotency, Job, LoginSession, Move, Profile, User, identifier
from .analysis import detail_json as analysis_detail, enqueue as enqueue_analysis, latest_run, run_json
from .openings import aggregate, describe_assignments, selection_condition
from .worker import ACTIVE


class ApiError(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[a-zA-Z0-9_-]{3,32}$")
    password: str = Field(min_length=12, max_length=128)


class ProfileInput(BaseModel):
    username: str = Field(min_length=2, max_length=25)


class SyncInput(BaseModel):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_range(self):
        if self.end_date < self.start_date or (self.end_date - self.start_date).days > 366:
            raise ValueError("Zeitraum: höchstens 366 Tage, Beginn vor Ende.")
        return self


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return salt + ":" + digest


def job_json(job):
    return {key: getattr(job, key) for key in (
        "id", "profile_id", "state", "start_date", "end_date", "attempts", "processed",
        "imported", "parse_errors", "error_code", "message", "created_at", "finished_at", "available_at",
    )}


def game_json(game):
    return {key: getattr(game, key) for key in (
        "id", "profile_id", "url", "white", "black", "color", "result", "ended_at",
        "time_class", "time_control", "rating", "parse_status", "parse_error", "analysis_status", "identity_source",
    )}


def create_app(database=None):
    app = FastAPI(title="Persönlicher Schachtrainer", version="0.3.0")
    db = database or Database()
    app.state.db = db
    # Single API process in S1; a shared gateway limiter is required when scaling it.
    auth_attempts, limiter_lock = {}, threading.Lock()
    secure_cookie = os.getenv("COOKIE_SECURE", "false").lower() == "true"
    dummy_hash = password_hash("dummy-password-for-timing", "00" * 16)

    @app.middleware("http")
    async def security(request, call_next):
        request.state.request_id = identifier()
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            origin = request.headers.get("origin")
            expected = os.getenv("PUBLIC_ORIGIN", str(request.base_url).rstrip("/"))
            if (request.headers.get("x-requested-with") != "ChessTrainer"
                    or (origin and origin != expected)):
                return JSONResponse(status_code=403, content=dict(code="csrf_rejected", message="Die Anfrage stammt nicht aus der Anwendung.", request_id=request.state.request_id))
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/v1/"):
            response.headers["Cache-Control"] = "no-store"
        elif request.url.path in ("/docs", "/redoc", "/docs/oauth2-redirect"):
            # FastAPI's documentation uses its generated bootstrap and CDN assets.
            response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https://fastapi.tiangolo.com; frame-ancestors 'none'"
        else:
            response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; img-src 'self' data:; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"
        return response

    @app.exception_handler(ApiError)
    async def api_error(request, error):
        return JSONResponse(status_code=error.status, content=dict(code=error.code, message=error.message, request_id=request.state.request_id))

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, error):
        return JSONResponse(status_code=422, content=dict(code="invalid_input", message="Eingaben prüfen: Nutzername, Passwort (mindestens 12 Zeichen) oder Zeitraum (höchstens 366 Tage).", request_id=request.state.request_id))

    @app.exception_handler(IntegrityError)
    async def conflict(request, error):
        return JSONResponse(status_code=409, content=dict(code="conflict", message="Die Daten wurden gleichzeitig verändert. Bitte erneut laden.", request_id=request.state.request_id))

    @app.exception_handler(HTTPException)
    async def http_error(request, error):
        return JSONResponse(status_code=error.status_code, content=dict(code="http_error", message="Die angeforderte Schnittstelle oder Methode ist nicht verfügbar.", request_id=request.state.request_id))

    @app.exception_handler(Exception)
    async def unexpected_error(request, error):
        logging.getLogger(__name__).error("request_failure request_id=%s exception_type=%s", request.state.request_id, type(error).__name__)
        return JSONResponse(status_code=500, content=dict(code="internal_error", message="Die Anfrage konnte nicht abgeschlossen werden.", request_id=request.state.request_id))

    def current_user(request: Request):
        token = request.cookies.get("chess_session", "")
        with db.transaction() as s:
            session = s.get(LoginSession, hashlib.sha256(token.encode()).hexdigest())
            if not session or session.expires_at <= time.time():
                raise ApiError(401, "authentication_required", "Bitte melde dich an.")
            user = s.get(User, session.user_id)
            return {"id": user.id, "username": user.username}

    def auth_limit(request):
        address = request.client.host if request.client else "local"
        now = time.time()
        with limiter_lock:
            expired = [key for key, times in auth_attempts.items() if not times or times[-1] < now - 60]
            for key in expired:
                del auth_attempts[key]
            times = [t for t in auth_attempts.get(address, []) if t > now - 60]
            if len(times) >= 10:
                raise ApiError(429, "login_rate_limited", "Zu viele Anmeldeversuche. Bitte warte eine Minute.")
            auth_attempts[address] = times + [now]

    def new_session(s, user, request, response):
        old = request.cookies.get("chess_session", "")
        s.execute(delete(LoginSession).where(or_(LoginSession.token_hash == hashlib.sha256(old.encode()).hexdigest(), LoginSession.expires_at <= time.time())))
        token = secrets.token_urlsafe(32)
        s.add(LoginSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), user_id=user.id, expires_at=time.time() + 604800))
        response.set_cookie("chess_session", token, httponly=True, secure=secure_cookie, samesite="strict", max_age=604800, path="/")
        return {"id": user.id, "username": user.username}

    def profile_owned(s, profile_id, user_id, lock=False):
        query = select(Profile).where(Profile.id == profile_id, Profile.user_id == user_id)
        profile = s.scalar(query.with_for_update() if lock else query)
        if profile is None:
            raise ApiError(404, "not_found", "Profil nicht gefunden.")
        return profile

    def game_owned(s, game_id, user_id):
        game = s.scalar(select(Game).where(Game.id == game_id, Game.user_id == user_id))
        if game is None:
            raise ApiError(404, "not_found", "Partie nicht gefunden.")
        return game

    def game_conditions(s, user_id, profile_id, color, time_class, start_date, end_date, opening_id):
        if start_date and end_date and start_date > end_date:
            raise ApiError(422, "invalid_period", "Das Anfangsdatum muss vor oder auf dem Enddatum liegen.")
        conditions = [Game.user_id == user_id]
        if profile_id:
            profile_owned(s, profile_id, user_id)
            conditions.append(Game.profile_id == profile_id)
        if color:
            conditions.append(Game.color == color)
        if time_class:
            conditions.append(Game.time_class == time_class)
        if start_date:
            conditions.append(Game.ended_at >= int(datetime.combine(start_date, daytime.min, timezone.utc).timestamp()))
        if end_date:
            if end_date == date.max:
                raise ApiError(422, "invalid_period", "Das Enddatum liegt außerhalb des unterstützten Bereichs.")
            conditions.append(Game.ended_at < int(datetime.combine(end_date + timedelta(days=1), daytime.min, timezone.utc).timestamp()))
        if opening_id:
            try:
                conditions.append(selection_condition(opening_id))
            except ValueError:
                raise ApiError(422, "invalid_opening", "Diese Eröffnungsgruppe ist nicht im aktuellen Katalog enthalten.") from None
        return conditions

    def idempotent(s, user_id, request, payload, action):
        key = request.headers.get("Idempotency-Key")
        if key is not None and not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", key):
            raise ApiError(422, "invalid_key", "Ungültiger Idempotency-Key.")
        if not key:
            return action()
        scope = request.method + " " + request.url.path
        fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        existing = s.scalar(select(Idempotency).where(Idempotency.user_id == user_id, Idempotency.scope == scope, Idempotency.key == key))
        if existing:
            if existing.fingerprint != fingerprint:
                raise ApiError(409, "idempotency_conflict", "Dieser Anfrageschlüssel gehört zu anderen Eingaben.")
            return existing.response
        result = action()
        s.add(Idempotency(user_id=user_id, scope=scope, key=key, fingerprint=fingerprint, response=result))
        return result

    @app.get("/v1/health")
    def health():
        with db.transaction() as s:
            s.execute(select(1))
        return {"status": "ok"}

    @app.post("/v1/auth/register", status_code=201)
    def register(body: Credentials, request: Request, response: Response):
        auth_limit(request)
        with db.transaction() as s:
            username = body.username.casefold()
            if s.scalar(select(User).where(User.username == username)):
                raise ApiError(409, "username_taken", "Dieser lokale Nutzername ist bereits vergeben.")
            user = User(username=username, password_hash=password_hash(body.password))
            s.add(user)
            s.flush()
            return new_session(s, user, request, response)

    @app.post("/v1/auth/login")
    def login(body: Credentials, request: Request, response: Response):
        auth_limit(request)
        with db.transaction() as s:
            user = s.scalar(select(User).where(User.username == body.username.casefold()))
            saved = user.password_hash if user else dummy_hash
            if not hmac.compare_digest(password_hash(body.password, saved.split(":")[0]), saved) or user is None:
                raise ApiError(401, "invalid_credentials", "Nutzername oder Passwort ist falsch.")
            return new_session(s, user, request, response)

    @app.get("/v1/auth/session")
    def session(user=Depends(current_user)):
        return user

    @app.post("/v1/auth/logout")
    def logout(request: Request, response: Response, user=Depends(current_user)):
        token = request.cookies.get("chess_session", "")
        with db.transaction() as s:
            s.execute(delete(LoginSession).where(LoginSession.token_hash == hashlib.sha256(token.encode()).hexdigest()))
        response.delete_cookie("chess_session", path="/", secure=secure_cookie, httponly=True, samesite="strict")
        return {"ok": True}

    @app.get("/v1/profiles")
    def profiles(user=Depends(current_user)):
        with db.transaction() as s:
            result = []
            for profile in s.scalars(select(Profile).where(Profile.user_id == user["id"]).order_by(Profile.username)):
                job = s.scalar(select(Job).where(Job.profile_id == profile.id, Job.user_id == user["id"]).order_by(Job.created_at.desc()).limit(1))
                result.append(dict(id=profile.id, username=profile.username, last_sync_at=profile.last_sync_at, latest_job=job_json(job) if job else None))
            return result

    @app.post("/v1/profiles", status_code=201)
    def add_profile(body: ProfileInput, request: Request, user=Depends(current_user)):
        username = body.username.strip().casefold()
        if not re.fullmatch(r"[a-z0-9_-]{2,25}", username):
            raise ApiError(422, "invalid_username", "Bitte gib nur den Chess.com-Nutzernamen ein.")
        with db.transaction() as s:
            # Serializes concurrent profile creation and sync requests for this user.
            s.scalar(select(User).where(User.id == user["id"]).with_for_update())
            def action():
                profile = s.scalar(select(Profile).where(Profile.user_id == user["id"], Profile.username == username))
                if profile is None:
                    count = len(list(s.scalars(select(Profile.id).where(Profile.user_id == user["id"]))))
                    if count >= 5:
                        raise ApiError(409, "profile_limit", "Maximal fünf Profile pro Nutzer.")
                    profile = Profile(user_id=user["id"], username=username)
                    s.add(profile)
                    s.flush()
                return {"id": profile.id, "username": profile.username}
            return idempotent(s, user["id"], request, {"username": username}, action)

    @app.post("/v1/profiles/{profile_id}/sync", status_code=202)
    def sync(profile_id: str, body: SyncInput, request: Request, user=Depends(current_user)):
        with db.transaction() as s:
            profile_owned(s, profile_id, user["id"], lock=True)
            def action():
                active = s.scalar(select(Job).where(Job.profile_id == profile_id, Job.state.in_(ACTIVE)))
                if active:
                    if (active.start_date, active.end_date) != (body.start_date.isoformat(), body.end_date.isoformat()):
                        raise ApiError(409, "import_active", "Für dieses Profil läuft bereits ein Import mit einem anderen Zeitraum.")
                    return {"job_id": active.id}
                job = Job(user_id=user["id"], profile_id=profile_id, start_date=body.start_date.isoformat(), end_date=body.end_date.isoformat())
                s.add(job)
                s.flush()
                return {"job_id": job.id}
            return idempotent(s, user["id"], request, body.model_dump(mode="json"), action)

    @app.get("/v1/jobs/{job_id}")
    def job_status(job_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            job = s.scalar(select(Job).where(Job.id == job_id, Job.user_id == user["id"]))
            if job is None:
                raise ApiError(404, "not_found", "Importauftrag nicht gefunden.")
            return job_json(job)

    @app.delete("/v1/profiles/{profile_id}")
    def remove_profile(profile_id: str, request: Request, user=Depends(current_user)):
        with db.transaction() as s:
            def action():
                # Lock jobs first, matching the worker's write order.
                jobs = list(s.scalars(select(Job).where(Job.profile_id == profile_id, Job.user_id == user["id"]).with_for_update()))
                profile = profile_owned(s, profile_id, user["id"], lock=True)
                for job in jobs:
                    if job.state in ACTIVE:
                        job.state, job.finished_at = "cancelled", time.time()
                        job.message = "Profil wurde gelöscht; Import gestoppt."
                s.flush()
                # Remove cached creation/sync responses containing the deleted
                # profile reference or username, while retaining this delete key.
                for entry in s.scalars(select(Idempotency).where(Idempotency.user_id == user["id"])):
                    if entry.response.get("id") == profile_id or entry.scope == f"POST /v1/profiles/{profile_id}/sync":
                        s.delete(entry)
                s.delete(profile)
                return {"ok": True}
            return idempotent(s, user["id"], request, {}, action)

    @app.get("/v1/games")
    def games(profile_id: str | None = None, color: str | None = Query(None, pattern="^(white|black)$"),
              time_class: str | None = Query(None, pattern="^(blitz|rapid)$"), cursor: str | None = None,
              start_date: date | None = None, end_date: date | None = None,
              opening_id: str | None = Query(None, max_length=80),
              limit: int = Query(25, ge=1, le=50), user=Depends(current_user)):
        with db.transaction() as s:
            query = select(Game).where(*game_conditions(s, user["id"], profile_id, color, time_class, start_date, end_date, opening_id))
            if cursor:
                try:
                    ended, game_id = json.loads(base64.urlsafe_b64decode(cursor.encode()))
                    if not isinstance(ended, int) or not isinstance(game_id, str) or len(game_id) != 36:
                        raise ValueError()
                    query = query.where(or_(Game.ended_at < ended, and_(Game.ended_at == ended, Game.id < game_id)))
                except (ValueError, TypeError, UnicodeError):
                    raise ApiError(422, "invalid_cursor", "Ungültiger Seitenzeiger.") from None
            rows = list(s.scalars(query.order_by(Game.ended_at.desc(), Game.id.desc()).limit(limit + 1)))
            page = rows[:limit]
            next_cursor = base64.urlsafe_b64encode(json.dumps([page[-1].ended_at, page[-1].id]).encode()).decode() if len(rows) > limit else None
            assignments = describe_assignments(s, page)
            return {"items": [dict(**game_json(game), opening=assignments[game.id]) for game in page], "next_cursor": next_cursor}

    @app.get("/v1/openings")
    def openings(level: str = Query("family", pattern="^(family|variation)$"), profile_id: str | None = None,
                 color: str | None = Query(None, pattern="^(white|black)$"), time_class: str | None = Query(None, pattern="^(blitz|rapid)$"),
                 start_date: date | None = None, end_date: date | None = None, opening_id: str | None = Query(None, max_length=80),
                 user=Depends(current_user)):
        with db.transaction() as s:
            conditions = game_conditions(s, user["id"], profile_id, color, time_class, start_date, end_date, opening_id)
            result = aggregate(s, conditions, level)
            result["filters"] = dict(profile_id=profile_id, color=color, time_class=time_class,
                                     start_date=start_date.isoformat() if start_date else None,
                                     end_date=end_date.isoformat() if end_date else None, opening_id=opening_id)
            return result

    @app.get("/v1/games/{game_id}")
    def game_detail(game_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            game = game_owned(s, game_id, user["id"])
            moves = s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply))
            run = latest_run(s, game)
            return dict(**game_json(game), opening=describe_assignments(s, [game])[game.id], initial_fen=game.initial_fen,
                        analysis=run_json(run, game) if run else None,
                        moves=[{key: getattr(move, key) for key in ("ply", "uci", "san", "fen_before", "fen_after", "clock")} for move in moves])

    @app.post("/v1/games/{game_id}/analysis", status_code=202)
    def request_analysis(game_id: str, request: Request, user=Depends(current_user)):
        with db.transaction() as s:
            game = s.scalar(select(Game).where(Game.id == game_id, Game.user_id == user["id"]).with_for_update())
            if game is None:
                raise ApiError(404, "not_found", "Partie nicht gefunden.")
            def action():
                run = enqueue_analysis(s, game, retry=True)
                if run is None:
                    raise ApiError(409, "analysis_unavailable", "Analysierbar sind die jüngsten 200 gültigen Standardpartien in Blitz und Rapid.")
                return {"run_id": run.id}
            return idempotent(s, user["id"], request, {}, action)

    @app.get("/v1/analyses/{run_id}")
    def get_analysis(run_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            run = s.scalar(select(AnalysisRun).where(AnalysisRun.id == run_id, AnalysisRun.user_id == user["id"]))
            if run is None:
                raise ApiError(404, "not_found", "Analyse nicht gefunden.")
            game = game_owned(s, run.game_id, user["id"])
            return analysis_detail(s, run, game)

    @app.get("/v1/games/{game_id}/pgn", response_class=PlainTextResponse)
    def export_pgn(game_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            game = game_owned(s, game_id, user["id"])
            return PlainTextResponse(game.pgn, media_type="application/x-chess-pgn", headers={"Content-Disposition": f'attachment; filename="{game.id}.pgn"'})

    dist = Path(os.getenv("WEB_DIST", str(Path(__file__).resolve().parents[2] / "web" / "dist"))).resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str):
        if path.startswith("v1/"):
            raise ApiError(404, "not_found", "Schnittstelle nicht gefunden.")
        target = (dist / path).resolve()
        if target.is_relative_to(dist) and target.is_file():
            return FileResponse(target)
        if (dist / "index.html").is_file():
            return FileResponse(dist / "index.html")
        raise ApiError(404, "frontend_not_built", "Weboberfläche zuerst mit npm run build erstellen oder Vite starten.")

    return app


app = create_app()
