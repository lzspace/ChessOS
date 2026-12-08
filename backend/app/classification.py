"""Deterministic expected-points review from docs/Zugbewertungen.md.

Q=2W+D (0..2000); exact integer comparisons precede display rounding.
Training selection remains independent. No unvalidated sacrifice awards.
"""
from functools import lru_cache
import re

import chess

from .db import MoveClassification
from .openings import get_catalog, position_key

VERSION = "expected-points-v1"
MODEL = "stockfish-17.1-native-wdl"
POSITIVE = ("best", "excellent", "good")


def expected_q(evaluation, color):
    score = evaluation.get("score_white")
    if score and score["type"] == "mate":
        return 2000 if score["winner"] == ("white" if color else "black") else 0
    wdl = evaluation.get("wdl_white")
    if (not isinstance(wdl, (list, tuple)) or len(wdl) != 3
            or any(type(value) is not int or not 0 <= value <= 1000 for value in wdl) or sum(wdl) != 1000):
        return None
    w, d, loss = wdl
    return 2 * (w if color else loss) + d


def is_exact(evaluation):
    return bool(evaluation.get("complete")) and evaluation.get("bound") == "exact" and evaluation.get("score_white") is not None


def classify_pair(best, played, color, actual):
    b, p = expected_q(best, color), expected_q(played, color)
    score_b, score_p = best.get("score_white"), played.get("score_white")
    cp = ((score_b["value"] - score_p["value"]) * (1 if color else -1)
          if score_b and score_p and score_b["type"] == score_p["type"] == "cp" else None)
    top = best.get("pv", [])
    result = dict(status="provisional", base_class=None, display_class=None, features={},
                  expected_best=b / 2000 if b is not None else None, expected_played=p / 2000 if p is not None else None,
                  expected_loss_raw=(b - p) / 2000 if b is not None and p is not None else None,
                  expected_loss=max(0, b - p) / 2000 if b is not None and p is not None else None,
                  cp_loss=cp, best_move_uci=top[0]["uci"] if top else None, reason_codes=[])
    if not is_exact(best) or not is_exact(played):
        return dict(result, status="uncertain", reason_codes=["incomplete_or_bound"])
    if b is None or p is None:
        return dict(result, status="pending", reason_codes=["missing_wdl"])
    raw = b - p
    if raw < -10 or (cp is not None and cp < -50):
        return dict(result, status="uncertain", reason_codes=["contradictory_searches"])
    loss = max(0, raw)
    same_mate = (score_b["type"] == score_p["type"] == "mate"
                 and score_b["winner"] == score_p["winner"] and score_b["value"] == score_p["value"])
    # Saturated WDL alone never establishes equivalence.
    equal_alternative = loss <= 10 and (cp is not None and 0 <= cp <= 10 or same_mate)
    mate_involved = score_b["type"] == "mate" or score_p["type"] == "mate"
    peak_played = result["best_move_uci"] == actual and loss <= 10 and (not mate_involved or same_mate)
    if result["best_move_uci"] == actual and mate_involved and not same_mate:
        return dict(result, status="uncertain", reason_codes=["contradictory_mate_searches"])
    if result["best_move_uci"] == actual and loss > 10:
        return dict(result, status="uncertain", reason_codes=["contradictory_searches"])
    base = "best" if peak_played or equal_alternative else "excellent" if loss < 40 else "good" if loss < 100 else "inaccuracy" if loss < 200 else "mistake" if loss < 400 else "blunder"
    player = "white" if color else "black"
    features = {}
    if score_p["type"] == "mate" and score_p["winner"] != player and (score_b["type"] != "mate" or score_b["winner"] == player):
        features["allows_mate"] = True
    if score_b["type"] == "mate" and score_b["winner"] == player and (score_p["type"] != "mate" or score_p["winner"] != player):
        features["missed_mate"] = True
    return dict(result, base_class=base, display_class=base, features=features,
                reason_codes=["small_negative_difference"] if raw < 0 else ["expected_points_loss"])


def stable_classification(previous, current, previous_pair, current_pair):
    if (previous["status"] != "provisional" or current["status"] != "provisional"
            or previous["base_class"] != current["base_class"]
            or abs(round(previous["expected_loss"] * 2000) - round(current["expected_loss"] * 2000)) > 20):
        return dict(current, status="uncertain" if current["status"] != "pending" else "pending",
                    reason_codes=list(dict.fromkeys(current["reason_codes"] + ["classification_not_stable"])))
    # Mate outcome and distance must remain stable at both budgets.
    for before, after in zip(previous_pair, current_pair):
        a, b = before.get("score_white"), after.get("score_white")
        if a and b and (a["type"] == "mate" or b["type"] == "mate") and a != b:
            return dict(current, status="uncertain", reason_codes=["mate_not_stable"])
    if current["base_class"] == "best":
        # A peak can change between searches only if the played alternative is
        # independently equivalent at both budgets (classify_pair checks both).
        if previous["best_move_uci"] != current["best_move_uci"] and any(
                row["cp_loss"] is not None and row["cp_loss"] > 10 for row in (previous, current)):
            return dict(current, status="uncertain", reason_codes=["best_move_not_stable"])
    return dict(current, status="confirmed")


@lru_cache(maxsize=1)
def book_edges():
    edges = set()
    for entry in get_catalog().entries:
        board = chess.Board()
        for san in re.sub(r"\d+\.(?:\.\.)?", " ", entry["pgn"]).split():
            move = board.parse_san(san)
            edges.add((position_key(board.fen()), move.uci()))
            board.push(move)
    return frozenset(edges)


