import hashlib
import re
from dataclasses import replace
from datetime import datetime

import chess
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.db import Game, GameOpening, Move, Opening, OpeningCatalog
from app.main import create_app
from app.openings import (CATALOG_PATH, assign_game, classify, ensure_catalog,
                          get_catalog, position_key, reindex)
from app.worker import work_once

FRENCH = "1. e4 e6 2. d4 d5 3. e5"
ITALIAN = "1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5"
UNKNOWN = "1. a3 a6"


def replay(line):
    board, moves = chess.Board(), []
    for ply, san in enumerate(re.sub(r"\d+\.", " ", line).split(), 1):
        move = board.parse_san(san)
        before = board.fen()
        board.push(move)
        moves.append(dict(ply=ply, uci=move.uci(), san=san, fen_before=before, fen_after=board.fen(), clock=None))
    return chess.STARTING_FEN, moves


def seed_game(client, db, line=FRENCH, color="white", outcome="win", time_class="rapid", ended="2026-11-01T00:00:00+00:00", assigned=True, parse_status="ok"):
    user_id = client.get("/v1/auth/session").json()["id"]
    profile_id = client.post("/v1/profiles", json={"username": "referenz"}).json()["id"]
    initial, moves = replay(line)
    result = "1/2-1/2" if outcome == "draw" else "1-0" if (color == "white") == (outcome == "win") else "0-1"
    white, black = ("referenz", "gegner") if color == "white" else ("gegner", "referenz")
    with db.transaction() as s:
        game = Game(user_id=user_id, profile_id=profile_id, provider_game_id="fixture-" + str(s.scalar(select(func.count()).select_from(Game))),
                    identity_source="provider_id", pgn=f'[White "{white}"]\n[Black "{black}"]\n[Result "{result}"]\n\n{line} {result}',
                    white=white, black=black, color=color, result=result,
                    ended_at=int(datetime.fromisoformat(ended).timestamp()), time_class=time_class, time_control="600", rating=1200,
                    parse_status=parse_status, initial_fen=initial if parse_status == "ok" else None,
                    parse_error=None if parse_status == "ok" else "Fehlerhafte PGN")
        s.add(game)
        s.flush()
        if parse_status == "ok":
            s.add_all(Move(game_id=game.id, **move) for move in moves)
        if assigned:
            assign_game(s, game, game.initial_fen, moves)
        return game.id, profile_id


def seed_repertoire(client, db):
    records = [
        dict(line=FRENCH, color="white", outcome="win", time_class="rapid", ended="2026-11-01T00:00:00+00:00"),
        dict(line="1. d4 e6 2. e4 d5 3. e5", color="black", outcome="draw", time_class="blitz", ended="2026-11-02T23:59:59+00:00"),
        dict(line=FRENCH, color="black", outcome="win", time_class="rapid", ended="2026-11-03T12:00:00+00:00"),
        dict(line=ITALIAN, color="white", outcome="loss", time_class="rapid", ended="2026-11-04T12:00:00+00:00"),
        dict(line=UNKNOWN, color="white", outcome="draw", time_class="rapid", ended="2026-11-30T23:59:59+00:00"),
        dict(line=UNKNOWN, color="black", outcome="loss", time_class="blitz", ended="2026-10-31T23:59:59+00:00", parse_status="error"),
        dict(line="1. e4 e6", color="white", outcome="draw", time_class="blitz", ended="2026-11-02T12:00:00+00:00"),
    ]
    for record in records:
        record["id"], record["profile_id"] = seed_game(client, db, **record)
    return records


def test_catalog_is_legal_versioned_and_idempotent(db):
    catalog = get_catalog()
    assert catalog.metadata["license"] == "CC0-1.0"
    assert catalog.metadata["checksum"] == hashlib.sha256(CATALOG_PATH.read_bytes()).hexdigest()
    assert catalog.metadata["entry_count"] == len(catalog.entries) > 40
    assert len({entry["id"] for entry in catalog.entries}) == len(catalog.entries)
    for entry in catalog.entries:
        initial, moves = replay(entry["pgn"])
        assert position_key(moves[-1]["fen_after"]) == entry["position_key"]
        assert classify(initial, moves)["opening_id"] == entry["id"]
    with db.transaction() as s:
        ensure_catalog(s)
        ensure_catalog(s)
        assert s.scalar(select(func.count()).select_from(OpeningCatalog)) == 1
        assert s.scalar(select(func.count()).select_from(Opening)) == len(catalog.entries)
        changed = replace(catalog, metadata={**catalog.metadata, "checksum": "0" * 64})
        with pytest.raises(ValueError, match="without a new version"):
            ensure_catalog(s, changed)


