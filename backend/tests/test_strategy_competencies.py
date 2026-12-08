from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import chess
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import select
from starlette.testclient import TestClient

from app import knowledge_practice
from app.db import Database, ModuleLearningAttempt, ModuleLearningProgress, OpeningModuleVersion, StrategyPracticeAttempt
from app.main import create_app
from scripts.prepare_damengambit_ap09 import build_ap09_draft
from tests.test_knowledge import grant
from tests.test_personal_lessons import publish


@pytest.fixture(scope='module')
def draft():
    return build_ap09_draft()


@pytest.fixture
def version(client, db, draft):
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    return response.json()['id']


def practice_url(version, preview=True):
    root = '/v1/admin/opening-module-imports' if preview else '/v1/opening-modules'
    return f'{root}/{version}/strategy-practice'


def answer(client, base, exercise, selection, attempt=None, history=()):
    result = client.post(f'{base}/{exercise}/answer', json=dict(
        attempt_id=attempt or str(uuid4()), selection=selection, history=list(history)))
    assert result.status_code == 200, result.text
    return result.json()


def skills(client, base):
    response = client.get(base + '/competencies')
    assert response.status_code == 200, response.text
    return {dimension['id']: dimension for dimension in response.json()['dimensions']}


def test_evidence_keeps_levels_and_course_progress_separate(client, db, version):
    base = practice_url(version)
    assert {dimension['level'] for dimension in skills(client, base).values()} == {0}
    assert client.get('/v1/strategy-competencies').json()['items'] == []

    attempt = str(uuid4())
    assert client.get(base + '/SE01/hint', params={'attempt_id': attempt}).status_code == 200
    assert skills(client, base)['strategic_plans']['level'] == 1
    assisted = answer(client, base, 'SE01', 'queenside', attempt)
    assert assisted['assessment']['level'] == 1
    assert assisted['assessment']['assistance'] == ['hint']
    assert answer(client, base, 'SE01', 'queenside', attempt) == assisted
    assert client.post(base + '/SE01/answer', json=dict(
        selection='center', attempt_id=attempt)).status_code == 409
    repeat = answer(client, base, 'SE01', 'queenside')
    assert repeat['assessment']['prior_exposure']
    assert repeat['assessment']['level'] == 1

    assert answer(client, base, 'SE02', 'C')['assessment']['level'] == 2
    assert skills(client, base)['strategic_plans']['level'] == 2
    assert answer(client, base, 'SE08', 'b8d7')['assessment']['level'] == 3
    assert skills(client, base)['opening_theory']['level'] == 3
    failed = answer(client, base, 'SE22', 'B')
    assert failed['assessment']['level'] == 1
    assert answer(client, base, 'SE22', 'A')['assessment']['level'] == 1
    assert answer(client, base, 'SE10', 'A')['assessment']['level'] == 4

    profile = skills(client, base)
    assert profile['transfer']['level'] == 4
    assert profile['transfer']['exercises'] == 2
    evidence = profile['transfer']['evidence'][0]
    assert evidence['exercise_id'] == 'SE10' and evidence['independent']
    assert 'Welcher Aufbau' in evidence['prompt']
    assert client.get('/v1/learning-progress').json()['items'] == []
    with db.transaction() as s:
        assert s.scalar(select(ModuleLearningProgress)) is None
        assert s.scalar(select(ModuleLearningAttempt)) is None


def test_analysis_threats_and_legacy_requests_mark_exposure(client, version, monkeypatch):
    analysis_boards = []

    def evaluate(board, _):
        analysis_boards.append(board.fen())
        return {'fen': board.fen(), 'legal_moves': [], 'lines': []}

    monkeypatch.setattr('app.knowledge_practice_api.evaluate_position', evaluate)
    base = practice_url(version)
    attempt = str(uuid4())
    assert client.post(base + '/SE10/position-analysis', json={'attempt_id': attempt}).status_code == 200
    assert analysis_boards
    result = answer(client, base, 'SE10', 'A', attempt)
    assert result['assessment']['level'] == 1
    assert result['assessment']['assistance'] == ['analysis']

    assert client.post(base + '/SE12/threats', json={}).status_code == 200
    other_tab = answer(client, base, 'SE12', 'c5d4')
    assert other_tab['assessment']['prior_exposure'] and other_tab['assessment']['level'] == 1

    unaided = answer(client, base, 'SE22', 'A')
    assert unaided['assessment']['level'] == 4
    assert client.post(base + '/SE22/position-analysis', json={'attempt_id': unaided['attempt_id']}).status_code == 200
    assert answer(client, base, 'SE22', 'A', unaided['attempt_id']) == unaided
    assert client.get(base + '/SE08/hint', params={'attempt_id': unaided['attempt_id']}).status_code == 409


