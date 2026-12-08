import chess
import pytest
from sqlalchemy import select, func
from app import motifs
from app.db import MotifOpportunity, Game, AnalysisRun, MotifScan
from tests.test_training import ready

CASES = {
    'fork': ('1q6/4kppp/8/4N3/8/8/5PPP/6K1 w - - 0 1', ['e5c6', 'e7f6', 'c6b8']),
    'pin': ('4k3/8/2n5/1B1P4/8/8/8/6K1 w - - 0 1', ['b5c6', 'e8d8']),
    'loose_piece': ('4k3/q7/8/8/8/8/8/R5K1 w - - 0 1', ['a1a7', 'e8d8']),
}


def evaluation(fen, moves, nodes=100000):
    board = chess.Board(fen)
    assert board.is_valid()
    line = []
    for uci in moves:
        move = chess.Move.from_uci(uci)
        assert move in board.legal_moves, (fen, uci)
        san = board.san(move)
        board.push(move)
        line.append(dict(uci=uci, san=san, fen_after=board.fen()))
    return dict(pv=line, complete=True, bound='exact', score_white=dict(type='cp', value=300), budget=nodes)


@pytest.mark.parametrize('motif', CASES)
def test_positive_and_color_mirror(motif):
    fen, moves = CASES[motif]
    value = evaluation(fen, moves)
    assert motif in motifs.detect(chess.Board(fen), value['pv'])
    mirror = chess.Board(fen).mirror()
    flipped = [chess.Move(chess.square_mirror(chess.Move.from_uci(move).from_square), chess.square_mirror(chess.Move.from_uci(move).to_square)).uci() for move in moves]
    assert motif in motifs.detect(mirror, evaluation(mirror.fen(), flipped)['pv'])


def test_fork_geometry_without_retained_gain_is_not_opportunity():
    fen, moves = CASES['fork']
    assert not motifs.detect(chess.Board(fen), evaluation(fen, moves[:2])['pv'])


def test_relative_alignment_without_absolute_pin_is_negative():
    fen = '6k1/8/2n5/1B1P4/8/8/8/6K1 w - - 0 1'
    assert 'pin' not in motifs.detect(chess.Board(fen), evaluation(fen, ['b5c6', 'g8f8'])['pv'])


def test_legally_defended_capture_is_not_loose_piece():
    fen = '1k6/q7/8/8/8/8/8/R5K1 w - - 0 1'
    assert 'loose_piece' not in motifs.detect(chess.Board(fen), evaluation(fen, ['a1a7', 'b8a7'])['pv'])


@pytest.mark.parametrize('motif', CASES)
def test_unstable_bound_or_illegal_evidence_is_rejected(motif):
    fen, moves = CASES[motif]
    value = evaluation(fen, moves)
    assert motif in motifs.stable(chess.Board(fen), [value, dict(value, budget=1000000)])
    assert motifs.stable(chess.Board(fen), [value, dict(value, bound='lower', budget=1000000)]) == {}
    assert motifs.detect(chess.Board(fen), [dict(uci='a8a1')]) == {}


def test_gate_is_closed_without_curated_holdout(tmp_path, monkeypatch):
    monkeypatch.setattr(motifs, 'DATA', tmp_path)
    assert all(not release['enabled'] for release in motifs.qualification().values())
    (tmp_path / 'heldout.json').write_text('{}')
    assert all(not release['enabled'] for release in motifs.qualification().values())


def test_validation_reports_recall_uncertainty_and_rejects_small_sample():
    cases = []
    for motif, (fen, moves) in CASES.items():
        value = evaluation(fen, moves)
        cases.append(dict(id=motif, family=motif, motif=motif, positive=True, fen=fen, evaluations=[value, dict(value, budget=1000000)]))
    report = motifs.validate(dict(detector_version=motifs.VERSION, split='heldout', reviewed_by='fixture only', cases=cases))
    for row in report.values():
        assert row['precision'] == row['recall'] == 1
        assert row['precision_interval'][0] < 1
        assert not row['enabled']
    with pytest.raises(ValueError):
        motifs.validate(dict(detector_version=motifs.VERSION, split='development', cases=cases))


def test_duplicate_family_cannot_unlock_gate():
    fen, moves = CASES['fork']
    value = evaluation(fen, moves)
    cases = [dict(id=str(i), family='same-family', motif='fork', positive=i < 30, fen=fen, evaluations=[value, dict(value, budget=1000000)] if i < 30 else [dict(value, complete=False)] * 2) for i in range(60)]
    report = motifs.validate(dict(detector_version=motifs.VERSION, split='heldout', reviewed_by='test', cases=cases))
    assert report['fork']['positive'] == report['fork']['negative'] == 30
    assert report['fork']['precision'] == 1 and not report['fork']['enabled']


def test_api_idempotent_private_and_source_scoped(client, db):
    tasks = ready(client, db)
    response = client.post('/v1/patterns/refresh')
    assert response.status_code == 200, response.text
    result = response.json()
    assert result['games'] == 1 and result['inspected'] == 3 and result['covered'] == 3
    assert all(not row['release']['enabled'] and row['rate'] is None for row in result['motifs'])
    client.post('/v1/patterns/refresh')
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(MotifScan)) == 1
        run = s.scalar(select(AnalysisRun))
        fen, moves = CASES['fork']
        s.add(MotifOpportunity(run_id=run.id, ply=1, motif='fork', direction='chance', detector_version=motifs.VERSION,
            missed=True, evidence=dict(facts=dict(confidence='stable_evidence', probability=None), evaluation_ids=[], lines=[])))
    result = client.get('/v1/patterns').json()
    fork = result['motifs'][0]
    assert fork['chances'] == fork['missed'] == 1 and fork['rate'] is None
    assert fork['examples'][0]['task_id'] in {task['id'] for task in tasks}
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='fremd', password='ein-langes-passwort'))
    assert client.get('/v1/patterns').json()['games'] == 0


def test_source_correction_excludes_old_evidence(client, db):
    task = ready(client, db)[0]
    client.post('/v1/patterns/refresh')
    with db.transaction() as s:
        s.get(Game, task['game_id']).pgn += '\n{corrected}'
    assert client.get('/v1/patterns').json()['games'] == 0


def test_real_engine_validates_fork_line_at_two_budgets():
    from app.engine import Stockfish, EngineError
    try:
        engine = Stockfish()
    except EngineError:
        pytest.skip('Pinned Stockfish not installed')
    try:
        fen, moves = CASES['fork']
        board = chess.Board(fen)
        pair = [engine.evaluate(board, nodes, 10, chess.Move.from_uci(moves[0])) for nodes in (100000, 300000)]
        assert 'fork' in motifs.stable(board, pair)
    finally:
        engine.close()


def test_training_after_solution_preview_is_assisted(client, db):
    from app.db import TrainingTask
    from tests.test_training import send
    task = ready(client, db)[0]
    path = '/v1/training/tasks/' + task['id'] + '/exposure'
    assert client.post(path).status_code == 200
    assert client.post(path).status_code == 200
    with db.transaction() as s:
        solution = s.get(TrainingTask, task['id']).evidence['solution']
    result = send(client, task, solution).json()
    assert result['outcome'] == 'accepted' and result['hint_level'] == 3 and not result['independent']
