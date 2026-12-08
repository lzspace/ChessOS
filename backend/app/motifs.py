"""Bounded PV detectors. Evidence stability is not a calibrated probability."""
import argparse
import hashlib
import json
from math import sqrt
from pathlib import Path

import chess
from sqlalchemy import select
from .analysis import source_hash
from .classification import is_exact
from .db import AnalysisRun, Game, Move, MoveClassification, PositionEvaluation, MotifScan, MotifOpportunity, TrainingTask
from .training import board_at, prepare as prepare_training, values

VERSION = 'tactical-pv-v1'
MOTIFS = {'fork': 'Gabel', 'pin': 'Absolute Fesselung', 'loose_piece': 'Ungedeckte Figur'}
DATA = Path(__file__).resolve().parents[1] / 'data' / 'motifs'
WEIGHTS = {chess.PAWN: 100, chess.KNIGHT: 300, chess.BISHOP: 300, chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}


def material(board, color):
    return sum(value * (len(board.pieces(piece, color)) - len(board.pieces(piece, not color))) for piece, value in WEIGHTS.items())


def detect(board, pv):
    """Only a legal first-move geometry with a retained material gain in the PV."""
    if not board.is_valid() or board.is_game_over(claim_draw=True) or not pv:
        return {}
    branch, color = board.copy(stack=True), board.turn
    baseline = material(board, color)
    first = chess.Move.from_uci(pv[0]['uci'])
    if first not in branch.legal_moves:
        return {}
    captured = board.piece_at(first.to_square)
    pinned = {square for square in chess.SQUARES if board.color_at(square) == (not color) and board.is_pinned(not color, square)}
    try:
        for step in pv[:8]:
            move = chess.Move.from_uci(step['uci'])
            if move not in branch.legal_moves or branch.is_game_over(claim_draw=True):
                return {}
            branch.push(move)
    except (ValueError, KeyError):
        return {}
    gain = material(branch, color) - baseline
    if gain < 100:
        return {}
    after = board.copy(stack=True)
    after.push(first)
    found = {}
    targets = sorted(square for square in after.attacks(first.to_square) if after.color_at(square) == (not color) and after.piece_type_at(square) != chess.PAWN)
    # A fork must attack at least two valuable targets and the line must capture
    # one of those concrete targets; a transient geometric fork alone is rejected.
    fork_captured = False
    check = after.copy(stack=True)
    for index, step in enumerate(pv[1:8], 1):
        move = chess.Move.from_uci(step['uci'])
        if check.turn == color and check.is_capture(move):
            fork_captured |= index == 2 and move.from_square == first.to_square and move.to_square in targets
        check.push(move)
    if len(targets) >= 2 and fork_captured:
        found['fork'] = dict(targets=[chess.square_name(square) for square in targets], move=first.uci(), material_gain=gain)
    if first.to_square in pinned:
        found['pin'] = dict(targets=[chess.square_name(square) for square in sorted(pinned)], move=first.uci(), material_gain=gain)
    if captured and captured.color != color and captured.piece_type not in (chess.PAWN, chess.KING):
        if not any(move.to_square == first.to_square and after.is_capture(move) for move in after.legal_moves):
            found['loose_piece'] = dict(targets=[chess.square_name(first.to_square)], move=first.uci(), material_gain=gain)
    return found


def stable(board, pair):
    if (len(pair) != 2 or any(not is_exact(value) for value in pair)
            or not 0 < pair[0].get('budget', 0) < pair[1].get('budget', 0)):
        return {}
    results = [detect(board, value['pv']) for value in pair]
    return {motif: dict(results[1][motif], confidence='stable_evidence', probability=None)
            for motif in results[0].keys() & results[1].keys()
            if results[0][motif]['targets'] == results[1][motif]['targets'] and results[0][motif]['move'] == results[1][motif]['move']}


