"""Authenticated public learning and explicitly privileged editorial routes."""
import time
from fastapi import Depends, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from typing import Literal
from . import knowledge, knowledge_learning as learning, knowledge_recommendations as recommendations
from .knowledge_schema import DraftPackage
from .knowledge_types import Identifier
from . import knowledge_progress as progress
from . import personal_lessons
from .db import (User, KnowledgeEditor, OpeningModuleVersion, ModuleValidationJob, ModuleLearningSession,
                 ModuleLearningAttempt, LearningRecommendationPause, ModuleExercise, TrainingTask, LearningRecommendationRecord)
from .engine import EngineError


class Action(BaseModel):
    action: Literal['researched', 'validate', 'reviewed', 'published', 'withdrawn']
    note: str = Field(min_length=1, max_length=4000)
    attest: bool = False


class SessionInput(BaseModel):
    version_id: str
    mode: Literal['study', 'test'] = 'test'


class TransferAnswer(BaseModel):
    option_id: Identifier


class Answer(BaseModel):
    exercise_id: str
    request_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,80}$')
    move: str | None = Field(default=None, pattern=r'^[a-h][1-8][a-h][1-8][qrbn]?$')
    selected_options: list[str] | None = Field(default=None, min_length=1, max_length=12)

    @model_validator(mode='after')
    def one_answer(self):
        if (self.move is None) == (self.selected_options is None):
            raise ValueError('Genau eine Zugantwort oder Auswahlantwort erforderlich.')
        if self.selected_options is not None:
            if len(self.selected_options) != len(set(self.selected_options)):
                raise ValueError('Antwortoptionen dürfen nicht doppelt vorkommen.')
            self.selected_options = sorted(self.selected_options)
        return self


class AnalysisInput(BaseModel):
    path_id: str
    ply: int = Field(ge=0, le=100)
    moves: list[str] = Field(default_factory=list, max_length=100)
    session_id: str | None = None


class PersonalPlanInput(BaseModel):
    model_config = {'extra': 'forbid'}
    version_id: str = Field(min_length=1, max_length=36)
    color: Literal['white', 'black'] | None = None
    time_class: Literal['blitz', 'rapid'] | None = None


class StrategyPlanInput(PersonalPlanInput):
    preview: bool = False


