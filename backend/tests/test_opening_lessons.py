import chess
from sqlalchemy import select
from app.analysis import enqueue, source_hash
from app.analysis_worker import work_once
from app.db import AnalysisRun, Game, Move, MoveClassification, MistakeEvent
from app.opening_lessons import group_key
from tests.test_slice2 import seed_game
from tests.test_training import LessonEngine


def analyzed(client, db, color='white', ended='2026-11-01T00:00:00+00:00'):
    game_id, profile_id = seed_game(client, db, color=color, ended=ended)
    with db.transaction() as s:
        run_id = enqueue(s, s.get(Game, game_id)).id
    work_once(db, lambda: LessonEngine(['e2e4', 'e7e6', 'd2d4', 'd7d5', 'e4e5']))
    return game_id, run_id, profile_id


def test_three_distinct_games_form_one_lesson_per_position_error(client, db):
    for _ in range(3):
        analyzed(client, db)
    result = client.post('/v1/opening-lessons')
    assert result.status_code == 200, result.text
    data = result.json()
    assert data['games'] == 3 and data['covered'] == data['confirmed_errors'] == 9
    assert len(data['items']) == 3
    for item in data['items']:
        assert item['games'] == 3 and item['recurring']
        assert item['occurrences'] == len(item['sources']) == len(item['task_ids']) == 3
        assert all(source['evaluation_ids'] for source in item['sources'])
    assert client.post('/v1/opening-lessons').json() == data


def test_single_error_remains_trainable_without_recurring_claim(client, db):
    analyzed(client, db)
    data = client.post('/v1/opening-lessons').json()
    assert all(not row['recurring'] and row['games'] == 1 and len(row['task_ids']) == 1 for row in data['items'])
    first = data['items'][0]
    tasks = client.post('/v1/training/tasks').json()['items']
    assert set(first['task_ids']) <= {task['id'] for task in tasks}
    assert 'solution' not in first


def test_position_key_ignores_counters_but_preserves_rights_and_move():
    first = chess.STARTING_FEN
    counters = first.rsplit(' ', 2)[0] + ' 8 9'
    assert group_key(first, 'e2e4') == group_key(counters, 'e2e4')
    assert group_key(first, 'e2e4') != group_key(first, 'd2d4')
    no_castling = first.replace('KQkq', '-')
    assert group_key(first, 'e2e4') != group_key(no_castling, 'e2e4')
    assert group_key(first, 'e2e4') != group_key(first.replace(' w ', ' b '), 'e2e4')


def test_book_departure_without_confirmed_disadvantage_is_not_error(client, db):
    _, run_id, _ = analyzed(client, db)
    with db.transaction() as s:
        for row in s.scalars(select(MoveClassification).where(MoveClassification.run_id == run_id)):
            row.expected_loss = 0
            row.base_class = 'best'
    data = client.get('/v1/opening-lessons').json()
    assert data['items'] == [] and data['covered'] == 3 and data['confirmed_errors'] == 0


def test_late_errors_are_excluded_from_opening_metric(client, db):
    game_id, run_id, _ = analyzed(client, db)
    with db.transaction() as s:
        game = s.get(Game, game_id)
        board = chess.Board(game.initial_fen)
        board.fullmove_number = 13
        game.initial_fen = board.fen()
        for row in s.scalars(select(Move).where(Move.game_id == game_id).order_by(Move.ply)):
            row.fen_before = board.fen()
            board.push_uci(row.uci)
            row.fen_after = board.fen()
        game.pgn = f'[SetUp "1"]\n[FEN "{game.initial_fen}"]\n\n13. e4 e6 14. d4 d5 15. e5 1-0'
        s.get(AnalysisRun, run_id).source_hash = source_hash(game)
    data = client.get('/v1/opening-lessons').json()
    assert data['inspected'] == data['covered'] == data['confirmed_errors'] == 0
    assert data['error_rate'] is None and data['items'] == []


def test_latest_run_only_and_source_correction(client, db):
    game_id, run_id, _ = analyzed(client, db)
    before = client.post('/v1/opening-lessons').json()
    assert before['games'] == 1
    with db.transaction() as s:
        s.get(Game, game_id).pgn += '\n{corrected}'
    after = client.get('/v1/opening-lessons').json()
    assert after['games'] == 0 and not after['items']


def test_filters_and_privacy_match_repertoire(client, db):
    analyzed(client, db, ended='2026-11-01T00:00:00+00:00')
    analyzed(client, db, color='black', ended='2026-11-03T00:00:00+00:00')
    assert client.get('/v1/opening-lessons?color=white').json()['covered'] == 3
    assert client.get('/v1/opening-lessons?color=black').json()['covered'] == 2
    assert client.get('/v1/opening-lessons?start_date=2026-11-02').json()['games'] == 1
    assert client.get('/v1/opening-lessons?time_class=blitz').json()['games'] == 0
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='andere', password='ein-langes-passwort'))
    assert client.get('/v1/opening-lessons').json()['games'] == 0
    assert client.post('/v1/opening-lessons').json()['items'] == []


def test_missing_or_unconfirmed_error_event_does_not_create_lesson(client, db):
    analyzed(client, db)
    with db.transaction() as s:
        for row in s.scalars(select(MistakeEvent)):
            s.delete(row)
    assert client.get('/v1/opening-lessons').json()['items'] == []


def test_transposed_prefixes_merge_same_position_and_decision(client, db):
    first, _, _ = analyzed(client, db)
    second, _ = seed_game(client, db, line='1. d4 e6 2. e4 d5 3. e5')
    with db.transaction() as s:
        enqueue(s, s.get(Game, second))
    work_once(db, lambda: LessonEngine(['d2d4', 'e7e6', 'e2e4', 'd7d5', 'e4e5']))
    data = client.post('/v1/opening-lessons').json()
    merged = [row for row in data['items'] if any(source['ply'] == 5 for source in row['sources'])]
    assert len(merged) == 1
    assert merged[0]['games'] == 2 and not merged[0]['recurring']
    assert {source['game_id'] for source in merged[0]['sources']} == {first, second}
    assert len({tuple(source['prefix']) for source in merged[0]['sources']}) == 2


def test_three_occurrences_in_one_game_are_not_recurring(client, db):
    game_id, _ = seed_game(client, db, line='1. Nf3 Nf6 2. Ng1 Ng8 3. Nf3 Nf6 4. Ng1 Ng8 5. Nf3')
    with db.transaction() as s:
        enqueue(s, s.get(Game, game_id))
    work_once(db, lambda: LessonEngine(['g1f3', 'g8f6', 'f3g1', 'f6g8', 'g1f3', 'g8f6', 'f3g1', 'f6g8', 'g1f3']))
    data = client.get('/v1/opening-lessons').json()
    group = next(row for row in data['items'] if row['occurrences'] == 3)
    assert group['games'] == 1 and not group['recurring']
