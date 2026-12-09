"""Synthetic engineering fixtures; no researched or published production course."""
import chess
import pytest
from sqlalchemy import select, func
from app.knowledge_worker import work_once
from app.db import KnowledgeEditor, OpeningModuleVersion, ModuleLearningAttempt, TrainingTask
from app.openings import get_catalog, position_key
from app.engine import legal_pv
from tests.test_slice2 import seed_game


class ModuleEngine:
    identity = dict(name='Synthetic test adapter', networks={}, binary_sha256='test-only')
    bad = {'e2e3', 'd2d3'}
    def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
        move = root_move or next(move for move in kwargs.get('root_moves', list(board.legal_moves)) if move.uci() not in self.bad)
        failed = move.uci() in self.bad
        branch = board.copy()
        branch.push(move)
        moves = [move] + ([] if branch.is_game_over() else [next(iter(branch.legal_moves))])
        wdl = [400, 0, 600] if failed else [700, 0, 300]
        return dict(score_white=dict(type='cp', value=(-100 if failed else 200) * (1 if board.turn else -1)),
            bound='exact', complete=True, wdl_white=wdl if board.turn else list(reversed(wdl)),
            nodes=nodes, budget=nodes, depth=10, pv=legal_pv(board, moves))
    def close(self):
        pass


def package():
    data = dict(schema_version='opening-knowledge-draft-v1',
        module=dict(id='test-opening-only', version='0.1.0', title='Synthetic test fixture', locale='de-DE', perspective='both', status='draft', target_group='Test only', scope='Engineering fixture, not chess instruction'),
        sources=[dict(id=f'S{i}', uri=f'https://example.invalid/{i}', title='Synthetic source', locator='Test fixture', accessed_at='2026-12-01', access='fulltext', role=role, usage='cleared', usage_note='Test only') for i, role in enumerate(('catalog', 'analysis', 'game'))],
        claims=[dict(id='C1', text='Fixture explanation', context='Test only', source_ids=['S1'], kind='editorial_judgment', status='supported')],
        objectives=[dict(id='O1', text='Choose a legal candidate')], chapters=[dict(id='CH1', title='Fixture chapter', objective_ids=['O1'], path_ids=['P0', 'P1', 'P2', 'P3'], introduction='Test only')],
        roots=[dict(id='R0')], positions=[dict(id='N0')], moves=[], paths=[], error_patterns=[], exercises=[], coverage=dict(scope='Test only'))
    lines = [['e2e4', 'e7e6', 'd2d4', 'd7d5', 'e4e5'], ['d2d4', 'd7d5'], ['c2c4', 'e7e5'], ['g1f3', 'd7d5']]
    for i, line in enumerate(lines):
        before = 'N0'
        edges = []
        for j, uci in enumerate(line):
            edge, after = f'M{i}_{j}', f'N{i}_{j}'
            data['positions'].append(dict(id=after))
            data['moves'].append(dict(id=edge, from_node=before, to_node=after, uci=uci, objective_id='O1', claim_ids=['C1'],
                **{field: 'Test fixture explanation' for field in ('purpose', 'change', 'attention', 'counterplay', 'alternatives', 'why_now', 'typical_error', 'rule')}))
            edges.append(edge)
            before = after
        data['paths'].append(dict(id=f'P{i}', root_id='R0', start_node='N0', move_ids=edges, role='mainline' if i == 0 else 'branch', selection_reason='Test', end_condition='Test'))
    board = chess.Board()
    for uci in lines[0]:
        board.push_uci(uci)
    entry = next(entry for entry in get_catalog().entries if entry['position_key'] == position_key(board.fen()))
    data['catalog_mappings'] = [dict(catalog_version=get_catalog().version, opening_id=entry['id'], relation='exact', recognition_nodes=['N0_4'])]
    histories = [[], ['a2a3', 'a7a6'], ['h2h3', 'h7h6'], ['b2b3', 'b7b6'], ['g2g3', 'g7g6'], ['a2a3']]
    for i, history in enumerate(histories):
        root, node, path = f'RX{i}', f'NX{i}', f'PX{i}'
        data['roots'].append(dict(id=root, history=history))
        data['positions'].append(dict(id=node))
        data['paths'].append(dict(id=path, root_id=root, start_node=node, move_ids=[], role='exercise', selection_reason='Test', end_condition='Test'))
        data['exercises'].append(dict(id=f'X{i}', objective_id='O1', chapter_id='CH1', node_id=node, path_id=path, ply=0,
            prompt='Choose a move', solutions=['g1f3'] if len(history) % 2 == 0 else ['b8c6'], hints=['Attention', 'Idea', 'Candidate'],
            explanation='Fixture feedback', claim_ids=['C1'], transfer='near_transfer' if i == 2 else 'counterexample' if i == 3 else 'original', family=f'F{i}'))
    for i, move in enumerate(('e2e3', 'd2d3')):
        data['error_patterns'].append(dict(id=f'E{i}', node_id='N0', path_id='P0', ply=0, move=move, better_moves=['e2e4'],
            refutation=['e7e5'], objective_id='O1', chapter_id='CH1', relationship='general_skill', claim_ids=['C1'], explanation='Fixture only'))
    return data


