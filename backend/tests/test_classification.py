from dataclasses import replace
import os
from pathlib import Path

import chess
import pytest
from sqlalchemy import func, select

from app.analysis import Policy, enqueue, review_policy
from app.analysis_worker import work_once
from app.classification import (VERSION, apply_features, classify_pair, expected_q,
                                stable_classification)
from app.db import AnalysisRun, Game, MoveClassification
from app.engine import Stockfish
from tests.test_slice2 import seed_game
from tests.test_slice3 import FixtureEngine


def evaluation(q=1400, cp=200, uci="e2e4", color=chess.WHITE):
    w, d = divmod(q, 2)
    wdl = [w, d, 1000 - w - d]
    return dict(score_white=dict(type="cp", value=cp if color else -cp), bound="exact", complete=True,
                wdl_white=wdl if color else list(reversed(wdl)), pv=[dict(uci=uci)], nodes=100_000, depth=16)


def pair(loss_q, color=chess.WHITE):
    return evaluation(2000, 400, color=color), evaluation(2000 - loss_q, 200, "d2d4", color)


@pytest.mark.parametrize("loss,expected", [(0, "excellent"), (39, "excellent"), (40, "good"), (99, "good"),
                                         (100, "inaccuracy"), (199, "inaccuracy"), (200, "mistake"), (399, "mistake"),
                                         (400, "blunder"), (2000, "blunder")])
@pytest.mark.parametrize("color", [chess.WHITE, chess.BLACK])
def test_exact_expected_points_boundaries_for_both_colors(loss, expected, color):
    result = classify_pair(*pair(loss, color), color, "d2d4")
    assert result["base_class"] == expected and result["status"] == "provisional"
    assert result["expected_loss"] == loss / 2000


@pytest.mark.parametrize("cp,loss,expected", [(10, 10, "best"), (11, 10, "excellent"), (10, 11, "excellent"), (100, 0, "excellent")])
def test_equivalent_alternative_needs_both_tolerances(cp, loss, expected):
    result = classify_pair(evaluation(2000, 1000), evaluation(2000 - loss, 1000 - cp, "d2d4"), chess.WHITE, "d2d4")
    assert result["base_class"] == expected


@pytest.mark.parametrize("difference,status", [(-10, "provisional"), (-11, "uncertain")])
def test_negative_expected_differences_are_not_hidden(difference, status):
    result = classify_pair(evaluation(1200, 200), evaluation(1200 - difference, 200, "d2d4"), chess.WHITE, "d2d4")
    assert result["status"] == status and result["expected_loss_raw"] == difference / 2000
    assert result["expected_loss"] == 0


@pytest.mark.parametrize("wdl", [None, [500, 300, 300], [1, 2], [-1, 1001, 0], [1.0, 999, 0]])
def test_missing_or_invalid_wdl_does_not_invent_a_class(wdl):
    best = {**evaluation(), "wdl_white": wdl}
    result = classify_pair(best, evaluation(1000, 0, "d2d4"), chess.WHITE, "d2d4")
    assert result["status"] == "pending" and result["base_class"] is None
    assert result["cp_loss"] == 200 and result["expected_best"] is None


def test_bounds_and_incomplete_searches_remain_uncertain():
    for fields in ({"bound": "lower"}, {"complete": False}):
        value = classify_pair({**evaluation(), **fields}, evaluation(1000, 0), chess.WHITE, "d2d4")
        assert value["status"] == "uncertain" and value["base_class"] is None


@pytest.mark.parametrize("difference,status", [(20, "confirmed"), (21, "uncertain")])
def test_confirmation_tolerance_is_exact(difference, status):
    a = pair(200)
    b = pair(200 + difference)
    before = classify_pair(*a, chess.WHITE, "d2d4")
    after = classify_pair(*b, chess.WHITE, "d2d4")
    assert stable_classification(before, after, a, b)["status"] == status


def test_mate_outcomes_distance_and_saturated_wdl():
    mate = {**evaluation(), "score_white": dict(type="mate", value=3, winner="white"), "wdl_white": None}
    maintained = {**mate, "pv": [dict(uci="d2d4")]}
    result = classify_pair(mate, maintained, chess.WHITE, "d2d4")
    assert result["base_class"] == "best"
    lost_mate = classify_pair(mate, evaluation(2000, 1500, "d2d4"), chess.WHITE, "d2d4")
    assert lost_mate["base_class"] == "excellent" and lost_mate["features"]["missed_mate"]
    longer = {**maintained, "score_white": dict(type="mate", value=4, winner="white")}
    assert classify_pair(mate, longer, chess.WHITE, "d2d4")["base_class"] == "excellent"
    changed = classify_pair(mate, longer, chess.WHITE, "d2d4")
    assert stable_classification(result, changed, (mate, maintained), (mate, longer))["status"] == "uncertain"
    assert expected_q(mate, chess.BLACK) == 0 and expected_q(mate, chess.WHITE) == 2000
    allowed = classify_pair(evaluation(1000), {**mate, "score_white": dict(type="mate", value=-1, winner="black")}, chess.WHITE, "d2d4")
    assert allowed["base_class"] == "blunder" and allowed["features"]["allows_mate"]


