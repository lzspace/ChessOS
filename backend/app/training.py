"""Conservative source-position exercises; no motif or transfer diagnosis."""
import chess
from sqlalchemy import select
from .analysis import source_hash
from .classification import is_exact, expected_q, classify_pair, stable_classification
from .db import Game, Move, AnalysisRun, MistakeEvent, MoveClassification, PositionEvaluation, TrainingTask
from .engine import Stockfish, EngineError, legal_pv

VERSION = "source-exercise-v1"


def board_at(s, game, ply):
    board = chess.Board(game.initial_fen)
    for row in s.scalars(select(Move).where(Move.game_id == game.id, Move.ply < ply).order_by(Move.ply)):
        board.push_uci(row.uci)
    return board


def values(row):
    return {key: getattr(row, key) for key in ('score_white', 'bound', 'complete', 'wdl_white', 'pv', 'nodes', 'budget')}


def checked_line(board, value):
    if not is_exact(value) or len(value['pv']) < 2:
        return False
    try:
        legal_pv(board, [chess.Move.from_uci(step['uci']) for step in value['pv']])
    except (ValueError, EngineError):
        return False
    return True


def prepare(s, user_id):
    runs = s.scalars(select(AnalysisRun).where(AnalysisRun.user_id == user_id, AnalysisRun.status == 'succeeded').order_by(AnalysisRun.created_at.desc()).limit(200))
    seen = set()
    for run in runs:
        if run.game_id in seen:
            continue
        seen.add(run.game_id)
        game = s.get(Game, run.game_id)
        if run.source_hash != source_hash(game):
            continue
        for mistake in s.scalars(select(MistakeEvent).where(MistakeEvent.run_id == run.id)):
            if s.scalar(select(TrainingTask.id).where(TrainingTask.run_id == run.id, TrainingTask.ply == mistake.ply)):
                continue
            grade = s.scalar(select(MoveClassification).where(MoveClassification.run_id == run.id, MoveClassification.ply == mistake.ply))
            if not grade or grade.status != 'confirmed' or grade.expected_loss is None or grade.expected_loss < .10:
                continue
            board = board_at(s, game, mistake.ply)
            if board.turn != (game.color == 'white') or board.is_game_over(claim_draw=True) or board.legal_moves.count() < 2:
                continue
            phases = ['confirm', 'refine'] if grade.comparisons.get('refined') else ['scan', 'confirm']
            pairs = []
            for phase in phases:
                pair = [s.scalar(select(PositionEvaluation).where(PositionEvaluation.run_id == run.id, PositionEvaluation.ply == mistake.ply, PositionEvaluation.phase == phase + '_' + role)) for role in ('best', 'played')]
                if any(row is None for row in pair):
                    break
                pairs.append([values(row) for row in pair])
            if len(pairs) != 2 or any(not checked_line(board, value) for pair in pairs for value in pair):
                continue
            roots = [pair[0]['pv'][0]['uci'] for pair in pairs]
            if roots[0] != roots[1] or expected_q(pairs[-1][0], board.turn) is None or expected_q(pairs[-1][0], board.turn) < 600:
                continue
            original = s.scalar(select(Move).where(Move.game_id == game.id, Move.ply == mistake.ply))
            s.add(TrainingTask(user_id=user_id, run_id=run.id, game_id=game.id, ply=mistake.ply, fen=board.fen(),
                evidence=dict(version=VERSION, source_hash=run.source_hash, engine=run.engine, pairs=pairs, solution=roots[0], original=original.uci)))


def public_task(task):
    board = chess.Board(task.fen)
    return dict(id=task.id, fen=task.fen, color='white' if board.turn else 'black', ply=task.ply, game_id=task.game_id,
        goal='Wähle einen tragfähigen Zug und prüfe eine gegnerische Antwort.',
        prerequisites='Legale Züge und Schachabwehr kennen.', transfer='Ungeprüft · Übung an der eigenen Quellstellung',
        hint_level=task.hint_level, legal_moves=[move.uci() for move in board.legal_moves])


def hint(task):
    board = chess.Board(task.fen)
    solution = chess.Move.from_uci(task.evidence['solution'])
    hints = ['Prüfe zuerst Schachgebote, Schlagzüge und unmittelbare Drohungen beider Seiten.',
             f'Prüfe einen Kandidaten mit der Figur auf {chess.square_name(solution.from_square)} und suche die stärkste Antwort.',
             f'Der geprüfte Kandidat ist {board.san(solution)}. Berechne jetzt die gegnerische Antwort.']
    task.hint_level = min(3, task.hint_level + 1)
    return dict(level=task.hint_level, text=hints[task.hint_level - 1])


