"""Synthetic UCI transport fixture. It is not a chess evaluation engine."""
import sys
import chess

board = chess.Board()
for raw in sys.stdin:
    line = raw.strip()
    if line == "uci":
        print("id name Fixture UCI (not Stockfish)", flush=True)
        print("uciok", flush=True)
    elif line == "isready":
        print("readyok", flush=True)
    elif line.startswith("position "):
        parts = line.split()
        board = chess.Board() if parts[1] == "startpos" else chess.Board(" ".join(parts[2:8]))
        if "moves" in parts:
            for uci in parts[parts.index("moves") + 1:]:
                board.push_uci(uci)
    elif line.startswith("go ") and "--hang" not in sys.argv:
        parts = line.split()
        move = parts[parts.index("searchmoves") + 1] if "searchmoves" in parts else next(iter(board.legal_moves)).uci()
        bound = " lowerbound" if "--lowerbound" in sys.argv else ""
        print(f"info depth 14 score cp 75{bound} nodes 100000 pv {move}", flush=True)
        print(f"bestmove {move}", flush=True)
    elif line == "quit":
        break
