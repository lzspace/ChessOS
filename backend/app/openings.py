"""Versioned position recognition and disjoint repertoire statistics (no engine)."""
import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import chess
from sqlalchemy import and_, case, func, or_, select

from .db import Database, Game, GameOpening, Move, Opening, OpeningCatalog

CATALOG_PATH = Path(__file__).resolve().parents[1] / "data/openings/starter-1.0.0.json"
UNKNOWN = "unknown"


def position_key(fen):
    # python-chess omits a phantom/pinned en-passant square with this policy.
    # Counters and repetition history deliberately do not identify an opening.
    return chess.Board(fen).epd(en_passant="legal")


@dataclass(frozen=True)
class Catalog:
    metadata: dict
    entries: tuple[dict, ...]
    positions: dict[str, tuple[dict, ...]]

    @property
    def version(self):
        return self.metadata["version"]


@lru_cache(maxsize=1)
def get_catalog():
    raw = CATALOG_PATH.read_bytes()
    source = json.loads(raw)
    if source["license"] != "CC0-1.0" or not re.fullmatch(r"[a-z0-9.-]{1,64}", source["version"]):
        raise ValueError("Invalid catalog metadata")
    entries, positions, seen, families = [], {}, set(), {}
    for row in source["entries"]:
        slug, family_id = row["id"], row["family_id"]
        if (not re.fullmatch(r"[a-z0-9-]{1,64}", slug) or slug in seen or slug == UNKNOWN
                or not re.fullmatch(r"[a-z0-9-]{1,64}", family_id) or family_id == UNKNOWN
                or not re.fullmatch(r"[A-E]\d\d", row["eco"])):
            raise ValueError("Invalid/duplicate catalog entry")
        if family_id in families and families[family_id] != row["family"]:
            raise ValueError("Inconsistent family name")
        seen.add(slug)
        families[family_id] = row["family"]
        board = chess.Board()
        sans = re.sub(r"\d+\.(?:\.\.)?", " ", row["pgn"]).split()
        if not sans:
            raise ValueError("Catalog lines must contain moves")
        for san in sans:
            board.push_san(san)  # Reject illegal catalog lines before installing.
        entry = dict(id=source["version"] + "/" + slug, catalog_version=source["version"],
                     slug=slug, eco=row["eco"], name=row["name"], family_id=family_id,
                     family_name=row["family"], pgn=row["pgn"], position_key=position_key(board.fen()), depth=len(sans))
        entries.append(entry)
        positions.setdefault(entry["position_key"], []).append(entry)
    metadata = {key: source[key] for key in ("version", "title", "source", "license", "coverage", "references")}
    metadata.update(checksum=hashlib.sha256(raw).hexdigest(), entry_count=len(entries))
    return Catalog(metadata, tuple(entries), {key: tuple(sorted(value, key=lambda e: (-e["depth"], e["eco"], e["slug"]))) for key, value in positions.items()})


def ensure_catalog(session, catalog=None):
    catalog = catalog or get_catalog()
    existing = session.get(OpeningCatalog, catalog.version)
    if existing:
        if existing.checksum != catalog.metadata["checksum"]:
            raise ValueError("Catalog content changed without a new version")
        return catalog
    # All callers that can write catalog/game data serialize on the same row.
    # This also exists in an empty installation (seeded by migration 0001).
    from .db import ProviderLease
    session.scalar(select(ProviderLease).where(ProviderLease.name == "chess.com").with_for_update())
    existing = session.get(OpeningCatalog, catalog.version, populate_existing=True)
    if existing:
        if existing.checksum != catalog.metadata["checksum"]:
            raise ValueError("Catalog content changed without a new version")
        return catalog
    session.add(OpeningCatalog(**{key: catalog.metadata[key] for key in ("version", "title", "source", "license", "checksum", "entry_count")}))
    session.flush()
    session.add_all(Opening(**entry) for entry in catalog.entries)
    session.flush()
    return catalog


def classify(initial_fen, moves, parse_status="ok", catalog=None):
    catalog = catalog or get_catalog()
    empty = dict(opening_id=None, matched_ply=None, position_key=None)
    if parse_status != "ok" or not initial_fen:
        return dict(**empty, status="parse_error")
    best = None
    positions = [(0, initial_fen)] + [(move["ply"], move["fen_after"]) for move in moves]
    for ply, fen in positions:
        key = position_key(fen)
        choices = catalog.positions.get(key, ())
        if choices:
            chosen = choices[0]
            if best is None or (chosen["depth"], ply) > (best[0]["depth"], best[1]):
                equally_deep = [entry for entry in choices if entry["depth"] == chosen["depth"]]
                best = chosen, ply, key, len(equally_deep) > 1
    if best is None:
        return dict(**empty, status="unknown")
    entry, ply, key, ambiguous = best
    return dict(opening_id=entry["id"], matched_ply=ply, position_key=key, status="ambiguous" if ambiguous else "matched")


def assign_game(session, game, initial_fen, moves, catalog=None):
    catalog = ensure_catalog(session, catalog)
    values = classify(initial_fen, moves, game.parse_status, catalog)
    assignment = session.get(GameOpening, (game.id, catalog.version))
    if assignment is None:
        assignment = GameOpening(game_id=game.id, catalog_version=catalog.version, **values)
        session.add(assignment)
    else:
        for key, value in values.items():
            setattr(assignment, key, value)
    return assignment


