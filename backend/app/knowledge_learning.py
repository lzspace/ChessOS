"""Published module exercise origin, separate from private game tasks."""
import chess
from sqlalchemy import select
from .db import ModuleExercise, ModuleLearningSession, ModuleLearningAttempt, OpeningModuleVersion
from .knowledge import available, board_from_context, KnowledgeError
from .knowledge_worker import NODES
from .classification import classify_pair, stable_classification, expected_q
from .engine import Stockfish


def public_exercise(row, hint_level=0):
    data = row.data
    board = board_from_context(data['context'])
    return dict(id=row.id, local_id=row.local_id, origin='module_exercise', version_id=row.version_id,
        exercise_type=data['type'], options=data.get('options', []),
        fen=board.fen(), legal_moves=[move.uci() for move in board.legal_moves], prompt=data['prompt'], goal=data['prompt'], color='white' if board.turn else 'black',
        context=dict(path_id=data['path_id'], ply=data['ply']),
        objective_id=data['objective_id'], chapter_id=data['chapter_id'], hint_level=hint_level,
        transfer_status='not_measured')


def start(s, user_id, version_id, mode):
    available(s, version_id)
    session = ModuleLearningSession(user_id=user_id, version_id=version_id, exposed=mode == 'study')
    s.add(session)
    s.flush()
    from .knowledge_progress import touch
    row = touch(s, user_id, version_id)
    row.state = dict(row.state, session_id=session.id)
    return session_json(s, session)


def owned(s, session_id, user_id):
    session = s.get(ModuleLearningSession, session_id)
    if not session or session.user_id != user_id:
        raise KnowledgeError('Lernsitzung nicht gefunden.', 404)
    return session


def session_json(s, session):
    version = s.get(OpeningModuleVersion, session.version_id)
    attempts = {row.exercise_id: row for row in s.scalars(select(ModuleLearningAttempt).where(ModuleLearningAttempt.session_id == session.id))}
    items = []
    for row in s.scalars(select(ModuleExercise).where(ModuleExercise.version_id == session.version_id).order_by(ModuleExercise.local_id)):
        if row.id in attempts:
            items.append(dict(exercise_id=row.id, status='completed', result=attempts[row.id].result))
        elif version.status == 'published':
            items.append(dict(exercise_id=row.id, status='pending', task=public_exercise(row, session.hints.get(row.id, 0))))
    return dict(id=session.id, version_id=session.version_id, content_status=version.status, items=items,
        completed=len(attempts), total=len(items), scope='Modulübung; Transferwirkung ungeprüft')


def exercise_owned(s, session, exercise_id):
    version = available(s, session.version_id)
    exercise = s.get(ModuleExercise, exercise_id)
    if not exercise or exercise.version_id != session.version_id:
        raise KnowledgeError('Aufgabe nicht gefunden.', 404)
    return version, exercise


def hint(s, session, exercise_id):
    _, exercise = exercise_owned(s, session, exercise_id)
    level = min(3, session.hints.get(exercise_id, 0) + 1)
    session.hints = {**session.hints, exercise_id: level}
    return dict(level=level, text=exercise.data['hints'][level - 1])


def is_exposed(s, session, exercise):
    teaching = s.scalar(select(ModuleLearningSession.id).where(ModuleLearningSession.user_id == session.user_id,
        ModuleLearningSession.version_id == session.version_id, ModuleLearningSession.exposed.is_(True)).limit(1))
    prior = s.scalar(select(ModuleLearningAttempt.id).join(ModuleLearningSession, ModuleLearningSession.id == ModuleLearningAttempt.session_id).join(
        ModuleExercise, ModuleExercise.id == ModuleLearningAttempt.exercise_id).where(
            ModuleLearningSession.user_id == session.user_id, ModuleLearningSession.version_id == session.version_id,
            ModuleExercise.data['family'].as_string() == exercise.data['family']).limit(1))
    return session.exposed or teaching is not None or prior is not None


