import chess
import pytest

from app.knowledge import compile_package
from app.knowledge_study_boards import compile_study_boards
from scripts.prepare_damengambit_ap06 import build_ap06_draft
from scripts.prepare_damengambit_ap07 import build_ap07_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_ap07_draft()


def test_annotations_cover_guide_and_comparison_references(draft):
    compiled = compile_package(draft)
    boards = compiled['study_boards']
    guide_ids = {key for guide in compiled['chapter_guides'].values() for key in guide['references']}
    comparison_ids = {position['id'] for cases in compiled['variant_study']['chapters'].values()
                      for case in cases for position in case['positions']}
    assert set(boards['references']) == guide_ids | comparison_ids
    assert len(boards['references']) == 45
    assert sum(map(len, boards['references'].values())) == 54
    assert 'R035' not in boards['references']
    assert 'P09' not in boards['paths']


def test_same_position_does_not_override_distinct_histories(draft):
    compiled = compile_package(draft)
    preceding = compile_package(build_ap06_draft())
    assert compiled['paths'] == preceding['paths']
    assert compiled['exercises'] == preceding['exercises']
    lookup = compiled['study_boards']['paths']
    p01 = compiled['paths']['P01']['contexts'][-1]
    p11 = compiled['paths']['P11']['contexts'][-1]
    assert p01['fen'].split()[:4] == p11['fen'].split()[:4]
    assert p01['history'] != p11['history']
    assert lookup['P01']['19'] == ['R002']
    assert lookup['P11']['19'] == ['R003']
    # A different history with the same FEN has no automatic visual match.
    compiled['paths']['other'] = dict(role='branch', contexts=[dict(p01, history=[])])
    assert 'other' not in compile_study_boards(draft.strategy, compiled)['paths']


def test_annotation_semantics_and_sequence_snapshots(draft):
    references = compile_package(draft)['study_boards']['references']
    assert references['R016'][0]['kind'] == 'potential_threat'
    assert references['R048'][0]['kind'] == 'concrete_attack'
    assert references['R023'][0]['kind'] == 'move_candidate'
    assert references['R024'][0]['kind'] == 'blocker'
    seq = next(mark for mark in references['R045'] if mark['kind'] == 'numbered_sequence')
    steps = seq['steps']
    assert [step['uci'] for step in steps] == ['a1a3', 'c8b7', 'a3h3', 'd5f6']
    for step in steps:
        board = chess.Board(step['fen_before'])
        board.push_uci(step['uci'])
        assert board.fen() == step['fen_after']
    assert all(current['fen_after'] == next_step['fen_before'] for current, next_step in zip(steps, steps[1:]))
    final = chess.Board(steps[-1]['fen_after'])
    assert final.piece_at(chess.H3) == chess.Piece(chess.ROOK, chess.WHITE)
    assert final.piece_at(chess.F6) == chess.Piece(chess.KNIGHT, chess.BLACK)


def test_preview_includes_annotations_without_opening_draft_to_learners(client, db, draft):
    grant(client, db)
    imports = '/v1/admin/opening-module-imports'
    response = client.post(imports, json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    version = response.json()['id']
    preview = client.get(f'{imports}/{version}/lesson-preview')
    assert preview.status_code == 200
    marks = preview.json()['study_boards']
    assert marks['paths']['P10']['10'] == ['R024']
    assert not any(mark['id'] == 'A025' for marks in marks['references'].values() for mark in marks)
    assert client.get(f'/v1/opening-modules/{version}/chapters').status_code == 404