def install(app, db, current_user, idempotent):
    @app.exception_handler(knowledge.KnowledgeError)
    async def content_error(request, error):
        return JSONResponse(status_code=error.status, content=dict(code='knowledge_error', message=error.message))

    def editor(user=Depends(current_user)):
        with db.transaction() as s:
            if not s.get(KnowledgeEditor, user['id']):
                raise knowledge.KnowledgeError('Redaktionsberechtigung erforderlich.', 403)
        return user

    from .editorial_api import router as editorial_router
    app.include_router(editorial_router(app, db, editor))

    from .knowledge_competencies import dashboard_profiles
    from .knowledge_practice_api import practice_router
    app.include_router(practice_router(db, app, current_user), prefix='/v1/opening-modules')
    app.include_router(practice_router(db, app, editor, preview=True), prefix='/v1/admin/opening-module-imports')

    @app.get('/v1/strategy-competencies')
    def strategy_competencies(user=Depends(current_user)):
        with db.transaction() as s:
            return dict(items=dashboard_profiles(s, user['id'], s.get(KnowledgeEditor, user['id']) is not None))

    def locked_version(s, version_id):
        row = s.scalar(select(OpeningModuleVersion).where(OpeningModuleVersion.id == version_id).with_for_update())
        if row is None:
            raise knowledge.KnowledgeError('Modulversion nicht gefunden.', 404)
        return row

    def chapter_content(row):
        public = {key: value for key, value in row.compiled['paths'].items() if value['role'] != 'exercise'}
        claim_ids = {key for path in public.values() for step in path['steps'] for key in step['claim_ids']}
        content = dict(module=knowledge.version_json(row), paths=list(public.values()),
            chapters=[dict(chapter, path_ids=[key for key in chapter['path_ids'] if key in public])
                      for chapter in row.payload['chapters']],
            claims=[claim for claim in row.payload['claims'] if claim['id'] in claim_ids],
            objectives=row.payload['objectives'], sources=row.payload['sources'], coverage=row.payload['coverage'])
        if row.compiled.get('chapter_guides'):
            content['chapter_guides'] = row.compiled['chapter_guides']
        if row.compiled.get('variant_study'):
            content['variant_study'] = row.compiled['variant_study']
        if row.compiled.get('study_boards'):
            content['study_boards'] = row.compiled['study_boards']
        if row.compiled.get('model_game_studies'):
            content['model_game_studies'] = row.compiled['model_game_studies']
        return content

    def transfer_feedback(row, case_id, option_id):
        options = row.compiled.get('transfer_answers', {}).get(case_id) if row else None
        if options is None:
            raise knowledge.KnowledgeError('Vergleichsfrage nicht gefunden.', 404)
        if option_id not in options:
            raise knowledge.KnowledgeError('Die Auswahl gehört nicht zu dieser Vergleichsfrage.')
        return options[option_id]

    @app.get('/v1/opening-module-schema')
    def schema(user=Depends(current_user)):
        return DraftPackage.model_json_schema()

    @app.get('/v1/opening-modules/editor-access')
    def access(user=Depends(current_user)):
        with db.transaction() as s:
            return dict(editor=s.get(KnowledgeEditor, user['id']) is not None)

    @app.post('/v1/admin/opening-module-imports')
    def ingest(body: dict, user=Depends(editor)):
        from pydantic import ValidationError
        try:
            return ingest_transaction(body, user)
        except (ValidationError, ValueError, KeyError, TypeError, StopIteration) as error:
            raise knowledge.KnowledgeError(f'Entwurfsvertrag nicht erfüllt: {str(error)[:1500]}') from None

    def ingest_transaction(body, user):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            return knowledge.version_json(knowledge.ingest(s, body, user['id']), editor=True)

    @app.get('/v1/admin/opening-module-imports')
    def drafts(user=Depends(editor)):
        with db.transaction() as s:
            items = []
            for row in s.scalars(select(OpeningModuleVersion).order_by(OpeningModuleVersion.created_at.desc())):
                job = s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.version_id == row.id))
                items.append(dict(**knowledge.version_json(row, editor=True), job=dict(status=job.status, message=job.message) if job else None))
            return dict(items=items)

    @app.post('/v1/admin/opening-module-imports/{version_id}/actions')
    def action(version_id: str, body: Action, request: Request, user=Depends(editor)):
        with db.transaction(immediate=True) as s:
            row = locked_version(s, version_id)
            result = idempotent(s, user['id'], request, body.model_dump(), lambda: knowledge.version_json(
                knowledge.transition(s, row, body.action, user['id'], body.note, body.attest), editor=True))
            return result

    @app.get('/v1/admin/opening-module-imports/{version_id}')
    def editorial_detail(version_id: str, user=Depends(editor)):
        with db.transaction() as s:
            row = locked_version(s, version_id)
            job = s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.version_id == row.id))
            detail = dict(**knowledge.version_json(row, editor=True), package=row.payload, source_package=row.source_package,
                job=dict(status=job.status, message=job.message) if job else None)
            if 'strategy' in row.compiled:
                detail['compiled_strategy'] = row.compiled['strategy']
            return detail

    @app.get('/v1/admin/opening-module-imports/{version_id}/mechanisms')
    def mechanisms(version_id: str, user=Depends(editor)):
        from .knowledge_mechanisms import build_library

        with db.transaction() as s:
            row = s.get(OpeningModuleVersion, version_id)
            if row is None or row.payload.get('strategy') is None:
                raise knowledge.KnowledgeError('Für diese Modulversion ist keine Mechanismenbibliothek hinterlegt.', 404)
            return dict(version=knowledge.version_json(row), **build_library(row.payload['strategy']))

    @app.get('/v1/admin/opening-module-imports/{version_id}/lesson-preview')
    def lesson_preview(version_id: str, user=Depends(editor)):
        with db.transaction() as s:
            row = s.get(OpeningModuleVersion, version_id)
            if row is None or not row.compiled.get('chapter_guides'):
                raise knowledge.KnowledgeError('Für diese Modulversion ist keine Lektionsvorschau verfügbar.', 404)
            return chapter_content(row)

    @app.post('/v1/admin/opening-module-imports/{version_id}/comparisons/{case_id}/answer')
    def preview_transfer_answer(version_id: str, case_id: str, body: TransferAnswer, user=Depends(editor)):
        with db.transaction() as s:
            return transfer_feedback(s.get(OpeningModuleVersion, version_id), case_id, body.option_id)

    @app.post('/v1/opening-modules/{version_id}/comparisons/{case_id}/answer')
    def answer_transfer(version_id: str, case_id: str, body: TransferAnswer, user=Depends(current_user)):
        with db.transaction() as s:
            return transfer_feedback(knowledge.available(s, version_id), case_id, body.option_id)

    @app.get('/v1/learning-progress')
    def learning_progress(user=Depends(current_user)):
        with db.transaction() as s:
            return dict(items=progress.active(s, user['id']))

    @app.post('/v1/personal-lesson-plans')
    def create_personal_plan(body: PersonalPlanInput, request: Request, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            return idempotent(s, user['id'], request, body.model_dump(), lambda: personal_lessons.create(
                s, user['id'], body.version_id, body.color, body.time_class))

    @app.get('/v1/personal-lesson-plans')
    def personal_plans(version_id: str = Query(min_length=1, max_length=36), user=Depends(current_user)):
        with db.transaction() as s:
            return personal_lessons.list_plans(s, user['id'], version_id)

    @app.post('/v1/personal-strategy-plans')
    def create_strategy_plan(body: StrategyPlanInput, request: Request, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            return idempotent(s, user['id'], request, body.model_dump(), lambda: personal_lessons.create(
                s, user['id'], body.version_id, body.color, body.time_class, strategic=True, preview=body.preview))

    @app.get('/v1/personal-strategy-plans')
    def strategy_plans(preview: bool = False, version_id: str = Query(min_length=1, max_length=36), user=Depends(current_user)):
        with db.transaction() as s:
            return personal_lessons.list_plans(s, user['id'], version_id, strategic=True, preview=preview)

    @app.get('/v1/personal-lesson-plans/{plan_id}')
    def personal_plan(plan_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            return personal_lessons.detail(s, user['id'], plan_id)

    @app.put('/v1/opening-modules/{version_id}/progress')
    def save_progress(version_id: str, body: AnalysisInput, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            row = progress.touch(s, user['id'], version_id, body.path_id, body.ply)
            row.state = {key:value for key,value in row.state.items() if key != 'session_id'}
            return progress.summary(s,row)

    @app.get('/v1/opening-modules')
    def modules(perspective: str | None = Query(None, pattern='^(white|black|both)$'), user=Depends(current_user)):
        with db.transaction() as s:
            return dict(items=[knowledge.version_json(row) for row in recommendations.published_versions(s)
                if perspective is None or row.payload['module']['perspective'] in (perspective, 'both')])

    @app.get('/v1/opening-modules/{version_id}/chapters')
    def chapters(version_id: str, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            row = knowledge.available(s, version_id)
            progress.touch(s, user['id'], version_id)
            # Teaching exposure is user-private; it cannot masquerade as an unseen test.
            if not s.scalar(select(ModuleLearningSession.id).where(ModuleLearningSession.user_id == user['id'], ModuleLearningSession.version_id == row.id, ModuleLearningSession.exposed.is_(True)).limit(1)):
                s.add(ModuleLearningSession(user_id=user['id'], version_id=row.id, exposed=True))
            return chapter_content(row)

    @app.get('/v1/opening-modules/{version_id}/positions/{node_id}')
    def node(version_id: str, node_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            row = knowledge.available(s, version_id)
            public = [path for path in row.compiled['paths'].values() if path['role'] != 'exercise']
            contexts = [dict(path_id=path['id'], ply=ply, **context) for path in public for ply, context in enumerate(path['contexts']) if context['node_id'] == node_id]
            if not contexts:
                raise knowledge.KnowledgeError('Kein veröffentlichter Lernknoten.', 404)
            return dict(position=row.compiled['nodes'][node_id], contexts=contexts,
                explanations=[step for path in public for step in path['steps'] if step['from_node'] == node_id])

    @app.post('/v1/opening-modules/{version_id}/position-analysis')
    def analyze(version_id: str, body: AnalysisInput, user=Depends(current_user)):
        from .position_analysis import evaluate_position
        with db.transaction(immediate=True) as s:
            row = knowledge.available(s, version_id)
            path = row.compiled['paths'].get(body.path_id)
            if not path or body.ply >= len(path['contexts']):
                raise knowledge.KnowledgeError('Unbekannter Pfadkontext.', 404)
            if path['role'] == 'exercise':
                session = learning.owned(s, body.session_id, user['id']) if body.session_id else None
                if not session or session.version_id != row.id:
                    raise knowledge.KnowledgeError('Lernsitzung für diese Aufgabe erforderlich.', 403)
                session.exposed = True
            board = knowledge.board_from_context(path['contexts'][body.ply])
            try:
                for move in body.moves:
                    if board.is_game_over(claim_draw=False):
                        raise ValueError()
                    board.push_uci(move)
            except ValueError:
                raise knowledge.KnowledgeError('Illegale Folgevariante.') from None
        try:
            return evaluate_position(board, app.state.training_engine_factory)
        except EngineError as error:
            raise knowledge.KnowledgeError(error.message, 503) from None

    @app.get('/v1/learning-recommendations')
    def suggest(color: str | None = Query(None, pattern='^(white|black)$'), time_class: str | None = Query(None, pattern='^(blitz|rapid)$'), user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            return recommendations.recommendations(s, user['id'], color, time_class)

    @app.get('/v1/learning-recommendations/{record_id}')
    def recommendation_record(record_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            record = s.get(LearningRecommendationRecord, record_id)
            if record is None or record.user_id != user['id']:
                raise knowledge.KnowledgeError('Vorschlag nicht gefunden.', 404)
            version = s.get(OpeningModuleVersion, record.version_id)
            return dict(id=record.id, evaluated_at=record.created_at, content_status=version.status, evidence=record.payload)

    @app.post('/v1/learning-recommendations/{module_id}/snooze')
    def snooze(module_id: str, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            versions = recommendations.published_versions(s)
            if not any(row.module_id == module_id for row in versions):
                raise knowledge.KnowledgeError('Kein veröffentlichtes Modul.', 404)
            own = recommendations.recommendations(s, user['id'])
            games = sorted({game for row in own['items'] if row['module']['module_id'] == module_id for game in row['severe_games']})
            row = s.get(LearningRecommendationPause, (user['id'], module_id))
            if row is None:
                row = LearningRecommendationPause(user_id=user['id'], module_id=module_id, until=time.time()+14*86400, severe_games=games)
                s.add(row)
            else:
                row.until, row.severe_games = time.time()+14*86400, games
            return dict(until=row.until)

    @app.post('/v1/learning-sessions')
    def start(body: SessionInput, request: Request, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            return idempotent(s, user['id'], request, body.model_dump(), lambda: learning.start(s, user['id'], body.version_id, body.mode))

    @app.get('/v1/learning-sessions/{session_id}')
    def resume(session_id: str, user=Depends(current_user)):
        with db.transaction() as s:
            return learning.session_json(s, learning.owned(s, session_id, user['id']))

    @app.post('/v1/learning-sessions/{session_id}/exercises/{exercise_id}/hint')
    def hint(session_id: str, exercise_id: str, request: Request, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            session = learning.owned(s, session_id, user['id'])
            return idempotent(s, user['id'], request, {}, lambda: learning.hint(s, session, exercise_id))

    @app.post('/v1/learning-sessions/{session_id}/exercises/{exercise_id}/retry')
    def retry(session_id: str, exercise_id: str, request: Request, user=Depends(current_user)):
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            original = learning.owned(s, session_id, user['id'])
            learning.exercise_owned(s, original, exercise_id)
            if not s.scalar(select(ModuleLearningAttempt.id).where(ModuleLearningAttempt.session_id == original.id,
                    ModuleLearningAttempt.exercise_id == exercise_id)):
                raise knowledge.KnowledgeError('Zuerst einen Versuch abschließen.', 409)
            def create_retry():
                retry_session = ModuleLearningSession(user_id=user['id'], version_id=original.version_id, exposed=True)
                s.add(retry_session)
                s.flush()
                return dict(session_id=retry_session.id, exercise_id=exercise_id, practice=True)
            return idempotent(s, user['id'], request, {}, create_retry)

    @app.post('/v1/learning-sessions/{session_id}/exercises/{exercise_id}/{kind}')
    def exercise_help(session_id: str, exercise_id: str, kind: str, user=Depends(current_user)):
        from types import SimpleNamespace
        from .training import threats
        if kind not in ('threats', 'exposure'):
            raise knowledge.KnowledgeError('Unbekannte Hilfe.', 404)
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            session = learning.owned(s, session_id, user['id'])
            _, exercise = learning.exercise_owned(s, session, exercise_id)
            if kind == 'exposure':
                session.exposed = True
                return dict(solution_exposed=True)
            proxy = SimpleNamespace(fen=exercise.data['context']['fen'], hint_level=session.hints.get(exercise.id, 0))
            data = threats(proxy)
            session.hints = {**session.hints, exercise.id: proxy.hint_level}
            return data

    @app.post('/v1/learning-sessions/{session_id}/attempts')
    def answer(session_id: str, body: Answer, user=Depends(current_user)):
        def previous(s, session):
            row = s.scalar(select(ModuleLearningAttempt).where(ModuleLearningAttempt.session_id == session.id, ModuleLearningAttempt.request_id == body.request_id))
            if row:
                if (row.exercise_id != body.exercise_id or row.move != body.move
                        or row.selected_options != (body.selected_options or [])):
                    raise knowledge.KnowledgeError('Versuchsschlüssel gehört zu anderen Eingaben.', 409)
                return row.result
            if s.scalar(select(ModuleLearningAttempt.id).where(ModuleLearningAttempt.session_id == session.id, ModuleLearningAttempt.exercise_id == body.exercise_id)):
                raise knowledge.KnowledgeError('Aufgabe bereits bearbeitet. Bitte Sitzung fortsetzen.', 409)
        with db.transaction() as s:
            session = learning.owned(s, session_id, user['id'])
            replay = previous(s, session)
            if replay:
                return replay
            version, exercise = learning.exercise_owned(s, session, body.exercise_id)
            try:
                result = learning.assess(s, session, exercise, version, body.move, app.state.training_engine_factory,
                                         selected_options=body.selected_options)
            except EngineError as error:
                raise knowledge.KnowledgeError(error.message, 503) from None
        with db.transaction(immediate=True) as s:
            s.scalar(select(User).where(User.id == user['id']).with_for_update())
            session = learning.owned(s, session_id, user['id'])
            replay = previous(s, session)
            if replay:
                return replay
            version, exercise = learning.exercise_owned(s, session, body.exercise_id)
            hint_level = session.hints.get(exercise.id, 0)
            result = dict(result, hint_level=hint_level, independent=result['independent'] and not hint_level and not learning.is_exposed(s, session, exercise))
            row = ModuleLearningAttempt(session_id=session.id, exercise_id=exercise.id, request_id=body.request_id,
                                        move=body.move, selected_options=body.selected_options or [], hint_level=hint_level, result=result)
            s.add(row)
            s.flush()
            row.result = dict(result, attempt_id=row.id)
            return row.result

    @app.get('/v1/learning-tasks/{origin}/{task_id}')
    def task_view(origin: str, task_id: str, user=Depends(current_user)):
        from . import training
        from .db import Game
        from .analysis import source_hash
        with db.transaction() as s:
            if origin == 'module_exercise':
                row = s.get(ModuleExercise, task_id)
                if not row:
                    raise knowledge.KnowledgeError('Aufgabe nicht gefunden.', 404)
                knowledge.available(s, row.version_id)
                return learning.public_exercise(row)
            if origin == 'game_task':
                row = s.get(TrainingTask, task_id)
                if not row or row.user_id != user['id'] or row.evidence['source_hash'] != source_hash(s.get(Game, row.game_id)):
                    raise knowledge.KnowledgeError('Aufgabe nicht gefunden.', 404)
                return dict(origin='game_task', version_id=row.run_id, **training.public_task(row))
            raise knowledge.KnowledgeError('Unbekannter Aufgabenursprung.', 404)
