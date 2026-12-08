import json

import pytest

from app.knowledge_mechanisms import build_library
from scripts.prepare_damengambit_ap03 import BASELINE, build_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_draft()


def test_catalogue_keeps_evidence_and_counterexamples_distinct(draft):
    catalogue = build_library(draft.strategy.model_dump())
    profiles = {row['id']: row for row in catalogue['profiles']}
    assert set(profiles) == {f'M{i:02}' for i in range(1, 20)}
    assert all(not row['editorial_gaps'] for row in profiles.values())
    assert sum(profile['supported_variants'] for profile in profiles.values()) == 95

    minority = profiles['M01']
    assert minority['name'] == 'Minderheitsangriff'
    assert minority['supported_variants'] == 2
    coverage = {row['variant_id']: row for row in minority['coverage']}
    assert coverage['QGD_EXCHANGE_NF3']['relationship'] == 'characteristic'
    assert coverage['SLAV_EXCHANGE']['relationship'] == 'not_characteristic'
    assert coverage['SLAV_EXCHANGE']['reference_position_ids'] == ['R029']
    assert coverage['TARRASCH']['relationship'] == 'insufficiently_investigated'
    assert {'R002', 'R003', 'R028', 'R029'} <= set(minority['reference_ids'])
    assert catalogue['comparisons']['VG01']['same_position'] is True
    assert catalogue['references']['R002']['history_uci'] != catalogue['references']['R003']['history_uci']

    for profile in profiles.values():
        for passage_id in profile['passage_ids']:
            citation = catalogue['citations'][passage_id]
            assert citation['work']['title']
            assert citation['pdf_pages'] or citation['book_pages'] or citation['anchor']
    assert profiles['M07']['supported_variants'] == profiles['M13']['supported_variants'] == 1
    assert catalogue['model_games']['G02']['white'] == 'Lev Gofshtein'


def test_catalogue_marks_incomplete_profiles_without_filling_gaps(draft):
    strategy = draft.strategy.model_dump()
    strategy['mechanisms'][0]['application_prerequisites'] = [' ']
    strategy['coverage'] = [row for row in strategy['coverage'] if row['mechanism_id'] != 'M01']
    profile = next(row for row in build_library(strategy)['profiles'] if row['id'] == 'M01')
    assert profile['supported_variants'] == 0
    assert profile['editorial_gaps'] == ['Konkrete Anwendungsvoraussetzung fehlt.', 'Belegte Variantenanwendung fehlt.']


def test_library_is_versioned_and_editor_only(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    original = client.post(imports, json=json.loads(BASELINE.read_bytes()))
    assert original.status_code == 200
    assert 'has_strategy' not in original.json()
    assert client.get(f'{imports}/{original.json()["id"]}/mechanisms').status_code == 404

    imported = client.post(imports, json=draft.model_dump(mode='json'))
    assert imported.status_code == 200, imported.text
    version = imported.json()
    assert version['has_strategy']
    assert version['status'] == 'draft'
    route = f'{imports}/{version["id"]}/mechanisms'
    response = client.get(route)
    assert response.status_code == 200
    assert response.json()['version']['id'] == version['id']
    assert response.json()['version']['status'] == 'draft'
    assert 'correct_option_id' not in response.text

    newer = draft.model_copy(deep=True)
    newer.module.version = '0.3.0-ap04.1'
    newer.strategy.mechanisms[0].name = 'Minderheitsangriff (Redaktionsfassung)'
    other = client.post(imports, json=newer.model_dump(mode='json'))
    assert other.status_code == 200
    assert client.get(f'{imports}/{other.json()["id"]}/mechanisms').json()['profiles'][0]['name'].endswith('(Redaktionsfassung)')
    assert client.get(route).json()['profiles'][0]['name'] == 'Minderheitsangriff'

    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='mechanism_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.get(route).status_code == 403
    assert client.get(f'/v1/opening-modules/{version["id"]}/chapters').status_code == 404
