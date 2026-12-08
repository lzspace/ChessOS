import json

import chess
import pytest
from sqlalchemy import select

from app.db import ModuleLearningAttempt, ModuleLearningProgress, ModuleLearningSession
from app.knowledge import KnowledgeError, compile_package
from scripts.prepare_damengambit_ap05 import build_ap05_draft
from scripts.prepare_damengambit_ap06 import build_ap06_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_ap06_draft()


def test_transfer_keeps_ap05_theory_and_projects_ap04_evidence(draft):
    prior = compile_package(build_ap05_draft())
    revised = compile_package(draft)
    assert all(revised[key] == prior[key] for key in ('paths', 'exercises', 'chapter_guides'))
    study = revised['variant_study']
    assert len(study['variants']) == 44
    assert len(study['matrix']) == 19
    assert sum(len(row['cells']) for row in study['matrix'].values()) == 836
    assert study['matrix']['M01']['cells']['QGD_EXCHANGE_NF3'] == 'characteristic'
    assert study['matrix']['M01']['cells']['SLAV_EXCHANGE'] == 'not_characteristic'
    assert study['matrix']['M01']['cells']['TARRASCH'] == 'insufficiently_investigated'
    assert len(study['chapters']) == 6 and all(any(not case['same_variant'] for case in cases)
                                               for cases in study['chapters'].values())
    cases = {case['id']: case for values in study['chapters'].values() for case in values}
    assert len(cases) == 11 and len(revised['transfer_answers']) == 6
    assert cases['VG01']['same_position'] and cases['VG01']['same_variant']
    assert cases['VG02']['same_position'] and not cases['VG02']['same_variant']
    assert not cases['VG05']['same_position'] and cases['VG05']['sources']
    e3, e4 = (chess.Board(position['fen']) for position in cases['VG04']['positions'])
    e3.push_san('Qf3')
    e4.push_san('Qf3')
    assert chess.A8 in e3.attacks(chess.F3)
    assert chess.A8 not in e4.attacks(chess.F3)
    assert 'correct_option_id' not in json.dumps(study) and 'feedback' not in json.dumps(study)


@pytest.mark.parametrize('bad_case, message', [
    ('unrelated', 'passt nicht zur Lektion'),
    ('reserved', 'reservierte Stellung'),
    ('answer', 'ungültige Selbstkontrolle'),
])
def test_transfer_rejects_bad_comparisons(draft, bad_case, message):
    changed = draft.model_copy(deep=True)
    strategy = changed.strategy
    if bad_case == 'unrelated':
        strategy.transfer_cases[0].reference_ids = ('R009', 'R034')
    elif bad_case == 'reserved':
        albin = next(case for case in strategy.transfer_cases if case.chapter_id == 'CH06')
        comparison = next(row for row in strategy.comparisons if row.id == albin.comparison_id)
        comparison.references.append('R035')
        albin.reference_ids = ('R021', 'R035')
    else:
        strategy.transfer_cases[0].check.correct_option_id = 'missing'
    with pytest.raises(KnowledgeError, match=message):
        compile_package(changed)


def test_draft_comparison_feedback_is_editor_only_and_stateless(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    response = client.post(imports, json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    version = response.json()['id']
    preview = client.get(f'{imports}/{version}/lesson-preview')
    assert preview.status_code == 200
    assert 'variant_study' in preview.json()
    assert 'transfer_answers' not in preview.text and 'correct_option_id' not in preview.text

    route = f'{imports}/{version}/comparisons/VG05/answer'
    wrong = client.post(route, json={'option_id': 'A'})
    assert wrong.status_code == 200 and wrong.json()['correct'] is False
    correct = client.post(route, json={'option_id': 'C'})
    assert correct.status_code == 200 and correct.json()['correct'] is True
    assert client.post(route, json={'option_id': 'unknown'}).status_code == 422
    assert client.post(f'{imports}/{version}/comparisons/VG03/answer', json={'option_id': 'A'}).status_code == 404
    assert client.post(f'/v1/opening-modules/{version}/comparisons/VG05/answer',
                       json={'option_id': 'C'}).status_code == 404
    with db.transaction() as s:
        for record in (ModuleLearningSession, ModuleLearningProgress, ModuleLearningAttempt):
            assert s.scalar(select(record)) is None

    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='transfer_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.post(route, json={'option_id': 'C'}).status_code == 403