def grant(client, db):
    uid = client.get('/v1/auth/session').json()['id']
    with db.transaction() as s:
        s.add(KnowledgeEditor(user_id=uid))
    return uid


def imported(client, db):
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=package())
    assert response.status_code == 200, response.text
    return response.json()['id']


def action(client, version, name):
    return client.post(f'/v1/admin/opening-module-imports/{version}/actions', json=dict(action=name, note='Synthetic engineering test only', attest=True))


def published(client, db):
    version = imported(client, db)
    assert action(client, version, 'researched').status_code == 200
    assert action(client, version, 'validate').status_code == 200
    assert work_once(db, ModuleEngine)
    assert action(client, version, 'reviewed').status_code == 200
    assert action(client, version, 'published').status_code == 200
    client.app.state.training_engine_factory = ModuleEngine
    return version


def test_editor_only_import_and_immutable_idempotent_versions(client, db):
    assert client.post('/v1/admin/opening-module-imports', json=package()).status_code == 403
    version = imported(client, db)
    assert client.post('/v1/admin/opening-module-imports', json=package()).json()['id'] == version
    changed = package()
    changed['module']['title'] = 'Changed'
    assert client.post('/v1/admin/opening-module-imports', json=changed).status_code == 409
    assert client.get('/v1/opening-modules').json()['items'] == []
    assert client.get(f'/v1/opening-modules/{version}/chapters').status_code == 404


@pytest.mark.parametrize('bad', ['duplicate', 'reference', 'illegal', 'spoof', 'fake_validation', 'fake_status', 'catalog'])
def test_rejects_bad_draft_contract(client, db, bad):
    grant(client, db)
    data = package()
    if bad == 'duplicate':
        data['sources'][1]['id'] = 'S0'
    elif bad == 'reference':
        data['claims'][0]['source_ids'] = ['missing']
    elif bad == 'illegal':
        data['moves'][0]['uci'] = 'e2e5'
    elif bad == 'spoof':
        data['positions'][0]['fen'] = chess.Board().mirror().fen().replace(' b ', ' w ').replace('KQkq', '-')
    elif bad == 'fake_validation':
        data['validations'] = [dict(status='passed', nodes=999999)]
    elif bad == 'fake_status':
        data['module']['status'] = 'published'
    else:
        data['catalog_mappings'][0]['recognition_nodes'] = ['N0']
    result = client.post('/v1/admin/opening-module-imports', json=data)
    assert result.status_code == 422, result.text
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(OpeningModuleVersion)) == 0


def test_status_gates_real_jobs_and_theory_test_separation(client, db):
    version = imported(client, db)
    assert action(client, version, 'published').status_code == 409
    assert action(client, version, 'reviewed').status_code == 409
    assert action(client, version, 'researched').status_code == 200
    assert action(client, version, 'validate').status_code == 200
    assert client.get('/v1/opening-modules').json()['items'] == []
    work_once(db, ModuleEngine)
    assert action(client, version, 'reviewed').status_code == 200
    assert action(client, version, 'published').status_code == 200
    chapters = client.get(f'/v1/opening-modules/{version}/chapters').json()
    assert all(path['role'] != 'exercise' for path in chapters['paths'])
    assert client.get(f'/v1/opening-modules/{version}/positions/NX2').status_code == 404
    assert 'solutions' not in str(chapters)


