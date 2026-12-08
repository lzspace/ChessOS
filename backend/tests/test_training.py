import uuid
import chess
import pytest
from sqlalchemy import select, func
from app.analysis import enqueue
from app.analysis_worker import work_once
from app.db import Game, TrainingTask, TrainingAttempt, MoveClassification, PositionEvaluation
from app.engine import legal_pv
from tests.test_slice2 import seed_game
from tests.test_slice3 import FixtureEngine


class LessonEngine(FixtureEngine):
    def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
        value = super().evaluate(board, nodes, seconds, root_move, **kwargs)
        first = chess.Move.from_uci(value['pv'][0]['uci'])
        branch = board.copy()
        branch.push(first)
        if not branch.is_game_over():
            value['pv'] = legal_pv(board, [first, next(iter(branch.legal_moves))])
        return value


def ready(client, db):
    game_id, _ = seed_game(client, db)
    with db.transaction() as s:
        enqueue(s, s.get(Game, game_id))
    work_once(db, lambda: LessonEngine(['e2e4', 'e7e6', 'd2d4', 'd7d5', 'e4e5']))
    response = client.post('/v1/training/tasks')
    assert response.status_code == 200, response.text
    tasks = response.json()['items']
    assert len(tasks) == 3
    return tasks


def send(client, task, move, key=None):
    return client.post('/v1/training/tasks/' + task['id'] + '/attempts', json=dict(move=move, request_id=key or uuid.uuid4().hex))


def test_source_exercise_no_solution_leak_and_idempotent_generation(client, db):
    tasks = ready(client, db)
    assert set(tasks[0]) == {'id', 'fen', 'color', 'ply', 'game_id', 'goal', 'prerequisites', 'transfer', 'hint_level', 'legal_moves'}
    assert len(client.post('/v1/training/tasks').json()['items']) == 3
    assert all(t['color'] == 'white' for t in tasks)
    with db.transaction() as s:
        for task in s.scalars(select(TrainingTask)):
            board = chess.Board(task.fen)
            for pair in task.evidence['pairs']:
                for ev in pair:
                    assert len(legal_pv(board, [chess.Move.from_uci(x['uci']) for x in ev['pv']])) >= 2


def test_attempt_saved_once_conflict_and_source_feedback(client, db):
    task = ready(client, db)[0]
    with db.transaction() as s:
        move = s.get(TrainingTask, task['id']).evidence['solution']
    result = send(client, task, move, 'same')
    assert result.status_code == 200, result.text
    data = result.json()
    assert data['outcome'] == 'accepted' and data['independent']
    assert data['source']['game_id'] == task['game_id']
    assert len(data['solution']) >= 2
    assert send(client, task, move, 'same').json() == data
    other = next(m for m in task['legal_moves'] if m != move)
    assert send(client, task, other, 'same').status_code == 409
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(TrainingAttempt)) == 1
    assert not send(client, task, move).json()['independent']  # seen solution


def test_hints_increasing_idempotent_and_assisted(client, db):
    task = ready(client, db)[0]
    path = '/v1/training/tasks/' + task['id'] + '/hint'
    first = client.post(path, headers={'Idempotency-Key': 'hint1'}).json()
    assert first['level'] == 1
    assert client.post(path, headers={'Idempotency-Key': 'hint1'}).json() == first
    assert client.post(path).json()['level'] == 2
    assert client.post(path).json()['level'] == 3
    with db.transaction() as s:
        move = s.get(TrainingTask, task['id']).evidence['solution']
    result = send(client, task, move).json()
    assert result['outcome'] == 'accepted' and not result['independent']
    assert result['hint_level'] == 3


def test_original_error_rejected_illegal_not_saved(client, db):
    task = ready(client, db)[0]
    assert send(client, task, 'e2e5').status_code == 422
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(TrainingAttempt)) == 0
        original = s.get(TrainingTask, task['id']).evidence['original']
    result = send(client, task, original).json()
    assert result['outcome'] == 'rejected' and result['attempted_line']


