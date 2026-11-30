import json
import time
from datetime import datetime, timezone

import chess
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.db import Archive, Game, Job, Move, ProviderLease
from app.main import create_app
from app.pgn import parse_pgn
from app.provider import ChessCom, ProviderError
from app.worker import cache_lifetime, claim, game_identity, import_job, LeaseLost, work_once

PERIOD = {"start_date": "2026-11-01", "end_date": "2026-11-30"}


def schedule(client, username="referenz", **headers):
    response = client.post("/v1/profiles", json={"username": username})
    assert response.status_code == 201
    profile = response.json()
    response = client.post(f"/v1/profiles/{profile['id']}/sync", json=PERIOD, headers=headers)
    assert response.status_code == 202
    return profile, response.json()["job_id"]


def test_import_replay_results_and_duplicate_safety(client, db, provider):
    adapter, calls = provider
    profile, job_id = schedule(client, "Referenz")
    assert work_once(db, adapter)
    job = client.get("/v1/jobs/" + job_id).json()
    assert (job["state"], job["processed"], job["imported"], job["parse_errors"]) == ("succeeded", 3, 3, 1)
    games = client.get("/v1/games").json()["items"]
    assert len(games) == 3
    good = next(game for game in games if game["result"] == "0-1")
    assert (good["white"], good["black"], good["color"], good["analysis_status"]) == ("referenz", "gegner", "white", "not_analyzed")
    detail = client.get("/v1/games/" + good["id"]).json()
    assert [move["uci"] for move in detail["moves"]] == ["f2f3", "e7e5", "g2g4", "d8h4"]
    assert chess.Board(detail["moves"][-1]["fen_after"]).is_checkmate()
    assert detail["moves"][0]["clock"] == 595
    black = next(game for game in games if game["color"] == "black")
    assert black["result"] == "1/2-1/2"
    bad = next(game for game in games if game["parse_status"] == "error")
    assert client.get("/v1/games/" + bad["id"]).json()["moves"] == []
    assert "Ke9" in client.get("/v1/games/" + bad["id"] + "/pgn").text
    _, again = schedule(client)
    work_once(db, adapter)
    assert client.get("/v1/jobs/" + again).json()["imported"] == 0
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(Game)) == 3
        assert s.scalar(select(func.count()).select_from(Move)) == 10
    assert any(request.headers.get("if-none-match") == '"november-v1"' for request in calls)
    assert any(request.headers.get("if-modified-since") for request in calls)


def test_user_isolation_and_csrf(client, db, provider):
    profile, job_id = schedule(client)
    work_once(db, provider[0])
    game_id = client.get("/v1/games").json()["items"][0]["id"]
    with TestClient(create_app(db)) as other:
        other.headers["X-Requested-With"] = "ChessTrainer"
        assert other.post("/v1/auth/register", json={"username": "nutzer_b", "password": "ein-anderes-passwort"}).status_code == 201
        assert other.get("/v1/games").json()["items"] == []
        assert other.get("/v1/profiles").json() == []
        for path in ("/games/" + game_id, "/games/" + game_id + "/pgn", "/jobs/" + job_id, "/games?profile_id=" + profile["id"]):
            assert other.get("/v1" + path).status_code == 404
        assert other.post("/v1/profiles/" + profile["id"] + "/sync", json=PERIOD).status_code == 404
        assert other.delete("/v1/profiles/" + profile["id"]).status_code == 404
    assert client.post("/v1/auth/logout", headers={"Origin": "https://evil.example"}).status_code == 403
    token = client.cookies.get("chess_session")
    assert client.post("/v1/auth/logout").status_code == 200
    client.cookies.set("chess_session", token)
    assert client.get("/v1/games").status_code == 401


@pytest.mark.parametrize("username,code,state", [("missing", "profile_not_found", "failed"), ("limited", "rate_limited", "retry_wait")])
def test_visible_provider_errors(client, db, provider, username, code, state):
    _, job_id = schedule(client, username)
    work_once(db, provider[0])
    job = client.get("/v1/jobs/" + job_id).json()
    assert (job["state"], job["error_code"]) == (state, code)
    assert ("404" if username == "missing" else "429") in job["message"]
    if username == "limited":
        for _ in range(2):
            with db.transaction() as s:
                s.get(Job, job_id).available_at = 0
            work_once(db, provider[0])
        job = client.get("/v1/jobs/" + job_id).json()
        assert job["state"] == "failed" and job["attempts"] == 3


def test_idempotency_and_cancel_prevent_late_writes(client, db, provider):
    profile, job_id = schedule(client, **{"Idempotency-Key": "sync-one"})
    same = client.post(f"/v1/profiles/{profile['id']}/sync", json=PERIOD, headers={"Idempotency-Key": "sync-one"})
    assert same.json()["job_id"] == job_id
    changed = client.post(f"/v1/profiles/{profile['id']}/sync", json={**PERIOD, "start_date": "2026-11-02"}, headers={"Idempotency-Key": "sync-one"})
    assert changed.status_code == 409
    reservation = claim(db)
    assert reservation[0] == job_id and claim(db) is None
    assert client.delete("/v1/profiles/" + profile["id"]).status_code == 200
    with pytest.raises(LeaseLost):
        import_job(db, provider[0], *reservation)
    assert client.get("/v1/jobs/" + job_id).json()["state"] == "cancelled"
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(Game)) == 0
        assert s.scalar(select(func.count()).select_from(Archive)) == 0