def test_book_requires_the_specific_continuation_and_never_hides_a_bad_class():
    board = chess.Board()
    best, played = pair(400)
    best["pv"] = [dict(uci="g1f3")]
    played["pv"] = [dict(uci="e2e4")]
    bad = classify_pair(best, played, chess.WHITE, "e2e4")
    bad["status"] = "confirmed"
    row = apply_features(bad, board, chess.Move.from_uci("e2e4"))
    assert row["features"]["book"] and row["display_class"] == "blunder"
    unknown = apply_features(bad, board, chess.Move.from_uci("a2a3"))
    assert not unknown["features"]["book"]


def test_great_requires_two_independent_excluded_root_searches():
    board, move = chess.Board(), chess.Move.from_uci("e2e4")
    raw = classify_pair(evaluation(1400, 200), evaluation(1400, 200), chess.WHITE, move.uci())
    confirmed = {**raw, "status": "confirmed"}
    good_alt = evaluation(1000, 0, "d2d4")
    row = apply_features(confirmed, board, move, alternatives=[(raw, good_alt, True)] * 2)
    assert row["features"]["great"] and row["display_class"] == "great"
    row = apply_features(confirmed, board, move, alternatives=[(raw, good_alt, True)])
    assert not row["features"]["great"]
    row = apply_features(confirmed, board, move, alternatives=[(raw, good_alt, True), (raw, evaluation(1200), True)])
    assert not row["features"]["great"]
    assert row["features"]["brilliant"] is None and row["features"]["brilliant_status"] == "detector_not_validated"


def test_forced_move_does_not_receive_a_performance_award():
    board = chess.Board("5R1k/8/5K2/8/8/8/8/8 b - - 0 1")
    assert board.legal_moves.count() == 1
    move = next(iter(board.legal_moves))
    raw = classify_pair(evaluation(1000, 0, move.uci(), False), evaluation(1000, 0, move.uci(), False), False, move.uci())
    row = apply_features({**raw, "status": "confirmed"}, board, move, alternatives=[(raw, evaluation(0), False)] * 2)
    assert row["features"]["forced"] and not row["features"]["great"]


def test_missed_chance_requires_confirmed_opponent_error():
    board, move = chess.Board(), chess.Move.from_uci("d2d4")
    row = classify_pair(evaluation(1500), evaluation(1000, 0, "d2d4"), True, move.uci())
    row["status"] = "confirmed"
    previous = dict(status="confirmed", expected_best=.6, expected_played=.4, expected_loss=.2)
    assert apply_features(row, board, move, previous)["features"]["missed_chance"] is True
    assert apply_features(row, board, move, {**previous, "status": "provisional"})["features"]["missed_chance"] is None
    assert apply_features(row, board, move, {**previous, "expected_loss": .09})["features"]["missed_chance"] is False
    assert apply_features(row, board, move, {**previous, "expected_best": .3})["features"]["missed_chance"] is False


def test_worker_classifies_both_colors_and_exposes_labels_per_move(client, db):
    game_id, _ = seed_game(client, db)
    with db.transaction() as s:
        run = enqueue(s, s.get(Game, game_id))
        run_id = run.id
    engine = FixtureEngine(["e2e4", "e7e6", "d2d4", "d7d5", "e4e5"])
    work_once(db, lambda: engine)
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["status"] == "succeeded", result
    assert result["total"] == 5 and result["coverage_unit"] == "halfmoves"
    assert result["classification_counts"] == dict(pending=0, provisional=0, confirmed=5, uncertain=0)
    assert all(row["base_class"] == "blunder" for row in result["classifications"])
    assert len(result["mistakes"]) == 3  # training remains own-color only
    game = client.get("/v1/games/" + game_id).json()
    assert all(move["classification"]["status"] == "confirmed" for move in game["moves"])
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(MoveClassification)) == 5
        assert enqueue(s, s.get(Game, game_id)).id == run_id


def test_refinement_compares_the_two_higher_budgets(client, db):
    game_id, _ = seed_game(client, db, line="1. e4")
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id)).id
    class BoundaryEngine(FixtureEngine):
        def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
            value = super().evaluate(board, nodes, seconds, root_move, **kwargs)
            loss = 39 if nodes == 100_000 else 40 if nodes == 1_000_000 else 41
            data = evaluation(1500 - loss if root_move else 1500, 0 if root_move else 200,
                              value["pv"][0]["uci"], board.turn)
            return {**value, "wdl_white": data["wdl_white"]}
    work_once(db, lambda: BoundaryEngine(["e2e4"]))
    result = client.get("/v1/analyses/" + run_id).json()
    row = result["classifications"][0]
    assert row["status"] == "confirmed" and row["base_class"] == "good"
    assert row["comparisons"]["refined"] and row["comparisons"]["best_phase"] == "refine_best"
    assert len(row["evidence_ids"]) == 6


