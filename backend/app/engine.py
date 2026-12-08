"""Pinned UCI adapter. Scores and bounds are persisted from White's perspective."""
import asyncio
import hashlib
import json
import os
from pathlib import Path

import chess
import chess.engine

VERSION = "Stockfish 17.1"
SOURCE_COMMIT = "03e27488f3d21d8ff4dbf3065603afa21dbd0ef3"
NETWORKS = ("nn-1c0000000000.nnue", "nn-37f18f62d772.nnue")
OPTIONS = {"Threads": 1, "Hash": 64, "UCI_LimitStrength": False, "Skill Level": 20, "UCI_ShowWDL": True}


class EngineError(Exception):
    def __init__(self, code, message, retryable=False):
        self.code, self.message, self.retryable = code, message, retryable
        super().__init__(message)


def digest_file(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def normalize_score(score):
    white = score.white()
    if white.is_mate():
        return dict(type="mate", value=white.mate(), winner="white" if white > chess.engine.Cp(0) else "black")
    return dict(type="cp", value=white.score())


def legal_pv(board, pv):
    branch, result = board.copy(stack=True), []
    for move in pv[:16]:
        if move not in branch.legal_moves:
            raise EngineError("invalid_pv", "Die Engine lieferte eine ungültige Variante.", True)
        san = branch.san(move)
        branch.push(move)
        result.append(dict(uci=move.uci(), san=san, fen_after=branch.fen()))
    return result


class Stockfish:
    def __init__(self):
        default = Path(__file__).resolve().parents[2] / ".engine/stockfish-17.1"
        root = Path(os.getenv("STOCKFISH_HOME", str(default))).resolve()
        self.engine = None
        try:
            manifest = json.loads((root / "manifest.json").read_text())
            if manifest["version"] != VERSION or manifest["source_commit"] != SOURCE_COMMIT:
                raise ValueError("Unpinned build")
            binary = root / "stockfish"
            if digest_file(binary) != manifest["binary_sha256"]:
                raise ValueError("Changed binary")
            for name in NETWORKS:
                if digest_file(root / name) != manifest["networks"][name] or not manifest["networks"][name].startswith(name[3:15]):
                    raise ValueError("Changed network")
        except (OSError, ValueError, KeyError):
            raise EngineError("engine_unavailable", "Die geprüfte Stockfish-17.1-Installation fehlt oder ist unvollständig.") from None
        try:
            self.engine = chess.engine.SimpleEngine.popen_uci(str(binary), timeout=3)
            if self.engine.id.get("name") != VERSION:
                raise EngineError("engine_version_mismatch", "Die Engine stimmt nicht mit der freigegebenen Version überein.")
            configured = dict(OPTIONS, EvalFile=str(root / NETWORKS[0]), EvalFileSmall=str(root / NETWORKS[1]))
            self.engine.configure(configured)
            self.identity = dict(name=VERSION, source_commit=SOURCE_COMMIT, binary_sha256=manifest["binary_sha256"],
                                 networks=manifest["networks"], options=OPTIONS, architecture=manifest["machine"],
                                 python_chess=chess.__version__, license="GPL-3.0-or-later")
        except Exception as error:
            self.close()
            if isinstance(error, EngineError):
                raise
            raise EngineError("engine_start_failed", "Stockfish konnte nicht gestartet werden.", True) from None

    def evaluate(self, board, nodes, seconds, root_move=None, *, root_moves=None):
        if not board.is_valid() or board.chess960:
            raise EngineError("invalid_position", "Die Quellstellung ist ungültig.")
        if root_move is not None and root_move not in board.legal_moves:
            raise EngineError("invalid_move", "Der zu prüfende Zug ist nicht legal.")
        if root_moves is not None and (root_move is not None or not root_moves or any(move not in board.legal_moves for move in root_moves)):
            raise EngineError("invalid_moves", "Die erlaubten Wurzelzüge sind ungültig.")
        outcome = board.outcome(claim_draw=False)
        if outcome is not None:
            score = dict(type="cp", value=0) if outcome.winner is None else dict(type="mate", value=0, winner="white" if outcome.winner else "black")
            wdl = [0, 1000, 0] if outcome.winner is None else [1000, 0, 0] if outcome.winner else [0, 0, 1000]
            return dict(score_white=score, bound="exact", depth=0, nodes=0, budget=nodes, pv=[], wdl_white=wdl, complete=True)
        try:
            # A fresh game token clears transposition state between comparable searches.
            # Do not cancel python-chess's internal result future on timeout:
            # its termination callback must still be able to resolve that future.
            # A caller-side deadline followed by transport closure kills a stuck
            # subprocess without leaving the protocol's event-loop thread alive.
            future = asyncio.run_coroutine_threadsafe(
                self.engine.protocol.analyse(board, chess.engine.Limit(nodes=nodes, time=seconds), game=object(),
                                             root_moves=root_moves if root_moves is not None else [root_move] if root_move else None), self.engine.protocol.loop)
            info = future.result(timeout=seconds + (self.engine.timeout or 3))
        except (TimeoutError, chess.engine.EngineError, OSError):
            self.close()
            raise EngineError("engine_timeout", "Die Engine wurde unterbrochen oder hat ihr Zeitlimit überschritten.", True) from None
        pv = legal_pv(board, info.get("pv", []))
        if root_move is not None and (not pv or pv[0]["uci"] != root_move.uci()):
            raise EngineError("invalid_pv", "Die Engine hat den vorgegebenen Zug nicht geprüft.", True)
        if root_moves is not None and (not pv or pv[0]["uci"] not in {move.uci() for move in root_moves}):
            raise EngineError("invalid_pv", "Die Engine hat keinen erlaubten Wurzelzug geprüft.", True)
        bound = "lower" if info.get("lowerbound") else "upper" if info.get("upperbound") else "exact"
        if board.turn == chess.BLACK and bound != "exact":
            bound = "upper" if bound == "lower" else "lower"
        score = normalize_score(info["score"]) if "score" in info else None
        wdl = info.get("wdl")
        complete = score is not None and bool(pv) and (info.get("nodes", 0) >= nodes or score["type"] == "mate")
        return dict(score_white=score, bound=bound, depth=info.get("depth", 0), nodes=info.get("nodes", 0),
                    budget=nodes, pv=pv, wdl_white=list(wdl.white()) if wdl is not None else None, complete=complete)

    def close(self):
        if self.engine is not None:
            self.engine.close()
            try:
                self.engine.returncode.result(timeout=5)
            except (TimeoutError, chess.engine.EngineError):
                pass
            self.engine = None