def scan(s, run, game):
    if s.scalar(select(MotifScan.id).where(MotifScan.run_id == run.id, MotifScan.detector_version == VERSION)):
        return
    inspected = covered = 0
    for row in s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply)):
        if (row.fen_before.split()[1] == 'w') != (game.color == 'white'):
            continue
        inspected += 1
        grade = s.scalar(select(MoveClassification).where(MoveClassification.run_id == run.id, MoveClassification.ply == row.ply))
        if not grade or grade.status != 'confirmed' or grade.expected_loss is None:
            continue
        phases = ['confirm', 'refine'] if grade.comparisons.get('refined') else ['scan', 'confirm']
        pairs, ids = [], []
        for phase in phases:
            evaluations = [s.scalar(select(PositionEvaluation).where(PositionEvaluation.run_id == run.id, PositionEvaluation.ply == row.ply, PositionEvaluation.phase == phase + '_' + role)) for role in ('best', 'played')]
            if any(value is None for value in evaluations):
                break
            pairs.append([values(value) for value in evaluations])
            ids.extend(value.id for value in evaluations)
        if len(pairs) != 2 or any(not is_exact(value) for pair in pairs for value in pair):
            continue
        covered += 1
        board = board_at(s, game, row.ply)
        best = stable(board, [pair[0] for pair in pairs])
        # Intermediate losses cannot reliably distinguish realization from a miss.
        if grade.expected_loss <= .02 or grade.expected_loss >= .10:
            for motif, facts in best.items():
                s.add(MotifOpportunity(run_id=run.id, ply=row.ply, motif=motif, direction='chance', detector_version=VERSION,
                    missed=grade.expected_loss >= .10, evidence=dict(facts=facts, evaluation_ids=ids,
                        lines=[pair[0]['pv'] for pair in pairs], expected_loss=grade.expected_loss, fen=board.fen())))
        # Threats are only the concrete avoidable opponent replies in played PVs.
        # This detector cannot establish a denominator of all avoided threats.
        threats = []
        for pair in pairs:
            played = pair[1]
            after = board.copy(stack=True)
            after.push_uci(row.uci)
            if not played['pv'] or played['pv'][0]['uci'] != row.uci:
                break
            threats.append(dict(played, pv=played['pv'][1:]))
        if len(threats) != 2 or grade.expected_loss < .10:
            continue
        after = board.copy(stack=True)
        after.push_uci(row.uci)
        for motif, facts in stable(after, threats).items():
            # If the same opponent motif also occurs after the best move,
            # the evidence does not establish that it was avoidable.
            defended = []
            for pair in pairs:
                line = pair[0]['pv']
                if not line:
                    continue
                alternative = board.copy(stack=True)
                alternative.push_uci(line[0]['uci'])
                defended.append(detect(alternative, line[1:]))
            if len(defended) != 2 or any(motif in result for result in defended):
                continue
            s.add(MotifOpportunity(run_id=run.id, ply=row.ply, motif=motif, direction='threat', detector_version=VERSION,
                missed=True, evidence=dict(facts=facts, evaluation_ids=ids, lines=[value['pv'] for value in threats], fen=after.fen(), expected_loss=grade.expected_loss)))
    s.add(MotifScan(run_id=run.id, detector_version=VERSION, inspected=inspected, covered=covered))


def interval(successes, count):
    if not count:
        return None
    z = 1.96
    p = successes / count
    center = (p + z*z / (2*count)) / (1 + z*z/count)
    half = z * sqrt(p*(1-p)/count + z*z/(4*count*count)) / (1 + z*z/count)
    return [max(0, center-half), min(1, center+half)]