def test_profile_is_private_and_scopes_editorial_evidence(client, db, version):
    base = practice_url(version)
    response = answer(client, base, 'SE10', 'A')
    assert response['assessment']['level'] == 4
    dashboard = client.get('/v1/strategy-competencies').json()['items']
    assert len(dashboard) == 1 and dashboard[0]['preview']
    public = practice_url(version, False)
    assert client.get(public + '/competencies').status_code == 404

    with db.transaction() as s:
        s.get(OpeningModuleVersion, version).status = 'published'
    assert skills(client, public)['transfer']['level'] == 0
    assert answer(client, public, 'SE10', 'A')['assessment']['prior_exposure']

    client.post('/v1/auth/logout')
    assert client.get('/v1/strategy-competencies').status_code == 401
    assert client.post('/v1/auth/register', json=dict(username='other_profile',
        password='anderes-langes-testpasswort')).status_code == 201
    assert client.get(base + '/competencies').status_code == 403
    assert client.get('/v1/strategy-competencies').json()['items'] == []
    assert skills(client, public)['transfer']['level'] == 0
    assert answer(client, public, 'SE10', 'B', response['attempt_id'])['assessment']['outcome'] == 'rejected'


def test_sparring_requires_server_history_and_distinct_practice_positions(client, version):
    class Engine:
        def evaluate(self, board, *_):
            return {'pv': [{'uci': min(board.legal_moves, key=chess.Move.uci).uci()}]}

        def close(self):
            pass

    client.app.state.training_engine_factory = Engine
    base = practice_url(version)
    first_id = str(uuid4())
    first = answer(client, base, 'SE23', 'c7c5', first_id)
    assert first['outcome'] == 'continue'
    assert first == answer(client, base, 'SE23', 'c7c5', first_id)
    illegal_credit = client.post(base + '/SE23/answer', json=dict(attempt_id=str(uuid4()),
        history=first['history'], selection=first['legal_moves'][0]))
    assert illegal_credit.status_code == 409
    assert skills(client, base)['pawn_breaks']['level'] == 0

    def finish(exercise, state, attempt_id):
        while state['outcome'] == 'continue':
            state = answer(client, base, exercise, state['legal_moves'][0], attempt_id, state['history'])
        return state

    assert finish('SE23', first, first_id)['assessment']['practical']
    assert skills(client, base)['pawn_breaks']['level'] == 3
    repeat_id = str(uuid4())
    repeat = finish('SE23', answer(client, base, 'SE23', 'c7c5', repeat_id), repeat_id)
    assert not repeat['assessment']['practical']
    second_id = str(uuid4())
    assert finish('SE24', answer(client, base, 'SE24', 'e3e4', second_id), second_id)['assessment']['practical']
    resulting = skills(client, base)
    assert resulting['pawn_breaks']['level'] == resulting['strategic_plans']['level'] == 5
    assert resulting['pawn_breaks']['practical_positions'] == 2
    assert {row['exercise_id'] for row in resulting['pawn_breaks']['evidence']} == {'SE23', 'SE24'}


@pytest.mark.parametrize('same_id', [False, True])
def test_simultaneous_transfer_attempts_award_one_independent_result(client, db, version, monkeypatch, same_id):
    base = practice_url(version)
    original = knowledge_practice.answer_exercise
    barrier = Barrier(2)

    def synchronized(*args):
        result = original(*args)
        barrier.wait(timeout=10)
        return result

    monkeypatch.setattr(knowledge_practice, 'answer_exercise', synchronized)
    attempt_ids = [str(uuid4()), str(uuid4())]
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda index: answer(client, base, 'SE10', 'A',
            attempt_ids[0 if same_id else index]), range(2)))
    if same_id:
        assert results[0] == results[1]
    else:
        assert sorted(row['assessment']['level'] for row in results) == [1, 4]
    with db.transaction() as s:
        rows = list(s.scalars(select(StrategyPracticeAttempt)))
        assert len(rows) == (1 if same_id else 2)


def test_migration_preserves_course_progress_and_module_attempt(tmp_path, monkeypatch, draft):
    url = 'sqlite:///' + str(tmp_path / 'ap10-migration.db')
    monkeypatch.setenv('DATABASE_URL', url)
    config = Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini'))
    command.upgrade(config, '0011')
    db = Database(url)
    try:
        with TestClient(create_app(db)) as client:
            client.headers['X-Requested-With'] = 'ChessTrainer'
            assert client.post('/v1/auth/register', json=dict(username='ap10_migration',
                password='ein-langes-testpasswort')).status_code == 201
            legacy_version = publish(client, db)
            session = client.post('/v1/learning-sessions', json=dict(version_id=legacy_version)).json()
            task = session['items'][0]['task']
            attempt = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=dict(
                exercise_id=task['id'], request_id='legacy', move='g1f3')).json()
            before = client.get('/v1/learning-progress').json()
            command.upgrade(config, 'head')

            imported = client.post('/v1/admin/opening-module-imports', json=draft.model_dump(mode='json'))
            assert imported.status_code == 200, imported.text
            base = practice_url(imported.json()['id'])
            assert answer(client, base, 'SE01', 'queenside')['assessment']['level'] == 3
            assert client.get('/v1/learning-progress').json() == before
            with db.transaction() as s:
                assert s.get(ModuleLearningAttempt, attempt['attempt_id']).result == attempt
                assert s.get(OpeningModuleVersion, legacy_version).status == 'published'
    finally:
        db.engine.dispose()
