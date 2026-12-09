import os
import sys
import time
from pathlib import Path

import chess
import chess.engine
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.analysis import Policy, confirm_assessment, context_key, enqueue, invalidate, pair_assessment, source_hash
from app.analysis_worker import LeaseLost, analyze_run, claim, work_once
from app.db import AnalysisDecision, AnalysisRun, Game, MistakeEvent, PositionEvaluation
from app.engine import EngineError, Stockfish, legal_pv, normalize_score
from app.main import create_app
from tests.test_slice2 import seed_game


class FixtureEngine:
    identity = dict(name="Fixture engine (not Stockfish)", binary_sha256="fixture-v1", networks={}, options={})

    def __init__(self, moves, color=chess.WHITE, fail_at=None, bound="exact", unstable=False, callback=None):
        self.moves, self.color, self.fail_at = moves, color, fail_at
        self.bound, self.unstable, self.callback = bound, unstable, callback
        self.calls = []

    def evaluate(self, board, nodes, seconds, root_move=None, *, root_moves=None):
        self.calls.append((board.copy(stack=True), nodes, root_move))
        if self.callback:
            callback, self.callback = self.callback, None
            callback()
        if len(self.calls) == self.fail_at:
            raise EngineError("engine_timeout", "Fixture interruption", True)
        actual = self.moves[len(board.move_stack)]
        move = root_move or (root_moves[0] if root_moves else next(move for move in board.legal_moves if move.uci() != actual))
        own_score = 0 if root_move else 210 if nodes > 100_000 else 200
        if self.unstable and nodes > 100_000 and root_move:
            own_score = 180
        wdl = [700, 0, 300] if not root_move else [500, 0, 500]
        return dict(score_white=dict(type="cp", value=own_score * (1 if board.turn else -1)), bound=self.bound,
                    depth=14, nodes=nodes, budget=nodes, pv=legal_pv(board, [move]), wdl_white=wdl if board.turn else list(reversed(wdl)), complete=True)

    def close(self):
        pass


def prepare(client, db, color="white"):
    game_id, profile_id = seed_game(client, db, color=color)
    with db.transaction() as s:
        run = enqueue(s, s.get(Game, game_id), policy=Policy())
        run_id = run.id
    moves = ["e2e4", "e7e6", "d2d4", "d7d5", "e4e5"]
    return game_id, profile_id, run_id, moves


@pytest.mark.parametrize("color,own_plies", [("white", [1, 3, 5]), ("black", [2, 4])])
def test_two_stage_analysis_perspectives_and_source_history(client, db, color, own_plies):
    game_id, _, run_id, moves = prepare(client, db, color)
    before = client.get("/v1/analyses/" + run_id).json()
    assert before["coverage"] == 0 and before["mistakes"] == [] and before["decisions"] == []
    engine = FixtureEngine(moves, color == "white")
    assert work_once(db, lambda: engine)
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["status"] == "succeeded" and result["coverage"] == 1
    assert result["total"] == len(own_plies)
    assert [row["ply"] for row in result["mistakes"]] == own_plies
    assert all(row["loss_cp"] == 210 and row["priority"] == "high" for row in result["mistakes"])
    assert all(len(row["evidence"]) == 4 for row in result["mistakes"])
    for row in result["evaluations"]:
        if row["phase"].endswith("best"):
            assert row["score_white"]["value"] > 0 if color == "white" else row["score_white"]["value"] < 0
    for board, nodes, root in engine.calls:
        assert [move.uci() for move in board.move_stack] == moves[:len(board.move_stack)]
        assert board.turn == (color == "white")
        if root:
            assert root.uci() == moves[len(board.move_stack)]
        assert nodes in (100_000, 1_000_000)
    assert client.get("/v1/games/" + game_id).json()["analysis_status"] == "analyzed"


@pytest.mark.parametrize("bound,unstable", [("lower", False), ("exact", True)])
def test_bounds_and_unstable_candidates_are_not_confirmed(client, db, bound, unstable):
    game_id, _, run_id, moves = prepare(client, db)
    work_once(db, lambda: FixtureEngine(moves, bound=bound, unstable=unstable))
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["status"] == "succeeded" and result["mistakes"] == []
    assert result["uncertain"] == result["total"]
    assert client.get("/v1/games/" + game_id).json()["analysis_status"] == "partial"


