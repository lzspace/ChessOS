"""Separate CPU worker, with durable per-search evidence and per-decision commits."""
import logging
import resource
import time

import chess
from sqlalchemy import and_, func, or_, select, update

from .analysis import (Policy, confirm_assessment, context_key, eligible,
                       pair_assessment, source_hash)
from .db import (AnalysisDecision, AnalysisRun, Database, Game, MistakeEvent, Move,
                 MoveClassification, PositionEvaluation, identifier)
from .classification import VERSION as CLASSIFICATION_VERSION, review_move, row_values, save_classification
from .openings import get_catalog
from .engine import EngineError, Stockfish, legal_pv

LEASE_SECONDS = 90
logger = logging.getLogger(__name__)


class LeaseLost(Exception):
    pass


def claim(db):
    now, token = time.time(), identifier()
    with db.transaction() as s:
        condition = or_(and_(AnalysisRun.status.in_(("queued", "retry_wait")), AnalysisRun.available_at <= now),
                        and_(AnalysisRun.status == "running", AnalysisRun.lease_until <= now))
        run = s.scalar(select(AnalysisRun).where(condition).order_by(AnalysisRun.available_at, AnalysisRun.created_at).limit(1).with_for_update(skip_locked=True))
        if run is None:
            return None
        claimed = s.execute(update(AnalysisRun).where(AnalysisRun.id == run.id, condition).values(
            status="running", lease_token=token, lease_until=now + LEASE_SECONDS, attempts=AnalysisRun.attempts + 1)).rowcount
        return (run.id, token) if claimed else None


def owned(s, run_id, token):
    # All writers lock game before run, including source correction and deletion.
    reference = s.get(AnalysisRun, run_id)
    if reference is None:
        raise LeaseLost()
    game = s.scalar(select(Game).where(Game.id == reference.game_id).with_for_update())
    run = s.scalar(select(AnalysisRun).where(AnalysisRun.id == run_id).with_for_update().execution_options(populate_existing=True))
    if (game is None or run is None or run.status != "running" or run.lease_token != token
            or run.lease_until <= time.time() or run.source_hash != source_hash(game)):
        raise LeaseLost()
    run.lease_until = time.time() + LEASE_SECONDS
    return run, game


def evaluation_values(row):
    return {key: getattr(row, key) for key in ("score_white", "bound", "depth", "nodes", "budget", "pv", "wdl_white", "complete")}