def assess(s, session, exercise, version, move_uci, factory=Stockfish, *, selected_options=None):
    data = exercise.data
    if data['type'] in ('single_choice', 'multiple_choice'):
        allowed = {option['id'] for option in data['options']}
        if (move_uci is not None or not selected_options or len(selected_options) != len(set(selected_options))
                or not set(selected_options) <= allowed
                or data['type'] == 'single_choice' and len(selected_options) != 1):
            raise KnowledgeError('Bitte gültige Antwortoptionen für diese Frage auswählen.')
        accepted = set(selected_options) == set(data['correct_option_ids'])
        exposed = is_exposed(s, session, exercise)
        hints = session.hints.get(exercise.id, 0)
        return dict(outcome='accepted' if accepted else 'rejected', origin='module_exercise',
            version_id=version.id, exercise_id=exercise.id, hint_level=hints,
            independent=accepted and not hints and not exposed, assessment_scope='retrieval' if exposed else 'single_exercise',
            transfer='not_measured', selected_options=sorted(selected_options), correct_option_ids=data['correct_option_ids'],
            solution=[], attempted_line=[], explanation=dict(idea=data['explanation']),
            objective_id=data['objective_id'], chapter_id=data['chapter_id'], sources=version.payload['sources'])
    if selected_options is not None or move_uci is None:
        raise KnowledgeError('Diese Aufgabe benötigt eine Zugantwort.')
    board = board_from_context(data['context'])
    move = chess.Move.from_uci(move_uci)
    if move not in board.legal_moves:
        raise KnowledgeError('Dieser Zug ist nicht legal.')
    evaluations = version.validation['evaluations']
    canonical = data['solutions'][0]
    checked = version.validation.get('checks', {}).get(f'exercise:{exercise.local_id}:{canonical}', {})
    budgets = checked.get('budgets', NODES)
    best_pairs = [(evaluations[f'exercise:{exercise.local_id}:{canonical}:{nodes}:best'],
                   evaluations[f'exercise:{exercise.local_id}:{canonical}:{nodes}:played']) for nodes in budgets]
    known = move_uci in data['solutions']
    certain, accepted = True, known
    if known:
        known_budgets = version.validation.get('checks', {}).get(f'exercise:{exercise.local_id}:{move_uci}', {}).get('budgets', NODES)
        line = version.validation.get('exercise_lines', {}).get(f'{exercise.local_id}:{move_uci}', {}).get(
            'pv', evaluations[f'exercise:{exercise.local_id}:{move_uci}:{known_budgets[-1]}:played']['pv'])
    else:
        engine = factory()
        try:
            if engine.identity != version.validation['engine']:
                raise KnowledgeError('Engineidentität geändert; Modulprüfung muss erneuert werden.', 409)
            pairs, grades = [], []
            for nodes in budgets:
                best, played = engine.evaluate(board, nodes, 10), engine.evaluate(board, nodes, 10, move)
                pairs.append((best, played))
                grades.append(classify_pair(best, played, board.turn, move_uci))
            result = stable_classification(grades[0], grades[1], pairs[0], pairs[1])
            consistent = all(expected_q(pair[0], board.turn) is not None and abs(expected_q(pair[0], board.turn) - expected_q(saved[0], board.turn)) <= 40 for pair, saved in zip(pairs, best_pairs))
            certain = result['status'] == 'confirmed' and consistent
            accepted = certain and result['expected_loss'] <= .02 and (result['cp_loss'] is None or result['cp_loss'] <= 50)
            line = pairs[-1][1]['pv']
        finally:
            engine.close()
    # Prior teaching/attempts of this version are observable exposure, never
    # evidence of unknown-position transfer. Sessions retain their exact version.
    exposed = is_exposed(s, session, exercise)
    hints = session.hints.get(exercise.id, 0)
    return dict(outcome='accepted' if accepted else 'rejected' if certain else 'uncertain',
        origin='module_exercise', version_id=version.id, exercise_id=exercise.id, hint_level=hints,
        independent=accepted and not hints and not exposed, assessment_scope='retrieval' if exposed else 'single_exercise', transfer='not_measured',
        attempted_line=line, solution=version.validation.get('exercise_lines', {}).get(f'{exercise.local_id}:{canonical}', {}).get(
            'pv', best_pairs[-1][1]['pv']), explanation=dict(idea=data['explanation']),
        objective_id=data['objective_id'], chapter_id=data['chapter_id'], sources=version.payload['sources'])
