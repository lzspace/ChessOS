"""Italian content acceptance and isolation from the existing Queen's Gambit."""
import copy
import io
import json
from pathlib import Path
from types import SimpleNamespace

import chess
import chess.pgn
import pytest
from sqlalchemy import select

from app import editorial_proposals, personal_strategy
from app.db import ModuleLearningProgress, OpeningModuleVersion
from app.knowledge import KnowledgeError, compile_package, editorial_gaps
from app.knowledge_schema import DraftPackage
from app.knowledge_worker import supported_error
from tests.test_knowledge import grant

PROJECT = Path(__file__).resolve().parents[2]
COURSE = PROJECT / 'backend/data/knowledge/italian-0.1.1.json'


def test_new_forced_mate_is_separate_from_saturated_expected_points_loss():
    grades = [dict(expected_loss=.014, features={'allows_mate': True}),
              dict(expected_loss=.013, features={'allows_mate': True})]
    assert supported_error(grades)
    # Existing forced loss, an unconfirmed mate in only one search, or an
    # ordinary small loss cannot use the mate exception.
    assert not supported_error([dict(expected_loss=.014, features={}), grades[1]])
    assert not supported_error([dict(expected_loss=.014, features={})] * 2)
    assert supported_error([dict(expected_loss=.11, features={})] * 2)


@pytest.fixture(scope='module')
def italian():
    raw = json.loads(COURSE.read_text())
    package = DraftPackage.model_validate(raw)
    return raw, compile_package(package)


def test_source_bound_course_and_model_games_are_executable(italian):
    raw, compiled = italian
    assert not editorial_gaps(raw, compiled)
    assert len(compiled['chapter_guides']) == 9
    assert len(compiled['practice_exercises']) == 15
    assert len(compiled['model_game_studies']['games']) == 3
    assert raw['validations'] == []  # Imported research cannot award engine trust.
    assert raw['personalization_status'] == 'not_evaluated'
    assert all(len(guide['sections']) == 11 for guide in compiled['chapter_guides'].values())
    transposition = next(case for case in raw['strategy']['comparisons'] if case['id'] == 'VG10')
    refs = {ref['id']: ref for ref in raw['strategy']['references']}
    a, b = [refs[key] for key in transposition['references']]
    assert a['position_key'] == b['position_key']
    assert a['history_uci'] != b['history_uci']
    games = io.StringIO((PROJECT / 'docs/openings/italian/Italian_Modellpartien.pgn').read_text())
    for model in raw['strategy']['model_games']:
        game = chess.pgn.read_game(games)
        assert game and not game.errors
        assert [move.uci() for move in game.mainline_moves()] == model['mainline_uci']
        assert game.headers['Result'] == model['result']
    assert chess.pgn.read_game(games) is None
    bad = copy.deepcopy(raw)
    bad['strategy']['references'][0]['history_uci'][-1] = 'a1a8'
    with pytest.raises(KnowledgeError):
        compile_package(DraftPackage.model_validate(bad))


def test_exact_error_rules_and_structures_are_scoped_to_italian(italian):
    raw, compiled = italian
    version = SimpleNamespace(module_id=raw['module']['id'], payload=raw, compiled=compiled)
    rules, digest = personal_strategy.version_decision_rules(version)
    assert {rule.reference_id for rule in rules} == {'R-E01', 'R-E02'}
    assert {tuple(rule.error_moves) for rule in rules} == {('h5d1',), ('d8h4',)}
    assert len(digest) == 64
    assert digest != personal_strategy.decision_rules()[1]
    _, _, decisions, structures, actual_hash = personal_strategy.course_index(version)
    assert actual_hash == digest and len(decisions) == 2
    assert structures
    # A mere structure match stays a thematic association, never a diagnosis.
    assert all(row['dimension'] == 'pawn_structures' for rows in structures.values() for row in rows)


def test_draft_preview_answers_personal_focus_and_editorial_access(client, db, italian):
    raw, _ = italian
    grant(client, db)
    imported = client.post('/v1/admin/opening-module-imports', json=raw)
    assert imported.status_code == 200, imported.text
    version = imported.json()['id']
    assert imported.json()['status'] == 'draft'
    assert client.get('/v1/opening-modules').json()['items'] == []
    assert client.get(f'/v1/opening-modules/{version}/chapters').status_code == 404
    base = f'/v1/admin/opening-module-imports/{version}'
    preview = client.get(base + '/lesson-preview')
    assert preview.status_code == 200, preview.text
    assert len(preview.json()['chapters']) == 9
    assert all(path['role'] != 'exercise' for path in preview.json()['paths'])
    bank = client.get(base + '/strategy-practice').json()['items']
    assert len(bank) == 15
    assert all({'answer', 'sources', 'hint', 'explanation', 'context'}.isdisjoint(task) for task in bank)
    wrong = client.post(base + '/strategy-practice/IT-SE01/answer', json={'selection': 'B'})
    assert wrong.status_code == 200 and wrong.json()['outcome'] == 'rejected'
    right = client.post(base + '/strategy-practice/IT-SE01/answer', json={'selection': 'A'})
    assert right.status_code == 200 and right.json()['outcome'] == 'accepted'
    assert right.json()['assessment']['prior_exposure']
    plan = client.post('/v1/personal-strategy-plans', json={'version_id': version, 'preview': True})
    assert plan.status_code == 200, plan.text
    detail = client.get('/v1/personal-lesson-plans/' + plan.json()['id'])
    assert detail.status_code == 200 and detail.json()['evidence']['coverage']['total_games'] == 0
    with db.transaction() as s:
        row = editorial_proposals.version(s, version)
        assert row.module_id == 'italian-opening-both'
        assert editorial_proposals.chapters(row)
        assert s.scalar(select(ModuleLearningProgress)) is None
        assert s.get(OpeningModuleVersion, version).status == 'draft'
    assert client.post('/v1/admin/opening-module-imports', json=raw).json()['id'] == version
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json={'username': 'italian_reader', 'password': 'ein-langes-testpasswort'})
    assert client.get(base + '/lesson-preview').status_code == 403
    assert client.post('/v1/personal-strategy-plans', json={'version_id': version, 'preview': True}).status_code == 403