def analyze_run(db, engine, run_id, token):
    started = time.monotonic()
    with db.transaction() as s:
        run, game = owned(s, run_id, token)
        policy = Policy(**run.policy)
        policy_snapshot = run.policy
        if policy.classify_moves and (policy.classification_policy_version != CLASSIFICATION_VERSION or policy.catalog_version != get_catalog().version):
            raise EngineError("classification_changed", "Zugbewertung oder Eröffnungskatalog wurden verändert. Bitte einen neuen Analyselauf starten.")
        if not eligible(s, game, policy):
            raise EngineError("analysis_limit", "Die Partie gehört nicht zu den jüngsten 200 analysierbaren Partien.")
        if run.engine is not None and run.engine != engine.identity:
            raise EngineError("engine_changed", "Die Engine oder NNUE-Dateien wurden während dieses Analyselaufs verändert.")
        run.engine = engine.identity
        game.analysis_status = "running"
        initial, color = game.initial_fen, game.color == "white"
        moves = [dict(ply=move.ply, uci=move.uci, fen_before=move.fen_before, fen_after=move.fen_after) for move in s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply))]

    def search(board, ply, phase, nodes, root_move=None, roots=None):
        key = context_key(board, root_move, nodes, engine.identity, policy_snapshot, roots)
        with db.transaction() as s:
            owned(s, run_id, token)
            saved = s.scalar(select(PositionEvaluation).where(PositionEvaluation.run_id == run_id, PositionEvaluation.ply == ply, PositionEvaluation.phase == phase))
            if saved:
                if saved.context_key != key:
                    raise EngineError("context_changed", "Der Suchkontext stimmt nicht mehr mit der gespeicherten Analyse überein.")
                return saved.id, evaluation_values(saved)
        if time.monotonic() - started > policy.run_seconds:
            raise EngineError("run_timeout", "Das Zeitbudget dieser Partie ist ausgeschöpft.")
        values = engine.evaluate(board.copy(stack=True), nodes, policy.position_seconds, root_move, **({"root_moves": roots} if roots is not None else {}))
        # Validate even adapter output before persistence; no unchecked branch reaches UI.
        pv = legal_pv(board, [chess.Move.from_uci(step["uci"]) for step in values["pv"]])
        if root_move and pv and pv[0]["uci"] != root_move.uci():
            raise EngineError("invalid_pv", "Die Variante prüft nicht den gespielten Zug.", True)
        if roots is not None and (not pv or pv[0]["uci"] not in {allowed.uci() for allowed in roots}):
            raise EngineError("invalid_pv", "Die Variante verwendet keinen erlaubten Alternativzug.", True)
        values = dict(values, pv=pv)
        with db.transaction() as s:
            owned(s, run_id, token)
            evaluation = PositionEvaluation(run_id=run_id, ply=ply, phase=phase, context_key=key, **values)
            s.add(evaluation)
            s.flush()
            return evaluation.id, values

    board = chess.Board(initial)
    for row in moves:
        move, ply = chess.Move.from_uci(row["uci"]), row["ply"]
        if board.is_game_over(claim_draw=False):
            raise EngineError("source_terminal", "Die Zugfolge wird nach einer bereits beendeten Brettstellung fortgesetzt.")
        if board.fen() != row["fen_before"] or move not in board.legal_moves:
            raise EngineError("source_invalid", "Die gespeicherte Zugfolge widerspricht der Quellstellung.")
        if board.turn == color or policy.review_both:
            with db.transaction() as s:
                owned(s, run_id, token)
                completed = s.scalar(select(AnalysisDecision.id).where(AnalysisDecision.run_id == run_id, AnalysisDecision.ply == ply))
            if not completed:
                best_id, best = search(board, ply, "scan_best", policy.scan_nodes)
                played_id, played = search(board, ply, "scan_played", policy.scan_nodes, move)
                assessment = pair_assessment(best, played, board.turn, move.uci(), policy)
                evidence = [best_id, played_id]
                if policy.classify_moves:
                    with db.transaction() as s:
                        owned(s, run_id, token)
                        previous_row = s.scalar(select(MoveClassification).where(MoveClassification.run_id == run_id,
                            MoveClassification.ply == ply - 1, MoveClassification.classification_policy_version == CLASSIFICATION_VERSION))
                        previous = row_values(previous_row) if previous_row else None
                    def find(phase, nodes, root=None, roots=None):
                        return search(board, ply, phase, nodes, root, roots)
                    def save(values, ids, comparisons):
                        with db.transaction() as s:
                            owned(s, run_id, token)
                            save_classification(s, run_id, ply, values, ids, comparisons)
                    review_move(board, move, (best_id, best, played_id, played), find, save, policy, previous)
                if assessment["state"] == "candidate":
                    confirmed_best_id, confirmed_best = search(board, ply, "confirm_best", policy.confirm_nodes)
                    confirmed_played_id, confirmed_played = search(board, ply, "confirm_played", policy.confirm_nodes, move)
                    confirmed = pair_assessment(confirmed_best, confirmed_played, board.turn, move.uci(), policy)
                    assessment = confirm_assessment(assessment, confirmed, policy)
                    evidence += [confirmed_best_id, confirmed_played_id]
                with db.transaction() as s:
                    run, game = owned(s, run_id, token)
                    s.add(AnalysisDecision(run_id=run_id, ply=ply, state=assessment["state"], reason=assessment["reason"], loss_cp=assessment["loss_cp"]))
                    if assessment["state"] == "confirmed" and board.turn == color:
                        loss = assessment["loss_cp"]
                        s.add(MistakeEvent(run_id=run_id, ply=ply, category=assessment["category"], loss_cp=loss,
                                           priority="high" if loss is None or loss >= policy.priority_cp else "normal", evidence=evidence))
                    run.processed_positions += 1
        board.push(move)
        if board.fen() != row["fen_after"]:
            raise EngineError("source_invalid", "Die gespeicherte Folgestellung stimmt nicht überein.")
    with db.transaction() as s:
        run, game = owned(s, run_id, token)
        run.status, run.finished_at = "succeeded", time.time()
        run.error_code = None
        unit = "Halbzügen beider Farben" if policy.review_both else "eigenen Entscheidungen"
        run.message = f"{run.processed_positions} von {run.total_positions} {unit} geprüft."
        uncertain = s.scalar(select(func.count()).select_from(AnalysisDecision).where(AnalysisDecision.run_id == run_id, AnalysisDecision.state == "uncertain"))
        if policy.classify_moves:
            uncertain = s.scalar(select(func.count()).select_from(MoveClassification).where(MoveClassification.run_id == run_id, MoveClassification.status != "confirmed"))
        game.analysis_status = "partial" if uncertain else "analyzed"


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def work_once(db, engine_factory=Stockfish):
    reservation = claim(db)
    if reservation is None:
        return False
    run_id, token = reservation
    engine, started, cpu_started = None, time.monotonic(), child_cpu()
    try:
        engine = engine_factory()
        analyze_run(db, engine, run_id, token)
    except LeaseLost:
        with db.transaction() as s:
            s.execute(update(AnalysisRun).where(AnalysisRun.id == run_id, AnalysisRun.lease_token == token,
                                               AnalysisRun.status == "running").values(status="cancelled", finished_at=time.time(),
                                               error_code="source_changed", message="Quelle gelöscht, verändert oder Auftrag ersetzt."))
    except Exception as error:
        if not isinstance(error, EngineError):
            logger.error("analysis_failure run_id=%s exception_type=%s", run_id, type(error).__name__)
            error = EngineError("analysis_failed", "Die Analyse wurde unterbrochen.", True)
        try:
            with db.transaction() as s:
                run, game = owned(s, run_id, token)
                run.error_code, run.message = error.code, error.message
                if error.retryable and run.attempts < 3:
                    run.status, run.available_at = "retry_wait", time.time() + 2 ** run.attempts
                    game.analysis_status = "partial" if run.processed_positions else "queued"
                else:
                    run.status, run.finished_at = "failed", time.time()
                    game.analysis_status = "partial" if run.processed_positions else "failed"
        except LeaseLost:
            pass
    finally:
        if engine is not None:
            engine.close()
        with db.transaction() as s:
            s.execute(update(AnalysisRun).where(AnalysisRun.id == run_id, AnalysisRun.lease_token == token).values(
                cpu_seconds=AnalysisRun.cpu_seconds + max(0, child_cpu() - cpu_started),
                wall_seconds=AnalysisRun.wall_seconds + time.monotonic() - started))
    return True


def main():
    db = Database()
    try:
        while True:
            if not work_once(db):
                time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