def test_missing_fields_and_sources_block_release_but_keep_draft(client, db):
    grant(client, db)
    data = package()
    data['moves'][0]['attention'] = None
    data['sources'][0]['usage'] = 'open'
    result = client.post('/v1/admin/opening-module-imports', json=data)
    assert result.status_code == 200
    assert result.json()['gaps']
    assert action(client, result.json()['id'], 'researched').status_code == 409


def test_module_attempts_preserve_origin_no_solution_leak_and_idempotence(client, db):
    version = published(client, db)
    session = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    assert all('solutions' not in row['task'] and 'solution' not in row['task'] for row in session['items'])
    task = session['items'][0]['task']
    assert task['origin'] == 'module_exercise'
    body = dict(exercise_id=task['id'], request_id='same', move='g1f3')
    path = f'/v1/learning-sessions/{session["id"]}/attempts'
    result = client.post(path, json=body)
    assert result.status_code == 200, result.text
    assert result.json()['outcome'] == 'accepted'
    assert client.post(path, json=body).json() == result.json()
    assert client.post(path, json={**body, 'move': 'e2e4'}).status_code == 409
    assert client.post(path, json={**body, 'request_id': 'other-tab'}).status_code == 409
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(ModuleLearningAttempt)) == 1
        assert s.scalar(select(func.count()).select_from(TrainingTask)) == 0
    saved = client.get(f'/v1/learning-sessions/{session["id"]}').json()
    assert saved['completed'] == 1 and saved['version_id'] == version


def test_unknown_equal_candidate_is_checked_instead_of_wrong(client, db):
    version = published(client, db)
    session = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    task = session['items'][0]['task']
    result = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=dict(exercise_id=task['id'], request_id='alt', move='e2e4'))
    assert result.status_code == 200, result.text
    assert result.json()['outcome'] == 'accepted'


def test_withdrawal_preserves_old_attempt_but_blocks_new_sessions(client, db):
    version = published(client, db)
    session = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    task = session['items'][0]['task']
    path = f'/v1/learning-sessions/{session["id"]}/attempts'
    assert client.post(path, json=dict(exercise_id=task['id'], request_id='old', move='g1f3')).status_code == 200
    assert action(client, version, 'withdrawn').status_code == 200
    assert client.get('/v1/opening-modules').json()['items'] == []
    assert client.post('/v1/learning-sessions', json=dict(version_id=version)).status_code == 404
    saved = client.get(f'/v1/learning-sessions/{session["id"]}').json()
    assert saved['content_status'] == 'withdrawn' and saved['completed'] == 1
    assert all(row['status'] == 'completed' for row in saved['items'])


def test_frequent_repertoire_without_analysis_recommends_basics_privately(client, db):
    published(client, db)
    for _ in range(8):
        seed_game(client, db)
    result = client.get('/v1/learning-recommendations').json()
    # Fixture games are Nov 1: use an explicit clock inside the service.
    from app.knowledge_recommendations import recommendations
    uid = client.get('/v1/auth/session').json()['id']
    with db.transaction() as s:
        result = recommendations(s, uid, now=__import__('datetime').datetime.fromisoformat('2026-12-01T10:00:00+00:00').timestamp())
    row = result['items'][0]
    assert row['reason'] == 'frequent_repertoire' and row['n_opening'] == row['denominator'] == 8
    assert row['analysis_status'] == 'unknown'
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='privater', password='ein-langes-passwort'))
    assert client.get('/v1/learning-recommendations').json()['items'] == []