def test_failure_resume_reuses_searches_and_never_duplicates_results(client, db):
    _, _, run_id, moves = prepare(client, db)
    first = FixtureEngine(moves, fail_at=5)
    work_once(db, lambda: first)
    partial = client.get("/v1/analyses/" + run_id).json()
    assert partial["status"] == "retry_wait" and partial["processed"] == 1
    assert partial["coverage"] == 1 / 3
    assert len(partial["decisions"]) == len(partial["mistakes"]) == 1
    with db.transaction() as s:
        s.get(AnalysisRun, run_id).available_at = 0
    second = FixtureEngine(moves)
    work_once(db, lambda: second)
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["status"] == "succeeded" and result["attempts"] == 2
    assert len(result["evaluations"]) == 12 and len(second.calls) == 8
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(AnalysisDecision)) == 3
        assert s.scalar(select(func.count()).select_from(MistakeEvent)) == 3


def test_phase_checkpoint_survives_failure_mid_decision(client, db):
    _, _, run_id, moves = prepare(client, db)
    work_once(db, lambda: FixtureEngine(moves, fail_at=2))
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PositionEvaluation)) == 1
        s.get(AnalysisRun, run_id).available_at = 0
    engine = FixtureEngine(moves)
    work_once(db, lambda: engine)
    assert len(engine.calls) == 11
    assert client.get("/v1/analyses/" + run_id).json()["coverage"] == 1


def test_expired_lease_is_reclaimed_and_old_worker_cannot_write(client, db):
    _, _, run_id, moves = prepare(client, db)
    first = claim(db)
    assert claim(db) is None
    with db.transaction() as s:
        s.get(AnalysisRun, run_id).lease_until = 0
    second = claim(db)
    assert first[0] == second[0] and first[1] != second[1]
    with pytest.raises(LeaseLost):
        analyze_run(db, FixtureEngine(moves), *first)
    analyze_run(db, FixtureEngine(moves), *second)
    assert client.get("/v1/analyses/" + run_id).json()["coverage"] == 1


def test_deletion_during_search_cannot_reinsert_results(client, db):
    _, profile_id, run_id, moves = prepare(client, db)
    def delete():
        assert client.delete("/v1/profiles/" + profile_id).status_code == 200
    work_once(db, lambda: FixtureEngine(moves, callback=delete))
    assert client.get("/v1/analyses/" + run_id).status_code == 404
    with db.transaction() as s:
        for model in (AnalysisRun, PositionEvaluation, AnalysisDecision, MistakeEvent):
            assert s.scalar(select(func.count()).select_from(model)) == 0


def test_source_change_and_engine_change_preserve_evidence(client, db):
    game_id, _, run_id, moves = prepare(client, db)
    work_once(db, lambda: FixtureEngine(moves, fail_at=2))
    with db.transaction() as s:
        run = s.get(AnalysisRun, run_id)
        run.available_at = 0
    changed = FixtureEngine(moves)
    changed.identity = {**changed.identity, "binary_sha256": "different"}
    work_once(db, lambda: changed)
    assert client.get("/v1/analyses/" + run_id).json()["error_code"] == "engine_changed"
    with db.transaction() as s:
        game = s.get(Game, game_id)
        old_source = source_hash(game)
        game.pgn += "\n"
        invalidate(s, game)
        assert source_hash(game) != old_source
        new = enqueue(s, game)
        assert new.id != run_id
    assert client.get("/v1/analyses/" + run_id).json()["source_current"] is False
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PositionEvaluation)) == 1


def test_source_correction_during_search_cancels_stale_writer(client, db):
    game_id, _, old_id, moves = prepare(client, db)
    def correct():
        with db.transaction() as s:
            game = s.get(Game, game_id)
            game.pgn += "\n"
            invalidate(s, game)
            enqueue(s, game)
    work_once(db, lambda: FixtureEngine(moves, callback=correct))
    assert client.get("/v1/analyses/" + old_id).json()["status"] == "cancelled"
    replacement = client.get("/v1/games/" + game_id).json()["analysis"]
    assert replacement["id"] != old_id and replacement["status"] == "queued"
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PositionEvaluation)) == 0


def test_retries_are_bounded_and_manual_retry_creates_new_history(client, db):
    game_id, _, run_id, moves = prepare(client, db)
    for _ in range(3):
        with db.transaction() as s:
            s.get(AnalysisRun, run_id).available_at = 0
        work_once(db, lambda: FixtureEngine(moves, fail_at=1))
    failed = client.get("/v1/analyses/" + run_id).json()
    assert failed["status"] == "failed" and failed["attempts"] == 3
    new = client.post(f"/v1/games/{game_id}/analysis").json()["run_id"]
    assert new != run_id
    assert client.get("/v1/analyses/" + run_id).json()["status"] == "failed"


def test_existing_games_are_queued_once(client, db):
    from app.analysis import enqueue_existing
    seed_game(client, db)
    assert enqueue_existing(db) == 1
    assert enqueue_existing(db) == 0