def test_expired_lease_is_reclaimed(client, db, provider):
    _, job_id = schedule(client)
    old = claim(db)
    with db.transaction() as s:
        s.get(Job, job_id).lease_until = 0
        s.get(ProviderLease, "chess.com").expires_at = 0
    new = claim(db)
    assert new[0] == old[0] and new[1] != old[1]
    with pytest.raises(LeaseLost):
        import_job(db, provider[0], *old)
    import_job(db, provider[0], *new)
    assert client.get("/v1/jobs/" + job_id).json()["state"] == "succeeded"


def test_deleted_profile_removes_games_moves_and_cache(client, db, provider):
    profile, _ = schedule(client)
    work_once(db, provider[0])
    assert client.delete("/v1/profiles/" + profile["id"], headers={"Idempotency-Key": "delete-once"}).status_code == 200
    assert client.delete("/v1/profiles/" + profile["id"], headers={"Idempotency-Key": "delete-once"}).status_code == 200
    with db.transaction() as s:
        for model in (Game, Move, Archive):
            assert s.scalar(select(func.count()).select_from(model)) == 0


def test_limit_latest_50_date_filter_pagination(client, db, provider):
    original = json.loads((__import__('pathlib').Path(__file__).parent / "fixtures/november.json").read_text())
    base = original["games"][0]
    games = []
    for i in range(70):
        game = {**base, "uuid": f"fixture-{i}", "end_time": int(datetime(2026, 11, 10, tzinfo=timezone.utc).timestamp()) + i}
        games.append(game)
    games.extend([{**base, "uuid": "unsupported", "rules": "chess960"}, {**base, "uuid": "bullet", "time_class": "bullet"}, {**base, "uuid": "outside", "end_time": 1}])
    adapter = provider[0]
    original_get = adapter.get
    adapter.get = lambda path, headers=None: ({"games": games}, httpx.Headers()) if path.endswith("/2026/11") else original_get(path, headers)
    _, job_id = schedule(client)
    work_once(db, adapter)
    assert client.get("/v1/jobs/" + job_id).json()["processed"] == 50
    first = client.get("/v1/games?limit=25").json()
    second = client.get("/v1/games", params={"limit": 25, "cursor": first["next_cursor"]}).json()
    assert len(first["items"]) == len(second["items"]) == 25
    assert second["next_cursor"] is None
    assert not set(g["id"] for g in first["items"]) & set(g["id"] for g in second["items"])
    assert second["items"][-1]["ended_at"] == games[20]["end_time"]
    assert client.get("/v1/games?color=black").json()["items"] == []
    assert client.get("/v1/games?time_class=blitz").json()["items"] == []
    assert client.get("/v1/games?cursor=invalid").status_code == 422


@pytest.mark.parametrize("fen,moves,final_piece", [
    (None, "1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. O-O", None),
    ("7k/P7/8/8/8/8/8/7K w - - 0 1", "1. a8=Q+", chess.QUEEN),
    ("7k/8/8/3pP3/8/8/8/7K w - d6 0 1", "1. exd6", chess.PAWN),
])
def test_special_moves(fen, moves, final_piece):
    headers = '[White "referenz"]\n[Black "gegner"]\n[Result "1-0"]\n'
    if fen:
        headers += f'[SetUp "1"]\n[FEN "{fen}"]\n'
    initial, parsed, error = parse_pgn(headers + "\n" + moves + " 1-0", "referenz", "gegner", "1-0")
    assert error is None and initial and parsed
    board = chess.Board(parsed[-1]["fen_after"])
    if final_piece:
        assert board.piece_at(chess.A8 if final_piece == chess.QUEEN else chess.D6).piece_type == final_piece
    else:
        assert board.king(chess.WHITE) == chess.G1 and board.piece_at(chess.F1).piece_type == chess.ROOK


def test_cache_policy_and_safe_identity():
    assert cache_lifetime(httpx.Headers({"Cache-Control": "public, max-age=120", "Age": "20"})) == 100
    assert cache_lifetime(httpx.Headers({"Cache-Control": "no-cache, max-age=120"})) == 0
    assert game_identity({"url": "https://www.chess.com/game/live/123?foo=bar"}) == ("url:live:123", "url")
    assert game_identity({"pgn": "raw"}) == game_identity({"pgn": "raw"})


def test_adapter_handles_timeouts_and_5xx():
    for status in (429, 500, 503):
        adapter = ChessCom(httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(status, headers={"Retry-After": "3"}))))
        with pytest.raises(ProviderError) as error:
            adapter.get("/player/referenz")
        assert error.value.retryable and error.value.retry_after == 3
        adapter.close()
    def timeout(request):
        raise httpx.ReadTimeout("test", request=request)
    adapter = ChessCom(httpx.Client(transport=httpx.MockTransport(timeout)))
    with pytest.raises(ProviderError) as error:
        adapter.get("/player/referenz")
    assert error.value.code == "provider_unavailable" and error.value.retryable
    adapter.close()


def test_cached_archive_not_requested_before_expiry(client, db, provider):
    schedule(client)
    adapter, calls = provider
    work_once(db, adapter)
    with db.transaction() as s:
        for snapshot in s.scalars(select(Archive)):
            snapshot.expires_at = time.time() + 100
    before = len(calls)
    schedule(client)
    work_once(db, adapter)
    assert len(calls) == before + 1  # Public profile check only.