def test_actual_research_template_is_archived_without_promoting_external_proofs(client, db):
    from pathlib import Path
    import json
    path = Path(__file__).resolve().parents[2] / 'docs/openings/damengambit/Damengambit.draft.json'
    if not path.exists():
        pytest.skip('Optional research pilot not present')
    data = json.loads(path.read_text())
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=data)
    assert response.status_code == 200, response.text
    record = response.json()
    assert record['status'] == 'draft' and record['gaps']
    with db.transaction() as s:
        row = s.get(OpeningModuleVersion, record['id'])
        assert row.source_package == data
        assert row.source_package['validations'] and not row.validation['evaluations']
        assert len(row.compiled['nodes']) == len(data['positions'])
    assert action(client, record['id'], 'researched').status_code == 409


def test_hint_exposure_privacy_and_resume_keep_exact_content_version(client, db):
    version = published(client, db)
    session = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    task = session['items'][0]['task']
    hint = f'/v1/learning-sessions/{session["id"]}/exercises/{task["id"]}/hint'
    data = client.post(hint, headers={'Idempotency-Key': 'same'}).json()
    assert client.post(hint, headers={'Idempotency-Key': 'same'}).json() == data
    result = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=dict(exercise_id=task['id'], request_id='a', move='g1f3')).json()
    assert not result['independent'] and result['hint_level'] == 1
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='fremd', password='ein-langes-passwort'))
    assert client.get(f'/v1/learning-sessions/{session["id"]}').status_code == 404
    assert client.post(hint).status_code == 404


def test_severe_precursor_and_three_games_match_objective_not_later_name(client, db):
    from app.analysis import enqueue
    from app.analysis_worker import work_once as analyze_once
    from app.db import Game
    from app.knowledge_recommendations import recommendations
    from datetime import datetime
    published(client, db)
    uid = client.get('/v1/auth/session').json()['id']
    for _ in range(3):
        game_id, _ = seed_game(client, db, line='1. e3 e5 2. d4')
        with db.transaction() as s:
            enqueue(s, s.get(Game, game_id))
        analyze_once(db, ModuleEngine)
    with db.transaction() as s:
        data = recommendations(s, uid, now=datetime.fromisoformat('2026-12-01T10:00:00+00:00').timestamp())
    row = data['items'][0]
    assert row['rank'] == 2 and row['reason'] == 'recurring_error'
    assert row['n_opening'] == 0
    assert len({error['game_id'] for error in row['errors'] if error['objective_id'] == 'O1'}) == 3
    assert all(error['match_type'] == 'precursor' for error in row['errors'] if error['objective_id'] == 'O1')


def test_engine_failure_cannot_create_validated_or_published_state(client, db):
    from app.engine import EngineError
    version = imported(client, db)
    action(client, version, 'researched')
    action(client, version, 'validate')
    class Failure(ModuleEngine):
        def evaluate(self, *args, **kwargs):
            raise EngineError('engine_timeout', 'Test interruption', True)
    assert work_once(db, Failure)
    with db.transaction() as s:
        row = s.get(OpeningModuleVersion, version)
        assert row.status == 'needs_revision' and not row.validation.get('passed')
    assert action(client, version, 'published').status_code == 409


def test_native_module_position_analysis_has_no_fake_game(client, db):
    from app.engine import Stockfish, EngineError
    try:
        engine = Stockfish()
    except EngineError:
        pytest.skip('Pinned Stockfish not installed')
    engine.close()
    version = published(client, db)
    client.app.state.training_engine_factory = Stockfish
    result = client.post(f'/v1/opening-modules/{version}/position-analysis', json=dict(path_id='P0', ply=2, moves=[]))
    assert result.status_code == 200, result.text
    assert result.json()['engine']['name'] == 'Stockfish 17.1'
    with db.transaction() as s:
        from app.db import Game
        assert s.scalar(select(func.count()).select_from(Game)) == 0


