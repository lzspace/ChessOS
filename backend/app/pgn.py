"""Parse complete main lines atomically; retain raw PGN separately on failure."""
import io
import re

import chess
import chess.pgn


class QuietBuilder(chess.pgn.GameBuilder):
    def handle_error(self, error):
        self.game.errors.append(error)


def parse_pgn(raw, white, black, result):
    try:
        if not raw or len(raw) > 1_000_000:
            raise ValueError("PGN fehlt oder ist zu groß.")
        # python-chess intentionally tolerates unknown text. Reject unknown tokens
        # before parsing, otherwise e.g. 'Ke9' could silently disappear.
        text = re.sub(r'^\s*\[\w+\s+"(?:[^"\\]|\\.)*"\]\s*$', ' ', raw, flags=re.MULTILINE)
        text = re.sub(r'\{[^}]*\}|;[^\n]*', ' ', text)
        text = re.sub(r'\$\d+|\b\d+\.(?:\.\.)?|[()!?]', ' ', text)
        tokens = text.split()
        san_token = re.compile(r'(?:[KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=?[QRBN])?[+#]?|(?:O|0)-(?:O|0)(?:-(?:O|0))?[+#]?|1-0|0-1|1/2-1/2)')
        if not tokens or tokens[-1] != result or any(not san_token.fullmatch(token) for token in tokens):
            raise ValueError("PGN enthält unbekannte Zugnotation.")
        stream = io.StringIO(raw)
        game = chess.pgn.read_game(stream, Visitor=QuietBuilder)
        if game is None or game.errors:
            raise ValueError("PGN enthält ungültige oder illegale Züge.")
        if chess.pgn.read_game(stream, Visitor=QuietBuilder) is not None:
            raise ValueError("PGN enthält mehr als eine Partie.")
        if game.headers.get("Result") != result:
            raise ValueError("PGN-Ergebnis und API-Ergebnis stimmen nicht überein.")
        if any(game.headers.get(key, "").casefold() != name.casefold() for key, name in (("White", white), ("Black", black))):
            raise ValueError("PGN-Spieler und API-Spieler stimmen nicht überein.")
        board = game.board()
        if board.chess960 or type(board) is not chess.Board or not board.is_valid():
            raise ValueError("Ungültige Stellung oder nicht unterstützte Variante.")
        initial = board.fen()
        moves = []
        for ply, node in enumerate(game.mainline(), 1):
            move = node.move
            if move not in board.legal_moves:
                raise ValueError("PGN enthält einen illegalen Zug.")
            before, san = board.fen(), board.san(move)
            board.push(move)
            moves.append(dict(ply=ply, uci=move.uci(), san=san, fen_before=before, fen_after=board.fen(), clock=node.clock()))
        return initial, moves, None
    except (ValueError, TypeError, IndexError, KeyError):
        return None, [], "PGN konnte nicht vollständig legal nachgespielt werden oder widerspricht den Partiedaten. Die Original-PGN bleibt erhalten."
