"""Interactive on-demand analysis retaining the original game history."""
import chess
from sqlalchemy import select
from .db import Move
from .engine import Stockfish


def analyze(s, game, ply, moves, factory=Stockfish):
    board = chess.Board(game.initial_fen)
    source = list(s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply)))
    if ply > len(source):
        raise ValueError('Halbzug außerhalb der Partie.')
    for row in source[:ply]:
        board.push_uci(row.uci)
    for uci in moves:
        if board.is_game_over(claim_draw=False):
            raise ValueError('Die Stellung ist bereits beendet.')
        board.push_uci(uci)
    return dict(evaluate_position(board, factory), ply=ply, moves=moves, white=game.white, black=game.black, game_id=game.id)


def evaluate_position(board, factory=Stockfish):
    result = dict(fen=board.fen(), legal_moves=[] if board.is_game_over(claim_draw=False) else [move.uci() for move in board.legal_moves], lines=[])
    engine = factory()
    try:
        result['engine'] = engine.identity
        remaining = list(board.legal_moves)
        if board.is_game_over(claim_draw=False):
            result['lines'] = [engine.evaluate(board, 100000, 5)]
        else:
            for _ in range(min(3, len(remaining))):
                value = engine.evaluate(board, 100000, 5, root_moves=remaining)
                result['lines'].append(value)
                if not value['pv']:
                    break
                root = chess.Move.from_uci(value['pv'][0]['uci'])
                if root in remaining:
                    remaining.remove(root)
    finally:
        engine.close()
    return result