def test_match_snapshots_are_private_and_profile_deletion_keeps_shared_content(client, db):
    from app.analysis import enqueue
    from app.analysis_worker import work_once as analyze_once
    from app.db import Game, PersonalOpeningMatch, LearningRecommendationRecord
    from app.knowledge_recommendations import recommendations
    from datetime import datetime
    version = published(client, db)
    game_id, profile_id = seed_game(client, db, line='1. e3 e5 2. d4')
    with db.transaction() as s:
        enqueue(s, s.get(Game, game_id))
    analyze_once(db, ModuleEngine)
    uid = client.get('/v1/auth/session').json()['id']
    with db.transaction() as s:
        data = recommendations(s, uid, now=datetime.fromisoformat('2026-12-01T10:00:00+00:00').timestamp())
    snapshot = data['items'][0]['snapshot_id']
    assert client.get('/v1/learning-recommendations/' + snapshot).status_code == 200
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PersonalOpeningMatch)) >= 1
    assert client.delete('/v1/profiles/' + profile_id).status_code == 200
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PersonalOpeningMatch)) == 0
        assert s.scalar(select(func.count()).select_from(LearningRecommendationRecord)) == 0
        assert s.get(OpeningModuleVersion, version).status == 'published'


def test_black_exercise_and_known_repetition_are_not_unknown_transfer(client, db):
    version = published(client, db)
    first = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    black = next(item['task'] for item in first['items'] if item['task']['color'] == 'black')
    answer = dict(exercise_id=black['id'], request_id='black', move='b8c6')
    assert client.post(f'/v1/learning-sessions/{first["id"]}/attempts', json=answer).json()['outcome'] == 'accepted'
    second = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test')).json()
    result = client.post(f'/v1/learning-sessions/{second["id"]}/attempts', json=answer).json()
    assert not result['independent'] and result['assessment_scope'] == 'retrieval'
    assert result['transfer'] == 'not_measured'


def test_validation_lease_reclamation_ignores_old_owner(client, db):
    from app.knowledge_worker import claim, owned
    from app.knowledge import KnowledgeError
    from app.db import ModuleValidationJob
    version = imported(client, db)
    action(client, version, 'researched')
    action(client, version, 'validate')
    job_id, first = claim(db)
    with db.transaction() as s:
        s.get(ModuleValidationJob, job_id).lease_until = 0
    _, second = claim(db)
    assert first != second
    with db.transaction() as s, pytest.raises(KnowledgeError):
        owned(s, job_id, first)


def test_0008_preserves_existing_private_tasks_attempts_and_reviews(tmp_path, monkeypatch):
    from pathlib import Path
    from alembic import command
    from alembic.config import Config
    from starlette.testclient import TestClient
    from app import study, training
    from app.db import Database, TrainingAttempt, ReviewState, StudyItem, StudySession
    from app.main import create_app
    from tests.test_training import ready
    path = tmp_path / 'upgrade.db'
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///' + str(path))
    config = Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini'))
    command.upgrade(config, '0007')
    db = Database()
    with TestClient(create_app(db)) as client:
        client.headers['X-Requested-With'] = 'ChessTrainer'
        user_id = client.post('/v1/auth/register', json=dict(username='bestand', password='ein-langes-passwort')).json()['id']
        tasks = ready(client, db)
        # Seed S7 state while the database still has only the S7 schema.
        with db.transaction() as s:
            task = s.get(TrainingTask, tasks[0]['id'])
            move = task.evidence['solution']
            prior = training.assess(s, task, move)
            attempt = TrainingAttempt(task_id=task.id, request_id='preserve', move=move,
                reflection='', hint_level=0, result=prior)
            session = StudySession(user_id=user_id, timezone='Europe/Berlin', local_date='2026-12-01',
                budget_seconds=120, status='completed')
            review = ReviewState(user_id=user_id, family=study.family(task), due_at=1234, stage=1)
            s.add_all([attempt, session, review])
            s.flush()
            s.add(StudyItem(session_id=session.id, task_id=task.id, family=review.family, ordinal=0,
                review_version=0, status='completed', attempt_id=attempt.id))
        db.engine.dispose()
        for revision in ('0008', 'head'):
            command.upgrade(config, revision)
            with db.transaction() as s:
                assert {row.id for row in s.scalars(select(TrainingTask))} == {row['id'] for row in tasks}
                assert s.get(TrainingAttempt, attempt.id).result == prior
                assert s.scalar(select(func.count()).select_from(ReviewState)) == 1
            db.engine.dispose()
        saved = client.get('/v1/study/sessions/' + session.id).json()
        assert saved['items'][0]['result'] == prior
        assert saved['items'][0]['due_at'] == 1234
    db.engine.dispose()