def test_old_analysis_is_retained_and_unclassified_moves_are_pending(client, db):
    game_id, _ = seed_game(client, db)
    with db.transaction() as s:
        legacy = enqueue(s, s.get(Game, game_id), policy=Policy())
        old_id = legacy.id
    def engine():
        return FixtureEngine(["e2e4", "e7e6", "d2d4", "d7d5", "e4e5"])
    work_once(db, engine)
    old = client.get("/v1/analyses/" + old_id).json()
    assert old["classification_counts"]["pending"] == 5
    new_id = client.post(f"/v1/games/{game_id}/analysis").json()["run_id"]
    assert new_id != old_id
    work_once(db, engine)
    assert client.get("/v1/analyses/" + new_id).json()["classification_counts"]["confirmed"] == 5
    assert client.get("/v1/analyses/" + old_id).json() == old


def test_classification_survives_partial_failure_and_resumes(client, db):
    game_id, _ = seed_game(client, db, line="1. e4")
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id)).id
    work_once(db, lambda: FixtureEngine(["e2e4"], fail_at=3))
    partial = client.get("/v1/analyses/" + run_id).json()
    assert partial["classifications"][0]["status"] == "provisional"
    with db.transaction() as s:
        s.get(AnalysisRun, run_id).available_at = 0
    work_once(db, lambda: FixtureEngine(["e2e4"]))
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["classifications"][0]["status"] == "confirmed"
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(MoveClassification)) == 1


def test_new_review_uses_a_separate_policy_identity():
    assert review_policy().configuration_key() != Policy().configuration_key()
    assert review_policy().classify_moves and review_policy().review_both
    assert replace(review_policy(), refine_nodes=9).configuration_key() != review_policy().configuration_key()
    assert VERSION == "expected-points-v1"


def test_worker_searches_every_other_legal_root_for_great(client, db):
    game_id, _ = seed_game(client, db, line="1. e4")
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id)).id
    class BestEngine(FixtureEngine):
        def __init__(self):
            super().__init__(["e2e4"])
            self.allowed = []
        def evaluate(self, board, nodes, seconds, root_move=None, *, root_moves=None):
            value = super().evaluate(board, nodes, seconds, root_move, root_moves=root_moves)
            if root_moves is not None:
                self.allowed.append(({move.uci() for move in root_moves}, nodes))
                return {**value, "score_white": dict(type="cp", value=0), "wdl_white": [500, 0, 500]}
            return {**value, "score_white": dict(type="cp", value=200), "wdl_white": [700, 0, 300],
                    "pv": [dict(uci="e2e4", san="e4", fen_after="ignored; worker validates") ]}
    engine = BestEngine()
    work_once(db, lambda: engine)
    row = client.get("/v1/analyses/" + run_id).json()["classifications"][0]
    assert row["status"] == "confirmed" and row["display_class"] == "great" and row["base_class"] == "best"
    expected = {move.uci() for move in chess.Board().legal_moves} - {"e2e4"}
    assert engine.allowed == [(expected, 100_000), (expected, 1_000_000)]
    assert len(row["comparisons"]["alternative_ids"]) == 2


def test_historical_classes_are_not_reshaped_by_corrected_source(client, db):
    from app.analysis import invalidate
    from app.db import Move
    from sqlalchemy import delete
    game_id, _ = seed_game(client, db)
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id)).id
    work_once(db, lambda: FixtureEngine(["e2e4", "e7e6", "d2d4", "d7d5", "e4e5"]))
    before = client.get("/v1/analyses/" + run_id).json()
    with db.transaction() as s:
        game = s.get(Game, game_id)
        game.pgn += "\n"
        invalidate(s, game)
        s.execute(delete(Move).where(Move.game_id == game_id, Move.ply > 1))
    after = client.get("/v1/analyses/" + run_id).json()
    assert after["classifications"] == before["classifications"]
    assert not after["source_current"]


def test_real_stockfish_review_produces_native_wdl_for_both_colors(client, db):
    home = Path(os.getenv("STOCKFISH_HOME", str(Path(__file__).resolve().parents[2] / ".engine/stockfish-17.1")))
    if not (home / "manifest.json").exists() and os.getenv("REQUIRE_STOCKFISH_TESTS") != "1":
        pytest.skip("Pinned Stockfish not installed")
    game_id, _ = seed_game(client, db, line="1. e4 e5 2. Nf3")
    policy = replace(review_policy(), version="move-review-smoke", scan_nodes=2000, confirm_nodes=10_000, refine_nodes=20_000,
                     position_seconds=2, run_seconds=60)
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id), policy=policy).id
    work_once(db, Stockfish)
    result = client.get("/v1/analyses/" + run_id).json()
    assert result["status"] == "succeeded", result
    assert result["total"] == 3 and result["processed"] == 3
    assert len(result["classifications"]) == 3
    for row in result["classifications"]:
        assert row["status"] in ("confirmed", "uncertain")
        assert 0 <= row["expected_best"] <= 1 and 0 <= row["expected_played"] <= 1
    for value in result["evaluations"]:
        assert value["wdl_white"] is not None and sum(value["wdl_white"]) == 1000
