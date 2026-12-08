import chess
import pytest
from sqlalchemy import select

from app.db import ModuleLearningProgress, ModuleLearningSession
from app.knowledge import KnowledgeError, compile_package
from app.knowledge_model_games import compile_model_game_studies
from scripts.prepare_damengambit_ap07 import build_ap07_draft
from scripts.prepare_damengambit_ap08 import build_ap08_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_ap08_draft()


def test_model_games_keep_existing_theory_and_traceable_phases(draft):
    prior = compile_package(build_ap07_draft())
    course = compile_package(draft)
    assert all(course[key] == prior[key] for key in ('paths', 'exercises', 'chapter_guides', 'study_boards'))
    studies = course['model_game_studies']
    games = studies['games']
    assert len(games) == 6 and sum(game['complete'] for game in games.values()) == 4
    assert all(game['sources'] and len(game['stages']) == 7 for game in games.values())
    assert all(game['result'] == '*' for game in games.values() if not game['complete'])
    assert 'R014' in games['G02']['frames'][13]['reference_ids']
    assert 'R016' in games['G02']['frames'][24]['reference_ids']
    assert games['G02']['frames'][24]['notation'] == '12... Qe7'
    assert games['G04']['frames'][-1]['notation'] == '31... Bf4#'
    assert chess.Board(games['G04']['frames'][-1]['fen']).is_checkmate()
    for model in draft.strategy.model_games:
        board = chess.Board(model.initial_fen)
        for uci, frame in zip(model.mainline_uci, games[model.id]['frames'][1:], strict=True):
            board.push_uci(uci)
            assert board.fen() == frame['fen']
    assert all('G01' in {row['id'] for row in course['chapter_guides'][chapter]['model_games']}
               for chapter in ('CH03', 'CH05'))


def test_model_game_coverage_preserves_gaps_and_excerpts(draft):
    coverage = compile_package(draft)['model_game_studies']['coverage']
    assert sum(bool(row['full_games']) for row in coverage.values()) == 14
    assert {key for key, row in coverage.items() if not row['full_games'] and not row['excerpts']} == {'M01', 'M07'}
    assert coverage['M05'] == {'full_games': [], 'excerpts': ['G05']}
    assert coverage['M03'] == {'full_games': [], 'excerpts': ['G05']}
    assert coverage['M13']['full_games'] == ['G04']


def test_invalid_model_game_study_is_rejected(draft):
    altered = draft.model_copy(deep=True)
    altered.strategy.model_game_studies[0].stages[-1].ply = 100
    with pytest.raises(KnowledgeError, match='Lernphasen'):
        compile_package(altered)

    compiled = compile_package(draft)
    model = compiled['model_game_studies']['games']['G04']
    compiled['paths']['reserved'] = dict(role='exercise', contexts=[{'fen': model['frames'][-1]['fen']}])
    with pytest.raises(ValueError, match='reservierte Teststellung'):
        compile_model_game_studies(draft.strategy, compiled)


def test_model_game_preview_is_read_only_and_editor_only(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    result = client.post(imports, json=draft.model_dump(mode='json'))
    assert result.status_code == 200, result.text
    version = result.json()['id']
    path = f'{imports}/{version}/lesson-preview'
    preview = client.get(path)
    assert preview.status_code == 200
    assert preview.json()['model_game_studies']['games']['G05']['complete'] is False
    assert 'correct_option_ids' not in preview.text
    with db.transaction() as s:
        for record in (ModuleLearningSession, ModuleLearningProgress):
            assert s.scalar(select(record)) is None
    assert client.get(f'/v1/opening-modules/{version}/chapters').status_code == 404
    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='model_game_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.get(path).status_code == 403
