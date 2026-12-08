"""Mechanism evidence from current private games and AP09 outcomes."""
from datetime import datetime
from types import SimpleNamespace
from uuid import uuid4

import chess
import pytest
from sqlalchemy import select

from app import personal_lessons
from app.analysis import review_policy, source_hash
from app.classification import classify_pair, save_classification
from app.db import AnalysisRun, Game, KnowledgeEditor, Move, OpeningModuleVersion, PositionEvaluation
from app.personal_strategy import course_index, decision_rules
from scripts.prepare_damengambit_ap09 import build_ap09_draft
from tests.test_knowledge import grant
from tests.test_slice2 import seed_game

NOW = datetime.fromisoformat('2026-12-08T12:00:00+00:00').timestamp()


@pytest.fixture(scope='module')
def draft():
    return build_ap09_draft()


@pytest.fixture
def version(client, db, draft, monkeypatch):
    monkeypatch.setattr(personal_lessons, 'time', SimpleNamespace(time=lambda: NOW))
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=draft.model_dump(mode='json'))
    assert response.status_code == 200
    return response.json()['id']


def own_game(client, db, draft, reference, continuation, **filters):
    ref = next(row for row in draft.strategy.references if row.id == reference)
    line = chess.Board(ref.initial_fen).variation_san(
        [chess.Move.from_uci(uci) for uci in ref.history_uci + continuation])
    return seed_game(client, db, line=line, **filters)


def confirm_choice(db, game_id, played, candidate, *, approved_alternative=False, complete=True, wrong_source=False):
    """Persist the same checked roots and phase IDs the analysis worker saves."""
    from app.engine import legal_pv
    with db.transaction() as s:
        game = s.get(Game, game_id)
        move = s.scalar(select(Move).where(Move.game_id == game.id, Move.uci == played).order_by(Move.ply.desc()).limit(1))
        board = chess.Board(move.fen_before)
        policy = review_policy()
        run = AnalysisRun(game_id=game.id, user_id=game.user_id, source_hash='old' if wrong_source else source_hash(game),
                          configuration_key=policy.configuration_key(), policy_version=policy.version,
                          policy={'classify_moves': True}, status='succeeded', total_positions=move.ply)
        s.add(run)
        s.flush()
        saved_ids = []
        for phase in ('scan', 'confirm'):
            result = []
            for side, uci, cp, wdl in (
                ('best', candidate, 40, [180, 810, 10]),
                ('played', played, 20 if approved_alternative else -125, [165, 820, 15] if approved_alternative else [5, 385, 610]),
            ):
                if board.turn == chess.BLACK:
                    cp, wdl = -cp, wdl[::-1]
                values = dict(score_white={'type': 'cp', 'value': cp}, wdl_white=wdl,
                              complete=complete, bound='exact', pv=legal_pv(board, [chess.Move.from_uci(uci)]))
                evaluation = PositionEvaluation(run_id=run.id, ply=move.ply, phase=phase + '_' + side,
                    context_key='fixture', depth=18, nodes=100_000, budget=100_000, **values)
                s.add(evaluation)
                s.flush()
                saved_ids.append(evaluation.id)
                result.append(values)
        grade = classify_pair(*result, board.turn, played)
        if complete:
            grade['status'] = 'confirmed'
        save_classification(s, run.id, move.ply, grade, saved_ids,
                            {'best_phase': 'confirm_best', 'played_phase': 'confirm_played', 'refined': False})
        return run.id


def focus(client, version, **filters):
    data = client.post('/v1/personal-strategy-plans', json={'version_id': version, 'preview': True, **filters})
    assert data.status_code == 200, data.text
    result = client.get('/v1/personal-lesson-plans/' + data.json()['id'])
    assert result.status_code == 200, result.text
    return result.json()


def test_course_anchors_cover_every_editorial_rule(db, version):
    with db.transaction() as s:
        _, _, index, structures, _ = course_index(s.get(OpeningModuleVersion, version))
    rules, _ = decision_rules()
    assert sum(map(len, index.values())) == len(rules)
    assert any(row['mechanism_id'] == 'M01' for entries in structures.values() for row in entries)