def threats(task):
    """Legal immediate opponent captures, plus current checks; no future PV leak."""
    board = chess.Board(task.fen)
    enemy = not board.turn
    probe = board.copy(stack=False)
    probe.turn = enemy
    probe.ep_square = None
    arrows = []
    for move in probe.legal_moves:
        victim = board.piece_at(move.to_square)
        if victim and victim.color != enemy and victim.piece_type != chess.KING and probe.is_capture(move):
            arrows.append(dict(from_square=chess.square_name(move.from_square), to_square=chess.square_name(move.to_square), kind='threat'))
    king = board.king(board.turn)
    if board.is_check() and king is not None:
        arrows += [dict(from_square=chess.square_name(square), to_square=chess.square_name(king), kind='threat') for square in board.checkers()]
    task.hint_level = max(1, task.hint_level)
    return dict(arrows=arrows, hint_level=task.hint_level,
        scope='Unmittelbare gegnerische Schlagmöglichkeiten und aktuelle Schachgebote; keine vollständige taktische Drohungsanalyse.')


def assess(s, task, move_uci, factory=Stockfish):
    game = s.get(Game, task.game_id)
    if source_hash(game) != task.evidence['source_hash']:
        raise EngineError('source_changed', 'Die Quellpartie wurde verändert. Bitte eine neue Aufgabe wählen.')
    board = board_at(s, game, task.ply)
    move = chess.Move.from_uci(move_uci)
    if move not in board.legal_moves:
        raise ValueError('Dieser Zug ist nicht legal.')
    evidence = task.evidence
    accepted, certain = move_uci == evidence['solution'], True
    tried = evidence['pairs'][-1][0] if accepted else evidence['pairs'][-1][1] if move_uci == evidence['original'] else None
    if tried is not None and not accepted:
        accepted = False
    elif tried is None:
        engine = factory()
        try:
            if engine.identity != evidence['engine']:
                raise EngineError('engine_changed', 'Die Engine wurde verändert. Bitte die Partie neu analysieren.')
            pairs, grades = [], []
            for nodes in [pair[0]['budget'] for pair in evidence['pairs']]:
                best = engine.evaluate(board, nodes, 10)
                candidate = engine.evaluate(board, nodes, 10, move)
                pairs.append((best, candidate))
                grades.append(classify_pair(best, candidate, board.turn, move_uci))
            stable = stable_classification(grades[0], grades[1], pairs[0], pairs[1])
            baseline_consistent = all(
                expected_q(fresh[0], board.turn) is not None
                and abs(expected_q(fresh[0], board.turn) - expected_q(saved[0], board.turn)) <= 40
                and (fresh[0]['score_white']['type'] != 'mate' and saved[0]['score_white']['type'] != 'mate'
                     or fresh[0]['score_white'] == saved[0]['score_white'])
                for fresh, saved in zip(pairs, evidence['pairs']))
            certain = stable['status'] == 'confirmed' and checked_line(board, pairs[-1][1]) and baseline_consistent
            accepted = certain and stable['base_class'] in ('best', 'excellent', 'good') and stable['expected_loss'] <= .02 and (stable['cp_loss'] is None or stable['cp_loss'] <= 50)
            tried = pairs[-1][1]
        finally:
            engine.close()
    solution = evidence['pairs'][-1][0]['pv']
    response = tried['pv'] if tried else []
    better = chess.Move.from_uci(evidence['solution'])
    kind = 'ein Schachgebot' if board.gives_check(better) else 'ein Schlagzug' if board.is_capture(better) else 'ein ruhiger Zug'
    feature = f'Der geprüfte Kandidat {board.san(better)} ist {kind} von {chess.square_name(better.from_square)} nach {chess.square_name(better.to_square)}.'
    if board.is_check():
        feature = 'Dein König steht im Schach; der Zug muss das Schach abwehren. ' + feature
    return dict(outcome='accepted' if accepted else 'rejected' if certain else 'uncertain',
        independent=accepted and task.hint_level == 0, hint_level=task.hint_level,
        explanation=dict(feature=feature,
            response='Geprüfte Antwort auf deinen Zug: ' + (' '.join(step['san'] for step in response[:4]) or 'Noch nicht verlässlich bestimmt.'),
            improvement='Geprüfte Verbesserung: ' + ' '.join(step['san'] for step in solution[:4]),
            rule='Prüfe vor der Entscheidung mindestens einen Kandidaten und die stärkste gegnerische Antwort. Die gezeigte Variante belegt diesen Vergleich, keine allgemeine Motiverkennung.'),
        solution=solution, attempted_line=response, source=dict(game_id=game.id, ply=task.ply, white=game.white, black=game.black, url=game.url),
        evidence_version=VERSION, transfer='Ungeprüft')