def test_authorization_and_request_idempotency(client, db):
    game_id, _, run_id, _ = prepare(client, db)
    requested = []
    for _ in range(2):
        requested.append(client.post(f"/v1/games/{game_id}/analysis", headers={"Idempotency-Key": "same-analysis"}).json()["run_id"])
    assert requested[0] == requested[1]
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(AnalysisRun)) == 2  # legacy run retained alongside new review
    with TestClient(create_app(db)) as other:
        other.headers["X-Requested-With"] = "ChessTrainer"
        other.post("/v1/auth/register", json={"username": "other_user", "password": "another-long-password"})
        assert other.get("/v1/analyses/" + run_id).status_code == 404
        assert other.post(f"/v1/games/{game_id}/analysis").status_code == 404


def test_latest_game_limit_and_invalid_pgn(client, db):
    ids = [seed_game(client, db)[0] for _ in range(3)]
    with db.transaction() as s:
        ordered = list(s.scalars(select(Game).order_by(Game.ended_at.desc(), Game.id.desc())))
        assert enqueue(s, ordered[0], policy=Policy(max_games=2))
        assert enqueue(s, ordered[-1], policy=Policy(max_games=2)) is None
    bad_id, _ = seed_game(client, db, parse_status="error")
    assert client.post(f"/v1/games/{bad_id}/analysis").status_code == 409
    assert len(ids) == 3


@pytest.mark.parametrize("turn,score,expected", [
    (chess.WHITE, chess.engine.Cp(120), {"type": "cp", "value": 120}),
    (chess.BLACK, chess.engine.Cp(120), {"type": "cp", "value": -120}),
    (chess.BLACK, chess.engine.Mate(3), {"type": "mate", "value": -3, "winner": "black"}),
    (chess.WHITE, chess.engine.Mate(0), {"type": "mate", "value": 0, "winner": "black"}),
    (chess.WHITE, chess.engine.MateGiven, {"type": "mate", "value": 0, "winner": "white"}),
])
def test_score_normalization_including_mate_zero(turn, score, expected):
    assert normalize_score(chess.engine.PovScore(score, turn)) == expected


def test_mate_is_not_converted_to_centipawns_and_lost_positions_are_excluded():
    def value(score):
        return dict(score_white=score, complete=True, bound="exact", pv=[dict(uci="e2e4")])
    best = value(dict(type="cp", value=50))
    mate = value(dict(type="mate", value=-2, winner="black"))
    candidate = pair_assessment(best, mate, chess.WHITE, "f2f3", Policy())
    assert candidate["category"] == "allows_mate" and candidate["loss_cp"] is None
    assert confirm_assessment(candidate, candidate, Policy())["state"] == "confirmed"
    lost = pair_assessment(value(dict(type="cp", value=-600)), mate, chess.WHITE, "f2f3", Policy())
    assert lost["state"] == "excluded"


@pytest.mark.parametrize("fen,expected", [
    ("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", {"type": "cp", "value": 0}),
    ("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1", {"type": "mate", "value": 0, "winner": "white"}),
])
def test_terminal_stalemate_and_checkmate(fen, expected):
    engine = Stockfish.__new__(Stockfish)
    engine.engine = None
    assert engine.evaluate(chess.Board(fen), 100, 1)["score_white"] == expected


def test_history_and_search_settings_are_part_of_context_key():
    board = chess.Board()
    for san in ["Nf3", "Nf6", "Ng1", "Ng8"] * 2:
        board.push_san(san)
    assert board.is_repetition(3)
    identity = FixtureEngine.identity
    first = context_key(board, None, 100, identity, Policy())
    assert first != context_key(chess.Board(board.fen()), None, 100, identity, Policy())
    assert first != context_key(board, chess.Move.from_uci("e2e4"), 100, identity, Policy())
    assert first != context_key(board, None, 200, identity, Policy())
    assert first != context_key(board, None, 100, {**identity, "binary_sha256": "other"}, Policy())
    assert first != context_key(board, None, 100, identity, Policy(version="other"))


