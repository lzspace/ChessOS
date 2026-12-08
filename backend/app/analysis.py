"""Analysis policy, scheduling and authenticated result serialization."""
import argparse
import hashlib
import json
import time
from dataclasses import asdict, dataclass

import chess
from sqlalchemy import func, select, update

from .db import AnalysisDecision, AnalysisRun, Game, MistakeEvent, Move, PositionEvaluation
from .classification import VERSION as CLASSIFICATION_VERSION, classification_map, pending_classification
from .openings import get_catalog
from .engine import NETWORKS, OPTIONS, SOURCE_COMMIT, VERSION

ACTIVE = ("queued", "running", "retry_wait")


@dataclass(frozen=True)
class Policy:
    version: str = "decision-loss-v1"
    scan_nodes: int = 100_000
    confirm_nodes: int = 1_000_000
    position_seconds: float = 10
    run_seconds: float = 1800
    candidate_cp: int = 100
    priority_cp: int = 200
    stability_cp: int = 100
    search_tolerance_cp: int = 50
    already_lost_cp: int = -500
    still_winning_cp: int = 800
    max_games: int = 200
    classify_moves: bool = False
    review_both: bool = False
    refine_nodes: int = 3_000_000
    classification_policy_version: str = CLASSIFICATION_VERSION
    catalog_version: str | None = None

    def configuration_key(self):
        return digest(dict(policy=asdict(self), engine=VERSION, source=SOURCE_COMMIT, networks=NETWORKS, options=OPTIONS))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def source_hash(game):
    return digest(dict(pgn=game.pgn, initial_fen=game.initial_fen, color=game.color, parse_status=game.parse_status))


def eligible(session, game, policy):
    if game.parse_status != "ok" or not game.initial_fen or game.variant != "chess" or game.time_class not in ("blitz", "rapid"):
        return False
    ids = list(session.scalars(select(Game.id).where(Game.user_id == game.user_id, Game.parse_status == "ok", Game.variant == "chess",
                                                    Game.time_class.in_(("blitz", "rapid"))).order_by(Game.ended_at.desc(), Game.id.desc()).limit(policy.max_games)))
    return game.id in ids


def enqueue(session, game, retry=False, policy=None):
    policy = policy or review_policy()
    if not eligible(session, game, policy):
        return None
    key, source = policy.configuration_key(), source_hash(game)
    previous = session.scalar(select(AnalysisRun).where(AnalysisRun.game_id == game.id, AnalysisRun.source_hash == source,
                                                        AnalysisRun.configuration_key == key).order_by(AnalysisRun.generation.desc()).limit(1))
    if previous and (previous.status in ACTIVE + ("succeeded",) or not retry):
        return previous
    move_count = len(list(session.scalars(select(Move.ply).where(Move.game_id == game.id))))
    starts_own = (chess.Board(game.initial_fen).turn == chess.WHITE) == (game.color == "white")
    total = move_count if policy.review_both else (move_count + 1) // 2 if starts_own else move_count // 2
    run = AnalysisRun(game_id=game.id, user_id=game.user_id, source_hash=source, configuration_key=key,
                      generation=previous.generation + 1 if previous else 1, policy_version=policy.version,
                      policy=asdict(policy), total_positions=total)
    session.add(run)
    session.flush()
    game.analysis_status = "queued"
    return run


def prioritize(run, game):
    """Promote an explicit user request without interrupting a live lease."""
    if run.status == "running" and run.lease_until <= time.time():
        run.status, run.lease_token = "queued", None
        game.analysis_status = "queued"
    if run.status == "queued":
        # Negative timestamps sort explicit requests before automatic backlog.
        run.available_at = -time.time()


def invalidate(session, game):
    session.execute(update(AnalysisRun).where(AnalysisRun.game_id == game.id, AnalysisRun.status.in_(ACTIVE)).values(
        status="cancelled", error_code="source_changed", message="Die Quellpartie wurde korrigiert.", finished_at=time.time()))
    game.analysis_status = "not_analyzed"


def review_policy():
    return Policy(version="move-review-v1", classify_moves=True, review_both=True, catalog_version=get_catalog().version)


def context_key(board, root_move, nodes, identity, policy, root_moves=None):
    value = dict(root_fen=board.root().fen(), history=[move.uci() for move in board.move_stack],
                 root_move=root_move.uci() if root_move else None, nodes=nodes, engine=identity, policy=policy if isinstance(policy, dict) else asdict(policy))
    if root_moves is not None:
        value["root_moves"] = sorted(move.uci() for move in root_moves)
    return digest(value)


def pair_assessment(best, played, color, actual_move, policy):
    result = dict(state="checked", reason="no_confirmed_candidate", loss_cp=None, category=None)
    if any(not value["complete"] or value["bound"] != "exact" or value["score_white"] is None for value in (best, played)):
        return dict(result, state="uncertain", reason="incomplete_or_bound")
    b, p = best["score_white"], played["score_white"]
    player = "white" if color else "black"
    if (b["type"] == "mate" and b["winner"] != player) or (b["type"] == "cp" and b["value"] * (1 if color else -1) <= policy.already_lost_cp):
        return dict(result, state="excluded", reason="already_lost")
    if b["type"] == p["type"] == "cp":
        own_best, own_played = (score["value"] * (1 if color else -1) for score in (b, p))
        loss = own_best - own_played
        if loss < -policy.search_tolerance_cp:
            return dict(result, state="uncertain", reason="contradictory_searches")
        result["loss_cp"] = max(0, loss)
        if own_played >= policy.still_winning_cp:
            return dict(result, state="excluded", reason="still_decisive_advantage")
        if loss >= policy.candidate_cp:
            result.update(state="candidate", category="cp_loss")
    elif p["type"] == "mate" and p["winner"] != player:
        result.update(state="candidate", category="allows_mate")
    elif b["type"] == "mate" and b["winner"] == player and (p["type"] != "mate" or p["winner"] != player):
        result.update(state="candidate", category="loses_forced_mate")
    if result["state"] == "candidate" and best["pv"] and best["pv"][0]["uci"] == actual_move:
        return dict(result, state="uncertain", reason="contradictory_searches", category=None)
    return result


