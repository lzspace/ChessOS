"""Lesson-independent practice and its editorial preview."""
from fastapi import APIRouter, Depends
from pydantic import Field

from . import knowledge_practice as practice
from .db import OpeningModuleVersion
from .engine import EngineError
from .knowledge import KnowledgeError, available
from .knowledge_types import Record, Uci
from .position_analysis import evaluate_position


class PracticeLine(Record):
    history: list[Uci] = Field(default_factory=list, max_length=10)


class PracticeAnswerInput(PracticeLine):
    selection: str = Field(min_length=1, max_length=80)


class PracticeAnalysisInput(Record):
    moves: list[Uci] = Field(default_factory=list, max_length=100)


def practice_router(db, app, access, *, preview=False):
    router = APIRouter(prefix='/{version_id}/strategy-practice', dependencies=[Depends(access)])

    def bank(version_id):
        with db.transaction() as s:
            version = s.get(OpeningModuleVersion, version_id) if preview else available(s, version_id)
            if version is None or version.status == 'withdrawn' or not version.compiled.get('practice_exercises'):
                raise KnowledgeError('Für diese Version stehen keine strategischen Übungen bereit.', 404)
            return version.compiled['practice_exercises']

    def exercise(version_id, exercise_id):
        task = bank(version_id).get(exercise_id)
        if task is None:
            raise KnowledgeError('Strategische Übung nicht gefunden.', 404)
        return task

    @router.get('')
    def list_practice(version_id: str):
        return dict(items=[practice.public_exercise(task) for task in bank(version_id).values()])

    @router.post('/{exercise_id}/answer')
    def answer(version_id: str, exercise_id: str, body: PracticeAnswerInput):
        task = exercise(version_id, exercise_id)
        try:
            return practice.answer_exercise(task, body.selection, body.history, app.state.training_engine_factory)
        except EngineError as error:
            raise KnowledgeError(error.message, 503) from None

    @router.get('/{exercise_id}/hint')
    def hint(version_id: str, exercise_id: str):
        return dict(text=exercise(version_id, exercise_id)['hint'])

    @router.post('/{exercise_id}/threats')
    def threats(version_id: str, exercise_id: str, body: PracticeLine):
        return practice.practice_threats(exercise(version_id, exercise_id), body.history)

    @router.post('/{exercise_id}/position-analysis')
    def analyze(version_id: str, exercise_id: str, body: PracticeAnalysisInput):
        board, _ = practice.practice_board(exercise(version_id, exercise_id), body.moves)
        try:
            return evaluate_position(board, app.state.training_engine_factory)
        except EngineError as error:
            raise KnowledgeError(error.message, 503) from None

    return router
