"""Choice answers are private until submission and retain exact-set semantics."""
import json
import pytest
from sqlalchemy import select, func
from app.db import ModuleLearningAttempt
from app.knowledge_worker import work_once
from tests.test_knowledge import package, grant, action, ModuleEngine


def choice_package():
    data = package()
    for i, kind in enumerate(('single_choice', 'multiple_choice')):
        data['exercises'][i].update(type=kind, solutions=[], options=[
            dict(id='A', text='Erste begründete Aussage'), dict(id='B', text='Unzutreffende Aussage'),
            dict(id='C', text='Weitere begründete Aussage')], correct_option_ids=['A'] if i == 0 else ['A', 'C'])
    return data


def setup(client, db):
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=choice_package())
    assert response.status_code == 200, response.text
    version = response.json()['id']
    for name in ('researched', 'validate'):
        assert action(client, version, name).status_code == 200
    work_once(db, ModuleEngine)
    for name in ('reviewed', 'published'):
        assert action(client, version, name).status_code == 200
    return client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()


def test_choice_answers_hidden_and_exact_sets_persist_without_engine(client, db):
    session = setup(client, db)
    tasks = {item['task']['local_id']: item['task'] for item in session['items']}
    assert tasks['X0']['exercise_type'] == 'single_choice'
    assert 'correct_option_ids' not in json.dumps(session)
    assert 'solutions' not in json.dumps(tasks)
    # A choice never instantiates the engine.
    client.app.state.training_engine_factory = lambda: pytest.fail('Choice unexpectedly invoked engine')
    url = f'/v1/learning-sessions/{session["id"]}/attempts'
    first = client.post(url, json=dict(exercise_id=tasks['X0']['id'], request_id='single', selected_options=['B']))
    assert first.status_code == 200, first.text
    assert first.json()['outcome'] == 'rejected'
    assert first.json()['correct_option_ids'] == ['A']
    request = dict(exercise_id=tasks['X1']['id'], request_id='multi', selected_options=['C', 'A'])
    result = client.post(url, json=request)
    assert result.status_code == 200 and result.json()['outcome'] == 'accepted'
    assert client.post(url, json={**request, 'selected_options': ['A', 'C']}).json() == result.json()
    assert client.post(url, json={**request, 'selected_options': ['A']}).status_code == 409
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(ModuleLearningAttempt)) == 2
        row = s.scalar(select(ModuleLearningAttempt).where(ModuleLearningAttempt.request_id == 'multi'))
        assert row.move is None and row.selected_options == ['A', 'C']


@pytest.mark.parametrize('selection', [[], ['missing'], ['A', 'A'], ['A', 'B']])
def test_invalid_single_answers_do_not_create_attempts(client, db, selection):
    session = setup(client, db)
    task = session['items'][0]['task']
    response = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=dict(
        exercise_id=task['id'], request_id='bad', selected_options=selection))
    assert response.status_code == 422
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(ModuleLearningAttempt)) == 0


def test_partial_multiselect_rejected_and_hint_disqualifies_independence(client, db):
    session = setup(client, db)
    task = session['items'][1]['task']
    url = f'/v1/learning-sessions/{session["id"]}'
    assert client.post(url+'/attempts', json=dict(exercise_id=task['id'], request_id='partial', selected_options=['A'])).json()['outcome'] == 'rejected'
    version = session['version_id']
    new = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    task = new['items'][0]['task']
    client.post(f'/v1/learning-sessions/{new["id"]}/exercises/{task["id"]}/hint')
    response = client.post(f'/v1/learning-sessions/{new["id"]}/attempts', json=dict(exercise_id=task['id'], request_id='hinted', selected_options=['A']))
    assert response.json()['outcome'] == 'accepted' and not response.json()['independent']


@pytest.mark.parametrize('bad', ['unknown', 'duplicate', 'two_single_answers', 'both_answer_kinds'])
def test_choice_contract_rejects_bad_keys(client, db, bad):
    grant(client, db)
    data = choice_package(); ex = data['exercises'][0]
    if bad == 'unknown': ex['correct_option_ids'] = ['D']
    elif bad == 'duplicate': ex['options'][1]['id'] = 'A'
    elif bad == 'two_single_answers': ex['correct_option_ids'] = ['A', 'C']
    else: ex['solutions'] = ['e2e4']
    assert client.post('/v1/admin/opening-module-imports', json=data).status_code == 422