def test_source_correction_blocks_task(client, db):
    task = ready(client, db)[0]
    with db.transaction() as s:
        s.get(Game, task['game_id']).pgn += '\n{corrected}'
    assert send(client, task, task['legal_moves'][0]).status_code == 409
    assert client.post('/v1/training/tasks/' + task['id'] + '/hint').status_code == 409
    assert client.post('/v1/training/tasks').json()['items'] == []


@pytest.mark.parametrize('bad', ['uncertain', 'short_line', 'illegal_line'])
def test_quality_gate_excludes_unstable_or_unchecked_evidence(client, db, bad):
    tasks = ready(client, db)
    with db.transaction() as s:
        for row in s.scalars(select(TrainingTask)):
            s.delete(row)
        if bad == 'uncertain':
            for row in s.scalars(select(MoveClassification)):
                row.status = 'uncertain'
        else:
            for row in s.scalars(select(PositionEvaluation)):
                row.pv = row.pv[:1] if bad == 'short_line' else [dict(uci='a1a8'), dict(uci='a8a1')]
    assert tasks
    assert client.post('/v1/training/tasks').json()['items'] == []


def test_task_is_private(client, db):
    task = ready(client, db)[0]
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json={'username': 'anderer', 'password': 'ein-langes-passwort'})
    assert send(client, task, task['legal_moves'][0]).status_code == 404
    assert client.post('/v1/training/tasks/' + task['id'] + '/hint').status_code == 404
    assert client.post('/v1/training/tasks').json()['items'] == []


def test_unlisted_equivalent_move_is_checked_and_accepted(client, db):
    task = ready(client, db)[0]
    with db.transaction() as s:
        evidence = s.get(TrainingTask, task['id']).evidence
    move = next(m for m in task['legal_moves'] if m not in (evidence['solution'], evidence['original']))
    class EquivalentEngine(LessonEngine):
        identity = evidence['engine']
        def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
            value = super().evaluate(board, nodes, seconds, root_move, **kwargs)
            value['score_white'] = dict(type='cp', value=200)
            value['wdl_white'] = [700, 0, 300]
            return value
    client.app.state.training_engine_factory = lambda: EquivalentEngine(['e2e4'])
    result = send(client, task, move)
    assert result.status_code == 200, result.text
    assert result.json()['outcome'] == 'accepted'


def test_uncertain_alternative_is_not_marked_wrong_or_solved(client, db):
    task = ready(client, db)[0]
    with db.transaction() as s:
        evidence = s.get(TrainingTask, task['id']).evidence
    move = next(m for m in task['legal_moves'] if m not in (evidence['solution'], evidence['original']))
    class UncertainEngine(LessonEngine):
        identity = evidence['engine']
        def evaluate(self, *args, **kwargs):
            value = super().evaluate(*args, **kwargs)
            value['bound'] = 'lower'
            return value
    client.app.state.training_engine_factory = lambda: UncertainEngine(['e2e4'])
    result = send(client, task, move).json()
    assert result['outcome'] == 'uncertain'
    assert not result['independent']


def test_attempt_history_survives_reload(client, db):
    task = ready(client, db)[0]
    path = '/v1/training/tasks/' + task['id'] + '/attempts'
    assert client.get(path).json()['items'] == []
    with db.transaction() as s:
        original = s.get(TrainingTask, task['id']).evidence['original']
    attempt = send(client, task, original).json()
    saved = client.get(path).json()['items']
    assert len(saved) == 1 and saved[0]['result'] == attempt


def test_real_stockfish_training_defense_is_legal():
    from app.engine import Stockfish, EngineError
    from app.training import checked_line
    try:
        engine = Stockfish()
    except EngineError:
        pytest.skip('Pinned Stockfish not installed')
    try:
        board = chess.Board()
        value = engine.evaluate(board, 10000, 10)
        assert checked_line(board, value)
    finally:
        engine.close()