def validate(dataset):
    rows = dataset['cases']
    if dataset.get('detector_version') != VERSION or dataset.get('split') != 'heldout':
        raise ValueError('Wrong detector or non-heldout split')
    if len({row['id'] for row in rows}) != len(rows):
        raise ValueError('Duplicate case IDs')
    report = {}
    for motif in MOTIFS:
        cases = [row for row in rows if row['motif'] == motif]
        if any(type(row['positive']) is not bool for row in cases):
            raise ValueError('Labels must be boolean')
        # Mirrored positions and variations of one family are not independent cases.
        families = [row['family'] for row in cases]
        unique = len(set(families)) == len(families)
        tp = fp = fn = tn = 0
        for row in cases:
            predicted = motif in stable(chess.Board(row['fen']), row['evaluations'])
            if predicted and row['positive']:
                tp += 1
            elif predicted:
                fp += 1
            elif row['positive']:
                fn += 1
            else:
                tn += 1
        precision, recall = tp / (tp+fp) if tp+fp else None, tp / (tp+fn) if tp+fn else None
        report[motif] = dict(positive=tp+fn, negative=tn+fp, tp=tp, fp=fp, fn=fn, tn=tn,
            precision=precision, recall=recall, precision_interval=interval(tp, tp+fp), recall_interval=interval(tp, tp+fn),
            enabled=bool(dataset.get('reviewed_by') and unique and tp+fn >= 30 and tn+fp >= 30 and precision is not None and precision >= .90))
    return report


def qualification():
    path = DATA / 'heldout.json'
    if not path.exists():
        return {motif: dict(enabled=False, reason='Kuratierten zurückgehaltenen Prüfsatz noch nicht abgenommen.', precision=None, recall=None) for motif in MOTIFS}
    try:
        report = validate(json.loads(path.read_text()))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return {motif: dict(value, dataset_sha256=digest) for motif, value in report.items()}
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        return {motif: dict(enabled=False, reason='Prüfsatz ungültig.') for motif in MOTIFS}


def overview(s, user_id, prepare=False):
    releases = qualification()
    runs = list(s.scalars(select(AnalysisRun).where(AnalysisRun.user_id == user_id, AnalysisRun.status == 'succeeded').order_by(AnalysisRun.created_at.desc()).limit(200)))
    chosen = {}
    for run in runs:
        game = s.get(Game, run.game_id)
        if run.game_id not in chosen and run.source_hash == source_hash(game):
            chosen[run.game_id] = (run, game)
    if prepare:
        prepare_training(s, user_id)
        for run, game in chosen.values():
            scan(s, run, game)
        s.flush()
    items, inspected, covered = [], 0, 0
    for run, game in chosen.values():
        audit = s.scalar(select(MotifScan).where(MotifScan.run_id == run.id, MotifScan.detector_version == VERSION))
        if audit:
            inspected += audit.inspected
            covered += audit.covered
        for row in s.scalars(select(MotifOpportunity).where(MotifOpportunity.run_id == run.id, MotifOpportunity.detector_version == VERSION)):
            task = s.scalar(select(TrainingTask.id).where(TrainingTask.run_id == run.id, TrainingTask.ply == row.ply))
            items.append(dict(id=row.id, motif=row.motif, direction=row.direction, missed=row.missed, evidence=row.evidence,
                game_id=game.id, ply=row.ply, white=game.white, black=game.black, time_class=game.time_class, task_id=task,
                published=releases[row.motif]['enabled']))
    motifs = []
    for motif, name in MOTIFS.items():
        rows = [row for row in items if row['motif'] == motif]
        chances = [row for row in rows if row['direction'] == 'chance']
        missed = sum(row['missed'] for row in chances)
        motifs.append(dict(id=motif, name=name, release=releases[motif], chances=len(chances), missed=missed,
            rate=missed/len(chances) if chances and releases[motif]['enabled'] else None,
            threats=sum(row['direction'] == 'threat' for row in rows), threat_rate=None,
            repeated=len({row['game_id'] for row in rows if row['missed']}) >= 3 and releases[motif]['enabled'],
            examples=rows))
    return dict(detector_version=VERSION, games=len(chosen), inspected=inspected, covered=covered, motifs=motifs,
        coverage='Nur stabile Materialgewinn-Varianten der ersten acht Halbzüge. Keine vollständige Motiverkennung.',
        threat_scope='Nur zugelassene, durch die bessere Variante vermeidbare Antworten; keine Quote über abgewendete Drohungen.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--validate', required=True)
    args = parser.parse_args()
    print(json.dumps(validate(json.loads(Path(args.validate).read_text())), indent=2))


if __name__ == '__main__':
    main()