def selection_condition(selection, catalog=None):
    """Predicate reusable for both repertoire and its game drilldown."""
    catalog = catalog or get_catalog()
    matched = select(GameOpening.game_id).where(
        GameOpening.catalog_version == catalog.version, GameOpening.opening_id.is_not(None))
    if selection == UNKNOWN:
        return ~Game.id.in_(matched)
    level, separator, slug = selection.partition(":")
    if not separator or level not in ("family", "variation"):
        raise ValueError("Invalid opening selection")
    ids = [entry["id"] for entry in catalog.entries if entry["family_id" if level == "family" else "slug"] == slug]
    if not ids:
        raise ValueError("Unknown opening selection")
    return Game.id.in_(matched.where(GameOpening.opening_id.in_(ids)))


def aggregate(session, conditions, level, catalog=None):
    catalog = catalog or get_catalog()
    group = func.coalesce(Opening.family_id if level == "family" else Opening.slug, UNKNOWN)
    name = func.coalesce(Opening.family_name if level == "family" else Opening.name, "Nicht zugeordnet")
    family = func.coalesce(Opening.family_name, "Nicht zugeordnet")
    family_id = func.coalesce(Opening.family_id, UNKNOWN)
    win = or_(and_(Game.color == "white", Game.result == "1-0"), and_(Game.color == "black", Game.result == "0-1"))
    draw = Game.result == "1/2-1/2"
    def count_if(condition):
        return func.sum(case((condition, 1), else_=0))
    query = select(group.label("group"), name.label("name"), family.label("family"), family_id.label("family_id"),
                   Game.color.label("color"), func.count(Game.id).label("games"), count_if(win).label("wins"),
                   count_if(draw).label("draws"), count_if(Opening.id.is_not(None)).label("matched"),
                   count_if(Game.parse_status != "ok").label("parse_errors"),
                   count_if(and_(Game.parse_status == "ok", GameOpening.game_id.is_(None))).label("pending"),
                   count_if(GameOpening.status == "ambiguous").label("ambiguous"))
    query = (query.select_from(Game)
             .outerjoin(GameOpening, and_(GameOpening.game_id == Game.id, GameOpening.catalog_version == catalog.version))
             .outerjoin(Opening, Opening.id == GameOpening.opening_id)
             .where(*conditions).group_by(group, name, family, family_id, Game.color))
    by_slug = {entry["slug"]: entry for entry in catalog.entries}
    rows = []
    for record in session.execute(query).mappings():
        slug = record["group"]
        entry = by_slug.get(slug) if level == "variation" else None
        rows.append(dict(id=UNKNOWN if slug == UNKNOWN else level + ":" + slug,
                         name=record["name"], family=record["family"], family_id=record["family_id"],
                         color=record["color"], eco=entry["eco"] if entry else None,
                         games=record["games"], wins=record["wins"], draws=record["draws"],
                         losses=record["games"] - record["wins"] - record["draws"],
                         score=(record["wins"] + record["draws"] / 2) / record["games"],
                         small_sample=record["games"] < 20,
                         matched=record["matched"], parse_errors=record["parse_errors"], pending=record["pending"], ambiguous=record["ambiguous"]))
    rows.sort(key=lambda row: (-row["games"], row["family"], row["name"], row["color"], row["id"]))
    summary = {key: sum(row[key] for row in rows) for key in ("games", "wins", "draws", "losses", "matched", "parse_errors", "pending", "ambiguous")}
    summary["unknown"] = summary["games"] - summary["matched"]
    summary["score"] = (summary["wins"] + summary["draws"] / 2) / summary["games"] if summary["games"] else None
    summary["small_sample"] = 0 < summary["games"] < 20
    return dict(catalog=catalog.metadata, level=level, summary=summary, items=rows)


def describe_assignments(session, games, catalog=None):
    catalog = catalog or get_catalog()
    result = {game.id: dict(catalog_version=catalog.version, status="parse_error" if game.parse_status != "ok" else "pending",
                            id=UNKNOWN, name="Nicht zugeordnet", family="Nicht zugeordnet", eco=None, matched_ply=None) for game in games}
    if not result:
        return result
    query = (select(GameOpening, Opening).outerjoin(Opening, Opening.id == GameOpening.opening_id)
             .where(GameOpening.catalog_version == catalog.version, GameOpening.game_id.in_(list(result))))
    for assignment, opening in session.execute(query):
        result[assignment.game_id] = dict(catalog_version=catalog.version, status=assignment.status,
                                         id="variation:" + opening.slug if opening else UNKNOWN,
                                         name=opening.name if opening else "Nicht zugeordnet",
                                         family=opening.family_name if opening else "Nicht zugeordnet",
                                         eco=opening.eco if opening else None, matched_ply=assignment.matched_ply)
    return result


def reindex(db):
    catalog = get_catalog()
    with db.transaction() as session:
        ensure_catalog(session, catalog)
    cursor, count = "", 0
    while True:
        with db.transaction() as session:
            games = list(session.scalars(select(Game).where(Game.id > cursor).order_by(Game.id).limit(100)))
            if not games:
                break
            for game in games:
                # Import uses this same game lock before changing PGN or moves.
                game = session.scalar(select(Game).where(Game.id == game.id).with_for_update().execution_options(populate_existing=True))
                if game is None:
                    continue
                moves = [dict(ply=move.ply, fen_after=move.fen_after) for move in session.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply))]
                assign_game(session, game, game.initial_fen, moves, catalog)
                count += 1
            cursor = games[-1].id
    return count


def main():
    argparse.ArgumentParser(description="Installiert den aktuellen Eröffnungskatalog und ordnet bestehende Partien zu.").parse_args()
    count = reindex(Database())
    print(f"Katalog {get_catalog().version}: {count} Partien zugeordnet.")


if __name__ == "__main__":
    main()
