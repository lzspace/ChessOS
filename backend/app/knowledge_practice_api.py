"""Lesson-independent practice and its editorial preview."""
from fastapi import APIRouter, Depends
from pydantic import Field, UUID4

from . import knowledge_competencies as competencies
from . import knowledge_practice as practice
from . import knowledge_practice_attempts as attempts
from .db import OpeningModuleVersion
from .engine import EngineError
from .knowledge import KnowledgeError
from .knowledge_types import Record, Uci
from .position_analysis import evaluate_position


class PracticeLine(Record):
    history: list[Uci] = Field(default_factory=list, max_length=10)
    attempt_id: UUID4 | None = None


class PracticeAnswerInput(PracticeLine):
    selection: str = Field(min_length=1, max_length=80)


class PracticeAnalysisInput(Record):
    moves: list[Uci] = Field(default_factory=list, max_length=100)
    attempt_id: UUID4 | None = None


def practice_router(db, app, access, *, preview=False):
    router = APIRouter(prefix='/{version_id}/strategy-practice')

    def version(s, version_id, *, lock=False):
        row = s.get(OpeningModuleVersion, version_id, with_for_update={'read': True} if lock else None)
        if (row is None or row.status == 'withdrawn' or not row.compiled.get('practice_exercises')
                or not preview and row.status != 'published'):
            raise KnowledgeError('Für diese Version stehen keine strategischen Übungen bereit.', 404)
        return row

    def exercise(row, exercise_id):
        task = row.compiled['practice_exercises'].get(exercise_id)
        if task is None:
            raise KnowledgeError('Strategische Übung nicht gefunden.', 404)
        return task

    def note_assistance(s, row, task, user_id, attempt_id, kind):
        attempt = attempts.get_attempt(s, user_id, row, task, preview, attempt_id, assistance=True)
        attempts.record_assistance(s, row, task, attempt, kind)

    @router.get('')
    def list_practice(version_id: str, user=Depends(access)):
        with db.transaction() as s:
            bank = version(s, version_id).compiled['practice_exercises']
            return dict(items=[practice.public_exercise(task) for task in bank.values()])

    @router.get('/competencies')
    def profile(version_id: str, user=Depends(access)):
        with db.transaction() as s:
            return competencies.version_profile(s, user['id'], version(s, version_id), preview)

    @router.post('/{exercise_id}/answer')
    def answer(version_id: str, exercise_id: str, body: PracticeAnswerInput, user=Depends(access)):
        user_id = user['id']
        with db.transaction(immediate=body.attempt_id is not None) as s:
            if body.attempt_id:
                attempts.lock_user(s, user_id)
            row = version(s, version_id, lock=body.attempt_id is not None)
            task = exercise(row, exercise_id)
            if body.attempt_id:
                attempt = attempts.get_attempt(s, user_id, row, task, preview, body.attempt_id)
                replay = attempts.replay_or_check(attempt, body.selection, body.history)
                if replay is not None:
                    return replay

        # A Stockfish search can block for seconds. Only the persisted checkpoint is committed below.
        try:
            response = practice.answer_exercise(task, body.selection, body.history, app.state.training_engine_factory)
        except EngineError as error:
            raise KnowledgeError(error.message, 503) from None

        if body.attempt_id is None and response['outcome'] == 'continue':
            return response
        with db.transaction(immediate=True) as s:
            attempts.lock_user(s, user_id)
            row = version(s, version_id, lock=True)
            attempt = attempts.get_attempt(s, user_id, row, task, preview, body.attempt_id)
            if body.attempt_id:
                replay = attempts.replay_or_check(attempt, body.selection, body.history)
                if replay is not None:
                    return replay
            return attempts.record_answer(s, row, task, attempt, body.selection, body.history, response)

    @router.get('/{exercise_id}/hint')
    def hint(version_id: str, exercise_id: str, attempt_id: UUID4 | None = None, user=Depends(access)):
        with db.transaction(immediate=True) as s:
            attempts.lock_user(s, user['id'])
            row = version(s, version_id, lock=True)
            task = exercise(row, exercise_id)
            note_assistance(s, row, task, user['id'], attempt_id, 'hint')
            return dict(text=task['hint'])

    @router.post('/{exercise_id}/threats')
    def threats(version_id: str, exercise_id: str, body: PracticeLine, user=Depends(access)):
        with db.transaction(immediate=True) as s:
            attempts.lock_user(s, user['id'])
            row = version(s, version_id, lock=True)
            task = exercise(row, exercise_id)
            result = practice.practice_threats(task, body.history)
            note_assistance(s, row, task, user['id'], body.attempt_id, 'threats')
            return result

    @router.post('/{exercise_id}/position-analysis')
    def analyze(version_id: str, exercise_id: str, body: PracticeAnalysisInput, user=Depends(access)):
        with db.transaction() as s:
            task = exercise(version(s, version_id), exercise_id)
        board, _ = practice.practice_board(task, body.moves)
        try:
            result = evaluate_position(board, app.state.training_engine_factory)
        except EngineError as error:
            raise KnowledgeError(error.message, 503) from None
        with db.transaction(immediate=True) as s:
            attempts.lock_user(s, user['id'])
            row = version(s, version_id, lock=True)
            note_assistance(s, row, task, user['id'], body.attempt_id, 'analysis')
        return result

    return router
