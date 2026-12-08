import chess
from app import training
from tests.test_training import ready, LessonEngine
from app.db import TrainingTask


def test_threats_are_legal_help_not_solution_leak(client, db):
    task = ready(client, db)[0]
    path = '/v1/training/tasks/' + task['id'] + '/threats'
    data = client.post(path).json()
    assert set(data) == {'arrows', 'hint_level', 'scope'}
    assert data['hint_level'] == 1
    assert client.post(path).json() == data
    with db.transaction() as s:
        assert s.get(TrainingTask, task['id']).hint_level == 1


def test_real_capture_arrows_include_checks_and_exclude_pinned_captures():
    task = type('Task', (), {})()
    task.hint_level = 0
    # Black bishop b4 checks white king e1; rook h8 can capture h2.
    task.fen = '4k2r/8/8/8/1b6/8/7P/4K3 w - - 0 1'
    board = chess.Board(task.fen)
    assert board.is_valid()
    result = training.threats(task)
    assert dict(from_square='b4', to_square='e1', kind='threat') in result['arrows']
    assert dict(from_square='h8', to_square='h2', kind='threat') in result['arrows']
    task.fen = '4k3/4n3/8/3Q4/8/8/8/4R1K1 w - - 0 1'
    result = training.threats(task)
    assert not any(arrow['from_square'] == 'e7' and arrow['to_square'] == 'd5' for arrow in result['arrows'])


def test_position_endpoint_preserves_source_history_and_checks_variations(client, db):
    task = ready(client, db)[0]
    calls = []
    class Engine(LessonEngine):
        def evaluate(self, board, *args, **kwargs):
            calls.append([move.uci() for move in board.move_stack])
            return super().evaluate(board, *args, **kwargs)
    client.app.state.training_engine_factory = lambda: Engine(['e2e4', 'e7e6', 'd2d4', 'd7d5', 'e4e5'])
    path = '/v1/games/' + task['game_id'] + '/position-analysis'
    result = client.post(path, json=dict(ply=2, moves=['d2d4']))
    assert result.status_code == 200, result.text
    result = result.json()
    assert all(history == ['e2e4', 'e7e6', 'd2d4'] for history in calls)
    assert len(result['lines']) == 3
    assert result['fen'].split()[1] == 'b'
    assert len({line['pv'][0]['uci'] for line in result['lines']}) == 3
    board = chess.Board(result['fen'])
    for line in result['lines']:
        branch = board.copy()
        for step in line['pv']:
            move = chess.Move.from_uci(step['uci'])
            assert move in branch.legal_moves
            branch.push(move)
    assert client.post(path, json=dict(ply=1000)).status_code == 422
    assert client.post(path, json=dict(ply=2, moves=['d2d7'])).status_code == 422
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='privat', password='ein-langes-passwort'))
    assert client.post(path, json=dict(ply=0)).status_code == 404


def test_real_stockfish_on_demand_position(client, db):
    import pytest
    from app.engine import Stockfish, EngineError
    try:
        engine = Stockfish()
    except EngineError:
        pytest.skip('Pinned Stockfish not installed')
    engine.close()
    task = ready(client, db)[0]
    result = client.post('/v1/games/' + task['game_id'] + '/position-analysis', json=dict(ply=2, moves=[]))
    assert result.status_code == 200, result.text
    data = result.json()
    assert data['engine']['name'] == 'Stockfish 17.1'
    assert data['lines'] and all(row['pv'] for row in data['lines'])