def test_repeated_albin_error_opens_targeted_lesson_and_updates_with_ap09(client, db, draft, version):
    for _ in range(2):
        game_id, _ = own_game(client, db, draft, 'R021', ['d2b4', 'e3f2'])
        confirm_choice(db, game_id, 'd2b4', 'f2e3')
    plan = focus(client, version)
    lesson = plan['strategy_items'][0]
    assert lesson['mechanism_id'] == 'M16'
    assert lesson['gap_games'] == lesson['games'] == 2
    assert lesson['dimension'] == {'id': 'threat_recognition', 'label': 'Bedrohungserkennung', 'level': 0}
    assert lesson['chapter']['path_id'] == 'P06' and lesson['chapter']['ply'] == 10
    assert all(row['status'] == 'confirmed_gap' and row['kind'] == 'threat' and row['ply'] == 11 for row in lesson['examples'])
    assert all(row['comparisons'][1]['san'] == 'fxe3' for row in lesson['examples'])
    assert 'SE21' in {task['id'] for task in lesson['exercises']}
    assert lesson['sources']
    assert focus(client, version)['id'] == plan['id']

    path = f'/v1/admin/opening-module-imports/{version}/strategy-practice/SE21/answer'
    response = client.post(path, json=dict(attempt_id=str(uuid4()), selection='f2e3'))
    assert response.status_code == 200 and response.json()['assessment']['level'] == 3
    measured = client.get('/v1/personal-lesson-plans/' + plan['id']).json()
    assert measured['content_hash'] == plan['content_hash']
    assert measured['strategy_items'][0]['remeasurement'] == {
        'previous_level': 0, 'current_level': 3, 'completed': 1, 'independent': 1}
    assert client.get('/v1/learning-progress').json()['items'] == []


def test_a_sound_alternative_and_similar_pawns_do_not_count_as_missed_moves(client, db, draft, version):
    game, _ = own_game(client, db, draft, 'R041', ['a7a6', 'e1g1'], color='black')
    confirm_choice(db, game, 'a7a6', 'c7c5', approved_alternative=True)
    own_game(client, db, draft, 'R002', ['d7f8', 'b2b4'])
    plan = focus(client, version)
    lessons = {row['mechanism_id']: row for row in plan['strategy_items']}
    assert lessons['M03']['gap_games'] == 0
    assert lessons['M03']['examples'][0]['status'] == 'alternative'
    assert lessons['M01']['gap_games'] == 0
    own, = lessons['M01']['examples']
    assert own['status'] == 'structure' and own['structure'] == 'Karlsbader Struktur'
    assert own['reference']['fen'].split()[0] != own['fen'].split()[0]


@pytest.mark.parametrize('case', ['unconfirmed', 'stale', 'different_best', 'opponent'])
def test_only_current_verified_own_decisions_support_a_gap(client, db, draft, version, case):
    game, _ = own_game(client, db, draft, 'R023', ['g1f3', 'c8g4'],
                       color='black' if case == 'opponent' else 'white')
    confirm_choice(db, game, 'g1f3', 'f1e2' if case == 'different_best' else 'd1f3',
                   complete=case != 'unconfirmed', wrong_source=case == 'stale')
    result = focus(client, version)
    assert all(item['gap_games'] == 0 for item in result['strategy_items'])
    if case == 'stale':
        assert result['evidence']['coverage']['opening_analyzed_games'] == 0


def test_preview_is_isolated_and_source_deletion_redacts_own_boards(client, db, draft, version):
    game_id, _ = own_game(client, db, draft, 'R021', ['d2b4', 'e3f2'])
    confirm_choice(db, game_id, 'd2b4', 'f2e3')
    preview = focus(client, version)
    assert client.get('/v1/personal-strategy-plans', params={'version_id': version}).status_code == 404
    assert client.get('/v1/personal-lesson-plans', params={'version_id': version}).json()['items'] == []
    with db.transaction() as s:
        s.get(OpeningModuleVersion, version).status = 'published'
    assert client.get('/v1/personal-strategy-plans', params={'version_id': version}).json()['items'] == []
    assert client.get('/v1/personal-strategy-plans', params={'version_id': version, 'preview': True}).json()['items'][0]['id'] == preview['id']

    with db.transaction() as s:
        s.delete(s.get(Game, game_id))
    detail = '/v1/personal-lesson-plans/' + preview['id']
    invalid = client.get(detail).json()
    assert invalid['evidence_status'] == 'invalidated' and 'strategy_items' not in invalid
    with db.transaction() as s:
        s.delete(s.get(KnowledgeEditor, client.get('/v1/auth/session').json()['id']))
    assert client.get(detail).status_code == 403
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='andre_ap11', password='ein-langes-testpasswort'))
    assert client.get(detail).status_code == 404
    assert client.post('/v1/personal-strategy-plans', json=dict(version_id=version, preview=True)).status_code == 403


def test_existing_game_position_makes_transfer_familiar(client, db, draft, version):
    task = next(row for row in draft.strategy.practice_exercises if row.id == 'SE10')
    own_game(client, db, draft, task.reference_id, task.continuation_uci)
    path = f'/v1/admin/opening-module-imports/{version}/strategy-practice/SE10/answer'
    response = client.post(path, json=dict(attempt_id=str(uuid4()), selection='A'))
    assert response.status_code == 200
    assert response.json()['assessment']['prior_exposure']
    assert response.json()['assessment']['level'] == 1