@pytest.mark.parametrize("fen,uci,square,piece", [
    ("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "e1g1", chess.F1, chess.ROOK),
    ("7k/P7/8/8/8/8/8/7K w - - 0 1", "a7a8q", chess.A8, chess.QUEEN),
])
def test_special_moves_in_displayed_engine_variations(fen, uci, square, piece):
    line = legal_pv(chess.Board(fen), [chess.Move.from_uci(uci)])
    assert chess.Board(line[0]["fen_after"]).piece_at(square).piece_type == piece
    with pytest.raises(EngineError):
        legal_pv(chess.Board(fen), [chess.Move.from_uci("a1a8") if uci == "a7a8q" else chess.Move.from_uci("e1e8")])


def fixture_uci(hang=False, bound=False):
    adapter = Stockfish.__new__(Stockfish)
    command = [sys.executable, str(Path(__file__).parent / "fixtures/uci_engine.py")]
    if hang:
        command.append("--hang")
    if bound:
        command.append("--lowerbound")
    adapter.engine = chess.engine.SimpleEngine.popen_uci(command, timeout=2)
    if hang:
        # Keep the short search timeout, independent of Python process startup.
        adapter.engine.timeout = 0.1
    adapter.identity = FixtureEngine.identity
    return adapter


def test_real_uci_transport_uses_root_moves_and_white_perspective():
    adapter = fixture_uci()
    try:
        board = chess.Board()
        value = adapter.evaluate(board, 100, 1, chess.Move.from_uci("e2e4"))
        assert value["pv"][0]["uci"] == "e2e4" and value["score_white"]["value"] == 75
        board.push_san("e4")
        value = adapter.evaluate(board, 100, 1, chess.Move.from_uci("c7c5"))
        assert value["pv"][0]["uci"] == "c7c5" and value["score_white"]["value"] == -75
    finally:
        adapter.close()


def test_hung_uci_process_is_stopped_by_wallclock_timeout():
    adapter = fixture_uci(hang=True)
    started = time.monotonic()
    with pytest.raises(EngineError, match="Zeitlimit"):
        adapter.evaluate(chess.Board(), 100, 0.02)
    assert time.monotonic() - started < 3
    assert adapter.engine is None


def test_uci_bounds_are_inverted_for_black_when_normalized_to_white():
    adapter = fixture_uci(bound=True)
    try:
        board = chess.Board()
        assert adapter.evaluate(board, 100, 1)["bound"] == "lower"
        board.push_san("e4")
        assert adapter.evaluate(board, 100, 1)["bound"] == "upper"
    finally:
        adapter.close()


def test_benchmark_rejects_too_small_a_corpus(client, db):
    from app.benchmark_analysis import benchmark
    seed_game(client, db)
    user_id = client.get("/v1/auth/session").json()["id"]
    with pytest.raises(ValueError, match="Nur 1 geeignete Partien"):
        benchmark(db, user_id, 100, "Too small; must not be extrapolated")


def test_real_stockfish_pinned_build_when_installed():
    home = Path(os.getenv("STOCKFISH_HOME", str(Path(__file__).resolve().parents[2] / ".engine/stockfish-17.1")))
    if not (home / "manifest.json").exists() and os.getenv("REQUIRE_STOCKFISH_TESTS") != "1":
        pytest.skip("Pinned Stockfish not installed; fixture tests are not engine quality tests")
    engine = Stockfish()
    try:
        board = chess.Board("7k/8/5KQ1/8/8/8/8/8 w - - 0 1")
        for position, winner in ((board, "white"), (board.mirror(), "black")):
            value = engine.evaluate(position, 20_000, 5)
            assert value["score_white"]["type"] == "mate"
            assert value["score_white"]["winner"] == winner
            assert value["pv"]
    finally:
        engine.close()


def test_explicit_request_promotes_waiting_game(client, db):
    from dataclasses import replace
    from app.analysis import detail_json, prioritize
    game_id, _, first_id, _ = prepare(client, db)
    with db.transaction() as s:
        game = s.get(Game, game_id)
        second = enqueue(s, game, policy=replace(Policy(), version="priority-test"))
        second_id = second.id
        prioritize(second, game)
    with db.transaction() as s:
        second = s.get(AnalysisRun, second_id)
        assert detail_json(s, second, s.get(Game, game_id))["queue_position"] == 1
    assert claim(db)[0] == second_id
    assert claim(db)[0] == first_id


def test_explicit_request_recovers_expired_but_not_live_lease(client, db):
    from app.analysis import prioritize, run_json
    game_id, _, run_id, _ = prepare(client, db)
    _, token = claim(db)
    with db.transaction() as s:
        run, game = s.get(AnalysisRun, run_id), s.get(Game, game_id)
        prioritize(run, game)
        assert run.status == "running" and run.lease_token == token
        run.lease_until = 0
        assert run_json(run, game)["lease_expired"]
        prioritize(run, game)
        assert run.status == "queued" and run.lease_token is None
    with pytest.raises(LeaseLost):
        analyze_run(db, FixtureEngine([]), run_id, token)
    assert claim(db)[0] == run_id
