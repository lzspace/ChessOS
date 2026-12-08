import json

import pytest
from sqlalchemy import select

from app.db import ModuleExercise, ModuleLearningProgress, ModuleLearningSession, OpeningModuleVersion
from app.knowledge import KnowledgeError, compile_package
from app.knowledge_schema import DraftPackage
from scripts.prepare_damengambit_ap03 import BASELINE
from scripts.prepare_damengambit_ap05 import VERSION, build_ap05_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_ap05_draft()


def test_revision_retains_theory_and_adds_evidence_to_every_chapter(draft):
    baseline = DraftPackage.model_validate_json(BASELINE.read_bytes())
    original = compile_package(baseline)
    updated = compile_package(draft)
    assert draft.module.version == VERSION
    assert {key: updated['paths'][key] for key in original['paths']} == original['paths']
    assert {key: updated['exercises'][key] for key in original['exercises']} == original['exercises']
    assert [row.path_ids for row in draft.chapters] == [row.path_ids for row in baseline.chapters]
    assert all(new.introduction != old.introduction for new, old in zip(draft.chapters, baseline.chapters, strict=True))
    assert len(updated['exercises']) == len(original['exercises']) + 6

    guides = updated['chapter_guides']
    assert set(guides) == {chapter.id for chapter in baseline.chapters}
    assert all(len(guide['sections']) == 11 for guide in guides.values())
    assert all(section['sources'] for guide in guides.values() for section in guide['sections'])
    assert {game['id'] for game in guides['CH04']['model_games']} == {'G02', 'G03', 'G04'}
    assert all(not guides[chapter]['model_games'] for chapter in ('CH01', 'CH02', 'CH06'))
    assert 'R035' not in guides['CH06']['references']
    assert 'AP05-X-UE025' not in updated['exercises']
    assert updated['exercises']['AP05-X-UE012']['objective_id'] == 'O03'
    assert updated['exercises']['AP05-X-UE026']['objective_id'] == 'O05'


@pytest.mark.parametrize('bad_data,error', [
    ('missing_chapter', 'genau einen Leitfaden'),
    ('reserved_reference', 'reservierte Stellung R035'),
    ('held_candidate', 'passt nicht zum AP02-Kandidaten'),
])
def test_revision_rejects_bad_lesson_references(draft, bad_data, error):
    altered = draft.model_copy(deep=True)
    guides = altered.strategy.chapter_guides
    if bad_data == 'missing_chapter':
        guides.pop()
    elif bad_data == 'reserved_reference':
        guides[-1].sections[0].reference_ids = ['R035']
    elif bad_data == 'held_candidate':
        guides[4].practice_candidate_id = 'UE025'
    with pytest.raises(KnowledgeError, match=error):
        compile_package(altered)


def test_draft_preview_is_editor_only_read_only_and_hides_solutions(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    base = client.post(imports, json=json.loads(BASELINE.read_bytes()))
    assert base.status_code == 200
    base_id = base.json()['id']
    with db.transaction() as s:
        s.get(OpeningModuleVersion, base_id).status = 'published'
    saved = client.put(f'/v1/opening-modules/{base_id}/progress', json=dict(path_id='P15', ply=1))
    assert saved.status_code == 200
    before = client.get('/v1/learning-progress').json()
    response = client.post(imports, json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    imported = response.json()
    assert imported['status'] == 'draft' and imported['has_chapter_guides']
    created = imported['id']
    preview_path = f'{imports}/{created}/lesson-preview'
    preview = client.get(preview_path)
    assert preview.status_code == 200
    body = preview.json()
    assert len(body['chapters']) == 6 and len(body['paths']) == 14
    assert all(path['role'] != 'exercise' for path in body['paths'])
    assert 'correct_option_ids' not in preview.text and 'accepted_solutions' not in preview.text
    assert 'R035' not in body['chapter_guides']['CH06']['references']
    assert client.get(f'/v1/opening-modules/{created}/chapters').status_code == 404
    assert client.get('/v1/learning-progress').json() == before

    with db.transaction() as s:
        assert {row.version_id for row in s.scalars(select(ModuleLearningProgress))} == {base_id}
        assert s.scalar(select(ModuleLearningSession).where(ModuleLearningSession.version_id == created)) is None
        new_task = s.scalar(select(ModuleExercise).where(ModuleExercise.version_id == created,
                                                       ModuleExercise.local_id == 'AP05-X-UE012'))
        exercise_id = new_task.id
        # Exercise the existing assessment runtime in this disposable database only.
        s.get(OpeningModuleVersion, created).status = 'published'
    session = client.post('/v1/learning-sessions', json=dict(version_id=created, mode='test')).json()
    attempt = client.post(f'/v1/learning-sessions/{session["id"]}/attempts',
                          json=dict(exercise_id=exercise_id, request_id='ap05', selected_options=['A']))
    assert attempt.status_code == 200 and attempt.json()['outcome'] == 'accepted'
    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='guide_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.get(preview_path).status_code == 403