@pytest.mark.parametrize("first,second,expected", [
    (FRENCH, "1. d4 e6 2. e4 d5 3. e5", "french-advance"),
    ("1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 e6", "1. d4 Nf6 2. c4 e6 3. Nf3 d5 4. Nc3 c6", "semi-slav"),
])
def test_transpositions_reach_the_same_opening(first, second, expected):
    a, b = classify(*replay(first)), classify(*replay(second))
    assert a == b
    assert a["opening_id"].endswith("/" + expected)
    assert a["status"] == "matched"


def test_deepest_match_wins_and_unknown_is_explicit():
    match = classify(*replay("1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6"))
    assert match["opening_id"].endswith("/sicilian-najdorf")
    assert match["matched_ply"] == 10
    # A later return to a shallow position must not erase a deeper variant.
    match = classify(*replay(ITALIAN + " 4. Ng1 Bf8 5. Bf1 Nb8"))
    assert match["opening_id"].endswith("/italian-giuoco") and match["matched_ply"] == 6
    assert classify(*replay(UNKNOWN))["status"] == "unknown"
    assert classify(None, [], "error")["status"] == "parse_error"


def test_position_key_uses_side_castling_and_only_legal_en_passant():
    board = chess.Board()
    board.push_san("e4")
    fen = board.fen(en_passant="fen")
    parts = fen.split()
    phantom = " ".join(parts[:3] + ["-"] + ["17", "42"])
    assert position_key(fen) == position_key(phantom)
    assert position_key(fen) != position_key(fen.replace(" b ", " w "))
    assert position_key(chess.STARTING_FEN) != position_key(chess.STARTING_FEN.replace("KQkq", "-"))
    legal = "7k/8/8/3pP3/8/8/8/7K w - d6 0 1"
    assert position_key(legal) != position_key(legal.replace(" d6 ", " - "))
    pinned = "4r2k/8/8/3pP3/8/8/8/4K3 w - d6 0 1"
    assert position_key(pinned) == position_key(pinned.replace(" d6 ", " - "))


@pytest.mark.parametrize("filters", [
    {}, {"color": "white"}, {"color": "black"}, {"time_class": "blitz"}, {"time_class": "rapid"},
    {"color": "white", "time_class": "rapid"},
    {"start_date": "2026-11-01", "end_date": "2026-11-30"},
    {"start_date": "2026-11-02", "end_date": "2026-11-02"},
    {"color": "black", "time_class": "rapid", "start_date": "2026-11-02", "end_date": "2026-11-30"},
    {"start_date": "2026-12-01"},
])
def test_groups_results_and_game_drilldown_share_all_filters(client, db, filters):
    records = seed_repertoire(client, db)
    expected = [record for record in records if
                (not filters.get("color") or record["color"] == filters["color"]) and
                (not filters.get("time_class") or record["time_class"] == filters["time_class"]) and
                (not filters.get("start_date") or record["ended"][:10] >= filters["start_date"]) and
                (not filters.get("end_date") or record["ended"][:10] <= filters["end_date"])]
    expected_wins = sum(record["outcome"] == "win" for record in expected)
    expected_draws = sum(record["outcome"] == "draw" for record in expected)
    family_response = client.get("/v1/openings", params=filters)
    assert family_response.status_code == 200
    family = family_response.json()
    variation = client.get("/v1/openings", params={**filters, "level": "variation"}).json()
    listed = client.get("/v1/games", params={**filters, "limit": 50}).json()["items"]
    assert {game["id"] for game in listed} == {record["id"] for record in expected}
    assert family["summary"] == variation["summary"]
    for data in (family, variation):
        summary = data["summary"]
        assert summary["games"] == len(expected) == sum(row["games"] for row in data["items"])
        assert summary["wins"] == expected_wins and summary["draws"] == expected_draws
        assert summary["losses"] == len(expected) - expected_wins - expected_draws
        assert summary["score"] == ((expected_wins + expected_draws / 2) / len(expected) if expected else None)
        assert summary["matched"] + summary["unknown"] == summary["games"]
        ids = []
        for row in data["items"]:
            assert row["wins"] + row["draws"] + row["losses"] == row["games"]
            assert row["score"] == (row["wins"] + row["draws"] / 2) / row["games"]
            response = client.get("/v1/games", params={**filters, "color": row["color"], "opening_id": row["id"], "limit": 50})
            assert response.status_code == 200
            games = response.json()["items"]
            assert len(games) == row["games"]
            ids.extend(game["id"] for game in games)
        assert len(ids) == len(set(ids)) == len(expected)