def apply_features(result, board, move, previous=None, alternatives=None):
    result = dict(result, features=dict(result["features"]))
    features = result["features"]
    features["forced"] = board.legal_moves.count() == 1
    features["book"] = (position_key(board.fen()), move.uci()) in book_edges()
    # Full opponent evidence is required; lack of it means unknown, not false.
    features["missed_chance"] = None
    if result["status"] == "confirmed" and previous and previous["status"] == "confirmed":
        if previous["expected_loss"] is not None and round(previous["expected_loss"] * 2000) >= 200:
            before_own = 2000 - round(previous["expected_best"] * 2000)
            features["missed_chance"] = (before_own < 1400 and round(result["expected_best"] * 2000) >= 1400
                                          and round(result["expected_played"] * 2000) <= 1100 and round(result["expected_loss"] * 2000) >= 300)
        else:
            features["missed_chance"] = False
    features["great"] = False
    if result["status"] == "confirmed" and not features["forced"] and alternatives:
        tests = []
        for pair_result, alternative, color in alternatives:
            alt_q = expected_q(alternative, color)
            played_q = round(pair_result["expected_played"] * 2000) if pair_result["expected_played"] is not None else None
            tests.append(pair_result["status"] == "provisional" and pair_result["expected_loss"] <= .02
                         and played_q is not None and played_q >= 900 and is_exact(alternative)
                         and alt_q is not None and played_q - alt_q >= 300)
        features["great"] = len(tests) == 2 and all(tests)
    # No sacrifice detector has passed the concept's independent quality gate.
    features["brilliant"] = None
    features["brilliant_status"] = "detector_not_validated"
    result["display_class"] = ("great" if features["great"] else "book" if features["book"] and result["base_class"] in POSITIVE
                               and result["status"] == "confirmed" else result["base_class"])
    return result


def save_classification(session, run_id, ply, values, evidence, comparisons=None):
    row = session.query(MoveClassification).filter_by(run_id=run_id, ply=ply, classification_policy_version=VERSION).one_or_none()
    if row is None:
        row = MoveClassification(run_id=run_id, ply=ply, classification_policy_version=VERSION)
        session.add(row)
    for key, value in values.items():
        setattr(row, key, value)
    row.evidence_ids = evidence
    row.model_version = MODEL
    row.catalog_version = get_catalog().version
    row.detector_version = "critical-alternative-v1"
    row.comparisons = comparisons or {}
    return row


def row_values(row):
    return {key: getattr(row, key) for key in ("status", "base_class", "display_class", "features", "expected_best", "expected_played",
                                             "expected_loss_raw", "expected_loss", "cp_loss", "best_move_uci", "reason_codes")}


def classification_map(session, run_id):
    keys = ("ply", "classification_policy_version", "status", "base_class", "display_class", "features", "expected_best", "expected_played",
            "expected_loss_raw", "expected_loss", "cp_loss", "best_move_uci", "reason_codes", "evidence_ids", "model_version", "catalog_version", "detector_version", "comparisons")
    return {row.ply: {key: getattr(row, key) for key in keys} for row in session.query(MoveClassification).filter_by(run_id=run_id)} if run_id else {}


def pending_classification(ply):
    return dict(ply=ply, status="pending", base_class=None, display_class=None, features={}, reason_codes=["not_classified"])


def review_move(board, move, scan, search, save, policy, previous=None):
    """Search/save callbacks keep leases and transaction ownership in the worker."""
    best_id, best, played_id, played = scan
    evidence = [best_id, played_id]
    first = classify_pair(best, played, board.turn, move.uci())
    save(apply_features(first, board, move, previous), evidence, {})
    b_id, b = search("confirm_best", policy.confirm_nodes)
    p_id, p = search("confirm_played", policy.confirm_nodes, move)
    evidence += [b_id, p_id]
    second = classify_pair(b, p, board.turn, move.uci())
    result = stable_classification(first, second, (best, played), (b, p))
    comparisons = dict(best_phase="confirm_best", played_phase="confirm_played", refined=False)
    stages = [("scan", policy.scan_nodes, first), ("confirm", policy.confirm_nodes, second)]
    if result["status"] != "confirmed":
        r_b_id, r_b = search("refine_best", policy.refine_nodes)
        r_p_id, r_p = search("refine_played", policy.refine_nodes, move)
        evidence += [r_b_id, r_p_id]
        refined = classify_pair(r_b, r_p, board.turn, move.uci())
        result = stable_classification(second, refined, (b, p), (r_b, r_p))
        stages = [("confirm", policy.confirm_nodes, second), ("refine", policy.refine_nodes, refined)]
        comparisons = dict(best_phase="refine_best", played_phase="refine_played", refined=True)
    alternatives = []
    if (result["status"] == "confirmed" and result["expected_loss"] <= .02
            and result["expected_played"] >= .45 and board.legal_moves.count() >= 2):
        allowed = [candidate for candidate in board.legal_moves if candidate != move]
        alternative_ids = []
        for stage, budget, pair in stages:
            a_id, alternative = search(stage + "_alternative", budget, roots=allowed)
            evidence.append(a_id)
            alternative_ids.append(a_id)
            alternatives.append((pair, alternative, board.turn))
        comparisons["alternative_ids"] = alternative_ids
    result = apply_features(result, board, move, previous, alternatives)
    save(result, evidence, comparisons)
    return result
