import json

import chess
import pytest
from sqlalchemy import select

from app.db import ModuleExercise, ModuleLearningAttempt, ModuleLearningProgress, OpeningModuleVersion
from app.knowledge import KnowledgeError, compile_package
from app.knowledge_schema import DraftPackage
from scripts.prepare_damengambit_ap03 import BASELINE, build_draft
from tests.test_knowledge import action, grant


@pytest.fixture(scope='module')
def draft():
    return build_draft()


def test_ap02_positions_sources_and_lesson_survive_compilation(draft):
    strategy = draft.strategy
    compiled = compile_package(draft)['strategy']
    assert len(strategy.references) == 48
    assert len(strategy.mechanisms) == 19
    assert len(strategy.candidates) == 38
    assert {q.id for q in strategy.open_questions} == {f'F{i:02}' for i in range(1, 10)}
    assert {d.id for d in strategy.disagreements} == {f'D{i:02}' for i in range(1, 8)}
    assert {file.work_id for file in strategy.files if file.id in {'N03', 'N09'}} == {'N03'}
    assert next(candidate for candidate in strategy.candidates if candidate.id == 'UE025').hold_check_ids == ['EV06']
    references = {ref.id: ref for ref in strategy.references}
    e3, e4 = (chess.Board(references[key].fen) for key in ('R023', 'R024'))
    e3.push_san('Qf3')
    e4.push_san('Qf3')
    assert chess.A8 in e3.attacks(chess.F3)
    assert chess.A8 not in e4.attacks(chess.F3)
    assert 'c7' in compiled['reference_facts']['R009']['pawns']['black']
    assert 'e6' in compiled['reference_facts']['R034']['pawns']['black']
    assert 'c7' not in compiled['reference_facts']['R034']['pawns']['black']
    assert references['R002'].position_key == references['R003'].position_key
    assert references['R002'].history_uci != references['R003'].history_uci

    pilot, = strategy.lessons
    assert (pilot.chapter_id, pilot.model_game_id, pilot.candidate_id) == ('CH04', 'G02', 'UE017')
    assert references[pilot.reference_position_id].annotations
    assert len(compiled['validation']['strategy_sha256']) == 64


@pytest.mark.parametrize('bad_data,error', [
    ('history', 'Historie'),
    ('conditions', 'Brettbedingungen'),
    ('coverage', 'Variantenabdeckung'),
    ('family', 'Aufgabenfamilie'),
    ('answer', 'Antwortschlüssel'),
    ('annotation', 'Annotation'),
])
def test_bad_strategy_is_rejected(draft, bad_data, error):
    altered = draft.model_copy(deep=True)
    strategy = altered.strategy
    references = {ref.id: ref for ref in strategy.references}
    if bad_data == 'history':
        references['R023'].history_uci = references['R024'].history_uci
    elif bad_data == 'conditions':
        references['R024'].conditions[0].expected = True
    elif bad_data == 'coverage':
        next(row for row in strategy.coverage if row.passage_ids and row.relationship == 'characteristic').passage_ids = []
    elif bad_data == 'family':
        next(row for row in strategy.candidates if row.existing_exercise_id).existing_family = 'wrong'
    elif bad_data == 'answer':
        next(row for row in strategy.candidates if row.id == 'UE017').answer.correct_option_id = 'wrong'
    elif bad_data == 'annotation':
        references['R024'].annotations[0].executable_now = True
    with pytest.raises(KnowledgeError, match=error):
        compile_package(altered)


def test_strategy_import_keeps_actual_course_and_learning_records(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    base = client.post(imports, json=json.loads(BASELINE.read_bytes()))
    assert base.status_code == 200, base.text
    version = base.json()['id']
    with db.transaction() as s:
        # Represent the previously published baseline in the disposable test database.
        published = s.get(OpeningModuleVersion, version)
        published.status = 'published'
        task = s.scalar(select(ModuleExercise).where(ModuleExercise.version_id == version,
                                                     ModuleExercise.local_id == 'X01'))
        exercise_id, options, family = task.id, task.data['correct_option_ids'], task.data['family']

    progress_url = f'/v1/opening-modules/{version}/progress'
    assert client.put(progress_url, json=dict(path_id='P15', ply=1)).status_code == 200
    response = client.post('/v1/learning-sessions', json=dict(version_id=version, mode='test'))
    assert response.status_code == 200, response.text
    session_url = '/v1/learning-sessions/' + response.json()['id']
    saved = client.post(session_url + '/attempts', json=dict(exercise_id=exercise_id,
                         request_id='before-ap03', selected_options=options))
    assert saved.status_code == 200 and saved.json()['outcome'] == 'accepted'
    chapters_url = f'/v1/opening-modules/{version}/chapters'
    chapters_before = client.get(chapters_url).json()
    progress_before = client.get('/v1/learning-progress').json()
    session_before = client.get(session_url).json()

    response = client.post(imports, json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    imported = response.json()
    assert imported['status'] == 'draft' and not imported['validation'].get('passed')
    draft_id = imported['id']
    assert draft_id != version
    assert client.post(imports, json=draft.model_dump(mode='json')).json()['id'] == draft_id
    detail = client.get(f'{imports}/{draft_id}').json()
    assert detail['compiled_strategy']['validation']['status'] == 'passed'
    assert detail['package']['strategy']['base_version'] == '0.2.2'
    for step in ('researched', 'validate', 'published'):
        assert action(client, draft_id, step).status_code == 409
    assert client.get(f'/v1/opening-modules/{draft_id}/chapters').status_code == 404
    assert client.get('/v1/learning-progress').json() == progress_before
    assert client.get(session_url).json() == session_before
    assert client.get(chapters_url).json() == chapters_before
    with db.transaction() as s:
        assert s.get(ModuleExercise, exercise_id).data['family'] == family
        assert s.scalar(select(ModuleLearningProgress)).version_id == version
        assert s.scalar(select(ModuleLearningAttempt)).exercise_id == exercise_id

    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='strategy_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.get(f'{imports}/{draft_id}').status_code == 403
