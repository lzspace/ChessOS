"""Private, resumable move acknowledgements and server-side assessment evidence."""
import time

from sqlalchemy import and_, or_, select

from . import knowledge_competencies as competencies
from .db import Game, Move, OpeningModuleVersion, StrategyPracticeAttempt, User
from .knowledge import KnowledgeError, board_from_context
from .openings import position_key


def lock_user(s, user_id):
    if s.scalar(select(User.id).where(User.id == user_id).with_for_update()) is None:
        raise KnowledgeError('Anmeldung erforderlich.', 401)


def get_attempt(s, user_id, version, task, preview, attempt_id, *, assistance=False):
    row = None
    if attempt_id is not None:
        row = s.get(StrategyPracticeAttempt, (user_id, str(attempt_id)))
    elif assistance:
        row = s.scalar(select(StrategyPracticeAttempt).where(
            StrategyPracticeAttempt.user_id == user_id, StrategyPracticeAttempt.version_id == version.id,
            StrategyPracticeAttempt.exercise_id == task['id'], StrategyPracticeAttempt.preview == preview,
            StrategyPracticeAttempt.tracked.is_(False), StrategyPracticeAttempt.completed_at.is_(None)))
    if row is not None:
        if (row.version_id, row.exercise_id, row.preview) != (version.id, task['id'], preview):
            raise KnowledgeError('Dieser Übungsversuch gehört zu einer anderen Aufgabe.', 409)
        return row

    tracked = attempt_id is not None
    board = board_from_context(task['context'])
    row = StrategyPracticeAttempt(
        id=str(attempt_id) if tracked else None, user_id=user_id, version_id=version.id,
        exercise_id=task['id'], position_key=position_key(board.fen()), preview=preview, tracked=tracked,
        state=dict(history=[], replies=[], assistance=[] if tracked else ['legacy']))
    s.add(row)
    s.flush()
    return row


def prior_exposure(s, version, task, row):
    attempt = StrategyPracticeAttempt
    same_exercise = and_(OpeningModuleVersion.module_id == version.module_id,
                         attempt.exercise_id == row.exercise_id)
    related = or_(same_exercise, attempt.position_key == row.position_key) if task['kind'] == 'transfer' else same_exercise
    seen = s.scalar(select(attempt.id).join(OpeningModuleVersion).where(
        attempt.user_id == row.user_id, attempt.id != row.id, attempt.assessment.is_not(None), related
    ).limit(1)) is not None
    if seen or task['kind'] != 'transfer':
        return seen
    fen_prefix = row.position_key + ' %'
    return s.scalar(select(Move.id).join(Game).where(
        Game.user_id == row.user_id, Game.parse_status == 'ok', Game.variant == 'chess',
        or_(Move.fen_before.like(fen_prefix), Move.fen_after.like(fen_prefix))).limit(1)) is not None


def record_assistance(s, version, task, row, kind):
    if row.completed_at is not None or kind in row.state['assistance']:
        return
    used = sorted([*row.state['assistance'], kind])
    row.state = dict(row.state, assistance=used)
    row.assessment = competencies.assess(version, task, used, prior_exposure(s, version, task, row))


def replay_or_check(row, selection, history):
    for reply in row.state['replies']:
        if reply['input_history'] == history:
            if reply['selection'] != selection:
                raise KnowledgeError('Für diesen Übungsschritt ist bereits ein anderer Zug oder eine Antwort gespeichert.', 409)
            return reply['response']
    if row.completed_at is not None or history != row.state['history']:
        raise KnowledgeError('Der Zugverlauf stimmt nicht mit dem gespeicherten Übungsversuch überein.', 409)
    return None


def record_answer(s, version, task, row, selection, history, response):
    if response['outcome'] != 'continue':
        row.completed_at = time.time()
        row.assessment = competencies.assess(
            version, task, row.state['assistance'], prior_exposure(s, version, task, row), response)
        response = dict(response, attempt_id=row.id, assessment=row.assessment)

    checkpoint = dict(input_history=history, selection=selection, response=response)
    row.state = dict(row.state, history=response.get('history', history),
                     replies=[*row.state['replies'], checkpoint])
    return response