def test_family_details_and_game_source_evidence(client, db):
    seed_repertoire(client, db)
    details = client.get("/v1/openings", params={"opening_id": "family:french", "level": "variation"}).json()
    assert details["summary"]["games"] == 4
    assert {row["id"] for row in details["items"]} == {"variation:french", "variation:french-advance"}
    games = client.get("/v1/games", params={"opening_id": "variation:french-advance"}).json()["items"]
    assert len(games) == 3
    game = client.get("/v1/games/" + games[0]["id"]).json()
    assert game["opening"]["eco"] == "C02"
    assert game["opening"]["matched_ply"] == 5
    assert game["opening"]["catalog_version"] == get_catalog().version
    assert game["analysis_status"] == "not_analyzed"


def test_small_samples_empty_state_and_invalid_inputs(client, db):
    empty = client.get("/v1/openings").json()
    assert empty["items"] == [] and empty["summary"]["score"] is None
    for _ in range(19):
        seed_game(client, db)
    row = client.get("/v1/openings").json()["items"][0]
    assert row["small_sample"] is True
    seed_game(client, db)
    assert client.get("/v1/openings").json()["items"][0]["small_sample"] is False
    for path in ("/v1/openings", "/v1/games"):
        assert client.get(path, params={"start_date": "2026-12-01", "end_date": "2026-11-01"}).status_code == 422
        assert client.get(path, params={"opening_id": "family:nonexistent"}).status_code == 422
        assert client.get(path, params={"opening_id": "malformed"}).status_code == 422
        assert client.get(path, params={"color": "red"}).status_code == 422
    assert client.get("/v1/openings?level=both").status_code == 422


def test_user_and_profile_isolation(client, db):
    _, profile_id = seed_game(client, db)
    with TestClient(create_app(db)) as other:
        other.headers["X-Requested-With"] = "ChessTrainer"
        assert other.post("/v1/auth/register", json={"username": "nutzer_b", "password": "ein-anderes-passwort"}).status_code == 201
        assert other.get("/v1/openings").json()["summary"]["games"] == 0
        assert other.get("/v1/openings", params={"opening_id": "family:french"}).json()["items"] == []
        assert other.get("/v1/openings", params={"profile_id": profile_id}).status_code == 404
    assert client.get("/v1/openings", params={"profile_id": profile_id}).json()["summary"]["games"] == 1
    client.post("/v1/auth/logout")
    assert client.get("/v1/openings").status_code == 401


def test_backfill_is_idempotent_and_missing_classification_is_visible(client, db):
    game_id, _ = seed_game(client, db, assigned=False)
    before = client.get("/v1/openings").json()["summary"]
    assert before["pending"] == 1 and before["unknown"] == 1 and before["games"] == 1
    assert reindex(db) == 1
    assert reindex(db) == 1
    after = client.get("/v1/openings").json()["summary"]
    assert after["pending"] == 0 and after["matched"] == 1 and after["games"] == 1
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(GameOpening)) == 1
        assert s.get(GameOpening, (game_id, get_catalog().version)).matched_ply == 5


def test_import_assigns_openings_and_deletion_cascades(client, db, provider):
    profile_id = client.post("/v1/profiles", json={"username": "referenz"}).json()["id"]
    for _ in range(2):
        client.post(f"/v1/profiles/{profile_id}/sync", json={"start_date": "2026-11-01", "end_date": "2026-11-30"})
        work_once(db, provider[0])
    summary = client.get("/v1/openings").json()["summary"]
    assert (summary["games"], summary["matched"], summary["unknown"], summary["parse_errors"]) == (3, 1, 2, 1)
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(GameOpening)) == 3
    client.delete("/v1/profiles/" + profile_id)
    assert client.get("/v1/openings").json()["summary"]["games"] == 0
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(GameOpening)) == 0
        assert s.scalar(select(func.count()).select_from(Opening)) == get_catalog().metadata["entry_count"]


def test_migration_preserves_slice1_data_and_matches_orm(tmp_path, monkeypatch):
    from alembic import command
    from alembic.autogenerate import compare_metadata
    from alembic.config import Config
    from alembic.migration import MigrationContext
    from pathlib import Path
    from app.db import Base, Database, Profile, User
    path = tmp_path / "migration.db"
    monkeypatch.setenv("DATABASE_URL", "sqlite:///" + str(path))
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.upgrade(config, "0001")
    db = Database("sqlite:///" + str(path))
    with db.transaction() as s:
        user = User(username="existing", password_hash="not-a-login")
        s.add(user)
        s.flush()
        s.add(Profile(user_id=user.id, username="referenz"))
    command.upgrade(config, "head")
    with db.engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []
    assert reindex(db) == 0
    with db.transaction() as s:
        assert s.scalar(select(User.username)) == "existing"
    db.engine.dispose()