def test_identical_best_move_reuses_observed_root_without_noisy_second_search(client, db):
    from app.db import OpeningModuleVersion
    class NoisyRestrictedEngine(ModuleEngine):
        calls = []
        def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
            self.calls.append((len(board.move_stack), root_move.uci() if root_move else None))
            if not board.move_stack and root_move is None:
                import chess
                return super().evaluate(board, nodes, seconds, chess.Move.from_uci('e2e4'))
            if not board.move_stack and root_move and root_move.uci() == 'e2e4':
                pytest.fail('The identical best root decision was searched again')
            return super().evaluate(board, nodes, seconds, root_move, **kwargs)
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=choice_package())
    version = response.json()['id']
    action(client, version, 'researched'); action(client, version, 'validate')
    work_once(db, NoisyRestrictedEngine)
    with db.transaction() as s:
        row = s.get(OpeningModuleVersion, version)
        assert row.status == 'validated'
        assert row.validation['evaluation_aliases']['path:P0:0:100000:played']['reason'] == 'identical_root_move'


def test_migration_preserves_existing_move_attempt(tmp_path, monkeypatch):
    import time
    from pathlib import Path
    from alembic import command
    from alembic.config import Config
    from starlette.testclient import TestClient
    from sqlalchemy import text
    from app.db import Database, ModuleExercise, ModuleLearningSession
    from app.main import create_app
    from tests.test_knowledge import published
    database_file = tmp_path/'upgrade-choices.db'
    url = 'sqlite:///'+str(database_file)
    monkeypatch.setenv('DATABASE_URL', url)
    config = Config(str(Path(__file__).resolve().parents[1]/'alembic.ini'))
    command.upgrade(config, '0008')
    db = Database(url)
    with TestClient(create_app(db)) as client:
        client.headers['X-Requested-With'] = 'ChessTrainer'
        client.post('/v1/auth/register', json=dict(username='migration', password='ein-langes-passwort'))
        version = published(client, db)
        uid = client.get('/v1/auth/session').json()['id']
        with db.transaction() as s:
            exercise = s.scalar(select(ModuleExercise).where(ModuleExercise.version_id == version))
            session = ModuleLearningSession(user_id=uid, version_id=version)
            s.add(session); s.flush()
            s.execute(text('INSERT INTO module_learning_attempts (id, session_id, exercise_id, request_id, move, hint_level, result, created_at) '
                'VALUES (:id, :session, :exercise, :request, :move, 0, :result, :time)'),
                dict(id='legacy', session=session.id, exercise=exercise.id, request='legacy', move='g1f3', result='{"outcome":"accepted"}', time=time.time()))
        command.upgrade(config, 'head')
        with db.transaction() as s:
            row = s.get(ModuleLearningAttempt, 'legacy')
            assert row.move == 'g1f3' and row.selected_options == []
            assert row.result == {'outcome': 'accepted'}
    db.engine.dispose()


def test_short_root_pv_gets_real_documented_child_response(client, db):
    from app.db import OpeningModuleVersion
    class ShortPVEngine(ModuleEngine):
        def evaluate(self, *args, **kwargs):
            value = super().evaluate(*args, **kwargs)
            return dict(value, pv=value['pv'][:1])
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=choice_package())
    version = response.json()['id']
    action(client, version, 'researched'); action(client, version, 'validate')
    work_once(db, ShortPVEngine)
    with db.transaction() as s:
        row = s.get(OpeningModuleVersion, version)
        assert row.status == 'validated'
        assert all(len(value['pv']) >= 2 and value['continuation_search'] for value in row.validation['exercise_lines'].values())


def test_retry_preserves_original_attempt_and_marks_practice(client, db):
    session = setup(client, db)
    task = session['items'][0]['task']
    base = f'/v1/learning-sessions/{session["id"]}'
    retry_url = base + f'/exercises/{task["id"]}/retry'
    assert client.post(retry_url).status_code == 409
    first = client.post(base+'/attempts', json=dict(exercise_id=task['id'], request_id='first', selected_options=['B']))
    assert first.json()['outcome'] == 'rejected'
    retry = client.post(retry_url)
    assert retry.status_code == 200, retry.text
    repeated = client.post(f'/v1/learning-sessions/{retry.json()["session_id"]}/attempts', json=dict(
        exercise_id=task['id'], request_id='second', selected_options=['A']))
    assert repeated.json()['outcome'] == 'accepted'
    assert repeated.json()['independent'] is False
    original = client.get(base).json()
    assert original['completed'] == 1
    assert original['items'][0]['result']['outcome'] == 'rejected'