def confirm_assessment(scan, confirmed, policy):
    if confirmed["state"] != "candidate" or confirmed["category"] != scan["category"]:
        return dict(confirmed, state="uncertain", reason="candidate_not_stable", category=None)
    if scan["loss_cp"] is not None and abs(scan["loss_cp"] - confirmed["loss_cp"]) > policy.stability_cp:
        return dict(confirmed, state="uncertain", reason="candidate_not_stable", category=None)
    return dict(confirmed, state="confirmed", reason="confirmed_at_higher_budget")


def run_json(run, game):
    return dict(id=run.id, game_id=run.game_id, status=run.status, policy_version=run.policy_version, policy=run.policy,
                engine=run.engine, expected_engine=VERSION, source_hash=run.source_hash, source_current=run.source_hash == source_hash(game),
                processed=run.processed_positions, total=run.total_positions,
                coverage=run.processed_positions / run.total_positions if run.total_positions else 0,
                coverage_unit="halfmoves" if run.policy.get("review_both") else "own_decisions", attempts=run.attempts, cpu_seconds=run.cpu_seconds, wall_seconds=run.wall_seconds,
                lease_expired=run.status == "running" and run.lease_until <= time.time(),
                error_code=run.error_code, message=run.message, created_at=run.created_at, finished_at=run.finished_at)


def latest_run(session, game):
    return session.scalar(select(AnalysisRun).where(AnalysisRun.game_id == game.id, AnalysisRun.source_hash == source_hash(game))
                          .order_by(AnalysisRun.created_at.desc(), AnalysisRun.id.desc()).limit(1))


def detail_json(session, run, game):
    result = run_json(run, game)
    result["queue_position"] = None
    if run.status == "queued":
        result["queue_position"] = 1 + session.scalar(select(func.count()).select_from(AnalysisRun).where(
            AnalysisRun.user_id == run.user_id, AnalysisRun.status == "queued",
            (AnalysisRun.available_at < run.available_at) | ((AnalysisRun.available_at == run.available_at) & (AnalysisRun.created_at < run.created_at))))
    decisions = list(session.scalars(select(AnalysisDecision).where(AnalysisDecision.run_id == run.id).order_by(AnalysisDecision.ply)))
    starts_white = chess.Board(game.initial_fen).turn == chess.WHITE
    result["decisions"] = [dict(**{key: getattr(row, key) for key in ("ply", "state", "reason", "loss_cp")},
                                own_move=(((row.ply - 1) % 2 == 0) == starts_white) == (game.color == "white")) for row in decisions]
    result["uncertain"] = sum(row.state == "uncertain" for row in decisions)
    result["evaluations"] = [{key: getattr(row, key) for key in ("id", "ply", "phase", "score_white", "bound", "depth", "nodes", "budget", "pv", "wdl_white", "complete")}
                             for row in session.scalars(select(PositionEvaluation).where(PositionEvaluation.run_id == run.id).order_by(PositionEvaluation.ply, PositionEvaluation.phase))]
    result["mistakes"] = [{key: getattr(row, key) for key in ("id", "ply", "category", "priority", "loss_cp", "evidence")}
                          for row in session.scalars(select(MistakeEvent).where(MistakeEvent.run_id == run.id).order_by(MistakeEvent.ply))]
    by_ply = classification_map(session, run.id)
    if run.source_hash == source_hash(game):
        plies = list(session.scalars(select(Move.ply).where(Move.game_id == game.id).order_by(Move.ply)))
    else:
        # A historical review must not be reshaped using a corrected PGN.
        plies = list(range(1, run.total_positions + 1)) if run.policy.get("review_both") else sorted(by_ply)
    result["classifications"] = [by_ply.get(ply, pending_classification(ply)) for ply in plies]
    result["classification_counts"] = {status: sum(row["status"] == status for row in result["classifications"]) for status in ("pending", "provisional", "confirmed", "uncertain")}
    if run.policy.get("classify_moves"):
        result["uncertain"] = result["classification_counts"]["uncertain"] + result["classification_counts"]["pending"]
    return result


def enqueue_existing(db):
    created = 0
    with db.transaction() as s:
        users = list(s.scalars(select(Game.user_id).distinct()))
    for user_id in users:
        with db.transaction() as s:
            ids = list(s.scalars(select(Game.id).where(Game.user_id == user_id, Game.parse_status == "ok", Game.variant == "chess",
                                                      Game.time_class.in_(("blitz", "rapid"))).order_by(Game.ended_at.desc(), Game.id.desc()).limit(Policy().max_games)))
        for game_id in ids:
            with db.transaction() as s:
                game = s.scalar(select(Game).where(Game.id == game_id).with_for_update())
                if game:
                    before = set(s.scalars(select(AnalysisRun.id).where(AnalysisRun.game_id == game.id)))
                    run = enqueue(s, game)
                    created += int(run is not None and run.id not in before)
    return created


def main():
    from .db import Database
    parser = argparse.ArgumentParser(description="Stellt vorhandene Partien für die aktuelle Analysepolicy bereit.")
    parser.add_argument("--enqueue-existing", action="store_true", required=True)
    parser.parse_args()
    print(f"{enqueue_existing(Database())} neue Analyseaufträge erstellt.")


if __name__ == "__main__":
    main()
