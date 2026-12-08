"""Build the AP02 editorial exchange package, never import or publish a course.

Run with the project's Python environment. Curated prose is original; book text
and OCR intermediates are deliberately not included in the repository.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/openings/damengambit'
BASELINE = ROOT / 'backend/data/knowledge/damengambit-0.2.2.json'
BASELINE_SHA = '70373c19786bbcc02929eb7007d08c493595100b728199b204d675de4b6a5a9a'
DATE = '2026-12-08'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def cite(source, pages=None, book=None, anchor=None):
    return dict(source_id=source, pdf_pages=pages or [], book_pages=book,
                anchor=anchor, epistemic_scope='specified_passage_only')


def board_from_san(text):
    board = chess.Board()
    sans = []
    for token in text.split():
        token = re.sub(r'^\d+\.(?:\.\.)?', '', token)
        if not token or token in ('*', '1-0', '0-1', '1/2-1/2'):
            continue
        move = board.parse_san(token)
        sans.append(board.san(move))
        board.push(move)
    return board, sans


# Main moves only, manually separated from the printed analysis variations.
GAME_INPUTS = [
    ('G01', 'Ruslan Ponomariov', 'Ivan Sokolov', 'Zafra', '2007', '1-0',
     'QGA_E4_B5', cite('N01', [6, 7, 8, 9, 10], '135–139', 'Game 33'),
     'd4 d5 c4 dxc4 e4 b5 a4 c6 axb5 cxb5 Nc3 Bd7 Nf3 e6 Be2 Nf6 O-O Be7 d5 exd5 exd5 Qb6 Bf4 Bc5 Bxc4 bxc4 Qe2+ Kf8 Ne5 Bf5 Na4 Qb5 Nxc5 Qxc5 Nxc4 Qd4 Be5 Bd3 Qd2 Qxd5 Rfd1 Qxc4 Rac1 Qa6 Bxf6 Nd7 Bc3 Bb5 Qg5 Nf6 Qc5+ Kg8 Bxf6 h6 Bc3 Re8 Rd6 Qb7 Qf5 Qe7 Qxb5',
     True, ['M02', 'M10', 'M11', 'M14', 'M16', 'M17']),
    ('G02', 'Lev Gofshtein', 'Matthew Sadler', 'Ischia', '1996', '0-1',
     'SLAV_E3', cite('N05', [10, 11, 12, 13], '131–134', 'Game 38'),
     'd4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 a4 Bf5 e3 e6 Bxc4 Bb4 O-O Nbd7 Qe2 O-O e4 Bg6 Bd3 Bh5 Bf4 Qe7 e5 Nd5 Nxd5 cxd5 Qe3 Rfc8 a5 Bg6 Ra4 Bxd3 Qxd3 Rc4 h4 h6 h5 Nc5 dxc5 Rxf4 a6 bxa6 c6 a5 Rc1 Rc8 b3 Rc7 Rc2 Re4 Ra1 Bc5 Rxa5 Rxc6 Rb5 Qc7 Ra2 Bb6 Kh2 Rc3 Qd2 Qc6 Rxb6 axb6 Nd4 Rh4+',
     True, ['M02', 'M04', 'M08', 'M09', 'M10', 'M15', 'M16', 'M18']),
    ('G03', 'Mircea Parligras', 'Dragan Solak', 'Kragujevac', '2016', '0-1',
     'SLAV_NE5', cite('N05', [6, 7, 8, 9, 10], '127–131', 'Game 37'),
     'd4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 a4 Bf5 Ne5 Nbd7 Nxc4 Nb6 Ne5 a5 h4 e6 f3 h6 e4 Bh7 Be3 Nfd7 Nd3 Bd6 Ne2 Nc4 Bg1 O-O Qb3 b5 axb5 cxb5 Qxb5 Ndb6 Rc1 Rc8 b3 Na3 Qxa5 Nc2+ Kd1 Ra8 Qd2 Na3 Be3 Qb8 Ke1 Nd7 Qd1 e5 d5 f5 exf5 Bxf5 Ng3 Bh7 Ne4 Bxe4 fxe4 Nf6 Nf2 Qb4+ Bd2 Nxe4 Nxe4 Qxe4+ Qe2 Qg6 Qd3 e4 Qh3 e3 Bxe3 Rae8 Kd2 Bb4+ Ke2 Nc2',
     True, ['M02', 'M03', 'M04', 'M08', 'M09', 'M15', 'M16']),
    ('G04', 'Ferenc Berkes', 'Zhang Pengxiang', 'Taiyuan', '2006', '0-1',
     'SLAV_NA6', cite('N05', [13, 14, 15], '134–136', 'Game 39'),
     'd4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 a4 Na6 e4 Bg4 Bxc4 Bxf3 gxf3 e6 Be3 Nb4 f4 Qa5 O-O O-O-O Rc1 Kb8 Qf3 g6 Kh1 Be7 Rg1 Ne8 Rgd1 Nc7 Qg2 Rd7 Rd2 Rhd8 Rcd1 Na8 Qh3 Nb6 Bb3 Qa6 f5 gxf5 exf5 Nc4 Bxc4 Qxc4 fxe6 fxe6 Qxh7 Bd6 Qe4 Bxh2 d5 Rh8 Bxa7+ Ka8 Qxc4 Rg7 Rd4 Bf4',
     True, ['M02', 'M08', 'M09', 'M10', 'M12', 'M15', 'M18']),
    ('G05', 'Pinchuk', 'Csaba Horvath', 'Kobanya', '1991', '*',
     'QGA_IQP_EPAWN', cite('N08', [50, 51], '96–98', 'Pinchuk–Cs.Horvath'),
     'd4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6 Bd3 cxd4 exd4 Be7 Nc3 Nc6 Bg5 O-O Rc1 Nd5 Bxe7 Ncxe7 Nxd5 Nxd5 Ne5 Qb6 Nc4 Qa7 Qh5 h6 Qh3 Bd7 Ne5 Bb5 Rfd1 Rac8 Bb1 Nf6 Rc3 Rxc3 bxc3 Qb6 Ng4 Nxg4 Qxg4 Qc6 Qe4 Qxe4 Bxe4 b6 Bd3 Bxd3 Rxd3 Rc8',
     False, ['M05', 'M06', 'M09', 'M10', 'M15']),
    ('G06', 'Pavel Tregubov', 'Vladislav Tkachev', 'Bastia rapid', '1997', '*',
     'QGA_SYMMETRIC', cite('N08', [45], '87', 'Tregubov–Tkachev'),
     'd4 d5 c4 dxc4 e3 e6 Bxc4 a6 Nf3 c5 O-O Nf6 Bb3 Nc6 Nc3 b5 dxc5 Qxd1 Rxd1 Bxc5 Bd2 Bb7 Rac1 Be7 Ne2 O-O',
     False, ['M10', 'M11', 'M15']),
]


def make_games():
    games, metadata = [], []
    for gid, white, black, event, year, result, variant, source, text, complete, mechanisms in GAME_INPUTS:
        board, sans = board_from_san(text)
        game = chess.pgn.Game()
        game.headers.update(Event=event, Site='?', Date=year + '.??.??', Round='?',
                            White=white, Black=black, Result=result,
                            AP02Id=gid, SourceId=source['source_id'],
                            Completeness='complete_as_printed' if complete else 'source_fragment',
                            Annotator='Chess project: original AP02 editorial comments')
        node = game
        for move in board.move_stack:
            node = node.add_variation(move)
        games.append(game)
        metadata.append(dict(id=gid, white=white, black=black, event=event, year=int(year),
            result=result, complete=complete, result_known=complete, variant_id=variant,
            source_refs=[source], mechanism_ids=mechanisms, halfmoves=len(sans),
            source_scope='Printed mainline; unknown full PGN metadata not invented.',
            critical_decisions=[], reference_position_ids=[],
            validation=dict(legal=True, source_mainline_manually_transcribed=True,
                            whole_game_engine_validation=False)))
    return games, metadata


def make_references(raw, games):
    paths = {p['id']: p for p in raw['paths']}
    moves = {m['id']: m for m in raw['moves']}
    refs = []

    def add(rid, title, variant, source, description, mechanisms, *, text=None,
            path=None, ply=None, game=None, origin='source_sequence'):
        if path:
            board = chess.Board()
            selected = paths[path]['move_ids'][:ply]
            for mid in selected:
                board.push_uci(moves[mid]['uci'])
            origin = 'existing_course_position'
        elif game:
            board = chess.Board()
            for move in list(games[game - 1].mainline_moves())[:ply]:
                board.push(move)
            origin = 'source_game_mainline'
        else:
            board, _ = board_from_san(text)
        pgn = chess.pgn.Game.from_board(board)
        pgn.headers.update(Event='AP02 reference position', Result='*', AP02Id=rid)
        refs.append(dict(id=rid, title=title, variant_id=variant, fen=board.fen(),
            position_key=' '.join(board.fen(en_passant='legal').split()[:4]),
            pgn=pgn.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=False)),
            history_uci=[m.uci() for m in board.move_stack], initial_fen=chess.STARTING_FEN,
            fullmove_number=board.fullmove_number, side_to_move='white' if board.turn else 'black',
            origin=origin, existing_path_id=path, model_game_id=f'G{game:02d}' if game else None,
            ply=len(board.move_stack), description=description, mechanism_ids=mechanisms,
            objective=f'Die Funktion der Mechanismen {", ".join(mechanisms)} unter den genannten Bedingungen erklären.',
            source_refs=source, annotations=[], validation=dict(legal_replay=True, fen_matches_history=True,
                strategic_author_review='pending', annotation_semantics='editorial_proposal')))

    k = lambda anchor: cite('K00', anchor=anchor)
    add('R001', 'Damengambit: Antworten verändern die Stellung', 'QG_START', [k('CH01/P15'), cite('N04',[11,12],'14–15')],
        'Weiß greift mit c4 d5 an. Antworten ...e6, ...c6, ...dxc4 und ...e5 erfüllen unterschiedliche Funktionen.', ['M02','M08','M11'], path='P15', ply=3)
    add('R002', 'Karlsbad mit Nf3: Planbedingungen', 'QGD_EXCHANGE_NF3', [k('CH02/P01/BS01'),cite('N04',[10],'13')],
        'Halboffene c-Linie für Weiß, e-Linie für Schwarz; der Minderheitsangriff ist ein bedingter Plan.', ['M01','M03','M10','M14'], path='P01', ply=19)
    add('R003', 'Gleiche Karlsbader Stellung über andere Reihenfolge', 'QGD_EXCHANGE_NF3', [k('P11'),cite('T01',anchor='Carlsbad structure')],
        'P01 und P11 erreichen dieselbe Position; die vollständigen Historien bleiben separat.', ['M01','M10'], path='P11', ply=19)
    add('R004', 'Ne2 hält f3 für einen zentralen Aufbau frei', 'QGD_EXCHANGE_NE2', [cite('T01',anchor='knight on E2'),cite('N02',[9,19],'9,19')],
        'Didaktische legale Rekonstruktion des beschriebenen Aufbaus, keine transkribierte Autorvariante und keine Pflichtzugfolge.', ['M02','M10'],
        text='d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5 Bg5 Be7 e3 c6 Bd3 O-O Qc2 Nbd7 Nge2 Re8 O-O', origin='editorial_reconstruction')
    add('R005', 'QGA: ...c5 gegen d4 und Entwicklung', 'QGA_CLASSICAL', [k('P02'),cite('N08',[6,50],'8–9,96–97')],
        'Druck gegen d4; ...a6 bereitet eventuell ...b5 vor. Weiß kann unterschiedlich auf die Spannung reagieren.', ['M03','M11','M18'], path='P02',ply=12)
    add('R006', 'QGA: 3.Nf3 transponiert in denselben Aufbau', 'QGA_NF3_ORDER', [k('P14'),cite('N08',[6],'8')],
        'Gleiche Position wie R005, jedoch andere frühe Möglichkeiten.', ['M03','M11'],path='P14',ply=12)
    add('R007', 'Isolani und die Blockade auf d5', 'QGA_IQP_EPAWN', [cite('N08',[48,52],'92–93,100')],
        'Weiß besitzt einen isolierten Bauern d4. Schwarz hat den Springer über b4 nach d5 umgruppiert.', ['M05','M06','M09','M15'],
        text='d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O cxd4 exd4 Be7 Qe2 O-O Nc3 Nc6 Rd1 Nb4 Ne5 Nbd5')
    add('R008', 'Isolani: Durchbruch als Kandidat, kein Automatismus', 'QGA_IQP_EPAWN', [cite('N08',[51],'98')],
        'd5 ist hier ein in der Quelle diskutierter dynamischer Versuch; seine konkreten Folgen müssen gerechnet werden.', ['M05','M09','M12','M15'],
        text='d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6 Bb3 Nc6 Qe2 cxd4 Rd1 Be7 exd4 Na5 Bc2 b5 Nc3 Bb7 Bg5 O-O')
    add('R009', 'Frühes ...e5: anderer schwarzer Restbauer', 'QGA_E3_E5', [cite('N03',[13,14],'79–80'),cite('N08',[61],'118–119')],
        'Nach ...exd4 exd4 bleibt Schwarz ein c-Bauer, kein e-Bauer. Der Isolani auf d4 allein macht diese Stellung nicht identisch mit R007.', ['M04','M05','M06','M10','M15'],
        text='d4 d5 c4 dxc4 e3 e5 Bxc4 exd4 exd4 Bd6 Nf3 Nf6 O-O O-O')
    add('R010', 'QGA: zentral symmetrisierte Stellung ohne Damen', 'QGA_SYMMETRIC', [cite('N08',[45],'87')],
        'Zentraler Abtausch führt zu einer weitgehend symmetrischen Struktur; Flügelbauern und Figuren bleiben konkret zu bewerten.', ['M10','M15'],game=6,ply=20)
    add('R011', 'Hängende schwarze Bauern c5/d5', 'QGD_TARTAKOWER', [cite('N04',[8],'11'),cite('T05',anchor='hanging pawns')],
        'Legale didaktische Entstehungsfolge; keine aus dem Buch übernommene Repertoireempfehlung. Die c-/d-Bauern sind von anderen eigenen Bauern getrennt.', ['M03','M07','M08','M10'],
        text='d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6 Bd3 Bb7 O-O Nbd7 Rc1 c5 cxd5 exd5 dxc5 bxc5',origin='editorial_reconstruction')
    add('R012', 'Farbvergleich: schwarzer Isolani in Tarrasch', 'TARRASCH', [cite('N04',[7,8],'10–11'),cite('N07',[5],'5', 'Tarrasch chapter listing only')],
        'Didaktische Rekonstruktion einer schwarzen Isolani-Struktur; der Katalogtitel allein bestätigt keinen konkreten Repertoirezug.', ['M05','M06','M10'],
        text='d4 d5 c4 e6 Nc3 c5 cxd5 exd5 Nf3 Nc6 g3 Nf6 Bg2 Be7 O-O O-O Bg5 cxd4 Nxd4',origin='editorial_reconstruction')
    add('R013', 'Isolani im Halb-Tarrasch: Strukturtransfer', 'SEMI_TARRASCH', [cite('N08',[48],'92–93'),cite('N07',[5],'5')],
        'Eigene legale Rekonstruktion der in Buckley ausdrücklich genannten Strukturverwandtschaft. Kein vollständig analysiertes Halb-Tarraschrepertoire.', ['M05','M06'],
        text='d4 d5 c4 e6 Nc3 Nf6 Nf3 c5 cxd5 Nxd5 e3 Nc6 Bd3 cxd4 exd4',origin='editorial_reconstruction')
    add('R014', 'Slawisch: Läufer vor ...e6 entwickelt', 'SLAV_E3', [k('P03'),cite('N05',[5,10],'126,131')],
        'a4 erschwert die stabile Stütze ...b5; der Läufer ist bereits auf f5 außerhalb der Kette.', ['M08','M11','M14','M19'],path='P03',ply=13)
    add('R015', 'Slawisch: e4 vorbereiten und beantworten', 'SLAV_E3', [cite('N05',[10],'131')],
        'Weiß kann e4 spielen; Schwarz reagiert mit Läufererhalt und aktiven Figuren, statt jede Zentralbesetzung verhindern zu wollen.', ['M02','M08'],game=2,ply=18)
    add('R016', 'Slawisch: ...e5 als beabsichtigter Befreiungszug', 'SLAV_E3', [cite('N05',[11],'132')],
        '...Qe7 bereitet ...e5 vor; Weiß reagiert in der Partie mit e5. Absicht und bereits bestehende Drohung sind getrennt zu kennzeichnen.', ['M02','M04','M08'],game=2,ply=24)
    add('R017', 'Slawisch: Gegenspiel statt einseitigem h-Bauernplan', 'SLAV_E3', [cite('N05',[12],'133')],
        'Nach h5 ist ...Nc5 ein konkret diskutierter Gegenstoß; die schwarze Turmaktivität wird entscheidend.', ['M09','M10','M15','M16','M18'],game=2,ply=39)
    add('R018', 'Slawisch: ...f5 aktiviert einen bislang beschränkten Läufer', 'SLAV_NE5', [cite('N05',[9],'130')],
        'Nach 27.d5? kann ...f5 Linien und die Wirkung des Läufers h7 öffnen. Die zentrale Sperre verändert sich.', ['M08','M12','M18'],game=3,ply=53)
    add('R019', 'Slawisch: Na6 mit Ziel b4', 'SLAV_NA6', [cite('N05',[13],'134')],
        'Ein Springer am Rand kann eine konkrete Route auf ein durch a4 geschwächtes Feld besitzen.', ['M09','M18'],game=4,ply=10)
    add('R020', 'Albin: Raumkeil statt automatischem Rückgewinn', 'ALBIN_NORMAL', [k('P04/BS03')],
        'Der schwarze Bauer d4 kontrolliert c3/e3; Weiß hat entwickelt und fianchettiert. Weitere Unterminierungszüge sind hier noch fachlich zu belegen.', ['M14','M18'],path='P04',ply=11)
    add('R021', 'Albin: Bauernschach vor Läufergewinn prüfen', 'ALBIN_LASKER', [k('P06/E02/C06')],
        'Nach ...dxe3 ist Materialgewinn nicht die vorrangige Frage; der Bauer e3 kann mit Tempo auf f2 schlagen.', ['M16','M17'],path='P06',ply=10)
    add('R022', 'Albin: Umwandlung mit Schach', 'ALBIN_LASKER', [k('P06/C07/X04')],
        'Auf g1 gibt ein neuer Springer gegen Ke2 Schach; eine Dame tut dies in dieser Stellung nicht.', ['M16','M17'],path='P06',ply=13)
    add('R023', 'QGA: freie Diagonale f3–a8', 'QGA_E3_PAWN_HOLD', [k('P05/E01/C05'),cite('T01',anchor='Queen F3')],
        'Nach dem Bauernabtausch ist die Diagonale frei; mehrere schwarze Verteidigungen führen zu unterschiedlichen materiellen Ergebnissen.', ['M14','M16','M17'],path='P05',ply=10)
    add('R024', 'QGA: e4 blockiert dasselbe geometrische Muster', 'QGA_E4_B5', [k('P10/C08'),cite('N01',[6],'135')],
        'Ein Bauer auf e4 unterbricht die Diagonale. Qf3 darf nicht aus dem e3-Beispiel kopiert werden.', ['M14','M17'],path='P10',ply=10)
    add('R025', 'QGA: positive Entwicklung nach 3.e4/...b5', 'QGA_E4_B5', [cite('N01',[6],'135')],
        '6.Nc3 priorisiert Figurenentwicklung und Zentrum statt des verfrühten Qf3-Musters.', ['M02','M11','M14'],game=1,ply=11)
    add('R026', 'QGA: Entwicklungsvorsprung konkret nutzen', 'QGA_E4_B5', [cite('N01',[8],'137')],
        '13.Bxc4 ist in der Quelle ein konkreter taktischer Versuch; die Königsstellung entscheidet über Materialabwägungen.', ['M11','M12','M16','M17'],game=1,ply=24)
    add('R027', 'QGA: a4 hemmt ...b5 und gibt b4 her', 'QGA_CLASSICAL_A4', [cite('N08',[42,53],'80,103')],
        'Prophylaxe hat einen Preis: Schwarz kann den Springer über c6 nach b4 entwickeln.', ['M09','M18','M19'],
        text='d4 d5 Nf3 Nf6 c4 dxc4 e3 e6 Bxc4 c5 O-O a6 a4 Nc6')
    add('R028', 'Karlsbad: schwarzes ...b5 gegen den Minderheitsangriff', 'QGD_EXCHANGE_BF4', [cite('N02',[24,25],'24–25')],
        'Quelle analysiert die Untervariante 12.b4 b5 13.a4 a5: der weiße Plan erzeugt nicht automatisch eine günstige Schwäche.', ['M01','M08','M14','M18','M19'],
        text='d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5 Bf4 c6 e3 Bf5 Bd3 Bxd3 Qxd3 Bd6 Bxd6 Qxd6 Nf3 Nbd7 O-O O-O b4 b5 a4 a5')
    add('R029', 'Slawische Abtauschstruktur ist nicht Karlsbad', 'SLAV_EXCHANGE', [cite('N02',[19],'19'),cite('N04',[3],'5')],
        'Legale Strukturillustration zur expliziten Quellenabgrenzung: symmetrischer Abtausch und offene c-Linie statt Karlsbader Minderheiten.', ['M10'],
        text='d4 d5 c4 c6 cxd5 cxd5 Nc3 Nf6 Nf3 Nc6',origin='editorial_reconstruction')
    add('R030', 'QGA 3.e4 Nc6: Raum und Springerroute', 'QGA_E4_NC6', [cite('N08',[18,19],'33–35')],
        'd5 gewinnt Raum und zwingt den Springer zur Umgruppierung. Das Zentrum kann anschließend durch andere Hebel angegriffen werden.', ['M02','M09','M18'],
        text='d4 d5 c4 dxc4 e4 Nc6 d5 Ne5')
    add('R031', 'QGA: zentraler Gegenstoß ...e5', 'QGA_E4_E5', [cite('N08',[13],'22–23')],
        '...e5 greift den d4-Bauern an und öffnet beide Läufer. Dies ist ein anderer Kontext als die Vorbereitung von ...e5 im Slawen.', ['M04','M08','M11'],
        text='d4 d5 c4 dxc4 e4 e5 Nf3 Bb4+ Nc3 exd4')
    add('R032', 'QGD: strategische Fesselung Bg5', 'QGD_EXCHANGE_NF3', [cite('N02',[20],'20'),k('P01')],
        'Bg5 bindet den Springer f6 an die dahinter stehende Dame und beeinflusst den Druck auf d5. Es ist keine absolute Königsfesselung.', ['M08','M13'],path='P01',ply=9)
    add('R033', 'QGA: Weiß behält den c-Bauern des Gegners im Blick', 'QGA_E3_E5', [cite('N03',[15],'81')],
        'Nach frühem Damentausch wird mit dem Läufer zurückgenommen und die Rochade erhalten; vereinfachte Stellung bedeutet kein automatisches Remis.', ['M05','M10','M15'],
        text='d4 d5 c4 dxc4 e3 e5 Bxc4 exd4 exd4 Bd6 Nf3 Nf6 Qe2+ Qe7 Qxe7+ Bxe7 O-O O-O')
    add('R034', 'Gegenvergleich: verbleibender schwarzer c-/e-Bauer', 'QGA_IQP_EPAWN', [cite('N08',[48,52],'92,100'),cite('N03',[13],'79')],
        'Der Isolani entstand hier nach ...cxd4 exd4. Der schwarze e6-Bauer unterscheidet den Angriff gegen d5 von R009.', ['M03','M05','M06'],
        text='d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O cxd4 exd4 Be7')
    add('R035', 'Albin: nach der Unterverwandlung mit Tempo spielen', 'ALBIN_LASKER', [k('P09/X06')],
        'Die vorhandene reservierte Vergleichsstellung prüft Bg4+; keine unbekannte AP02-Transferstellung.', ['M16','M17'],path='P09',ply=15)
    add('R036', 'Symmetrische Verteidigung: umstrittene Bewertung', 'SYMMETRICAL_2C5', [cite('N04',[14,15],'17–18'),cite('N07',[10,11],'10–11')],
        'N04 zeigt hier 7.Nb3. N07 kritisiert denselben früheren Aufbau, setzt aber nach 6...Nf6 mit 7.g3 fort. Der gemeinsame Präfix und die abweichenden Entscheidungen sind getrennt zu vergleichen.', ['M09','M15','M18'],
        text='d4 d5 c4 c5 cxd5 Qxd5 Nf3 cxd4 Nc3 Qa5 Nxd4 Nf6 Nb3')
    add('R037', 'Strukturübergang: b-Bauer wird zum c3-Bauern', 'QGA_IQP_EPAWN', [cite('N08',[48,50],'92,97')],
        'Nach einem Tausch ist der d4-Bauer nicht mehr isoliert. c3/d4 kann bei Blockade von c4 unbeweglich werden; das ist eine neue Strukturfrage.', ['M06','M10','M15'],game=5,ply=43)
    add('R038', 'Doppelbauern als Preis des Läuferpaars', 'SLAV_NA6', [cite('N05',[13,14],'134–135')],
        'Weiß hat nach ...Bxf3 gxf3 Doppelbauern und eine offene g-Linie; statische Nachteile und aktive Möglichkeiten gemeinsam beurteilen.', ['M09','M10','M15','M18'],game=4,ply=15)
    add('R039', 'Zentraler Freibauer nach der Linienöffnung', 'QGA_E4_B5', [cite('N01',[7,8],'136–137')],
        'Der weiße d5-Bauer ist ein Freibauer und schränkt die schwarze Entwicklung ein; seine Stärke hängt mit dem Zeitvorsprung zusammen.', ['M02','M10','M12','M18'],game=1,ply=21)
    add('R040', 'Isolani: konkreter Turmschwenk zum Königsflügel', 'QGA_CLASSICAL_A4', [cite('N08',[53,54],'103–104')],
        'Ra3–h3 ist tatsächlich durchgeführt; Schwarz hat einen Springer zur Verteidigung von h7 zurückgeführt. Angriff ist weiterhin zu berechnen.', ['M05','M06','M09','M10','M12','M15','M18'],
        text='d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6 a4 Nc6 Qe2 cxd4 Rd1 Be7 exd4 O-O Nc3 Nd5 Ne4 Ncb4 Ne5 b6 Ra3 Bb7 Rh3 Nf6 Ng5 Nbd5')
    add('R041', 'QGA: Ausgangspunkt des Hebels ...c5', 'QGA_CLASSICAL', [k('P02'),cite('N08',[6,50],'8,96')],
        'Schwarz ist am Zug und kann c7-c5 als Angriff gegen d4 prüfen.', ['M03','M11'],path='P02',ply=9)
    add('R042', 'QGA: Ausgangspunkt des frühen ...e5', 'QGA_E3_E5', [cite('N03',[13],'79'),cite('N08',[61],'118')],
        '3.e3 öffnet den weißen Läufer, lässt aber den sofortigen schwarzen Zentralgegenstoß zu.', ['M04','M11'],text='d4 d5 c4 dxc4 e3')
    add('R043', 'QGA: die konkrete Bauernstütze b5', 'QGA_E3_PAWN_HOLD', [k('P05'),cite('T01',anchor='A4')],
        'a2-a4 greift den Stützbauern b5 an; die anschließenden Öffnungen hängen von den Rückschlägen ab.', ['M14','M19'],path='P05',ply=6)
    add('R044', 'Slawisch: Vorstoß h5 als negatives Lehrbeispiel', 'SLAV_E3', [cite('N05',[12],'133')],
        'h4 war bereits unpassend; nach ...h6 setzt h5 einseitig den Flügelplan fort und erlaubt aktives schwarzes Gegenspiel.', ['M18'],game=2,ply=38)
    add('R045', 'Ausgangsstellung zur Turmüberführung a3–h3', 'QGA_CLASSICAL_A4', [cite('N08',[53,54],'103–104')],
        'In der Quelle folgt Ra3, ...Bb7, Rh3, ...Nf6. Die Route ist eine konkrete Planumsetzung, keine behauptete einzige gute Fortsetzung.', ['M05','M09','M10','M12','M18'],
        text='d4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6 a4 Nc6 Qe2 cxd4 Rd1 Be7 exd4 O-O Nc3 Nd5 Ne4 Ncb4 Ne5 b6')
    add('R046', 'Slawisch: schwarzer Angriff am weißen Königsflügel', 'SLAV_NA6', [cite('N05',[15],'136')],
        'Nach ...Bxh2 muss Weiß den Angriff ernst nehmen; ein unpassender Zentralvorstoß erlaubt die Vorbereitung ...Rh8 und spätere Räumung der h-Linie.', ['M10','M12','M18'],game=4,ply=54)
    add('R047', 'Gemeinsamer Präfix vor unterschiedlicher Autorenentscheidung', 'SYMMETRICAL_2C5', [cite('N04',[14],'17'),cite('N07',[11],'11')],
        'Bis 6...Nf6 stimmen die untersuchten Zugfolgen überein. N04 behandelt 7.Nb3, N07 bevorzugt 7.g3; keine identische Folgestellung behaupten.', ['M09','M18'],
        text='d4 d5 c4 c5 cxd5 Qxd5 Nf3 cxd4 Nc3 Qa5 Nxd4 Nf6')
    add('R048', '2...Bf5: Zwischenschach vor dem Rückschlag', 'KERES_2BF5', [cite('N07',[16,17],'16–17'),cite('N04',[13,14],'16–17')],
        'Nach dem frühen Tausch des entwickelten Läufers gegen den Springer folgt ein forcierendes Zwischenschach. Entwicklungsregeln und Rückschläge sind konkret statt mechanisch anzuwenden.', ['M15','M16'],
        text='d4 d5 c4 Bf5 cxd5 Bxb1 Qa4+')
    next(r for r in refs if r['id']=='R036')['source_refs'][1]['support_scope']='common_prefix_only; source continues 7.g3, not 7.Nb3'
    # These are central king attacks, not evidence of a universal kingside plan.
    for r in refs:
        if r['id'] in ('R018','R026','R039'):
            r['mechanism_ids'] = [m for m in r['mechanism_ids'] if m != 'M12']
    return refs


# name, description/goal, side, direction, structure, prerequisites, maneuvers,
# supporting pieces, target, counterplay, risks, alternative, transfer boundary,
# reference positions. Each profile is bounded by these positions.
MECHANISM_INPUTS = [
 ('M01','Minderheitsangriff',
  'Mit weniger Bauern am Damenflügel eine angreifbare Schwäche erzeugen, statt Materialmehrheit als Angriffsvoraussetzung anzunehmen.',
  'white','queenside','Karlsbad: weiß a/b gegen schwarz a/b/c; c-Linie für Weiß halboffen',
  'Karlsbader Mehrheitsverteilung, gesicherter König und hinreichende Kontrolle zentraler Gegenstöße; die konkrete Figurenstellung erlaubt die Vorbereitung.',
  'b2-b4-b5; ggf. a2-a4 und Turm auf c1; diese Folge ist ein Plan, keine sofortige Zwangsvariante.',
  'Türme auf der c-Linie, Figuren gegen c6; Königsschutz und Zentraldeckung',
  'Bauer c6 bzw. nach Abtausch entstehende isolierte/ rückständige Bauern',
  'Schwarz kann ...b5 vorbereiten, mit ...a5 Struktur verändern oder im Zentrum/Königsflügel aktiv werden.',
  'Ein mechanischer Flügelvorstoß kann eigene Felder und die a-/b-Linie öffnen; ein Zwischenzug kann den Plan stoppen.',
  'Zentraler Aufbau oder Figurenverbesserung, wenn der Flügelhebel keine günstige Schwäche erzwingt.',
  'Keine Übertragung auf die symmetrische slawische Abtauschstellung oder beliebiges a4/b4 in anderen Varianten.',
  ['R002','R003','R028']),
 ('M02','Zentralbesetzung und Durchbruch e4',
  'Raum und aktive Figuren durch einen zentralen Bauernvorstoß gewinnen; Gegenangriffe auf das neue Zentrum mitberücksichtigen.',
  'white','center','Karlsbad, slawische Zentralstellung oder QGA-Zentrum; unterschiedliche Voraussetzungen',
  'Das Feld e4 ist taktisch und positionell ausreichend unterstützt; Linienöffnung schadet dem eigenen König nicht mehr als dem Gegner.',
  'Ne2/f3/e4 in geeignetem Karlsbad; Qe2/e4 im Slawen; sofort e4 im angenommenen Gambit.',
  'Springer und Dame zur Zentrumsdeckung, sicherer König, Läufer mit geöffneten Diagonalen',
  'Zentralraum, Beweglichkeit und späterer Durchbruch e5 oder d5',
  '...c5, ...e5, Figurendruck auf d4/e4 und vereinfachende Abtäusche.',
  'Raumgewinn kann Ziele schaffen oder einen strukturell ungünstigen Isolani hinterlassen.',
  'Entwicklung abschließen, Zentralspannung halten oder einen passenden Flügelplan wählen.',
  'Sofortiges e4 im QGA, vorbereitetes e4 im Slawen und Ne2/f3/e4 in Karlsbad sind keine austauschbaren Zugfolgen.',
  ['R004','R015','R016','R025','R030']),
 ('M03','Gegenhebel ...c5 gegen d4',
  'Die weiße Zentralstütze d4 angreifen und Befreiung oder eine günstigere Bauernstruktur anstreben.',
  'black','center','QGA-Zentralspannung, Karlsbad oder hängende c/d-Bauern',
  'd4 ist ein relevantes Zentrumziel; nach Abtausch oder Vorstoß bleiben König und Figuren koordiniert.',
  '...c7-c5 bzw. in anderem Aufbau ...c6-c5; nach ...cxd4 die konkrete Rücknahme bewerten.',
  'Springer f6/c6, Dame auf Zentralfeldern, entwickelte Läufer und Türme',
  'Bauer d4 und die weiße Zentralmehrheit',
  'Weiß kann Spannung halten, auf c5 schlagen, mit einer Figur zurücknehmen oder einen dynamischen Durchbruch suchen.',
  'Die Rücknahme kann eigene schwache Bauern oder offene Einbruchslinien schaffen.',
  'Figurenverbesserung oder ein anderer begründeter Befreiungszug.',
  'Der gleiche Zielbauer bedeutet keine gleiche Rücknahmestruktur; c7-c5 und c6-c5 unterscheiden sich im Tempo und in der Deckung.',
  ['R005','R006','R011','R034']),
 ('M04','Befreiung ...e5',
  'Zentralen Raum bestreiten oder neue Wirkungslinien für die schwarzen Figuren schaffen.',
  'black','center','QGA nach frühem e3/e4; slawischer kleiner Zentralaufbau',
  'Die konkrete Stellung trägt ...e5: Unterstützung, mögliche Schläge und Königslage prüfen.',
  'Frühes ...e7-e5 im QGA; im Slawen zuvor Figurenentwicklung und ggf. ...Qe7.',
  'Springer f6, Dame e7, aktive Läufer; je nach Aufbau andere Unterstützer',
  'Zentralspannung und eingeschränkte Figuren',
  'Weiß kann e5 vorziehen, schlagen oder mit Tempo auf eine neu geöffnete Linie reagieren.',
  'Verfrühtes ...e5 kann Bauern verlieren oder ein gegnerisches Schach mit Tempo ermöglichen.',
  '...c5 oder koordinierte Entwicklung, wenn ...e5 die Stellung nicht verbessert.',
  'Im QGA oft unmittelbarer Gegenstoß, im Slawen meist vorbereitete Befreiung. Eine Stellungsprüfung bleibt notwendig.',
  ['R009','R016','R031']),
 ('M05','Dynamik des isolierten Damenbauern',
  'Den isolierten d-Bauern als Raumgeber und Ausgangspunkt aktiver Figuren nutzen, bevor seine statische Schwäche überwiegt.',
  'both','center_and_kingside','Isolierter Bauer d4 oder d5 ohne eigenen c-/e-Bauern',
  'Hinreichend aktive Figuren und eine konkrete Wirkung des Raumvorteils; noch genügend Angriffskräfte.',
  'Ne5, Figuren gegen den König, Türme c1/d1/e1 und gegebenenfalls d4-d5; farbvertauscht entsprechend prüfen.',
  'Koordinierte Leichtfiguren, Turmunterstützung und Damenangriff',
  'König, zentrale Einbruchsfelder und Öffnung blockierter Linien',
  'Gegner blockiert vor dem Bauern, erzwingt Abtäusche und greift den isolierten Bauern an.',
  'Ohne Kompensation vereinfacht sich die Stellung zu einer dauerhaft zu verteidigenden Schwäche.',
  'Bauernauflösung durch geeigneten Abtausch oder Übergang in eine andere Struktur.',
  'Der verbleibende gegnerische c- oder e-Bauer verändert Hebel und Diagonalen; gleiche Isolani-Form genügt nicht für identische Taktik.',
  ['R007','R008','R009','R012','R013','R034']),
 ('M06','Blockade und Vereinfachung gegen den Isolani',
  'Die Beweglichkeit des isolierten d-Bauern hemmen, Angriffskräfte reduzieren und seine Verteidigung belasten.',
  'both','center','Isolani des Gegners; Blockadefeld direkt davor',
  'Ein Blockadefeld kann gehalten werden, ohne einen entscheidenden Angriff zuzulassen.',
  'Schwarzer Springer d5 gegen d4; Umgruppierungen über b4/d7/b6; gezielte statt pauschale Figurenabtausche.',
  'Springer als Blockadefigur, Türme gegen d4, aktive verbleibende Läufer',
  'Bauern d4/d5 und eingeschränkte gegnerische Figuren',
  'Durchbruch, Königsangriff, Abtausch des Blockadeurs oder Strukturveränderung.',
  'Zu viele Abtäusche können auch eigene Gewinnchancen beseitigen; falsche Abtäusche aktivieren den Gegner.',
  'Aktives Gegenspiel und Sicherung des Königs vor der reinen Bauernbelagerung.',
  'Die Faustregel ist keine Garantie eines gewonnenen Endspiels. Besitz des Blockadefeldes muss konkret belegt werden.',
  ['R007','R009','R012','R013','R034']),
 ('M07','Hängende Bauern: Mobilität bewahren oder erzwingen',
  'Mit isoliertem c/d-Bauernpaar Raum und dynamische Vorstöße nutzen; dagegen die Bauern festlegen und ihre Deckung belasten.',
  'both','center','Benachbarte eigene c-/d-Bauern ohne Verbindung zu anderen eigenen Bauern',
  'Die Paarstruktur ist tatsächlich vorhanden; ein Vorstoß öffnet brauchbare Linien und verliert nicht ohne Gegenwert Deckungsfelder.',
  'Koordinierte Vorbereitung von c5-c4 oder d5-d4; Verteidiger fördert günstige Abtäusche und seitlichen Druck.',
  'Türme hinter/gegen die Bauern; Leichtfiguren zur Deckung und Blockade',
  'Zentralfelder bzw. die Deckungsbedürftigkeit des Bauernpaares',
  'Vereinfachung und Blockade; Vorstöße können einen isolierten oder rückständigen Bauern zurücklassen.',
  'Ein reflexartiger Vorstoß schafft ein nutzbares Loch; völlige Passivität lässt die Bauern zu Zielen werden.',
  'Spannung halten und Figuren verbessern, bis ein konkreter günstiger Übergang möglich ist.',
  'Nicht jedes c/d-Bauernpaar sind hängende Bauern. R011 ist eine eigene Entstehungsillustration, kein vollständiger Tartakowerkurs.',
  ['R011']),
 ('M08','Aktivierung des Damenläufers',
  'Die Stellung des Läufers relativ zur eigenen Bauernkette und den gegnerischen Zentralfeldern verbessern.',
  'black','center_and_flanks','...e6-Kette, slawischer Aufbau oder QGA mit freier c8-Diagonale',
  'Das Entwicklungsfeld ist taktisch sicher und der spätere Rückzug bleibt möglich.',
  'Im Slawen ...Bf5 vor ...e6; im QGD alternative Wege/Abtäusche; im QGA ...Bb7 nach geeigneter Bauernführung.',
  'Deckende Bauern und Springer, nicht versperrte Diagonalen',
  'Einfluss auf e4/d5, Figurenkoordination und gegnerischen König',
  'Weiße Zentralbauern können den Läufer einschränken; Qc2/Bd3 oder h-Bauernzüge können seine Entwicklung stören.',
  'Entwicklung vor die Kette kann Tempi kosten; nach Stellungsänderung kann ein zunächst aktiver Läufer passiv werden.',
  'Läufer über andere Diagonale aktivieren oder gezielt abtauschen.',
  'Nach ...e6 ist c8 nicht immer dauerhaft schlecht; nach ...Bf5 ist der Läufer nicht automatisch dauerhaft gut.',
  ['R011','R014','R015','R018','R028','R031','R032']),
 ('M09','Strategische Springerstützpunkte und Umgruppierung',
  'Ein durch Bauern nicht leicht vertreibbares Feld mit konkreter Funktion besetzen und die Route dorthin begründen.',
  'both','center_and_flanks','IQP, slawische Raumstellung oder durch a4 entstandene Felder',
  'Das Feld ist erreichbar, ausreichend unterstützt und für Angriff/Blockade relevant.',
  'Ne5 über f3; ...Na6-b4; ...Nc6-b4-d5; nicht alle genannten Routen sind in jeder Stellung möglich.',
  'Deckende Bauern, übrige Leichtfiguren und Turmkoordination',
  'Blockadefeld, gegnerische Bauern und Einbruchsfelder',
  'Tausch des Springers, Hebel gegen seine Stütze, Gegenangriff auf der anderen Brettseite.',
  'Ein schön aussehender Springer kann das Zentrum verlassen oder auf dem Zielfeld eingeschlossen werden.',
  'Die Figur auf einem funktional besseren Feld behalten statt nur geometrisch vorzurücken.',
  'Ein Randfeld ist nur mit einer konkreten Fortsetzung gut; die Stützpunktidee ist keine pauschale Aufstellungsregel.',
  ['R007','R008','R019','R027','R030','R036']),
 ('M10','Druck auf offenen und halboffenen Linien',
  'Durch Abtäusche entstandene Linien mit koordinierten Schwerfiguren nutzen; Einbruch und Zielbauer bestimmen.',
  'both','line_dependent','Karlsbad c-/e-Linien, QGA c-Linie, Isolani-Zentrallinien, offene c-Linie im slawischen Abtausch',
  'Eine konkrete Linie und ein sinnvolles Ziel bzw. Einbruchsfeld bestehen; Figurenwege sind frei.',
  'Rc1 gegen c-Bauern, ...Re8 im Karlsbad, Rd1 gegen Zentrum; Turmschwenk erst nach tatsächlicher Routenprüfung.',
  'Dame und Leichtfiguren kontrollieren Einbruchsfelder',
  'Schwacher Bauer, siebte Reihe oder König',
  'Linie tauschen/überdecken, aktive Gegenlinie oder günstiger Strukturwechsel.',
  'Linienbesitz ohne Einbruch kann wertlos sein; ein Turm kann bei einseitigem Druck ungedeckt zurückbleiben.',
  'Besseres Einbruchsfeld vorbereiten oder den gegnerischen Hebel prophylaktisch behandeln.',
  'Offene und halboffene Linien sind nicht gleich. Das Ziel bestimmt die Spielrichtung, nicht der Eröffnungsname.',
  ['R002','R003','R009','R010','R011','R012','R017','R029','R033']),
 ('M11','Gambitbauernrückgewinn mit Entwicklung verbinden',
  'Materialrückgewinn als Teil einer koordinierten Entwicklung behandeln und konkrete Möglichkeiten vor Routine beachten.',
  'white','center_and_queenside','Angenommenes Gambit oder slawisches ...dxc4',
  'Der Rückgewinn ist taktisch möglich; gegnerische Stützen und Entwicklungstempi wurden geprüft.',
  'e3/Bxc4 in passenden Stellungen; a4 gegen die Stütze b5; gelegentlich zuerst Nc3 statt unmittelbarem Rückgewinn.',
  'Läufer f1, Springer und Königssicherheit',
  'Bauer c4, gegnerische Zentralabgabe und Figurenaktivität',
  '...b5 stützen, Zentrum mit ...c5/...e5 angreifen oder Material zurückgeben und aktiv werden.',
  'Zu hastiger Rückgewinn verschenkt Tempi; zu langes Warten kann aus einem vorübergehenden ein dauerhaftes Opfer machen.',
  'Gambitspiel mit konkret belegter Kompensation oder kontrollierte Rückgewinnfolge.',
  'Bxc4 ist keine universelle Zugpflicht. Im 3.e4/...b5-Beispiel blockiert e4 eine andere taktische Diagonale.',
  ['R001','R005','R006','R014','R025','R026','R031']),
 ('M12','Königsflügelangriff aus Figurenaktivität',
  'Einen Angriff aus Raum, geöffneten Linien und ausreichenden Angriffskräften aufbauen, statt ihn aus dem Eröffnungsnamen abzuleiten.',
  'both','kingside','Aktives Isolani-Spiel, QGA-Raumzentrum oder veränderte slawische Zentralstellung',
  'Figuren können rechtzeitig mitwirken; Zentrum und eigener König sind hinreichend sicher.',
  'Ne5, Dame und Läufer gegen den König, Turmüberführung oder geeigneter f-/h-Hebel nur bei konkreter Unterstützung.',
  'Zusammenwirkende Dame, Läufer, Springer und ggf. schwenkender Turm',
  'König und geschwächte Deckungsfelder',
  'Gegenstoß im Zentrum/Damenflügel, Figurenabtausch und Verteidigungsumgruppierung.',
  'Ein ungedeckter König oder fehlende Angriffskräfte können ein Opfer widerlegen; der Verteidiger erhält Tempi.',
  'Stellung verbessern oder gegnerisches Gegenspiel zuerst begrenzen.',
  'Quellen zeigen sowohl gelungene Angriffe als auch falsche Flügelvorstöße; kein allgemeiner Königsflügelplan für alle Varianten.',
  ['R008','R040']),
 ('M13','Strategische Fesselung',
  'Die Beweglichkeit einer Figur einschränken und damit zentrale Deckungsaufgaben oder Abtäusche beeinflussen.',
  'white','center','QGD mit Bg5 gegen Nf6 und dahinter stehender Dame',
  'Der Strahl ist frei und das dahinterliegende Ziel tatsächlich vorhanden.',
  'Bg5 bindet den Springer f6 relativ an die Dame; ...Be7 kann entlasten.',
  'Figuren mit Druck gegen d5 und Entwicklung der übrigen Kräfte',
  'Zentrale Deckungsfigur, nicht zwingend der König',
  'Dazwischenziehen, Dame wegziehen, Läuferabtausch oder taktisches Ignorieren einer relativen Fesselung.',
  'Relative Fesselung ist kein Zugverbot; taktische Gegenmittel müssen geprüft werden.',
  'Normale Entwicklung oder Läuferstellung f4 mit anderen Funktionen.',
  'Keine absolute Königsfesselung behaupten, wenn die Dame hinter dem Springer steht.',
  ['R032']),
 ('M14','Bauernketten und ihre Stützen angreifen',
  'Die Funktion des stützenden Bauern verändern, um Materialrückgewinn oder eine strukturelle Schwäche zu ermöglichen.',
  'both','center_or_queenside','b5–c4-Kette, Karlsbader c6/d5 oder Albin-Keil',
  'Stütze und Angriffspunkt wurden identifiziert; ein Abtausch öffnet tatsächlich nützliche Linien.',
  'a4 gegen b5; b4-b5 gegen c6; gegen den d4-Keil erst geeignete Entwicklung und genaue Hebelprüfung.',
  'Figuren zur Nutzung entstehender Linien und zur Deckung des eigenen Zentrums',
  'Stützbauern und die von ihnen abhängigen Figuren/Bauern',
  'Stütze verstärken, Kette vorziehen, Gegenstoß oder taktischer Zwischenzug.',
  'Die neue Linie kann auch dem Gegner helfen; gleiches Bauernmotiv hat je nach Figurentwicklung andere Folgen.',
  'Kette blockieren oder mit Figuren umgehen statt sofort abzutauschen.',
  'a4 im Slawen, QGA und Minderheitsangriff hat verwandte, aber nicht identische Aufgaben.',
  ['R002','R014','R020','R023','R024','R025','R028']),
 ('M15','Funktionale Figurenabtausche',
  'Die nach einem Tausch verbleibenden Figuren, Felder, Bauern und Königsangriffe beurteilen.',
  'both','center','IQP, slawischer Läuferkampf, QGA ohne Damen',
  'Vorher-/Nachherstellung und neue Bauernstruktur sind nachvollzogen.',
  'Blockade fördern, Angriffskräfte reduzieren, problematische Figur tauschen oder dem Gegner ein starkes Feld nehmen.',
  'Die verbleibende Koordination zählt stärker als ein pauschaler materieller Figurenvergleich',
  'Angriffskraft oder zentrale Verteidigung des Gegners',
  'Gegner kann durch Rücknahme eine Linie öffnen, Bauernmehrheit ändern oder aktive Gegenchancen erhalten.',
  'Vereinfachung kann eigene Gewinnchancen reduzieren; Läufer gegen Springer ist nicht ohne Stellung gut oder schlecht.',
  'Spannung halten oder die eigene problematische Figur verbessern.',
  'Isolani-Besitzer vermeiden nicht ausnahmslos jeden Tausch; auch nach Damentausch bleiben taktische Möglichkeiten.',
  ['R007','R008','R009','R010','R017','R033','R036']),
 ('M16','Forcierte Tempi vor Materialgewinn',
  'Schachgebote und direkte Angriffe beider Seiten vor einem Materialgriff berechnen und Umwandlungswahl daran messen.',
  'both','tactical_not_fixed_flank','Geöffnete Diagonalen und exponierte Könige',
  'Konkrete legale Zugfolge; Zugrecht und Rückschläge sind bekannt.',
  'Albin: ...exf2+ und ...fxg1=N+; QGA: konkrete Nutzung von Qf3 statt Routineentwicklung.',
  'Koordinierte Angriffsfiguren und vorgerückter Bauer',
  'König und nachfolgend ungedeckte Figur',
  'Gefährlichen Bauern entfernen, Linie schließen oder mit einem stärkeren Tempo reagieren.',
  'Ein Motivbild ersetzt keine Berechnung; eine Umwandlung mit Schach ist nicht in jeder Stellung die richtige.',
  'Sichere Gefahrenabwehr vor Materialgewinn.',
  'Lasker-Motiv im Albin ist von der QGD-Lasker-Verteidigung zu trennen; X06 ist bereits eine vorhandene Aufgabe.',
  ['R021','R022','R023','R026','R035']),
 ('M17','Liniengeometrie und Blockade eines Motivs',
  'Vor einem taktischen Muster prüfen, welche Zwischenfelder tatsächlich frei oder blockiert sind.',
  'both','line_dependent','Offene Diagonale oder Linie mit konkretem Ziel',
  'Die vollständige Strahlgeometrie und Zwischenzüge werden am Brett geprüft.',
  'Qf3 entlang f3-e4-d5-c6-b7-a8; eigenes e4 unterbricht genau diese Wirkung.',
  'Angriffsfigur, Linienöffner und Deckung gegen Gegenangriffe',
  'Ungedeckte Figur oder König am Ende der Linie',
  'Zwischenstellen, Ziel wegziehen oder den Angreifer mit Tempo angreifen.',
  'Kopieren des Musterzuges bei verändertem Bauernstand verliert die taktische Begründung.',
  'Entwicklung und Zentralspiel, wenn die Voraussetzung fehlt.',
  'Sichtbare geometrische Ähnlichkeit ist kein Beleg derselben taktischen Wirkung.',
  ['R021','R022','R023','R024','R026','R035']),
 ('M18','Gegenspiel und rechtzeitiger Planwechsel',
  'Den eigenen Plan unterbrechen, sobald gegnerische Aktivität, neue Felder oder ein Zentralhebel dringlicher werden.',
  'both','position_dependent','Asymmetrische Mehrheiten, Raumketten und aktive Figuren',
  'Konkrete gegnerische Möglichkeiten statt nur des eigenen Wunschplans wurden geprüft.',
  'Schwarz nutzt nach a4 b4; im Slawen reagieren ...Nc5 oder ...f5 auf weiße Flügelpläne; im Albin begrenzt d4 die weiße Entwicklung.',
  'Aktive Läufer/Springer und Türme gegen die relevante offene Linie',
  'Eigene Koordination und neue Ziele im gegnerischen Lager',
  'Prophylaxe, Vereinfachung, Rückzug oder eigener forcierter Gegenstoß.',
  'Ein universeller Flügelplan ignoriert Zentrum und Königssicherheit.',
  'Plan nach Neubewertung wechseln, auch wenn die ursprüngliche Idee grundsätzlich richtig war.',
  'Strukturgleichheit garantiert keine gleiche Spielrichtung; konkrete Zeitfaktoren entscheiden.',
  ['R005','R017','R018','R019','R020','R027','R028','R030','R036']),
 ('M19','Prophylaxe mit erkennbarem Preis',
  'Eine konkrete gegnerische Idee erschweren und zugleich die dadurch geschwächten Felder benennen.',
  'both','queenside_or_center','Slawisch/QGA mit geplanter Stütze ...b5; Karlsbader Gegenmaßnahmen',
  'Gegnerische Absicht ist stellungsbezogen identifiziert, keine bloß denkbare beliebige Folge.',
  'a4 erschwert die Bauernstütze b5, überlässt aber häufig b4; ...b5 kann gegen einen Minderheitsangriff festlegen.',
  'Deckende Figuren und Reaktion auf die freigegebenen Felder',
  'Stütze, Einbruchsfeld und gegnerische Vorbereitung',
  'Andere Hebel wählen oder das geschwächte Feld mit einer Figur besetzen.',
  'Ein prophylaktischer Bauernzug kostet Tempo und kann ein Einbruchsfeld schaffen.',
  'Entwicklung oder zentrale Gegenaktion, wenn die gegnerische Idee noch nicht dringend ist.',
  'a4 verhindert ...b5 nicht regeltechnisch und ist nicht in jeder QGA-Stellung nötig.',
  ['R014','R027','R028']),
]


def make_mechanisms(refs):
    by_ref = {r['id']: r for r in refs}
    result = []
    for row in MECHANISM_INPUTS:
        (mid,name,goal,side,direction,structure,conditions,sequence,support,target,
         counter,risk,alternative,limit,rids) = row
        rids = sorted(set(rids) | {r['id'] for r in refs if mid in r['mechanism_ids']})
        if mid == 'M12':
            rids = ['R008', 'R040']
        citations = []
        for rid in rids:
            for source in by_ref[rid]['source_refs']:
                if source not in citations:
                    citations.append(source)
        result.append(dict(id=mid,name=name,description=goal,strategic_goal=goal,
            executing_side=side,typical_direction=direction,relevant_pawn_structure=structure,
            application_prerequisites=[conditions],typical_sequences_and_maneuvers=[sequence],
            supporting_pieces=[support],attack_target=target,opponent_counterplay=[counter],
            risks=[risk],alternative_plans=[alternative],transfer_limits=[limit],
            variant_ids=sorted({by_ref[rid]['variant_id'] for rid in rids}),
            reference_position_ids=rids,
            model_game_ids=[g[0] for g in GAME_INPUTS if mid in g[-1]],source_refs=citations,
            statement_kind='cross_source_synthesis',
            validation=dict(source_traceable=True,reference_positions_legally_replayed=True,
                strategic_engine_confirmation=False,independent_human_review=False,
                status='editorial_candidate_requires_release_review')))
    return result


# Position-specific plans, kept separate for both colours. These are editorial
# paraphrases of the cited passages, not generated claims of an engine.
PLAN_CONTEXTS = {
 'R001': ('Zentrum und Entwicklung nach der schwarzen Antwort koordinieren.', 'Zwischen Zentrumstützung, Annahme und eigenem Gegengambit wählen.', 'Zentralen Raum vorbereiten.', 'Weiß durch eine andere Bauernstruktur zu anderen Entscheidungen veranlassen.'),
 'R002': ('Minderheitsangriff vorbereiten und Druck gegen c6 erzeugen.', 'Aktiv auf der e-Linie und gegen das Zentrum spielen; Flügelvorstöße nicht passiv abwarten.', 'Langfristig c6 als Ziel; noch keine forcierte Gewinnkombination.', 'Zentral- oder Königsflügelaktivität kann den weißen Plan unterbrechen.'),
 'R003': ('Den Karlsbader Plan aus der Stellung, nicht aus der Reihenfolge erkennen.', 'Dieselben Stellungsbedingungen wie in R002 beurteilen.', 'Wie R002; keine neue Drohung durch bloße Zugumstellung.', 'Wie R002; Historien bleiben separat.'),
 'R004': ('f3/e4 unter Beachtung der Königsstellung vorbereiten.', 'Das weiße Zentrum mit eigenen Hebeln und Figurenaktivität bestreiten.', 'Zentraler Raumgewinn und späterer Durchbruch.', 'Druck auf d4 und auf durch Bauernzüge geöffnete Linien.'),
 'R005': ('Entwicklung vervollständigen und den richtigen Umgang mit ...c5 wählen.', 'Den Druck auf d4 mit aktiver Entwicklung und gegebenenfalls ...b5 verbinden.', 'Zentralraum und eventuell Druck auf der c-Linie.', '...b5 kann den Läufer c4 mit Tempo angreifen; es ist noch nicht erzwungen.'),
 'R006': ('Die gleiche Endstellung wie über e3 erkennen; frühere Abzweigungen bleiben verschieden.', 'Wie in R005 Zentrum und Entwicklung koordinieren.', 'Keine zusätzliche Angriffsbehauptung aus der Zugumstellung.', 'Wie R005, aber das frühe ...a6-System ist nicht dieselbe Historie.'),
 'R007': ('Die Figurenaktivität des Isolani nutzen und den Blockadeur herausfordern.', 'd5 halten und günstige Leichtfigurenabtausche anstreben.', 'Springer e5 und aktive Linien bieten dynamische Chancen.', 'Nach Vereinfachung kann der d4-Bauer zum Angriffsziel werden.'),
 'R008': ('d5 als dynamischen Kandidaten prüfen und Königsangriff mit Figuren unterstützen.', 'Die Blockade organisieren, ohne taktische Linienöffnungen zu übersehen.', 'd4-d5 ist ein konkreter Kandidat mit zu berechnenden Konsequenzen.', 'Abtäusche und aktives Gegenspiel gegen die zentrale Basis.'),
 'R009': ('Den Isolani aktiv unterstützen; e-Linie und Läuferdiagonale beachten.', 'Mit Bd6 und aktiven Figuren das weiße Zentrum kontrollieren.', 'Aktive Figuren sind Ausgleich zur statischen Bauernschwäche.', 'Druck auf d4; der schwarze c-Bauer kann einen späteren ...c5-Hebel erlauben.'),
 'R010': ('Aktive Figuren und die offene d-Linie nutzen.', 'Entwicklung und Königssicherheit abschließen; auch ohne Damen aktiv bleiben.', 'Aktiver Turmeinbruch ist nur nach konkreter Feldkontrolle möglich.', 'Die Aktivierung der Leichtfiguren kann weißen Einbruch verhindern.'),
 'R011': ('Das schwarze Bauernpaar festlegen und günstige Vereinfachungen suchen.', 'Mobilität von c5/d5 und aktive Figuren als Kompensation nutzen.', 'Druck gegen die Bauern und die nach einem Vorstoß verlassenen Felder.', 'Gut vorbereitete Zentralvorstöße können Linien und Raum gewinnen.'),
 'R012': ('Den schwarzen Isolani d5 blockieren und angreifen.', 'Den Raum des d5-Bauern mit aktiven Figuren nutzen.', 'Statische Schwäche d5 nach Vereinfachung.', 'Dynamische Figurenaktivität und vorbereiteter ...d4-Durchbruch.'),
 'R013': ('Mit dem weißen Isolani aktiv spielen und d5 nur konkret vorbereiten.', 'Blockade und Abtäusche gegen d4 anstreben.', 'Raum und aktive Leichtfiguren.', 'Statische Belagerung, wenn der Angriff versiegt.'),
 'R014': ('Entwicklung und e4-Vorbereitung koordinieren.', 'Aktiven Läufer erhalten und eigene Entwicklung abschließen.', 'Zentralbesetzung, keine allgemeine Pflicht zu einem Flügelangriff.', 'Figurendruck gegen das Zentrum und spätere Zentralhebel.'),
 'R015': ('Mit e4 Raum gewinnen und den eigenen König gesichert halten.', 'Den Läufer erhalten und das neue Zentrum mit aktiven Figuren bearbeiten.', 'e4/e5 kann Raum und Rückzugszwang schaffen.', 'Aktive Figuren und ein späterer Befreiungszug.'),
 'R016': ('Die Absicht ...e5 erkennen und mit e5 oder einer anderen begründeten Antwort reagieren.', 'Mit ...Qe7 den zentralen Befreiungszug vorbereiten.', 'Raum durch e5, aber schwarze Figuren erhalten ebenfalls neue Felder.', '...e5 ist eine vorbereitete strategische Absicht; die Bewertung hängt von der Antwort ab.'),
 'R017': ('Den Flügelplan abbrechen und die schwarze Figurenaktivität berechnen.', 'Den Gegenstoß ...Nc5 und die nach dxc5 frei werdende Turmlinie nutzen.', 'Der h-Bauer allein schafft keinen tragfähigen Angriff.', 'Konkrete Aktivierung des Turms gegen f4 nach der Läuferbindung.'),
 'R018': ('Den schwarzen Befreiungszug vor weiterem Raumgewinn berücksichtigen.', 'Mit ...f5 den Turm f8 und den Läufer h7 aktivieren.', 'Das geschlossene Zentrum schützt den weißen Plan nicht dauerhaft.', '...f5 öffnet aktive Linien; Quelle zeigt einen tatsächlichen Umschwung.'),
 'R019': ('Den b4-Einbruch und die veränderten weißen Entwicklungsfelder beachten.', 'Den Springer über a6 nach b4 führen und die Zentralbesetzung des Gegners einkalkulieren.', 'Sofortiges e4 ist eine mögliche Antwort auf den Randzug.', 'b4 ist ein langfristiges Figurenzielfeld, kein bereits ausgeführter Angriff.'),
 'R020': ('Entwicklung um den d4-Keil; passende Unterminierung erst nach konkreter Prüfung.', 'Den Keil mit Entwicklung stützen und die eingeschränkten weißen Felder nutzen.', 'Bauernkeil später angreifen; konkrete Fortsetzung noch nicht extern belegt.', 'Bauer d4 kontrolliert c3/e3; kein automatischer unmittelbarer Materialgewinn.'),
 'R021': ('Den Bauern e3 und gegnerische Schachgebote vor Bxb4 prüfen.', 'Bei unpassendem Materialgriff mit ...exf2+ Tempo gewinnen.', 'fxe3 beseitigt die konkrete Gefahrenquelle.', 'Nach Bxb4 droht die forcierte Bauernfolge über f2 und g1.'),
 'R022': ('Nach dem gegnerischen Zug zunächst jedes Schach abwehren.', 'Die Umwandlungsfigur nach ihrer Tempowirkung wählen.', 'Nach Damenumwandlung ist Qxd8+ möglich, nicht nach der Springerumwandlung mit Schach.', 'fxg1=N+ gibt gegen Ke2 Schach und erzwingt Reaktion.'),
 'R023': ('Die freie Diagonale mit Qf3 konkret nutzen.', 'Verschiedene Verteidigungen und materielle Gegenwerte unterscheiden.', 'Qf3 greift a8 an; nicht jede Verteidigung verliert denselben Materialtyp.', 'Dazwischenziehen oder Kompensation kann die Abwicklung verändern.'),
 'R024': ('Den eigenen Bauern e4 als Blockade des Qf3-Musters erkennen und entwickeln.', 'Den gegnerischen Zeitverlust nutzen, wenn Weiß das Motiv kopiert.', 'Kein unmittelbarer Angriff Qf3–a8 wegen e4.', 'Der konkrete beste schwarze Zug bleibt Gegenstand der Engineprüfung, nicht bloßer Geometrie.'),
 'R025': ('Mit Nc3 entwickeln und den Raumvorteil nutzen.', 'Die Entwicklung nach dem Festhalten an c4 nachholen.', 'Zentraler Durchbruch und Entwicklungsvorsprung.', 'Schwarz muss einseitigem Materialdenken eine koordinierte Entwicklung entgegensetzen.'),
 'R026': ('Die noch nicht gesicherte schwarze Königsstellung konkret ausnutzen.', 'Gegnerische Tempi und Entwicklungsvorsprung vor Bauerngewinn bewerten.', 'Bxc4 ist ein taktischer Versuch mit anschließendem Qe2+ in der Quelle.', 'Schwarz muss verschiedene Verteidigungen rechnen; ein Rückschlag ist nicht die einzige Antwort.'),
 'R027': ('...b5 hemmen und zugleich b4 kontrollieren.', 'Den Preis von a4 durch Entwicklung nach c6 und gegebenenfalls b4 ausnutzen.', 'Stabilen Bauernstützpunkt b5 erschweren.', 'b4 als Springerfeld; a4 verhindert ...b5 nicht regeltechnisch.'),
 'R028': ('Prüfen, ob der Minderheitsangriff nach den schwarzen Gegenmaßnahmen noch dasselbe Ziel erreicht.', 'Mit ...b5/...a5 festlegen und aktive Flügelmöglichkeiten schaffen.', 'Ein möglicher Zielbauer allein garantiert keine günstige Abwicklung.', 'Nach unpassendem Abtausch können schwarze Freibauern entstehen.'),
 'R029': ('Die offene c-Linie und Figurenentwicklung beurteilen.', 'Dasselbe symmetrische Zentrum aktiv und konkret spielen.', 'Keine Karlsbader Minderheitsverteilung vorhanden.', 'Gleiche Bauernform liefert keine automatische Remis- oder Vorteilsgarantie.'),
 'R030': ('Den Raum d5 mit Entwicklung verbinden.', 'Springer umgruppieren und das weiße Zentrum gezielt angreifen.', 'Raum schränkt die schwarzen Springerfelder ein.', '...e5 oder ...e6 und gegebenenfalls Flügelspiel nach veränderter Zentralbindung.'),
 'R031': ('Entwicklung und den Zentralrückgewinn zusammen rechnen.', 'Durch ...e5 und Figurentempi die Zentralabgabe bestreiten.', 'Aktive Entwicklung statt alleiniger Materialrechnung.', 'Druck auf d4/e4 und die Wirkung des Läuferschachs.'),
 'R032': ('Mit Bg5 Druck auf eine zentrale Deckungsfigur ausüben.', 'Die relative Fesselung durch Entwicklung entlasten.', 'Druck auf d5 durch Bindung des Springers f6.', 'Die Dame hinter dem Springer macht die Fesselung relativ; Springerzüge bleiben legal.'),
 'R033': ('Ohne Damen aktive Figuren und den Isolani beurteilen.', 'Mit Bxe7 die Rochademöglichkeit erhalten und aktiv entwickeln.', 'Kein automatisches Ende aller Angriffs- und Einbruchsmöglichkeiten.', 'Aktive Blockade und Figurenentwicklung statt passiver Bauernbelagerung.'),
 'R034': ('Restbauern und konkrete Durchbruchsmöglichkeiten statt nur das Isolani-Etikett prüfen.', 'Den e6-Bauern in die Verteidigung gegen d5 einbeziehen.', 'Die gleiche d4-Schwäche kann unterschiedliche taktische Folgen haben.', '...exd5 ist hier eine andere Ressource als in R009 mit schwarzem c-Bauern.'),
 'R035': ('Schachabwehr und bedrohte Dame koordinieren.', 'Mit Bg4+ ein forcierendes Tempo und Angriff auf d1 verbinden.', 'Bereits bekannte Vergleichsstellung, kein unbekannter Transferbeleg.', 'Bg4+ gewinnt Reaktionszeit; Folgen müssen konkret nachgespielt werden.'),
 'R036': ('Entwicklungsvorsprung gegen die früh entwickelte Dame nutzen.', 'Die Dame aktiv halten und die Entwicklung aufholen.', 'Die Bewertung des ganzen Systems ist zwischen den Quellen strittig.', 'Eine günstige konkrete Dameposition kann Tempi zurückgeben; kein künstlicher Bewertungskonsens.'),
 'R037': ('Die neue c3/d4-Struktur erkennen und Mobilität vorbereiten.', 'Nicht mehr von einem isolierten d4-Bauern ausgehen; neue Bauernziele prüfen.', 'c3-c4 könnte die Struktur erneut ändern, benötigt aber Vorbereitung.', 'Blockade des rückwärtigen Bauern kann die Dynamik des Duos vermindern.'),
 'R038': ('Läuferaktivität und die halboffene g-Linie gegen Bauernschwächen abwägen.', 'Statische Schwächen und Figurenfelder nutzen, ohne Aktivität zu verschenken.', 'Doppelbauern sind hier kein ausreichendes Stellungsurteil.', 'Koordinierter Druck auf schwache Felder, nicht pauschales Abtauschen.'),
 'R039': ('Den Freibauern d5 mit der Entwicklung verbinden.', 'Den König sichern und den Bauern blockieren, soweit konkret möglich.', 'Der Bauer schränkt gegnerische Figuren ein und kann weiter vorgehen.', 'Ein isolierter vorgeschobener Bauer kann bei nachlassender Aktivität auch angegriffen werden.'),
 'R040': ('Den Turm h3 mit Dame und Springern koordinieren; Opfer nur konkret prüfen.', 'Angriffskräfte tauschen und den Springer zur Verteidigung von h7 führen.', 'Mehrere Angriffskräfte richten sich gegen den Königsflügel, aber ein Gewinn ist damit nicht bewiesen.', 'Das Rückführungsmanöver des Springers ist eine aktive Verteidigungsressource.'),
}
PLAN_CONTEXTS.update(R041=PLAN_CONTEXTS['R005'], R042=PLAN_CONTEXTS['R009'],
                     R043=PLAN_CONTEXTS['R023'], R044=PLAN_CONTEXTS['R017'])
PLAN_CONTEXTS['R045']=('Den Turm über a3 nach h3 an den Königsflügel überführen.',
                      PLAN_CONTEXTS['R040'][1],PLAN_CONTEXTS['R040'][2],PLAN_CONTEXTS['R040'][3])
PLAN_CONTEXTS['R046']=('Die Königssicherheit vor einem weiteren Zentralvorstoß prüfen.',
                      'Türme und Läufer gegen den weißen Königsflügel koordinieren.',
                      'Ein Zentralvorstoß ist nur gut, wenn die konkrete Königsgefahr behandelt ist.',
                      'Die h-Linie und der Läufer h2 ermöglichen nach weiterer Umgruppierung einen Angriff.')
PLAN_CONTEXTS['R047']=PLAN_CONTEXTS['R036']
PLAN_CONTEXTS['R048']=('Vor dem Rückschlag auf b1 das konkrete Schach und seine Stellungsfolgen prüfen.',
                      'Das Schach abwehren und die Folgen des frühen Läufer-gegen-Springer-Tauschs beurteilen.',
                      'Die Dame a4 gibt tatsächlich Schach gegen e8; ein Zwischenzug kann die Rückschlagfolge verändern.',
                      'Rücknahme, Entwicklungstempo und Läuferpaar müssen zusammen bewertet werden.')


STRUCTURE_INPUTS = [
 ('ST01','Karlsbader Struktur',['R002','R004','R028'],['M01','M02','M03','M10'],
  'Weiß hat die kleinere Damenflügelbauernzahl, Schwarz die kleinere Königsflügelbauernzahl; halboffene c-/e-Linien.',
  'b4-b5 oder ein passend vorbereiteter zentraler Aufbau.', 'Aktive e-Linie, Zentralhebel und konkrete Gegenmaßnahmen gegen den Flügelplan.',
  'c6 kann nach geeigneter Vorbereitung zum Ziel werden; verfrühtes b4 schafft eigene Ziele.'),
 ('ST02','Weißer Isolani gegen schwarzen e-Bauern',['R007','R008','R034'],['M05','M06','M09','M15'],
  'Weißer Bauer d4 ohne eigene c-/e-Bauern; Schwarz behält e6.',
  'Raum und Figurenaktivität, ggf. d5-Durchbruch.', 'Blockade d5, Abtausch von Angriffskräften und Druck gegen d4.',
  'e6 kann auf d5 schlagen; Taktik hängt von Figuren und Deckung ab.'),
 ('ST03','Weißer Isolani gegen schwarzen c-Bauern',['R009','R033'],['M04','M05','M06','M10'],
  'Der weiße d4-Bauer ist isoliert, Schwarz behält c7 statt e6.',
  'Aktive Figuren, offene e-Linie und passende Vereinfachung.', 'Aktives Bd6 und Figurendruck auf d4; späterer ...c5-Hebel.',
  'Der gegen e6 gewohnte Abtausch ...exd5 existiert nicht; Strukturetikett allein genügt nicht.'),
 ('ST04','Schwarzer Isolani / Farbvergleich',['R012'],['M05','M06','M10'],
  'Schwarzer Bauer d5 ohne eigenen c-/e-Bauern; didaktische legale Strukturillustration.',
  'Blockade d4 und Druck auf d5 vorbereiten.', 'Dynamik des d5-Bauern und aktiver Figuren nutzen.',
  'Ein Farbtausch verändert Zugrecht, Tempi und konkrete Manöver; keine automatische Spiegelung der Taktik.'),
 ('ST05','Hängende Bauern',['R011'],['M03','M07','M10'],
  'Benachbarte isolierte schwarze Bauern c5/d5; b-/e-Bauern fehlen.',
  'Festlegen und gegen die Bauern spielen.', 'Die Mobilität und den Raum mit aktiven Figuren nutzen.',
  'Ein Vorstoß schafft ein Loch oder isolierten/rückständigen Restbauern; völlige Passivität ebenfalls problematisch.'),
 ('ST06','QGA: symmetrisierter Zentralbestand',['R010'],['M10','M15'],
  'Nach Abtausch auf c5 und Damentausch weitgehend symmetrische Bauern; a-/b-Bauernstellung kann abweichen.',
  'Aktivität und Einbruchsfelder prüfen.', 'Entwicklung und aktive Verteidigung, nicht auf ein automatisches Remis vertrauen.',
  'Ohne Damen können Figuren und König dennoch taktisch verwundbar sein.'),
 ('ST07','Slawischer kleiner Zentralaufbau',['R014','R015','R016'],['M02','M04','M08'],
  'Schwarz hat nach ...dxc4, ...c6 und ...e6 ein kleineres Zentrum, aber den Läufer schon entwickelt.',
  'e4 unter ausreichender Unterstützung aufbauen.', 'Läuferaktivität erhalten und Zentrum mit Figuren oder einem Hebel bearbeiten.',
  'Weiße Zentralbauern können den Läufer einschränken; spätere Hebel können ihn wieder aktivieren.'),
 ('ST08','Slawische symmetrische Abtauschstruktur',['R029'],['M10'],
  'Beide Seiten mit d-Bauern; c-Linie offen, kein Karlsbader Minderheitenverhältnis.',
  'Figuren und offene Linie koordinieren.', 'Dieselben zentralen Felder aktiv bestreiten.',
  'Nicht alle Pläne des QGD-Abtauschs übertragen, obwohl beide Eröffnungen Abtausch heißen.'),
 ('ST09','Albins zentraler d4-Keil',['R020','R021'],['M14','M16','M18'],
  'Schwarzer Bauer d4 beschränkt c3/e3; die weißen Figuren brauchen passende Entwicklungsfelder.',
  'Entwicklung und konkrete Gefahrenprüfung vor Unterminierung.', 'Raumkeil stützen und forcierte Möglichkeiten nutzen.',
  'Mechanisches e3 kann die Schachdiagonale öffnen; weiterführender regulärer Plan noch extern zu belegen.'),
 ('ST10','c3/d4-Duo und möglicher rückständiger c-Bauer',['R037'],['M06','M10','M15'],
  'Nach bxc3 stützt ein eigener c3-Bauer d4; der frühere Isolani ist verschwunden.',
  'Die Mobilität des rückwärtigen Bauern vorbereiten.', 'Bei gesperrtem c4 den c3-Bauern als Angriffsziel behandeln.',
  'Rückständigkeit hängt von der Blockade und der tatsächlichen Durchführbarkeit von c4 ab.'),
 ('ST11','Doppelbauern und halboffene Linie',['R038'],['M09','M10','M15'],
  'Nach ...Bxf3 gxf3 weiße Bauern auf der f-Linie und freie g-Linie.',
  'Aktive Figuren und die g-Linie nutzen, ohne die Königssicherheit zu vergessen.', 'Geschwächte Felder und die gegnerische Koordination angreifen.',
  'Doppelbauern allein beweisen weder Nachteil noch Vorteil; konkrete Läufer- und Springerwirkung zählt.'),
 ('ST12','Zentraler Freibauer',['R039'],['M02','M10','M18'],
  'R039 zeigt tatsächlich einen weißen Freibauern d5, dessen benachbarte gegnerische Bauern ihn nicht mehr aufhalten.',
  'Raum und Entwicklung zusammen nutzen.', 'Blockade, Aktivität und gegnerische Ziele schaffen.',
  'Ein Freibauer ist kein unmittelbarer Gewinn; die Entwicklung und Königslage begrenzen seine Wirkung.'),
 ('ST13','Asymmetrische Flügelmehrheiten',['R002','R028'],['M01','M10','M18'],
  'Karlsbad: unterschiedliche Bauernmehrheiten auf beiden Flügeln; dies ist eine überlappende Strukturansicht zu ST01.',
  'Minderheitsangriff oder zentralen Aufbau wählen, nicht automatisch die eigene Mehrheit vorstoßen.',
  'Eigene dynamische Möglichkeiten aus Struktur, Figuren und Königslage herleiten.',
  'Mehrheit allein ist weder ein fertiger Angriffsplan noch Beleg für einen gedeckten Freibauern.'),
]


def make_knowledge(refs, mechanisms):
    by_m = {m['id']: m for m in mechanisms}
    blocks = []
    for r in refs:
        white,black,wt,bt = PLAN_CONTEXTS[r['id']]
        ms = [by_m[mid] for mid in r['mechanism_ids']]
        interpretation = r['origin']=='editorial_reconstruction' or r['id']=='R020'
        existing = r['origin']=='existing_course_position'
        classification = ('already_complete_for_scoped_claim' if r['id'] in ['R003','R021','R022','R023','R024','R035']
                          else 'present_but_incomplete' if existing else 'new')
        if r['id'] in ['R003','R032']:
            classification='didactic_improvement_needed'
        blocks.append(dict(id='W'+r['id'][1:],title=r['title'],variant_ids=[r['variant_id']],
            reference_position_ids=[r['id']],mechanism_ids=r['mechanism_ids'],source_refs=r['source_refs'],
            statement_kind='editorial_interpretation' if interpretation else 'cross_source_synthesis' if len(r['source_refs'])>1 else 'source_explicit_paraphrase',
            origin_note='Reconstructed position is not claimed to be an author’s exact move order.' if interpretation else 'Original German paraphrase of the specified passage or existing scoped course claim.',
            core_idea=r['description'],white_plan=white,black_plan=black,
            play_direction=dict(white='Determine from the white plan and concrete target.',black='Determine from the black plan and concrete target.',
                mechanism_direction_ids=r['mechanism_ids']),
            threats=dict(white=dict(immediate=[],potential=[wt],strategic=[white]),
                         black=dict(immediate=[],potential=[bt],strategic=[black]),
                         semantics='Potential statements are conditional, not a declaration of forced immediate moves.'),
            prophylaxis=[x['transfer_limits'][0] for x in ms if x['id'] in ['M08','M11','M18','M19']],
            plan_interrupt_conditions=[x['opponent_counterplay'][0] for x in ms],
            static_factors=[x['relevant_pawn_structure'] for x in ms[:2]],
            dynamic_factors=[x['strategic_goal'] for x in ms[:2]],
            piece_functions=[x['supporting_pieces'][0] for x in ms],
            maneuvers=[x['typical_sequences_and_maneuvers'][0] for x in ms],
            premature_plan_risks=[x['risks'][0] for x in ms],
            alternative_plans=[x['alternative_plans'][0] for x in ms],
            transfer_boundaries=[x['transfer_limits'][0] for x in ms],
            existing_course_assessment=dict(primary_class=classification,
                additional_classes=['cross_variant_reusable'] if len({v for m in ms for v in m['variant_ids']})>1 else [],
                existing_path_id=r['existing_path_id'],scope='Current scoped claim; not the completeness of the whole chapter.'),
            validation=dict(legal_position=True,engine_evidence_ids=[],
                strategic_human_review='pending',hypothesis_only=r['id']=='R020',
                external_source_for_extended_albin_plan_missing=r['id']=='R020')))
        if r['id'] in ['R009','R036','R047']:
            blocks[-1]['existing_course_assessment']['additional_classes'].append('requires_source_disagreement_review')
        if r['id']=='R026':
            blocks[-1]['existing_course_assessment']['additional_classes'].append('requires_engine_quality_review')
            blocks[-1]['validation']['publication_blocked_by']=['F08','F06']
    structures=[]
    by_r={r['id']:r for r in refs}
    for sid,name,rids,mids,features,wp,bp,risks in STRUCTURE_INPUTS:
        structures.append(dict(id=sid,name=name,reference_position_ids=rids,mechanism_ids=mids,
            identifying_features=features,white_plan=wp,black_plan=bp,strategic_risks=risks,
            pawn_breaks=[by_m[m]['typical_sequences_and_maneuvers'][0] for m in mids],
            open_and_semiopen_files='Determine from the actual reference position; do not infer only from the structure name.',
            source_refs=[c for rid in rids for c in by_r[rid]['source_refs']],
            validation_status='legal_reference_and_source_traceable_editorial_profile'))
    # Concrete threats are separated from long-term plans, with exact sequences.
    threat_specs=[
        ('W021','black','potential_tactical','Nach einem weißen Bxb4 folgt das Bauernschach exf2+.',['d2b4','e3f2']),
        ('W022','black','immediate_tactical_candidate','Die Springerumwandlung gibt Schach.',['f2g1n']),
        ('W022','white','conditional_tactical','Nach Damenumwandlung, die kein Schach gibt, folgt Qxd8+.',['f2g1q','d1d8']),
        ('W023','white','immediate_tactical_candidate','Qf3 nutzt die offene Diagonale.',['d1f3']),
        ('W035','black','immediate_tactical_candidate','Bg4+ verbindet Schach mit Angriff auf die Dame.',['c8g4']),
    ]
    by_w={w['id']:w for w in blocks}
    for wid,side,kind,note,line in threat_specs:
        by_w[wid]['threats'][side]['immediate' if kind=='immediate_tactical_candidate' else 'potential'].append(
            dict(kind=kind,description=note,conditional_sequence_uci=line,legal_sequence_checked=False))
    by_r={r['id']:r for r in refs}
    break_specs=[
        ('PB01','R002','white','b2','b4','M01','b4-b5 gegen c6 vorbereiten','Deckung und gegnerische Zentralreaktion; der zweite Schritt braucht einen eigenen Zug.','Zielschwäche oder Strukturwechsel, nicht automatischer Bauerngewinn.'),
        ('PB02','R004','white','f2','f3','M02','e4 vorbereiten','Königssicherheit und Kontrolle von e4; Ne2 hält f3 frei.','Zentralraum, aber geschwächte Königsfelder.'),
        ('PB03','R015','white','e3','e4','M02','Zentrum besetzen','Unterstützende Figuren, Rochade und schwarze Reaktionen prüfen.','Neue Zentralspannung; Läufer f5 wird später zu einer Reaktion gezwungen.'),
        ('PB04','R041','black','c7','c5','M03','d4 angreifen','Entwicklung und passende Rücknahme nach cxd4/dxc5.','Isolani, symmetrisierter Bestand oder erhaltene Spannung.'),
        ('PB05','R042','black','e7','e5','M04','d4 sofort bestreiten','Konkrete Folgen nach Bxc4 oder dxe5 prüfen.','Nach exd4 exd4 bleibt Schwarz ein c-Bauer.'),
        ('PB06','R016','black','e6','e5','M04','Befreiung vorbereiten','Erst nach einer weißen Antwort erneut prüfen; Weiß kann selbst e5 spielen.','Zentralöffnung oder von Weiß verhinderter Hebel.'),
        ('PB07','R008','white','d4','d5','M05','Dynamische Linienöffnung','Unterstützende Figuren und Rückschläge konkret berechnen; Quelle nennt einen Versuch.','Auflösung des Isolani oder neue taktische Linien.'),
        ('PB08','R043','white','a2','a4','M14','Die Stütze b5 angreifen','Schwarze Deckung, Abtauschfolgen und die tatsächliche lange Diagonale prüfen.','Linienöffnung nach geeigneten Bauernrückschlägen.'),
        ('PB09','R018','black','f7','f5','M18','Läufer h7 und Turm f8 aktivieren','Konkrete Zentralstellung nach 27.d5 beachten.','Aktive Diagonale und f-Linie; Änderung der Initiative.'),
        ('PB10','R037','white','c3','c4','M15','Das c3/d4-Duo mobilisieren','Kontrolle von c4 und aktuelle Deckung; kein sofortiger Pflichtzug.','Übergang zu beweglichem c/d-Paar oder ungünstige Öffnung.'),
        ('PB11','R005','black','b7','b5','M18','Mit Tempo Raum am Damenflügel gewinnen','...a6 ist gespielt; weiße Antwort und das Feld b4 prüfen.','Läufer wird angegriffen; Flügelraum statt zentralem Tausch.'),
        ('PB12','R044','white','h4','h5','M18','Negativbeispiel eines unbegründeten Flügelplans','Quelle beurteilt den Plan ungünstig; schwarze Aktivität wird übersehen.','Gegenspiel mit ...Nc5 und aktiven Türmen; Legalität bedeutet keine Zweckmäßigkeit.'),
    ]
    breaks=[]
    for pid,rid,side,start,end,mid,goal,preparation,transition in break_specs:
        r=by_r[rid];m=by_m[mid]
        breaks.append(dict(id=pid,reference_position_id=rid,fen=r['fen'],executing_side=side,
            pawn_from=start,pawn_to=end,strategic_goal=goal,necessary_preparation=preparation,
            supporting_pieces=m['supporting_pieces'],favourable_conditions=m['application_prerequisites'],
            opponent_responses=m['opponent_counterplay'],premature_push_risks=m['risks'],
            possible_structural_consequences=transition,source_refs=r['source_refs'],
            mechanism_id=mid,execution_semantics='conditional_plan_candidate_not_forced_or_immediately_available',
            is_negative_example=pid=='PB12'))
    return dict(items=blocks,structure_profiles=structures,pawn_break_profiles=breaks,
        course_assessment_labels=dict(already_complete_for_scoped_claim='Bereits vollständig für die abgegrenzte Aussage vorhanden',
            present_but_incomplete='Vorhanden, aber unvollständig',factually_needs_correction='Fachlich korrekturbedürftig',
            didactic_improvement_needed='Didaktisch verbesserungsbedürftig',new='Vollständig neu',
            cross_variant_reusable='Variantenübergreifend zusammenführbar',
            requires_source_disagreement_review='Aufgrund unterschiedlicher Quellen prüfungsbedürftig',
            requires_engine_quality_review='Aufgrund konkreter Engineevidenz prüfungsbedürftig'),
        epistemic_kinds=['source_explicit_paraphrase','cross_source_synthesis','editorial_interpretation','engine_evidence','unconfirmed_hypothesis'],
        counts_are_nonexclusive='Structure profiles overlap and are not disjoint opening variants.')


def annotate(refs):
    by_r={r['id']:r for r in refs}
    specs=[
        ('R002','strategic_direction','b2','b4','M01','Vorbereitung des Minderheitsangriffs; b5 erst in späterer Stellung.'),
        ('R002','target',None,'c6','M01','Mögliches späteres Angriffsziel, kein unmittelbarer Gewinn.'),
        ('R004','strategic_direction','f2','f3','M02','Bedingte Vorbereitung von e4; erst Zugrecht und Gegenspiel prüfen.'),
        ('R007','key_square',None,'d5','M06','Tatsächlich besetztes Blockadefeld vor d4.'),
        ('R007','weak_pawn',None,'d4','M06','Isolani: statische Schwäche und dynamische Funktionen gemeinsam beurteilen.'),
        ('R008','pawn_break','d4','d5','M05','Kandidat, keine Garantie des besten Zuges.'),
        ('R009','key_square',None,'d4','M05','Isolierter Bauer; Schwarz behält einen c-Bauern.'),
        ('R011','key_square',None,'c5','M07','Ein Teil des hängenden Bauernpaares.'),
        ('R011','key_square',None,'d5','M07','Zweiter Teil des Paares; Vorstoß verändert Deckungsfelder.'),
        ('R014','piece_target',None,'f5','M08','Der Läufer ist bereits vor der Bauernkette entwickelt.'),
        ('R015','pawn_break','e3','e4','M02','Weiße Zentralbesetzung als zu prüfender Zug.'),
        ('R016','potential_threat','e6','e5','M04','Schwarze Absicht nach ...Qe7; kein sofortiger schwarzer Zug, da Weiß am Zug ist.'),
        ('R018','pawn_break','f7','f5','M18','Konkreter Gegenstoß aus der Modellpartie.'),
        ('R019','strategic_direction','a6','b4','M09','Springerroute als Plan, erst nach einer weißen Antwort erneut legal prüfen.'),
        ('R020','key_square',None,'c3','M18','Vom schwarzen Bauern d4 kontrolliertes weißes Entwicklungsfeld.'),
        ('R020','key_square',None,'e3','M18','Ebenfalls durch den Keil kontrolliert.'),
        ('R021','potential_threat','e3','f2','M16','Nach geeignetem weißen Materialgriff droht exf2+; aktuell ist Weiß am Zug.'),
        ('R022','move_candidate','f2','g1','M16','Springerumwandlung mit Schach; Umwandlungsfigur explizit n.'),
        ('R023','move_candidate','d1','f3','M17','Qf3 als konkret zu prüfender Kandidat.'),
        ('R024','blocker',None,'e4','M17','Der eigene Bauer unterbricht die Diagonale.'),
        ('R025','piece_target',None,'c3','M11','Der Springer ist tatsächlich entwickelt, nicht ein künftiger Scheinzug.'),
        ('R027','key_square',None,'b4','M19','Preis von a4; schwarzes Figurenzielfeld.'),
        ('R028','key_square',None,'b5','M01','Schwarze Gegenmaßnahme ändert die Minderheitsangriffsbedingungen.'),
        ('R032','concrete_attack','g5','f6','M13','Relative Bindung an die Dame d8, keine absolute Königsfesselung.'),
        ('R035','move_candidate','c8','g4','M16','Bg4+ ist ein legaler konkreter Kandidat.'),
        ('R037','key_square',None,'c4','M15','Mobilitätsfeld des hinteren Bauern; Kontrolle neu beurteilen.'),
        ('R038','key_square',None,'f3','M15','Doppelbauernstruktur nach gxf3.'),
        ('R039','passed_pawn',None,'d5','M18','Tatsächlicher zentraler Freibauer.'),
        ('R040','strategic_direction','h3','h7','M12','Angriffsrichtung; keine Behauptung, dass ein sofortiges Rxh7 gut oder notwendig ist.'),
        ('R040','key_square',None,'h7','M12','Zu verteidigendes Angriffsziel.'),
        ('R041','pawn_break','c7','c5','M03','Schwarzer Gegenhebel gegen d4.'),
        ('R042','pawn_break','e7','e5','M04','Unmittelbarer schwarzer Zentralzug als Kandidat.'),
        ('R043','pawn_break','a2','a4','M14','Angriff auf die Bauernstütze.'),
        ('R046','strategic_direction','d8','h8','M12','Mögliche spätere Turmaktivierung auf der h-Linie; erst nach weißer Antwort neu prüfen.'),
        ('R048','concrete_attack','a4','e8','M16','Tatsächliches Zwischenschach gegen den schwarzen König.'),
    ]
    for index,(rid,kind,start,end,mid,note) in enumerate(specs,1):
        b=chess.Board(by_r[rid]['fen'])
        promotion='n' if rid=='R022' and start=='f2' else None
        legal_now=(chess.Move.from_uci(start+end+(promotion or '')) in b.legal_moves) if start else None
        by_r[rid]['annotations'].append(dict(id=f'A{index:03d}',kind=kind,from_square=start,
            to_square=end,mechanism_id=mid,label=note,display_stage='explanation_after_answer',
            promotion=promotion,legal_move_now=legal_now,
            executable_now=kind in ['move_candidate','pawn_break'] and bool(legal_now),requires_position_match=True,
            coordinate_semantics='board_coordinates_independent_of_orientation'))
    by_r['R022']['annotations'].append(dict(id=f'A{len(specs)+1:03d}',kind='numbered_sequence',
        sequence_uci=['f2g1q','d1d8'],label='Nur nach der Damenumwandlung folgt Qxd8+ ohne Schachabwehrpflicht.',
        mechanism_id='M16',display_stage='explanation_after_answer',executable_now=False,
        requires_position_match=True))
    return refs


# Each row: chapter, reference, category, mechanisms, question, correct answer,
# two distractors with specific explanations. No free-text assessment is used.
EXERCISE_INPUTS = [
 ('CH01','R001','orientation',['M08','M11'],'Was unterscheidet ...c6 von ...e6 in Bezug auf den Läufer c8?',
  '...c6 stützt d5 und lässt dem Läufer zunächst die Diagonale offen.',
  'Beide Züge sperren den Läufer auf genau dieselbe Weise ein.','c6 besetzt nicht e6; die Entwicklungswege unterscheiden sich.',
  '...c6 gewinnt den Bauern c4 sofort mit Schach.','c6 ist ein Deckungszug, kein Schlag und kein Schach.'),
 ('CH01','R001','opponent_plan',['M11'],'Was muss Weiß nach ...dxc4 gemeinsam beurteilen?',
  'Bauernrückgewinn, Entwicklung und gegnerischen Zentraldruck.',
  'Nur den schnellsten Rückgewinn; die Entwicklung kann immer warten.','Der Rückgewinn kann Tempi und Königssicherheit kosten.',
  'Das Gambit ist immer ein dauerhaftes Opfer ohne Rückgewinnchance.','Die normalen Rückgewinnwege hängen von der schwarzen Antwort ab.'),
 ('CH01','R032','threat_type',['M13'],'Warum ist die Fesselung des Springers f6 relativ?',
  'Hinter dem Springer steht die Dame, nicht der König.',
  'Der Springer darf nach den Regeln überhaupt nicht ziehen.','Eine relative Fesselung ist kein legales Zugverbot.',
  'Der Läufer greift den König unmittelbar auf e8 an.','Die dargestellte Diagonale führt über f6 nach e7/d8, nicht zum König e8.'),
 ('CH02','R002','plan_selection',['M01'],'Welche Bedingung gehört vor einen Minderheitsangriff?',
  'Das Zentrum und gegnerisches Gegenspiel müssen ausreichend kontrolliert sein.',
  'Schwarz darf keine Bauernmehrheit am Damenflügel besitzen.','Gerade die kleinere weiße Bauernzahl gibt dem Plan seinen Namen.',
  'Der Zug b4 ist unabhängig von der Figurenstellung immer vorrangig.','Drohungen und Zeitfaktoren können den Flügelplan unterbrechen.'),
 ('CH02','R004','piece_maneuver',['M02'],'Welche konkrete Funktion hat Ne2 für einen f3/e4-Aufbau?',
  'Der Springer lässt f3 für den f-Bauern frei.',
  'Ne2 garantiert unabhängig von Schwarz einen Königsangriff.','Ein Entwicklungsfeld garantiert keinen Angriff; die Bedingungen bleiben zu prüfen.',
  'Nach Ne2 kann Weiß ohne Zeitverlust sofort zwei Bauernzüge gleichzeitig spielen.','f3 und e4 brauchen getrennte Züge und gegnerische Antworten.'),
 ('CH02','R028','counterplay',['M01','M18'],'Was zeigt der schwarze Aufbau ...b5/...a5 gegen den Flügelplan?',
  'Die Hebelbedingungen verändern sich; Weiß muss die Strukturfolgen neu bewerten.',
  'Ein Minderheitsangriff gewinnt immer zwangsläufig einen Bauern c6.','Die Quelle zeigt aktive schwarze Gegenmaßnahmen und mögliche Freibauern.',
  'Die Bauernkontakte bleiben unverändert, deshalb ist keine Neubewertung nötig.','Die schwarzen Vorstöße verändern gerade die Hebel- und Abtauschbedingungen.'),
 ('CH02','R029','variant_comparison',['M01','M10'],'Warum darf der Karlsbader Minderheitsangriff nicht unverändert kopiert werden?',
  'Hier ist die Bauernstruktur symmetrisch und die c-Linie offen.',
  'Alle Abtauschvarianten besitzen dieselbe Minderheitenverteilung.','QGD und Slawisch nehmen mit unterschiedlichen Bauern zurück.',
  'In dieser Stellung gibt es überhaupt keine Türme mehr.','Die Türme sind noch vorhanden und können um die offene Linie kämpfen.'),
 ('CH02','R003','transposition',['M01'],'Welche Grundlage entscheidet über denselben strategischen Plan wie in R002?',
  'Die gleiche Stellung einschließlich Zugrecht und Rochaderechten.',
  'Die bloße Tatsache, dass beide Partien mit d4 beginnen.','Ein gemeinsamer Anfangszug belegt weder Struktur noch Plan.',
  'Die Bauernstellung allein genügt, unabhängig von Figuren und Zugrecht.','Figuren, Rechte und Zeitfaktoren können denselben Bauernplan verändern.'),
 ('CH03','R005','opponent_threat',['M18'],'Welche Absicht kann Schwarz nach ...a6 mit ...b5 verbinden?',
  'Raum am Damenflügel und Tempo gegen den Läufer c4.',
  'Sofortiges Schach durch den b-Bauern gegen g1.','Ein Bauer b5 greift a4/c4 an, nicht den König g1.',
  'Automatische Blockade des weißen Bauern d4 auf d5 durch einen Bauern b5.','Der Hebel wirkt zunächst am Flügel; die zentrale Spannung ist gesondert zu prüfen.'),
 ('CH03','R007','pawn_structure',['M05','M06'],'Welches Feld ist das zentrale Blockadefeld gegen den weißen Isolani?',
  'd5: das Feld unmittelbar vor d4.',
  'd3: das Feld hinter dem weißen Bauern.','Die Blockade gegen dessen Vorstoß liegt vor dem Bauern.',
  'e5: jeder zentrale Springerstützpunkt blockiert dadurch automatisch d4.','Ein aktiver Stützpunkt ist nicht dasselbe wie die Blockade unmittelbar vor dem Bauern.'),
 ('CH03','R008','pawn_break',['M05'],'Welche Aussage zum Kandidaten d5 ist fachlich angemessen?',
  'Er kann Linien für aktive Figuren öffnen, muss aber konkret berechnet werden.',
  'Ein Isolani darf nie vorziehen.','Dynamische Durchbrüche sind eine zentrale Ressource.',
  'd5 ist in jeder Isolanistellung automatisch der einzige richtige Zug.','Blockade, Figurenstellung und Rückschläge entscheiden.'),
 ('CH03','R009','knowledge_transfer',['M05','M06'],'Was unterscheidet diese Stellung von R034 trotz des weißen Isolani d4?',
  'Schwarz hat hier einen c-Bauern statt eines e-Bauern.',
  'Die übrigen Bauern und Abtauschmöglichkeiten spielen keine Rolle.','Die Restbauern verändern Hebel und Diagonalen.',
  'Der weiße d-Bauer ist in beiden Stellungen durch einen weißen e-Bauern gedeckt.','Gerade das Fehlen eigener Nachbarbauern macht ihn zum Isolani.'),
 ('CH03','R033','piece_exchange',['M15'],'Warum ist der Läuferrückschlag nach dem Damentausch in der Quelle wichtig?',
  'Er hält die schwarze Rochade als Entwicklungsoption verfügbar.',
  'Ein Damentausch beendet alle taktischen Möglichkeiten.','Auch ohne Damen bleiben Figuren, Linien und Königslage relevant.',
  'Der König darf nach einem eigenen Königszug trotzdem normal rochieren.','Nach einem Königszug ist das Rochaderecht verloren.'),
 ('CH03','R025','development',['M11'],'Warum wird hier Nc3 gegenüber einem kopierten Qf3-Motiv begründet?',
  'Es entwickelt eine Figur für das Zentrum; e4 blockiert die andere Diagonale.',
  'Nc3 greift den Turm a8 unmittelbar entlang f3-a8 an.','Ein Springer auf c3 erzeugt diesen Damenstrahl nicht.',
  'Qf3 hat trotz des Bauern e4 dieselbe unmittelbare Wirkung wie im e3-Beispiel.','Der Bauer e4 unterbricht genau diese Linie.'),
 ('CH03','R040','practical_plan',['M12'],'Was fehlt noch, bevor ein Opfer gegen h7 als richtig gilt?',
  'Die konkrete Berechnung der gegnerischen Verteidigungen.',
  'Nichts: Ein Turm auf h3 beweist immer ein erzwungenes Matt.','Die schwarze Verteidigung und alle Rückschläge bleiben relevant.',
  'Das Vorhandensein des Isolani reicht als Beweis jedes Opfers.','Eine Strukturbezeichnung ersetzt weder Angriffskräfte noch konkrete Berechnung.'),
 ('CH04','R014','piece_development',['M08'],'Welcher Unterschied zum frühen ...e6-Aufbau ist bereits sichtbar?',
  'Der schwarze Damenläufer steht schon außerhalb der Bauernkette.',
  'Der Läufer c8 steht immer noch unverändert auf c8.','Er steht hier auf f5.',
  'Der Läufer auf f5 kann durch spätere Zentralbauern niemals eingeschränkt werden.','Aktivität ist stellungsabhängig und kann sich verändern.'),
 ('CH04','R015','central_plan',['M02'],'Was muss Weiß bei der Zentralbesetzung e4 berücksichtigen?',
  'Aktive schwarze Figuren und spätere Zentralhebel.',
  'Schwarz kann nach e4 keine Zentralzüge mehr spielen.','Bauernbesetzung verbietet gegnerische Hebel nicht.',
  'Der Raumgewinn entscheidet die Partie sofort.','Die folgende Modellpartie zeigt umfangreiches beiderseitiges Spiel.'),
 ('CH04','R016','opponent_intention',['M04'],'Welche Absicht nennt die Quelle hinter ...Qe7?',
  'Die Vorbereitung des zentralen Hebels ...e5.',
  'Nur einen Damentausch; schwarze Zentralhebel spielen bei diesem Zug keine Rolle.','Die Quelle nennt ausdrücklich die zentrale Befreiung als Absicht.',
  'Die Dame greift d4 unmittelbar an und gewinnt den Bauern sofort.','e7 und d4 liegen nicht auf derselben Damenlinie; die Vorbereitung ist von einer Sofortdrohung zu trennen.'),
 ('CH04','R017','counterplay',['M16','M18'],'Welche Reaktion muss Weiß nach seinem h-Bauernvorstoß konkret beachten?',
  '...Nc5 mit anschließender aktiver Turmnutzung nach dxc5.',
  'h5 sperrt das Zentrum dauerhaft gegen jede weitere Linienöffnung.','Zentrale Schläge und Figurenzüge können gerade jetzt die Wirkung der Türme verändern.',
  'Der schwarze Turm bleibt unabhängig von jedem Zentralabtausch wirkungslos.','Gerade Abtäusche können seine Linie öffnen.'),
 ('CH04','R018','plan_change',['M08','M18'],'Welche Figuren aktiviert der Quellenzug ...f5 besonders?',
  'Den Turm f8 und den Läufer h7.',
  'Den bereits verschwundenen schwarzen Damenflügelbauern auf b7.','Es geht um die konkret genannten Figuren und geöffneten Linien.',
  'Nur den weißen Läufer, Schwarz erhält dabei keinerlei Aktivität.','Die Quelle erklärt den schwarzen Aktivitätsumschwung.'),
 ('CH04','R019','key_square',['M09'],'Welches Zielfeld begründet hier ...Na6?',
  'b4, das durch a4 an Bedeutung gewinnt.',
  'Na6 verhindert e4 sofort durch direkten Angriff auf e4.','Der Springer a6 kontrolliert e4 nicht.',
  'c6 ist hier das Blockadefeld unmittelbar vor dem weißen Bauern d4.','Das Feld unmittelbar vor d4 ist d5; die Quellenidee betrifft das durch a4 geschwächte b4.'),
 ('CH05','R023','tactical_move',['M17'],'Welcher bekannte Zug nutzt die freie Diagonale?',
  'Qf3.',
  'Nf3 erfüllt genau dieselbe taktische Aufgabe.','Der Springer greift a8 nicht auf einer langen Diagonale an.',
  'Qf3 gewinnt gegen jede Antwort zwingend denselben Turm ohne weitere Rechnung.','Verteidigungen und materielle Abwicklungen unterscheiden sich.'),
 ('CH05','R024','counterexample',['M17'],'Welches konkrete Detail widerlegt den unmittelbaren Angriff Qf3–a8?',
  'Der eigene Bauer auf e4 blockiert die Diagonale.',
  'Der eigene Bauer d4 liegt auf der Diagonale f3-e4-d5-c6-b7-a8.','d4 liegt nicht auf diesem Strahl.',
  'Qf3 ist hier regeltechnisch illegal, weil e4 besetzt ist.','Qf3 ist legal; seine behauptete Diagonalwirkung fehlt.'),
 ('CH05','R025','positive_transfer',['M11','M17'],'Welche Reaktion zeigt einen sinnvollen Wechsel nach dem gesperrten Motiv?',
  'Mit Nc3 entwickeln und den zentralen Raum nutzen.',
  'Die Damenidee unverändert kopieren, weil beide Eröffnungen QGA heißen.','Der andere e-Bauernstand verändert die Taktik.',
  'Die Dame muss weiter auf derselben gesperrten Diagonale nach einem unmittelbaren Turmgewinn suchen.','Das fehlende Linienmotiv wird durch das Verharren beim alten Plan nicht wiederhergestellt.'),
 ('CH05','R026','time_vs_material',['M16'],'Welcher Faktor begründet den taktischen Versuch Bxc4 in der Quelle?',
  'Der Entwicklungsvorsprung und der noch nicht gesicherte schwarze König.',
  'Das bloße Zählen des angebotenen Bauern beweist die Qualität.','Materielle Bilanz allein erfasst die Tempi nicht.',
  'Jedes Läuferopfer auf c4 ist unabhängig vom Brett gut.','Der konkrete König und die legalen Antworten sind entscheidend.'),
 ('CH06','R020','pawn_chain',['M14','M18'],'Welche weißen Entwicklungsfelder beeinflusst der schwarze Keil d4 direkt?',
  'c3 und e3.',
  'c5 und e5.','Das wären die Angriffsrichtungen eines weißen Bauern d4, nicht eines schwarzen.',
  'c4 und e4, weil ein Zentralbauer zunächst seine eigene Reihe kontrolliert.','Bauern kontrollieren die beiden diagonal davorliegenden Felder.'),
 ('CH06','R021','threat_response',['M16'],'Welche bekannte Korrektur entfernt den gefährlichen Bauern?',
  'fxe3 statt Bxb4.',
  'Bxb4 ist allein wegen des Läuferwerts zwingend richtig.','Das ignoriert ...exf2+.',
  'Ein Bauernschach ist grundsätzlich weniger dringend als Materialgewinn.','Schachgebote erzwingen konkrete Reaktionen.'),
 ('CH06','R022','promotion',['M16'],'Welche Umwandlung gibt hier gegen Ke2 Schach?',
  'fxg1=N+.',
  'fxg1=Q gibt hier dasselbe Schach gegen e2.','Die Dame g1 greift e2 in dieser Stellung nicht an.',
  'fxg1=R+ hat hier dieselbe Schachwirkung wie die Springerumwandlung.','Ein Turm auf g1 greift den König e2 nicht an.'),
 ('CH06','R035','forcing_tempo',['M16'],'Welcher bereits vorhandene Vergleichszug verbindet Schach mit Damenangriff?',
  'Bg4+.',
  'Bg4+ ist nur Schach und kann nach einer Königsreaktion keinen Angriff auf d1 erzeugen.','Der Königsrückzug kann gerade die Diagonale zur Dame freigeben.',
  'Ein ruhiger Läuferzug ohne Schach erzwingt dieselbe Königsreaktion.','Ohne Schach besteht die gleiche Reaktionspflicht nicht.'),
 ('CH06','R022','counterexample_sequence',['M16','M17'],'Was darf Weiß nach der Damenumwandlung im Unterschied zur Springerumwandlung tun?',
  'Mit Qxd8+ ein eigenes Schach spielen, weil die neue Dame kein Schach gibt.',
  'Nach der Springerumwandlung das Schach durch einen sachfremden Damenraub ignorieren.','Ein bestehendes Schach muss abgewehrt werden.',
  'Qxd8+ ist nach beiden Umwandlungen legal, weil Gegenschach jedes andere Schach automatisch aufhebt.','Der Damenzug entfernt das Schach des Springers g1 gegen e2 nicht.'),
 ('CH03','R011','hanging_pawns',['M07'],'Welche Bewertung des schwarzen c5/d5-Paares ist angemessen?',
  'Es besitzt Dynamik und Deckungsbedarf; Vorstoß und Vereinfachung sind konkret zu beurteilen.',
  'Zwei Bauern nebeneinander sind immer hängende Bauern und immer verloren.','Verbindung zu anderen Bauern und konkrete Stellung unterscheiden die Strukturen.',
  'Ein Bauernvorstoß kann niemals ein schwaches Feld hinterlassen.','Die zuvor kontrollierten Felder können nach dem Vorstoß nutzbar werden.'),
 ('CH03','R037','structure_transition',['M15'],'Was hat bxc3 an der bisherigen Isolanistellung verändert?',
  'Ein eigener c3-Bauer stützt d4; die Struktur ist neu zu beurteilen.',
  'd4 bleibt definitionsgemäß isoliert, weil die Eröffnung denselben Namen trägt.','Die Definition hängt vom aktuellen Bauernbestand ab.',
  'Erst c4 verändert die Definition; ein Bauer auf c3 zählt noch nicht als benachbarter Bauer.','Bereits der Bauer c3 liegt auf der Nachbarlinie und kontrolliert d4.'),
 ('CH04','R038','static_dynamic',['M10','M15'],'Welche gemeinsame Bewertung ist hier erforderlich?',
  'Doppelbauern, Läuferaktivität, offene Linien und Königssicherheit zusammen prüfen.',
  'Doppelbauern beweisen ohne weitere Betrachtung einen verlorenen Stand.','Die Quelle behandelt aktive Gegenwerte und konkrete Figuren.',
  'Eine halboffene Linie bedeutet, dass es keine Bauern dieser Datei mehr gibt.','Bei einer halboffenen Linie fehlt nur auf einer Seite ein eigener Bauer.'),
 ('CH06','R020','piece_coordination',['M18'],'Warum ist die Wirkung des Läufers g2 auf der langen Diagonale noch teilweise latent?',
  'Der eigene Springer f3 steht auf seiner Diagonale.',
  'Der schwarze Bauer d4 blockiert unmittelbar die Diagonale g2–a8.','d4 liegt nicht auf der Diagonale g2–f3–e4–d5–c6–b7–a8.',
  'Bg2 greift d5 bereits unmittelbar an; der eigene Springer f3 spielt dabei keine Rolle.','Die eigene Figur f3 unterbricht die tatsächliche Wirkung des Läufers.'),
 ('CH03','R012','colour_reversed_transfer',['M05','M06'],'Welche Übertragung vom weißen zum schwarzen Isolani ist zulässig?',
  'Aktivität gegen Blockade als Strukturfrage übertragen, konkrete Züge und Tempi neu prüfen.',
  'Die komplette weiße Zugfolge unverändert mit Schwarz ausführen.','Farben, Zugrecht, Felder und konkrete Gegnerzüge unterscheiden sich.',
  'Ein schwarzer isolierter d-Bauer kann prinzipiell keine dynamische Wirkung haben.','Raum und mögliche Durchbrüche sind farbunabhängige Grundideen mit konkreten Grenzen.'),
]


def make_exercises(refs):
    by_r={r['id']:r for r in refs}
    reuse={22:'X02',23:'X07',27:'X03',28:'X04',29:'X06'}
    extra={7:['R002'],8:['R002'],12:['R034'],24:['R024'],35:['R007']}
    result=[]
    for n,row in enumerate(EXERCISE_INPUTS,1):
        ch,rid,kind,mids,prompt,answer,bad1,why1,bad2,why2=row
        r=by_r[rid]
        options=[(answer,True,'Die Aussage folgt aus der angegebenen Stellung und Quellenpassage.'),
                 (bad1,False,why1),(bad2,False,why2)]
        shift=n%3
        options=options[shift:]+options[:shift]
        formatted=[dict(id=chr(65+i),text=t,correct=ok,feedback=why) for i,(t,ok,why) in enumerate(options)]
        result.append(dict(id=f'UE{n:03d}',existing_chapter_id=ch,reference_position_id=rid,
            comparison_reference_ids=extra.get(n,[]),mechanism_ids=mids,
            learning_objective=f'{kind}: {answer}',prompt=prompt,format='single_choice',
            free_text_required=False,options=formatted,
            solution=dict(correct_option_ids=[o['id'] for o in formatted if o['correct']],rationale=answer),
            alternative_solutions=[],alternative_solution_scope='This is an assertion-selection task, not a claim that all other legal chess moves are wrong.',
            source_refs=r['source_refs'],fen=r['fen'],
            existing_exercise_id=reuse.get(n),decision='reuse_and_contextualize' if n in reuse else 'new_candidate',
            transfer_status='known_position_retrieval' if n in reuse or r['origin']=='existing_course_position' else 'candidate_only_not_unseen_by_default',
            exposure_rule='Hide annotations and solutions during assessment; never reuse an explained position as evidence of unknown-position transfer.',
            implementation_status='not_implemented_ap02_editorial_candidate',
            validation_status='source_linked_legal_position_answer_semantics_need_release_review'))
    extras=[
        dict(id='UE036',existing_chapter_id='CH03',reference_position_id='R045',format='guided_board_sequence',
             mechanism_ids=['M10','M12'],learning_objective='Eine belegte Turmüberführung mit vorgegebenen gegnerischen Antworten ausführen.',
             prompt='Führe die gezeigte Quellenroute Ra3–h3 aus. Die gegnerischen Antworten sind vorgegeben.',
             solution=dict(accepted_sequence_uci=['a1a3','c8b7','a3h3','d5f6'],learner_move_indices=[0,2],
                           rationale='Der Turm erreicht die dritte Reihe und dann die h-Linie; Schwarz führt einen Springer zur Verteidigung zurück.'),
             alternative_solutions=[],alternative_solution_scope='Sequenzabruf mit vorgegebener Route; keine Bestzugaufgabe und keine Ablehnung anderer spielbarer Pläne.'),
        dict(id='UE037',existing_chapter_id='CH04',reference_position_id='R019',format='square_select',
             mechanism_ids=['M09'],learning_objective='Ein strategisches Springerzielfeld an der konkreten Stellung markieren.',
             prompt='Markiere das in der Quelle begründete Zielfeld für den Springer a6.',
             solution=dict(accepted_squares=['b4'],rationale='a4 hat b4 als mögliches Einbruchsfeld freigegeben.'),
             alternative_solutions=[],alternative_solution_scope='Ein Quellenzielfeld, keine Behauptung, dass alle anderen Springerzüge schlecht sind.'),
        dict(id='UE038',existing_chapter_id='CH01',reference_position_id='R032',format='arrow_select',
             mechanism_ids=['M13'],learning_objective='Die relative Fesselung geometrisch korrekt am Brett identifizieren.',
             prompt='Wähle den Pfeil des Läufers zur gebundenen Figur.',
             solution=dict(accepted_arrows=[dict(from_square='g5',to_square='f6')],rationale='Der Springer f6 steht vor der Dame d8 auf der Läuferdiagonale.'),
             alternative_solutions=[],alternative_solution_scope='Geometrische Markierung, keine Zugabgabe.'),
    ]
    for ex in extras:
        r=by_r[ex['reference_position_id']]
        ex.update(source_refs=r['source_refs'],fen=r['fen'],free_text_required=False,
            comparison_reference_ids=[],existing_exercise_id=None,decision='new_candidate',
            transfer_status='candidate_only_not_unseen_by_default',
            exposure_rule='Hide annotations before answer; this position is not intrinsically unknown.',
            implementation_status='requires_future_ap03_assessment_contract_not_implemented',
            validation_status='legal_reference_source_linked_release_review_pending')
        result.append(ex)
    objective_by_chapter={'CH01':'O01','CH02':'O02','CH03':'O03','CH04':'O04','CH05':'O06','CH06':'O07'}
    for ex in result:
        ex['side_to_move']=by_r[ex['reference_position_id']]['side_to_move']
        ex['learner_perspective']={'UE027':'white','UE028':'black','UE029':'black','UE030':'white',
                                  'UE036':'white','UE037':'black','UE038':'white'}.get(ex['id'],'both')
        ex['existing_objective_id']=('O05' if ex['reference_position_id']=='R020' else 'O09' if ex['reference_position_id']=='R024'
                                    else 'O08' if ex['reference_position_id']=='R035' else objective_by_chapter[ex['existing_chapter_id']])
        if ex['id']=='UE025':
            ex['validation_status']='hold_for_editorial_review_due_to_EV06'
    return result


VARIANT_INPUTS = [
 ('QG_START','Gemeinsamer Damengambiteinstieg',['P15']),
 ('QGD_EXCHANGE_NF3','QGD-Abtausch mit Nf3',['P01','P11']),
 ('QGD_EXCHANGE_NE2','QGD-Abtausch mit Ne2/f3/e4',[]),
 ('QGD_EXCHANGE_BF4','QGD-Abtausch mit Bf4',[]),
 ('QGA_CLASSICAL','QGA: reguläres e3/Nf3',['P02']),
 ('QGA_NF3_ORDER','QGA: frühes Nf3 mit späterem e3',['P14']),
 ('QGA_CLASSICAL_A4','QGA: klassischer Aufbau mit a4',[]),
 ('QGA_IQP_EPAWN','QGA: Isolani nach ...cxd4',[]),
 ('QGA_E3_E5','QGA: 3.e3 e5',[]),
 ('QGA_E3_PAWN_HOLD','QGA: 3.e3 und frühes ...b5',['P05','P12','P13']),
 ('QGA_E4_B5','QGA: 3.e4 b5 / Zaltsman-Struktur',['P10']),
 ('QGA_E4_E5','QGA: 3.e4 e5',[]),
 ('QGA_E4_NC6','QGA: 3.e4 Nc6',[]),
 ('QGA_E4_NF6','QGA: 3.e4 Nf6',[]),
 ('QGA_SYMMETRIC','QGA: zentral symmetrisierter Damentausch',[]),
 ('QGA_EARLY_A6','QGA: frühes ...a6/...b5',[]),
 ('QGA_EARLY_NC3','QGA: frühes Nc3',[]),
 ('QGA_RUBINSTEIN','QGA: Rubinstein-System',[]),
 ('SLAV_E3','Slawisch: a4/Bf5/e3',['P03']),
 ('SLAV_NE5','Slawisch: 6.Ne5',[]),
 ('SLAV_NA6','Slawisch: 5...Na6',[]),
 ('SLAV_EXCHANGE','Slawische Abtauschvariante',[]),
 ('ALBIN_NORMAL','Albin: Nf3/g3',['P04']),
 ('ALBIN_LASKER','Albin: Lasker-Motiv und Gegenbeispiele',['P06','P07','P08','P09']),
 ('TARRASCH','Tarrasch-Verteidigung',[]),
 ('SEMI_TARRASCH','Halb-Tarrasch',[]),
 ('QGD_TARTAKOWER','Tartakower-Struktur',[]),
 ('QGD_ORTHODOX','Orthodoxes QGD ohne frühen Abtausch',[]),
 ('QGD_LASKER','QGD-Lasker-Verteidigung',[]),
 ('RAGOZIN','Ragosin',[]),('VIENNA','Wiener Variante',[]),
 ('CAMBRIDGE_SPRINGS','Cambridge-Springs',[]),('WESTPHALIA','Westphalia',[]),
 ('CAPABLANCA','Capablanca-System',[]),('ANTI_TARTAKOWER','Anti-Tartakower',[]),
 ('CHIGORIN','Chigorin',[]),('KERES_2BF5','2...Bf5',[]),
 ('SYMMETRICAL_2C5','Symmetrische Verteidigung 2...c5',[]),
 ('SEMI_SLAV','Halbslawisch',[]),('MERAN','Meraner',[]),
 ('BOTVINNIK','Botwinnik-System',[]),('MOSCOW','Moskauer Variante',[]),
 ('ANTI_MERAN','Anti-Meraner',[]),('CATALAN','Katalanisch',[]),
]


def make_matrix(refs, mechanisms):
    variants=[dict(id=v,name=n,existing_path_ids=p,
        scope='orientation_only' if v=='QG_START' else 'existing_course' if p else 'additional_or_structural_comparison') for v,n,p in VARIANT_INPUTS]
    characteristic={('QGD_EXCHANGE_NF3','M01'),('QGD_EXCHANGE_NF3','M10'),
        ('QGA_CLASSICAL','M03'),('QGA_CLASSICAL','M11'),('QGA_NF3_ORDER','M03'),
        ('QGA_IQP_EPAWN','M05'),('QGA_IQP_EPAWN','M06'),('QGA_IQP_EPAWN','M09'),
        ('QGA_E3_E5','M04'),('SLAV_E3','M08'),('SLAV_E3','M11'),
        ('ALBIN_LASKER','M16'),('QGA_E3_PAWN_HOLD','M17')}
    assignments=[]
    for v in variants:
        for m in mechanisms:
            evidence=[r for r in refs if r['variant_id']==v['id'] and m['id'] in r['mechanism_ids']]
            if v['id']=='QG_START':
                evidence=[]
            relation=('characteristic' if (v['id'],m['id']) in characteristic else 'situational') if evidence else 'insufficiently_investigated'
            if v['id']=='SLAV_EXCHANGE' and m['id']=='M01':
                relation='not_characteristic'
                evidence=[r for r in refs if r['id']=='R029']
            assignments.append(dict(variant_id=v['id'],mechanism_id=m['id'],relationship=relation,
                reference_position_ids=[r['id'] for r in evidence],
                source_refs=[c for r in evidence for c in r['source_refs']],
                assessment_basis='Source statements and bounded examples; no game-frequency estimate.',
                origin='editorial_structural_transfer' if any(r['origin']=='editorial_reconstruction' for r in evidence) else 'passage_and_position',
                limitation=m['transfer_limits'][0] if evidence else 'No positive association without a concrete position and substantive source passage; chapter titles are not enough.'))
    comparisons=[
        dict(id='VG01',kind='transposition',references=['R002','R003'],mechanisms=['M01','M10'],same_position=True,
             conclusion='Same position key; separate histories and context remain stored.'),
        dict(id='VG02',kind='transposition',references=['R005','R006'],mechanisms=['M03','M11'],same_position=True,
             conclusion='Same end position; earlier response options differ.'),
        dict(id='VG03',kind='similar_structure_different_conditions',references=['R009','R034'],mechanisms=['M05','M06'],same_position=False,
             conclusion='Opponent retains c-pawn versus e-pawn; do not transfer the exact d5 calculation.'),
        dict(id='VG04',kind='invalid_transfer',references=['R023','R024'],mechanisms=['M17'],same_position=False,
             conclusion='e4 blocks the diagonal that is free with e3.'),
        dict(id='VG05',kind='different_structure_same_label',references=['R002','R029'],mechanisms=['M01','M10'],same_position=False,
             conclusion='QGD and Slav exchanges do not create the same pawn majority or half-open files.'),
        dict(id='VG06',kind='colour_reversed_concept',references=['R007','R012'],mechanisms=['M05','M06'],same_position=False,
             conclusion='Activity versus blockade transfers as a conditional concept, not a mirrored forced line.'),
        dict(id='VG07',kind='similar_move_different_function',references=['R014','R027','R043'],mechanisms=['M14','M19'],same_position=False,
             conclusion='a4 attacks/prohibits stable support with different development and b4-square consequences.'),
        dict(id='VG08',kind='same_structure_different_plan',references=['R002','R004','R028'],mechanisms=['M01','M02','M18'],same_position=False,
             conclusion='Minority attack, Ne2 central build-up and black ...b5/...a5 require separate conditions.'),
        dict(id='VG09',kind='structural_transition',references=['R007','R037'],mechanisms=['M05','M15'],same_position=False,
             conclusion='bxc3 changes the pawn definition; the isolani label no longer describes the resulting duo.'),
    ]
    return dict(variants=variants,relationship_labels=dict(characteristic='Charakteristisch laut Struktur/Quelle',
        regularly_occurring='Regelmäßig laut belegter Quelle; hier keine empirische Häufigkeit erhoben',
        situational='An der konkreten Referenzstellung bedingt anwendbar',not_characteristic='Konkrete Struktur spricht gegen den benannten charakteristischen Plan',
        insufficiently_investigated='Noch nicht ausreichend untersucht'),assignments=assignments,comparisons=comparisons,
        no_frequency_claim=True)


def make_sources(ap01):
    sources=[]
    analyzed_pages={
        'N01':list(range(1,17)),
        'N02':[1,2,3,6,9,10,11,17,18,19,20,21,22,23,24,25,26],
        'N03':list(range(1,18)), 'N04':list(range(2,16)),
        'N05':list(range(1,16)), 'N06':[2,3,4,5,6,7,8,9,10],
        'N07':list(range(2,22)),
        'N08':list(range(1,21))+list(range(39,55))+list(range(61,65)),
        'N09':[1,2,3,4,13,14,15,16,17],
    }
    topics={
        'N01':['QGA 3.e4','Entwicklung gegen Bauerngewinn','Zentraler Freibauer','König im Zentrum'],
        'N02':['Karlsbad','Damenläufer','Minderheitsangriff und Gegenmaßnahmen','Alternative schwarze Repertoirewahl'],
        'N03':['QGA 3.e3 e5','Aktives Bd6','Damentausch','c-/e-Restbauer'],
        'N04':['Isolani','Hängende Bauern','Karlsbad','Bauernübergänge','Seltene Antworten'],
        'N05':['Slawisch e3/Ne5/Na6','Läuferaktivität','Zentralhebel','Gegenspiel'],
        'N06':['Zugzweck','Zeitpunkt','Damenbauernspiele ohne frühes c4'],
        'N07':['2...c5','2...Bf5','Variantenübersicht'],
        'N08':['Isolani','Blockade','Figurenabtausch','Springerfelder','c-Linie','Dynamischer Königsangriff','QGA-Zentralvarianten'],
        'N09':['Inhaltsgleiches Dlugy-Leseprobenmaterial'],
    }
    for source in ap01['new_pdf_sources']:
        p=ROOT/source['path']
        assert digest(p)==source['sha256'], f'AP01 source changed: {p}'
        sources.append(dict(source))
    sources += [
        dict(id='N08',path='docs/openings/damengambit/Easy Guide to the Queens Gambit Accepted (Cadogan Chess Books).pdf',
            title='Easy Guide to the Queen’s Gambit Accepted',authors=['Graeme Buckley'],publication_year=1998,
            publisher='Cadogan / Gambit',pdf_pages=65,available_content='Scanned book including printed pages to 125; mostly two book pages per PDF sheet.',
            limitations=['OCR corrupts figurines and columns; selected move sequences are separately replayed and visually checked.','Not every theoretical subline has received a new engine or editorial review.'],
            intended_chapters=['CH01','CH03','CH05']),
        dict(id='N09',path='docs/openings/damengambit/The-Queens-Gambit-Accepted-2nd-Edition-A-Modern-Counterattack-in-an-Ancient-Opening-Max-Dlugy_chessmarket.pdf',
            title='The Queen’s Gambit Accepted: A Modern Counterattack in an Ancient Opening',authors=['Max Dlugy'],publication_year=2024,
            publisher='Russell Enterprises',pdf_pages=17,available_content='Image copy of the same 17-page second-edition excerpt as N03, not the complete book.',
            duplicate_of='N03',same_work_and_edition=True,duplication_evidence='Same title, contents, Quiet Line pages 79–83 and final partial page; checked by OCR and visual title page.',
            limitations=['Technical PDF title names a bookseller, not the author.','No independent corroboration and no extra missing chapters.'],intended_chapters=['CH03']),
    ]
    for s in sources:
        p=ROOT/s['path'];s.update(bytes=p.stat().st_size,sha256=digest(p),document_type='pdf',
            work_id=s.get('duplicate_of',s['id']),strategic_topics=topics[s['id']],
            analyzed_pdf_pages=analyzed_pages[s['id']],
            processing_status='duplicate_content_verified' if s['id']=='N09' else 'methodological_sections_analyzed' if s['id']=='N06' else 'relevant_passages_analyzed',
            analysis_scope='Selected substantive passages only; extraction or OCR of every page does not mean full theoretical validation.',
            text_access='tesseract_ocr' if s['id'] in ['N02','N08','N09'] else 'native_pdf_text',
            new_since_ap01=s['id'] in ['N08','N09'],
            ap01_gap_refs=[e['id'] for ch in ap01['lessons'] if ch['id'] in s.get('intended_chapters',[]) for e in ch['required_extensions']],
            usage='Original paraphrases and factual moves only; no permission for wholesale republication is inferred.',
            independently_reviewed=False)
    for s in ap01['existing_sources']:
        row=dict(s)
        row.update(authors=[s.get('author')] if s.get('author') else [],document_type='transcript' if s['id'].startswith('T') else 'catalog' if s['id'] in ['S01','S11'] else 'legacy_reference',
            path=s.get('uri'),processing_status='relevant_passages_crosschecked' if s['id'].startswith('T') else 'inherited_reference_not_reaccessed',
            strategic_topics=[s.get('locator','')],analysis_scope='AP01 source record and local content; external websites not newly fetched.',work_id=s['id'])
        p=ROOT/s['uri']
        if p.is_file():row.update(sha256=digest(p),bytes=p.stat().st_size)
        sources.append(row)
    sources.append(dict(id='K00',path=str(BASELINE.relative_to(ROOT)),sha256=digest(BASELINE),document_type='course_baseline',
        title='Damengambit-Kurs 0.2.2',authors=['Chess project'],publication_year=2026,
        processing_status='ap01_baseline_preserved_and_crosschecked',work_id='K00',strategic_topics=['Existing paths, claims, exercises and evidence'],
        available_content='94 positions, 95 edges, 15 paths, 8 exercises; source claims are not independent book evidence.'))
    known={s['path'] for s in sources}
    related=sorted(p for p in OUT.rglob('*') if p.is_file() and not p.name.startswith('AP02_'))
    internal=[]
    for p in related:
        rel=str(p.relative_to(ROOT))
        if rel in known:continue
        internal.append(dict(id=f'I{len(internal)+1:03d}',path=rel,sha256=digest(p),bytes=p.stat().st_size,
            title=p.name,authors=['Chess project'],publication_year=2026,document_type='internal_'+p.suffix.lstrip('.'),
            processing_status='role_and_provenance_classified',work_id='damengambit_internal_version_history',
            strategic_topics=['Course history, audit, research or validation evidence'],
            relevance='Historical/internal material, not an additional independent authored chess source.',
            ap01_gap_refs=['GLOBAL-A','GLOBAL-E']))
    sources+=internal
    return dict(sources=sources,scope='All input files recursively in the Damengambit folder, plus the referenced transcripts/course/legacy source catalog. Generated AP02 outputs excluded from source counts.',
        duplicate_groups=[dict(work_id='N03',source_ids=['N03','N09'],relation='same_work_same_edition_same_excerpt_different_pdf_encoding')],
        source_count_semantics='Files, independent works, historical records and inherited external references are reported separately.',
        missing_fulltext_notes=['Most non-QGA/non-Slav variant chapters appear only in tables of contents.','Albin regular continuation/model game remains insufficiently sourced locally.'])


DISAGREEMENTS = [
 dict(id='D01',kind='different_repertoire_recommendations',source_refs=[cite('N03',[13,14],'79–80'),cite('N08',[61],'118–119')],
      reference_ids=['R009'],issue='After 3.e3 e5 4.Bxc4 exd4 5.exd4 Dlugy emphasizes ...Bd6; Buckley examines ...Bb4+ as the main continuation.',
      resolution='Keep both as authored alternatives; age and repertoire aims differ. No unique mandatory bishop square is inferred.',status='alternatives_preserved_quality_review_open'),
 dict(id='D02',kind='genuine_evaluation_disagreement',source_refs=[cite('N04',[14,15],'17–18'),cite('N07',[10,11],'10–11')],
      reference_ids=['R036','R047'],issue='Konikowski/Bekemann present 2...c5 as playable with equalizing chances after accurate decisions; Kornev judges the early symmetry unfavourably for Black.',
      resolution='Both reach R047, then N04 treats 7.Nb3 while N07 prefers 7.g3. Compare branches rather than voting by source count; EV10 at R036 does not settle the entire opening.',status='unresolved_opening_level_evaluation'),
 dict(id='D03',kind='source_overgeneralization_already_corrected_in_course',source_refs=[cite('T01',anchor='rook on A8'),cite('K00',anchor='C05/P05/P12')],
      reference_ids=['R023','R024'],issue='Transcript wording suggests an unavoidable rook loss after Qf3; the course already distinguishes ...Nc6 and ...a6 and the e4 blocker.',
      resolution='Retain the course’s scoped material-advantage statement and recheck concrete candidates; no new course correction under the same version.',status='context_resolved'),
 dict(id='D04',kind='different_structures_not_a_contradiction',source_refs=[cite('N03',[13,14],'79–80'),cite('N08',[48,52,61],'92,100,118')],
      reference_ids=['R009','R034'],issue='Both positions contain a white isolani d4, but the black surviving c-/e-pawn differs.',
      resolution='Separate structure subprofiles and move-order contexts. Do not copy the same d5 calculation.',status='context_resolved'),
 dict(id='D05',kind='repertoire_style_preference',source_refs=[cite('N01',[5],'134'),cite('N08',[54],'104')],
      reference_ids=['R005','R025','R040'],issue='Lemos selects an ambitious white 3.e4 repertoire; Buckley allows classical choices and explicitly expresses personal reservations about early ...cxd4 IQP play.',
      resolution='Distinguish objective claims from chosen repertoire and personal taste. Both perspectives enrich the course without forced agreement.',status='style_difference_preserved'),
 dict(id='D06',kind='misleading_file_or_page_metadata',source_refs=[cite('N01',[5,6],'134–135'),cite('N09',[1,13,17],'79–83')],
      reference_ids=['R025'],issue='Lemos running header sometimes says Chigorin despite QGA moves; the second Dlugy PDF is not a full book despite its long filename.',
      resolution='Use actual moves/pages and bibliographic work identities; deduplicate N03/N09.',status='metadata_resolved'),
]

OPEN_QUESTIONS = [
 dict(id='F01',priority='P1',chapters=['CH06'],question='What independently sourced regular continuation and full model game should extend P04 after 6.Bg2?',
      reason='Local substantive new material is concentrated on QGA/Slav; Albin PDFs mostly provide chapter listings.',blocks=['Regular Albin repertoire recommendation','Complete regular Albin model-game lesson']),
 dict(id='F02',priority='P1',chapters=['CH02'],question='Which complete model game matches the chosen ...Be7/Nf3 Karlsbad core and the Ne2 comparison?',
      reason='Rodi sample supplies alternative analysis but its selected-games section starts outside the available excerpt.',blocks=['Claim of a complete source-matched Karlsbad model-game lesson']),
 dict(id='F03',priority='P2',chapters=['CH01'],question='Which additional systems should actually enter the bounded course rather than remain in the comparison catalog?',
      reason='Most additional variant chapters are absent from the available excerpts.',blocks=['Comprehensive repertoire claim','New independent lessons for unresearched systems']),
 dict(id='F04',priority='P2',chapters=['CH03'],question='How should the current quality of the two authored early ...e5 bishop choices be reviewed?',
      reason='D01 preserves differing repertoire recommendations; bounded tactical checks do not prove opening completeness.',blocks=['Unique compulsory bishop-placement claim']),
 dict(id='F05',priority='P2',chapters=['CH01'],question='Can the source disagreement on the full 2...c5 system be resolved with a deeper branch-specific analysis?',
      reason='D02 is a real evaluation difference with distinct follow-up branches.',blocks=['Opening-wide verdict for 2...c5']),
 dict(id='F06',priority='P1',chapters=['CH01','CH02','CH03','CH04','CH05','CH06'],question='Which editor will perform the independent chess and answer-semantics release review?',
      reason='AP02 is an AI-assisted editorial extraction; legal replay and engine scores do not review pedagogy.',blocks=['Production publication']),
 dict(id='F07',priority='P1',chapters=['CH02','CH03','CH04','CH06'],question='Which new comparison positions will be held back from teaching and reused only with tracked exposure?',
      reason='Current references are intentionally documented here and are not intrinsically unknown to the learner.',blocks=['Measured transfer claim']),
]
DISAGREEMENTS.append(dict(id='D07',kind='source_illustration_vs_engine_candidate_quality',
    source_refs=[cite('N01',[8],'137')],reference_ids=['R026'],
    issue='Lemos illustrates 13.Bxc4 as an imaginative attacking try. Fresh bounded engine comparisons prefer another move and do not support teaching Bxc4 as a uniquely correct solution.',
    resolution='Keep it as a sourced game event and conditional explanation, withhold UE025 from release, and retain the original independent search evidence.',
    status='editorial_quality_decision_open',engine_evidence_ids=['EV06']))
OPEN_QUESTIONS.extend([
 dict(id='F08',priority='P1',chapters=['CH03','CH05'],question='Should 13.Bxc4 be retained only as a historical illustrative attempt or converted into a critical-comparison example?',
      reason='EV06 at eight million nodes reports materially worse candidate quality than the free-search alternative; numerical loss stability is also outside the stated tolerance.',
      blocks=['UE025 release','Claim that Bxc4 is uniquely correct']),
 dict(id='F09',priority='P2',chapters=['CH02','CH03'],question='Which additional complete games should cover the mechanisms without a source-matched game in this package, especially minority attack and hanging pawns?',
      reason='Mechanism source profiles and reconstructed positions do not substitute for a complete played-game record.',blocks=['Complete model-game coverage of every mechanism']),
])

# German editorial wording is shared by the human report and exchange records.
disagreement_text={
 'D01':('Nach 3.e3 e5 4.Bxc4 exd4 5.exd4 betont Dlugy ...Bd6; Buckley untersucht hauptsächlich ...Bb4+.',
        'Beide Autorenalternativen erhalten. Zeitstand und Repertoireziel unterscheiden sich; kein zwingendes einziges Läuferfeld ableiten.'),
 'D02':('Konikowski/Bekemann stellen 2...c5 bei genauer Fortsetzung als spielbar mit Ausgleichschancen dar; Kornev beurteilt die frühe Symmetrie für Schwarz ungünstig.',
        'Beide erreichen R047. Danach untersucht N04 7.Nb3, N07 bevorzugt 7.g3. Die Abzweigungen getrennt prüfen; EV10 in R036 entscheidet nicht die ganze Eröffnung.'),
 'D03':('Die Transkriptformulierung legt nach Qf3 einen unvermeidlichen Turmverlust nahe. Der bestehende Kurs unterscheidet bereits ...Nc6, ...a6 und den Blockadebauern e4.',
        'Die eingegrenzte Kursaussage zum Materialvorteil erhalten. Keine ungeprüfte pauschale Turmgewinnbehauptung übernehmen.'),
 'D04':('In beiden Stellungen steht ein weißer Isolani auf d4; Schwarz behält aber einen c- beziehungsweise e-Bauern.',
        'Getrennte Strukturunterprofile und Zugfolgenkontexte. Die konkrete d5-Berechnung nicht automatisch übertragen.'),
 'D05':('Lemos wählt ein ambitioniertes weißes 3.e4-Repertoire. Buckley behandelt klassische Möglichkeiten und nennt persönliche Vorbehalte gegen frühes ...cxd4 mit Isolanispiel.',
        'Objektive Behauptung, Repertoirewahl und Geschmack unterscheiden. Perspektiven erhalten, ohne künstlichen Konsens zu erzwingen.'),
 'D06':('Der Lemos-Seitenkopf nennt stellenweise Chigorin trotz QGA-Inhalt. Die zweite Dlugy-Datei ist trotz langem Dateinamen kein Vollbuch.',
        'Tatsächliche Zugfolge, Seiteninhalt und Werkidentität verwenden; N03/N09 deduplizieren.'),
 'D07':('Lemos zeigt 13.Bxc4 als anschaulichen Angriffsversuch. Die neue begrenzte Engineprüfung bevorzugt eine andere Fortsetzung und stützt keine eindeutige richtige Zuglösung Bxc4.',
        'Als tatsächliches Partieereignis mit eingeschränkter Erklärung erhalten; UE025 bis zur fachlichen Entscheidung sperren und unabhängige Suchbelege behalten.'),
}
for _record in DISAGREEMENTS:
    _record['issue'],_record['resolution']=disagreement_text[_record['id']]
question_text={
 'F01':('Welche unabhängig belegte reguläre Fortsetzung und vollständige Modellpartie soll P04 nach 6.Bg2 ergänzen?',
        'Die neuen fachlichen Quellen behandeln vorwiegend QGA und Slawisch; Albin steht in den PDFs hauptsächlich im Inhaltsverzeichnis.',
        ['Reguläre Albin-Repertoireempfehlung','Vollständige reguläre Albin-Modellpartie']),
 'F02':('Welche vollständige Modellpartie passt zur gewählten Karlsbader ...Be7/Nf3-Kernlinie und zum Ne2-Vergleich?',
        'Der Rodi-Auszug enthält alternative Analysen, aber nicht den Abschnitt mit ausgewählten Partien.',
        ['Vollständige quellenpassende Karlsbader Modellpartienlektion']),
 'F03':('Welche zusätzlichen Systeme sollen tatsächlich in den begrenzten Kurs aufgenommen werden?',
        'Die meisten zusätzlichen Variantenkapitel fehlen in den vorliegenden Auszügen.',
        ['Vollständigkeitsanspruch eines Repertoires','Neue eigenständige Lektionen für unzureichend untersuchte Systeme']),
 'F04':('Wie soll die heutige Qualität der beiden Autorenempfehlungen zur frühen ...e5-Linie geprüft werden?',
        'D01 erhält unterschiedliche Repertoireentscheidungen; lokale Taktikprüfungen bestätigen keine vollständige Eröffnungstheorie.',
        ['Behauptung eines einzig zwingenden Läuferfelds']),
 'F05':('Lässt sich der Bewertungsunterschied zur gesamten 2...c5-Verteidigung durch vertieften Variantenvergleich auflösen?',
        'D02 enthält einen echten Bewertungsunterschied bei unterschiedlichen Folgeentscheidungen.',
        ['Eröffnungsweites Urteil zu 2...c5']),
 'F06':('Wer führt das unabhängige fachliche und didaktische Freigabereview durch?',
        'AP02 ist eine KI-gestützte redaktionelle Extraktion. Legalität und Enginewerte prüfen keine Antwortsemantik oder Lernwirkung.',
        ['Produktive Veröffentlichung']),
 'F07':('Welche neuen Vergleichsstellungen bleiben von der Theorie getrennt und werden mit Expositionsnachweis geprüft?',
        'Die dokumentierten Referenzen sind nicht allein durch eine neue ID unbekannte Stellungen.',
        ['Behauptung gemessenen Wissenstransfers']),
 'F08':('Soll 13.Bxc4 nur als historischer Angriffsversuch bleiben oder ein kritisches Vergleichsbeispiel werden?',
        'EV06 zeigt bei acht Millionen Knoten einen deutlichen Abstand zur freien Suche; auch die numerische Stabilitätsgrenze wird verfehlt.',
        ['Freigabe UE025','Behauptung einer eindeutigen richtigen Lösung Bxc4']),
 'F09':('Welche weiteren vollständigen Partien sollen insbesondere Minderheitsangriff und hängende Bauern abdecken?',
        'Mechanismenprofile und rekonstruierte Stellungen ersetzen keine vollständige gespielte Modellpartie.',
        ['Vollständige Modellpartienabdeckung jedes Mechanismus']),
}
for _record in OPEN_QUESTIONS:
    _record['question'],_record['reason'],_record['blocks']=question_text[_record['id']]


def run_engine(refs):
    import sys
    import time
    sys.path.insert(0,str(ROOT/'backend'))
    from app.engine import Stockfish
    by_r={r['id']:r for r in refs}
    specs=[('EV01','R023',['Qf3','Nf3']),('EV02','R024',['Qf3']),
           ('EV03','R021',['fxe3','Bxb4']),('EV04','R022',['fxg1=N+','fxg1=Q']),
           ('EV05','R035',['Bg4+']),('EV06','R026',['Bxc4']),
           ('EV07','R017',['Nc5']),('EV08','R018',['f5']),
           ('EV09','R008',['d5']),('EV10','R036',['Qh5','Qc7'])]
    engine=Stockfish()
    result=dict(schema_version='ap02-engine-evidence-v1',baseline_sha256=BASELINE_SHA,
        generated_at_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        engine=engine.identity,scope='Bounded tactical/representative candidate checks, not a production release or strategic proof.',cases=[],search_count=0)
    try:
        for eid,rid,sans in specs:
            board=chess.Board()
            for uci in by_r[rid]['history_uci']:board.push_uci(uci)
            case=dict(id=eid,reference_position_id=rid,fen=board.fen(),
                initial_fen=chess.STARTING_FEN,history_uci=[m.uci() for m in board.move_stack],candidates=[],root_evaluations=[])
            roots={}
            for budget in (100_000,1_000_000):
                roots[budget]=engine.evaluate(board,budget,10)
                case['root_evaluations'].append(roots[budget]);result['search_count']+=1
            for san in sans:
                move=board.parse_san(san);evaluations=[]
                for budget in (100_000,1_000_000):
                    ev=engine.evaluate(board,budget,10,move);evaluations.append(ev);result['search_count']+=1
                losses=[]
                for root,ev in zip(case['root_evaluations'],evaluations):
                    cp=None
                    if root['score_white']['type']==ev['score_white']['type']=='cp':
                        sign=1 if board.turn else -1
                        cp=(root['score_white']['value']-ev['score_white']['value'])*sign
                    expected=None
                    if root.get('wdl_white') and ev.get('wdl_white'):
                        def exp(wdl):
                            w,d,l=wdl
                            return ((w if board.turn else l)+d/2)/1000
                        expected=exp(root['wdl_white'])-exp(ev['wdl_white'])
                    losses.append(dict(cp_loss=cp,expected_points_loss=expected))
                drift=abs(losses[0]['expected_points_loss']-losses[1]['expected_points_loss']) if all(x['expected_points_loss'] is not None for x in losses) else None
                case['candidates'].append(dict(san=board.san(move),uci=move.uci(),evaluations=evaluations,
                    losses=losses,expected_loss_drift=drift,numerically_stable_under_001=drift is not None and drift<=.01,
                    evaluation_complete=all(e['complete'] and e['bound']=='exact' for e in evaluations),
                    note='Negative measured loss can reflect independent search fluctuation; never clamped into a best-move claim.'))
            result['cases'].append(case)
            write_json('AP02_Enginepruefung.json',result)
            print(eid,rid,'checked',flush=True)
    finally:engine.close()
    return result


def deepen_engine():
    """Adaptive follow-up only; retain all earlier searches verbatim."""
    import sys
    sys.path.insert(0,str(ROOT/'backend'))
    from app.engine import Stockfish
    p=OUT/'AP02_Enginepruefung.json'
    evidence=json.loads(p.read_text())
    targets={'EV02':[3_000_000],'EV03':[3_000_000],
             'EV06':[3_000_000,8_000_000],'EV07':[3_000_000,8_000_000],
             'EV08':[3_000_000,8_000_000],'EV09':[3_000_000,8_000_000]}
    engine=Stockfish()
    try:
        assert evidence['engine']==engine.identity
        for case in evidence['cases']:
            if case['id'] not in targets:continue
            board=chess.Board()
            for uci in case['history_uci']:board.push_uci(uci)
            done={e['budget'] for e in case['root_evaluations']}
            for budget in targets[case['id']]:
                if budget in done:continue
                root=engine.evaluate(board,budget,25)
                case['root_evaluations'].append(root);evidence['search_count']+=1
                for candidate in case['candidates']:
                    ev=engine.evaluate(board,budget,25,chess.Move.from_uci(candidate['uci']))
                    candidate['evaluations'].append(ev);evidence['search_count']+=1
                    cp=None
                    if root['score_white']['type']==ev['score_white']['type']=='cp':
                        cp=(root['score_white']['value']-ev['score_white']['value'])*(1 if board.turn else -1)
                    def exp(wdl):
                        w,d,l=wdl
                        return ((w if board.turn else l)+d/2)/1000
                    loss=exp(root['wdl_white'])-exp(ev['wdl_white']) if root.get('wdl_white') and ev.get('wdl_white') else None
                    candidate['losses'].append(dict(cp_loss=cp,expected_points_loss=loss))
                    pair=candidate['losses'][-2:]
                    drift=abs(pair[0]['expected_points_loss']-pair[1]['expected_points_loss']) if all(x['expected_points_loss'] is not None for x in pair) else None
                    candidate['expected_loss_drift']=drift
                    candidate['numerically_stable_under_001']=drift is not None and drift<=.01+1e-12
                    candidate['evaluation_complete']=all(e['complete'] and e['bound']=='exact' for e in candidate['evaluations'])
                write_json('AP02_Enginepruefung.json',evidence)
                print('DEEP',case['id'],budget,flush=True)
    finally:engine.close()
    return evidence


CHAPTER_SELECTION = {
 'CH01':(['R001','R032','R041','R042','R048'],['M02','M03','M04','M08','M11','M13','M15','M16'],[],
         'Antworten nach Zentralfunktion und Läuferentwicklung unterscheiden; relative Fesselung als konkretes Beispiel der Prüfroutine.',
         'Orientierung und gegnerische Absicht werden vor isolierten Zugfolgen gelernt.'),
 'CH02':(['R002','R003','R004','R028','R029'],['M01','M02','M03','M08','M10','M14','M18'],[],
         'Karlsbad als bedingte Planwahl ausarbeiten: Minderheitsangriff, Ne2-Aufbau, schwarze Gegenmaßnahmen und Grenzen zum slawischen Abtausch.',
         'Verhindert automatisches Flügelspiel; vollständige passende Modellpartie bleibt F02.'),
 'CH03':(['R005','R006','R007','R008','R009','R010','R011','R012','R013','R025','R027','R030','R031','R033','R034','R037','R039','R040'],
         ['M02','M03','M04','M05','M06','M07','M09','M10','M11','M12','M15','M18','M19'],['G01','G05','G06'],
         'Reguläre QGA-Entscheidungen und O03 ergänzen; Isolani nach unterschiedlichen Rückschlägen, Strukturübergänge und positiver 3.e4-Aufbau.',
         'Verbindet Entwicklung, gegnerische Absichten und Mittelspielstrukturen; G05/G06 bleiben Partieabschnitte.'),
 'CH04':(['R014','R015','R016','R017','R018','R019','R038','R044','R046'],['M02','M04','M08','M09','M10','M12','M15','M18','M19'],['G02','G03','G04'],
         'Den direkten Anschluss an P03 mit e4 und schwarzer Aktivität erklären; h4/h5 als falsche Priorität und ...f5 als Planwechsel zeigen.',
         'Die drei vollständigen Partien zeigen sowohl plausible Pläne als auch scheiternde Umsetzung.'),
 'CH05':(['R023','R024','R025','R026','R043'],['M11','M14','M16','M17'],['G01'],
         'Bekanntes Qf3-Motiv samt Blockade beibehalten, positive Entwicklung nach 3.e4 ergänzen und illustrative Opfer von geprüften Lösungen trennen.',
         'Mustererkennung erhält eine geprüfte Grenze und einen sinnvollen Ersatzplan.'),
 'CH06':(['R020','R021','R022','R035'],['M14','M16','M17','M18'],[],
         'O05 anhand des Keils und der Figurenkoordination erstmals prüfen; die vorhandenen Taktikaufgaben kontextualisieren.',
         'Reguläres Verständnis wird von der Falle getrennt; vertiefte Fortsetzung und Modellpartie bleiben F01.'),
}


def enrich_games(games, metadata, refs):
    notes={
        'G01':{11:'Nc3 entwickelt für das Zentrum; die e4-Position erlaubt keinen blinden Qf3-Transfer.',
               19:'d5 nutzt Zeit und Raum; die konkrete Reaktion bleibt wichtig.',
               25:'Illustrativer Versuch Bxc4. Die AP02-Engineprüfung weist eine stärkere Alternative aus: kein eindeutiger Lösungszug.',
               41:'Die Partie zeigt auch einen Fehler des Angreifers; Aktivität ersetzt keine Berechnung.'},
        'G02':{19:'e4 verwirklicht den weißen Zentralplan; Schwarz entwickelt aktives Gegenspiel.',
               24:'Qe7 bereitet den Hebel e5 vor.',
               37:'h4 ist in der Quelle ein unpassender Flügelplan.',
               40:'Nc5 ist eine konkrete Quellenressource. Enginequalität und Stabilität sind separat dokumentiert.'},
        'G03':{11:'Ne5 führt zu einem anderen Aufbau als die e3-Grundlinie.',
               53:'d5 verändert die Zentralbindung und erlaubt aktives schwarzes Gegenspiel.',
               54:'f5 aktiviert Turm und Läufer; konkrete Bewertung siehe AP02-Enginebeleg.'},
        'G04':{10:'Na6 ist durch das künftige Zielfeld b4 begründet.',
               15:'gxf3 schafft Doppelbauern und aktive Möglichkeiten; kein eindimensionales Struktururteil.',
               55:'Der Zentralvorstoß d5 ignoriert hier die schwarzen Angriffsmöglichkeiten.'},
        'G05':{15:'exd4 schafft einen Isolani; die statische Schwäche kann zunächst aktive Figuren stützen.',
               22:'Nd5 organisiert die schwarze Blockade und mögliche Abtäusche.',
               43:'bxc3 erzeugt eine neue Struktur; d4 ist danach nicht mehr isoliert.'},
        'G06':{17:'dxc5 öffnet die Möglichkeit des Damentauschs.',
               20:'Die entstandene Stellung ist zentral weitgehend symmetrisch; Entwicklung bleibt erforderlich.'},
    }
    for game,meta in zip(games,metadata):
        gid=meta['id'];node=game
        for ply in range(1,len(list(game.mainline_moves()))+1):
            node=node.variation(0)
            if ply in notes.get(gid,{}):
                node.comment=notes[gid][ply]
                meta['critical_decisions'].append(dict(ply=ply,note=node.comment))
        meta['reference_position_ids']=[r['id'] for r in refs if r['model_game_id']==gid]
        meta['didactic_use']='Mechanism realization and its limits, including errors and counterplay; complete games are not certified optimal lines.'
        meta['opponent_counterplay']='Evaluate the cited critical decisions and corresponding position profiles from both sides.'
        meta['mechanism_usage']={mid:('source_analysis_alternative_not_played' if gid=='G03' and mid=='M03'
                                    else 'intention_prevented_by_opponent' if gid=='G02' and mid=='M04'
                                    else 'illustrated_or_countered_in_mainline') for mid in meta['mechanism_ids']}
        meta['relevant_sections']=[dict(start_ply=max(0,x['ply']-2),end_ply=x['ply']) for x in meta['critical_decisions']]
    return games,metadata


def render_reports(sources, knowledge, mechanisms, matrix, refs, games, exercises, ap01, engine):
    positive=[a for a in matrix['assignments'] if a['relationship'] in ['characteristic','regularly_occurring','situational']]
    roots_complete=all(e['complete'] and e['bound']=='exact' for c in engine.get('cases',[]) for e in c['root_evaluations'])
    candidate_count=sum(len(c['candidates']) for c in engine.get('cases',[]))
    stable=sum(cand['numerically_stable_under_001'] for c in engine.get('cases',[]) for cand in c['candidates'])
    metrics=dict(pdf_files=9,independent_pdf_works=8,duplicate_pdf_files=1,pdf_sheets=214,
        local_transcripts=5,source_catalog_entries=len(sources['sources']),
        substantively_analyzed_literature_and_transcript_files=12,
        methodological_pdf_sources=1,technical_pdf_access='9/9',
        knowledge_blocks=len(knowledge['items']),structure_profiles=len(knowledge['structure_profiles']),pawn_break_profiles=len(knowledge['pawn_break_profiles']),
        mechanisms=len(mechanisms),variants=len(matrix['variants']),positive_variant_associations=len(positive),matrix_cells=len(matrix['assignments']),
        reference_positions=len(refs),model_game_records=len(games),complete_model_games=sum(g['complete'] for g in games),
        game_fragments=sum(not g['complete'] for g in games),exercise_candidates=len(exercises),
        new_exercise_candidates=sum(e['decision']=='new_candidate' for e in exercises),reused_exercises=sum(e['decision']=='reuse_and_contextualize' for e in exercises),
        chapters_to_extend=6,new_lessons_proposed=0,documented_disagreements=len(DISAGREEMENTS),
        unresolved_evaluation_or_repertoire_questions=2,open_questions=len(OPEN_QUESTIONS),
        engine_cases=len(engine.get('cases',[])),engine_candidates=candidate_count,engine_searches=engine.get('search_count',0),
        numerically_stable_candidates=stable,root_evaluations_complete=roots_complete)
    source_rows='\n'.join(f"| {s['id']} | {', '.join(s.get('authors',[]))} | {s['pdf_pages']} | {s['processing_status']} | {s.get('duplicate_of','Eigenständiges Werk')} |" for s in sources['sources'] if s['id'].startswith('N'))
    labels=dict(pdf_files='Identifizierte PDF-Dateien',independent_pdf_works='Unabhängige PDF-Werke',duplicate_pdf_files='Zusätzliche Duplikatdateien',
        pdf_sheets='PDF-Blätter insgesamt',local_transcripts='Lokale Transkriptdateien',source_catalog_entries='Quellenkatalogeinträge einschließlich interner Historie',
        substantively_analyzed_literature_and_transcript_files='Fachlich ausgewertete Literatur-/Transkriptdateien ohne Methodik und Duplikat',
        methodological_pdf_sources='Separat methodisch ausgewertete PDF-Quelle',technical_pdf_access='Technisch zugängliche PDF-Dateien',
        knowledge_blocks='Extrahierte Wissensbausteine',structure_profiles='Überlappende Strukturprofile',pawn_break_profiles='Konkrete Hebelprofile',
        mechanisms='Strategische Mechanismen',variants='Varianten- und Strukturkontexte',positive_variant_associations='Belegte positive Varianten-Mechanismen-Zuordnungen',
        matrix_cells='Matrixzellen einschließlich offener Zuordnungen',reference_positions='Referenzstellungen',model_game_records='Modellpartiendatensätze insgesamt',
        complete_model_games='Vollständige Modellpartien',game_fragments='Ausdrücklich begrenzte Partieabschnitte',exercise_candidates='Übungskandidaten insgesamt',
        new_exercise_candidates='Neue Übungskandidaten',reused_exercises='Wiederverwendete vorhandene Übungen',chapters_to_extend='Zu erweiternde bestehende Lektionen',
        new_lessons_proposed='Vorgeschlagene eigenständige neue Lektionen',documented_disagreements='Dokumentierte Quellen-/Interpretationsunterschiede',
        unresolved_evaluation_or_repertoire_questions='Offene Autorenbewertungs-/Repertoirefragen',open_questions='Offene fachliche Fragen insgesamt',
        engine_cases='Enginegeprüfte Stellungen',engine_candidates='Enginegeprüfte Kandidaten',engine_searches='Tatsächlich ausgeführte Enginesuchen',
        numerically_stable_candidates='Numerisch stabile Kandidatenvergleiche',root_evaluations_complete='Alle freien Suchen vollständig')
    metrics_rows='\n'.join(f'| {labels[k]} | {"ja" if v is True else "nein" if v is False else v} |' for k,v in metrics.items())
    main=f'''# AP02 – Quellenanalyse und strukturierte Wissensextraktion

Stand: {DATE}. Fachliche Austauschfassung 0.1.0 für den Kurs `damengambit-basis-both` 0.2.2. Grundlage sind [AP01](AP01_Bestandsaufnahme.md), das [AP01-Inventar](AP01_Inventar.json) und der Arbeitsauftrag in `docs/AP02 – Quellenanalyse und strukturierte Wissensextraktion.md`.

Die Quellenbasis ist in verknüpfte Wissens-, Mechanismen-, Stellungs- und Übungskandidaten überführt. Die Daten sind **Redaktionsmaterial für AP03**. Sie sind kein neues veröffentlichtes Kursmodul und kein produktives Datenbankschema.

## Ergebnis

{len(knowledge['items'])} stellungsgebundene Wissensbausteine, {len(mechanisms)} Mechanismen, {len(refs)} legale Referenzstellungen und {len(exercises)} Übungskandidaten stehen für die Erweiterung aller sechs Lektionen bereit. Von den Übungen sind fünf ausdrücklich Wiederverwendungen vorhandener Aufgaben. Vier Modellpartien sind bis zum gedruckten Partieende vorhanden; zwei Datensätze sind Abschnitte mit unbekanntem Partieausgang und `Result "*"`.

Die stärkste neue fachliche Ergänzung ist Buckleys *Easy Guide* (1998): Isolani-Dynamik, Blockade, Abtäusche, Springerfelder und Gegenchancen sind dort zusammenhängend erläutert. Die zweite Dlugy-Datei liefert dieselbe 17-seitige Leseprobe wie `QGA.pdf`, keinen Vollzugriff auf weitere Kapitel. Nach AP01 sind damit zwei PDF-Dateien, aber nur ein zusätzliches unabhängiges Werk hinzugekommen.

## Dateien und Einstieg

| Datei | Inhalt |
| --- | --- |
| [AP02_Quelleninventar.json](AP02_Quelleninventar.json) | Alle Eingangsdateien, Werkidentitäten, Herkunft, Bearbeitungsstatus und Abdeckungsgrenzen |
| [AP02_Wissensextraktion.json](AP02_Wissensextraktion.json) | {len(knowledge['items'])} Wissensbausteine, 13 überlappende Strukturprofile, zwölf konkrete Hebelprofile |
| [AP02_Mechanismenbibliothek.json](AP02_Mechanismenbibliothek.json) | 19 Mechanismen mit Bedingungen, Gegenspiel, Risiken und Transfergrenzen |
| [AP02_Variantenmatrix.json](AP02_Variantenmatrix.json) | Alle {len(matrix['variants'])} erfassten Varianten-/Strukturkontexte; jede positive Zuordnung mit Stellung und Quelle |
| [AP02_Referenzstellungen.json](AP02_Referenzstellungen.json) | Vollständige Historien, FEN, PGN, Zugrecht und Vorschläge für Brettannotationen |
| [AP02_Modellpartien.pgn](AP02_Modellpartien.pgn) | Vier vollständige Partien und zwei Abschnitte, ausschließlich mit eigenen Lehrkommentaren |
| [AP02_Uebungskandidaten.json](AP02_Uebungskandidaten.json) | Aufgaben ohne Texteingabe; begründete Antwort und konkrete Rückmeldung zu Ablenkantworten |
| [AP02_Lektionserweiterungen.md](AP02_Lektionserweiterungen.md) | Entscheidungen für jede bestehende Lektion und alle 30 AP01-Erweiterungen |
| [AP02_Validierungsbericht.md](AP02_Validierungsbericht.md) | Prüfergebnisse, Herkunftsgrenzen, Abweichungen und offene Fragen |
| [AP02_Enginepruefung.json](AP02_Enginepruefung.json) | Tatsächliche Suchkontexte und Ergebnisse der vertieften Stockfish-Prüfung |
| [AP02_AP03_Handover.md](AP02_AP03_Handover.md) | Anforderungen an Modell, Beziehungen, Validierung und administrative Freigabe |

Die Metadaten der Modellpartien stehen zusätzlich in `AP02_Referenzstellungen.json.model_games`. IDs sind dateiübergreifend stabil: N = Literaturdatei, T = Transkript, K00 = bestehender Kurs, I = interne Dokumentation, W = Wissen, ST = Struktur, PB = Hebel, M = Mechanismus, R = Referenz, G = Partie, UE = Übung, EV = Enginefall. N03/N09 besitzen dieselbe Werkidentität.

## Quellenabdeckung und Methode

| ID | Autoren | PDF-Blätter | Bearbeitung | Unabhängigkeit |
| --- | --- | --- | --- | --- |
{source_rows}

Alle neun PDFs wurden technisch erschlossen: sechs über vorhandenen PDF-Text, drei Bild-PDFs über Tesseract. Das Quelleninventar nennt die **tatsächlich fachlich herangezogenen Seiten**. Texterkennung aller Seiten bedeutet keine Vollvalidierung jedes Buchzuges. Buckley ist als Doppelseitenscan vorhanden; PDF-Seite 50 enthält etwa die Buchseiten 96–97. Quellenfundstellen trennen deshalb PDF-Blatt und gedruckte Buchseite.

Jede übernommene Aussage ist eigenständig formuliert und mit einer konkreten Passage oder einem vorhandenen Kursbeleg verknüpft. Kapitelüberschriften begründen keine positive Theorieabdeckung. Technische Metadaten wurden nicht als Autorennachweis verwendet. Die fünf lokalen Transkripte sind mit ihren AP01-IDs berücksichtigt; ASR-Notation wird nicht ungeprüft zu legalen Zügen erklärt. Bereits in AP01 inventarisierte externe Webreferenzen werden als übernommen und nicht neu abgerufen gekennzeichnet. Die neuen fachlichen Extraktionen beruhen auf den lokalen Quellen.

Verwendungskategorien: explizite Quellenparaphrase, quellenübergreifende Synthese, eigene schachliche Interpretation und getrennte Engineevidenz. R004/R011/R012/R013/R029 sind **eigene legale Rekonstruktionen** zu beschriebenen Strukturen; sie werden nicht als originale Zugfolge eines Autors ausgegeben. Der weiterführende reguläre Albin-Plan ist eine offene Hypothese, kein freigegebenes Repertoire.

## Zentrale fachliche Synthesen

| Gemeinsamkeit | Bedingung / Grenze | Vergleich |
| --- | --- | --- |
| Isolani: Aktivität gegenüber Blockade | Gegenspiel und Restbauern ändern die konkreten Durchbrüche | R007/R009/R034; M05/M06 |
| a4 gegen die Stütze b5 | Figurenentwicklung und das freigegebene Feld b4 unterscheiden die Fälle | R014/R027/R043; M14/M19 |
| Zentrum mit e4 stärken | Sofortiges QGA-e4, vorbereiteter slawischer Aufbau und Ne2/f3/e4 sind unterschiedliche Abläufe | R004/R015/R030; M02 |
| Läufer c8 aktivieren | Vor oder nach ...e6 entstehen andere Felder, Tauschmöglichkeiten und Zeitfaktoren | R011/R014/R028/R032; M08 |
| Druck auf offenen Linien | Ziel, Einbruchsfeld und Figuren entscheiden, nicht allein die offene Datei | R002/R009/R010/R029; M10 |
| Forcierte Tempi vor Materialgewinn | Zugrecht, Linien und tatsächliches Schach prüfen | R021/R022/R035; M16 |
| Gleicher Musterzug | Eigenes e4 verhindert die Wirkung von Qf3 gegen a8 | R023/R024; M17 |
| Flügelplan und Gegenspiel | Gegnerische Hebel können einen grundsätzlich plausiblen Plan unpassend machen | R017/R018/R028/R044; M18 |

Es gibt keinen durch die Quellen belegten universellen Damengambit-Flügelplan. Die Matrix benutzt „charakteristisch“ nur für eng begrenzte, quellenbelegte Kontexte und „situativ“ für bedingte Beispiele. Es wurden keine Explorerhäufigkeiten erhoben. Nicht untersuchte Zellen heißen ausdrücklich „noch nicht ausreichend untersucht“, auch wenn ein allgemeines Schachprinzip dort plausibel erscheint.

## Validierung und Publikationsgrenze

Alle Referenzhistorien und Modellzüge wurden mit python-chess legal nachgespielt und aus PGN wieder eingelesen. FEN, Zugrecht, Querverweise und platzierte Annotationen werden zusätzlich geprüft. {engine.get('search_count',0)} tatsächliche Stockfish-Suchen untersuchen zehn ausgewählte Kontexte bei 100.000/1.000.000 Knoten; instabile oder fachlich kritische Fälle wurden auf 3 bzw. 8 Millionen vertieft. Engineidentität, Tiefe, Nodebudget, Bounds, WDL und Varianten sind im Beleg erhalten. Die Engine prüft konkrete Kandidaten, keine allgemeine strategische Aussage und keine deutsche Antwortsemantik.

Der Vergleich 13.Bxc4 in G01 wird nicht als eindeutige Lösung übernommen. Quellenillustration und Kandidatenqualität sind im Validierungsbericht getrennt; UE025 bleibt für fachliches Review gesperrt. Negative gemessene Verluste werden als Suchschwankung ausgewiesen, nicht als Beweis eines besseren Bestzuges umgedeutet.

Offen bleiben insbesondere die reguläre Albin-Fortsetzung samt vollständiger Modellpartie, eine vollständige passende Karlsbader Modellpartie, nicht zugängliche Variantenkapitel und das unabhängige fachliche Freigabereview. Die Extraktion der **ausgewiesenen** Passagen ist abgeschlossen; eine vollständige schachliche oder didaktische Freigabe aller Kursinhalte wird nicht behauptet. Nutzerdaten und Kursfassung 0.2.2 bleiben unverändert.

## Kennzahlen

Die Zahlen zählen unterschiedliche Objekttypen getrennt; Strukturprofile überschneiden sich, und Partieabschnitte werden nicht als vollständige Partien gezählt.

| Kennzahl | Wert |
| --- | --- |
{metrics_rows}

## Reproduktion

```sh
.venv/bin/python scripts/prepare_damengambit_ap02.py
.venv/bin/python scripts/check_damengambit_ap02.py
```

Die Erstellung verwendet kuratierte Extraktionen und die bestehenden Enginebelege; sie publiziert nichts. Für eine ausdrücklich neue Prüfung kann `--engine` verwendet werden. Die zwischenzeitlichen PDF-Texte/OCR-Bilder gehören nicht zu den Ergebnisdateien und sind für die Erstellung der kuratierten Austauschdaten nicht erforderlich.
'''
    (OUT/'AP02_Quellenanalyse.md').write_text(main)
    return metrics


def render_lessons(ap01, refs, mechanisms, games, exercises):
    by_r={r['id']:r for r in refs}
    parts=['# AP02 – Konkrete Lektionserweiterungen',f'\nStand: {DATE}. Alle sechs bestehenden Kapitel bleiben fachlicher Integrationspunkt; keine produktive Kursänderung und keine neue eigenständige Lektion in AP02.\n',
           'Die 30 AP01-Aufträge werden unten einzeln zugeordnet. „Fachliche Basis“ bedeutet Quellen-/Stellungsarbeit, nicht implementierte Oberfläche oder veröffentlichte Aufgaben.\n']
    open_extension={'CH02-E':'Offen: vollständige passende Karlsbader Modellpartie fehlt (F02).',
        'CH02-F':'Teilbasis: Rodi nennt ...Bd6, die Hauptunterkapitel ab Buchseiten 29/34/41 fehlen. Keine neue verbindliche Repertoirelinie.',
        'CH03-C':'Teilbasis: frühes ...e5, positives ...b5 und ...Nc6 vorhanden; weitere Untervarianten bleiben ausdrücklich nicht ausreichend untersucht.',
        'CH06-A':'Teilbasis: Keil und Figurenkoordination vorhanden; weiterführende reguläre Linie bleibt F01.',
        'CH06-D':'Teilbasis: Strukturprofil vorhanden; regelmäßige Modellpartie/Vertiefungsquelle fehlen (F01).'}
    source_ids=lambda rids: sorted({s['source_id'] for rid in rids for s in by_r[rid]['source_refs']})
    gap_summaries={
        'CH01':'Vier Antworten sind im Text genannt, aber nicht vergleichend geprüft; Einstieg/Lernzielzuordnung sind unscharf.',
        'CH02':'Plannamen und eine Auswahlfrage ersetzen keine Planausführung, Gegenreaktion oder vollständige Modellpartie.',
        'CH03':'Die regulären Pfade münden in dieselbe Stellung; O03 besitzt keine direkte Übung und Strukturübergänge fehlen.',
        'CH04':'a4 wird lokal geprüft; Mittelspielplan, Läuferaktivität und gegnerische Zentralhebel bleiben unterentwickelt.',
        'CH05':'Lokales Muster und Gegenbeispiel sind vorhanden; positiver Ersatzplan, weitere Verteidigungen und Transferbedingungen fehlen.',
        'CH06':'Die Lasker-Sequenz dominiert; der reguläre Aufbau O05 ist ungeprüft und ohne vertiefte Quelle/Modellpartie.',
    }
    for chapter in ap01['lessons']:
        cid=chapter['id'];rids,mids,gids,proposal,benefit=CHAPTER_SELECTION[cid]
        candidate_ids=[e['id'] for e in exercises if e['existing_chapter_id']==cid]
        parts += [f"## {cid} – {chapter['title']}\n",
            f"**AP01-Lücke:** {gap_summaries[cid]}\n",
            f'**Entscheidung:** {proposal}\n',
            '| Bezug | Konkrete Zuordnung |','| --- | --- |',
            f"| Mechanismen | {', '.join(mids)} |",f"| Quellen | {', '.join(source_ids(rids))}; genaue Seiten je Referenz |",
            f"| Referenzstellungen | {', '.join(rids)} |",f"| Modellpartien / Abschnitte | {', '.join(gids) or 'Noch keine passende vollständige Partie verfügbar; F01/F02 beachten'} |",
            f"| Übungskandidaten | {', '.join(candidate_ids)} |",f'| Priorität | P1: bestehende Grundlinie; zusätzliche Äste P2 |',
            f'| Fachliche Begründung / Mehrwert | {benefit} |\n',
            '| AP01-Auftrag | Vorhandene fachliche Basis und Entscheidung für die Umsetzung |', '| --- | --- |']
        for extension in chapter['required_extensions']:
            eid=extension['id']
            status=open_extension.get(eid,
                'AP03-Zuordnung/Technik erforderlich; bestehende IDs und Fortschritte erhalten.' if eid=='CH01-D'
                else f"Mit den oben genannten Quellen/Stellungen integrieren; konkretes Ziel: {extension['required_extension']}")
            parts.append(f'| {eid} ({extension["priority"]}) | {status} |')
        parts.append('')
    parts += ['## Gemeinsame Wiederverwendung\n',
        '- Strukturprofile ST01–ST13 sind gemeinsam nutzbar und teilweise überlappend. Eine Mehrfachzuordnung bedeutet keine identische konkrete Zugfolge.',
        '- VG01/VG02 zeigen tatsächlich gleiche Stellungen mit anderen Historien. VG03–VG09 unterscheiden ähnliche Bedingungen, falschen Transfer, Farben und Strukturübergänge.',
        '- UE022/023/027/028/029 verwenden X02/X07/X03/X04/X06 wieder. Sie sind keine fünf neuen unbekannten Transferaufgaben.',
        '- UE036 ist eine geführte Brettsequenz, UE037 eine Feldauswahl, UE038 eine Pfeilauswahl. Diese Kandidaten benötigen spätere Prüfverträge; AP02 implementiert sie nicht.',
        '- UE025 bleibt wegen EV06 für fachliches Review gesperrt. Spielbare Alternativen werden bei Auswahlfragen nicht pauschal als falsche Schachzüge behandelt.',
        '- Nicht belegte neue Eröffnungssysteme werden in der Matrix als offen geführt; allein ihr Name löst keine neue Kurslektion aus.\n',
        'Die vorhandenen Freigaben, JSON-Inhaltsversionen und Nutzerfortschritte wurden nicht verändert. Alle Kandidaten benötigen die separate Freigabekette der späteren Inhaltsfassung.']
    (OUT/'AP02_Lektionserweiterungen.md').write_text('\n'.join(parts)+'\n')


def render_validation(metrics, engine):
    ev6=next((c for c in engine.get('cases',[]) if c['id']=='EV06'),None)
    ev6_candidate=ev6['candidates'][0] if ev6 else None
    ev6_note=(f"Die eingeschränkte Suche nach Bxc4 liegt {ev6_candidate['losses'][-1]['cp_loss']} cp bzw. "
              f"{ev6_candidate['losses'][-1]['expected_points_loss']:.4f} Erwartungspunkte unter der freien Suche; "
              f"Drift der letzten zwei Budgets: {ev6_candidate['expected_loss_drift']:.4f}. "
              f"Bevorzugter Zug der letzten freien Suche: {ev6['root_evaluations'][-1]['pv'][0]['san']}."
              if ev6 else 'Enginevergleich noch nicht ausgeführt.')
    lines=['# AP02 – Validierungsbericht',f'\nStand: {DATE}. Eigenständige redaktionelle Extraktion mit tatsächlichem Legalitäts-/Referenztest und lokalen Engineprüfungen. Kein unabhängiges menschliches Fachreview.\n',
        '## Prüfstand\n','| Bereich | Ergebnis / Reichweite |','| --- | --- |',
        f"| Referenzstellungen | {metrics['reference_positions']} vollständige legale Historien; PGN/FEN/Zugrecht werden gegengeprüft |",
        f"| Modellmaterial | {metrics['complete_model_games']} vollständige Partien, {metrics['game_fragments']} Abschnitte; alle gelieferten Hauptzüge legal, keine vervollständigten Lücken |",
        '| Quellen | 9 PDF-Dateien, 8 Werke; N03/N09 dieselbe Ausgabe/Leseprobe. Autoren/Jahre aus Titelei/Impressum; ungesicherte Jahre bleiben offen |',
        '| OCR | Tesseract für N02/N08/N09; Figurenbuchstaben und Spalten nicht blind übernommen. N08: 11.Rc1 und 25.Qe4 Qxe4 26.Bxe4 der Pinchuk-Partie visuell korrigiert |',
        '| Rekonstruktionen | R004/R011/R012/R013/R029 ausdrücklich eigene legale Strukturillustrationen; keine Autor-Hauptvarianten |',
        '| Annotationen | Ausgangs-/Zielfelder sowie vorhandene Ausgangsfiguren geprüft; Richtung/Absicht und konkrete Zugsequenz getrennt |',
        '| Übungsantworten | 35 Einfachauswahlen mit Lösung/Feedback; eine Brettsequenz, eine Feldwahl, eine Pfeilwahl. Antwortsemantik braucht fachliches Review |',
        '| Produktionsdaten | Baseline-Hash 0.2.2 unverändert; Generator/Prüfer führen keinen Kursimport, keine Migration und keine Fortschrittsänderung aus |',
        '| Empirische Wirkung | Nicht gemessen; kein Beleg unbekannten Transfers oder erworbener Beherrschung |\n',
        '## Tatsächliche Engineevidenz\n',
        f"{metrics['engine_searches']} Suchen, {metrics['engine_cases']} Stellungen, {metrics['engine_candidates']} Kandidaten. Stockfish 17.1, gepinnte Binär-/NNUE-Identität, ein Thread und 64 MiB Hash. Standard 100.000/1.000.000 Knoten; gezielte Vertiefung bis 8.000.000. Tiefe ist gemessen, nicht vorgegeben. Vollständige Resultate stehen in `AP02_Enginepruefung.json`.\n",
        'Bewertung in Weißsicht; Verlust aus Sicht der ziehenden Seite. WDL-Erwartungsverlust ist keine persönliche Gewinnwahrscheinlichkeit. Die Stabilität vergleicht die zwei zuletzt gemessenen Budgets je Kandidat mit einer Grenze von 0,01 Erwartungspunkten. Negative gemessene Verluste bleiben als unabhängige Suchschwankung sichtbar.\n',
        '| Fall / Stellung | Kandidat | Letzte Knoten | Tiefe | Verlust cp | Erwartungsverlust | Drift | Zahlenstabil |',
        '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for case in engine.get('cases',[]):
        for c in case['candidates']:
            e=c['evaluations'][-1];loss=c['losses'][-1]
            lines.append(f"| {case['id']} / {case['reference_position_id']} | {c['san']} | {e['budget']} | {e['depth']} | {loss['cp_loss']} | {loss['expected_points_loss']:.4f} | {c['expected_loss_drift']:.4f} | {'ja' if c['numerically_stable_under_001'] else 'nein'} |")
    lines += ['\nAlle protokollierten Suchen sind hinsichtlich Budget/Score und Bound einzeln nachprüfbar. Numerische Stabilität ist weder fachliche Quellenbestätigung noch Publikationsfreigabe. Bereits freigegebene Kurstaktiken behalten ihre originale Evidenz; diese neue Teilprüfung ersetzt deren Freigabe nicht.\n',
        f'**Wichtiger Befund EV06:** Nach 12...Bc5 wird 13.Bxc4 mit der freien Suche verglichen. {ev6_note} Lemos nennt Bxc4 einen anschaulichen Angriffsversuch, nicht nachweislich den einzigen besten Zug. Das rechtfertigt ein historisches Beispiel, aber keine eindeutige richtige Zuglösung. UE025 ist bis zur fachlichen Entscheidung gesperrt.\n',
        '**Weitere Grenzen:** ...Nc5 in R017 und ...f5 in R018 stehen in der höchsten freien Suche an erster Stelle, doch die unabhängigen eingeschränkten Verlustvergleiche bleiben numerisch instabil. d5 in R008 ist ein dynamischer Quellenversuch und bei der letzten Suche spielbar, aber kein belegter Bestzug. Qf3 im e4-Gegenbeispiel bleibt deutlich nachteilig, ohne in dieser frischen Budgetfolge die Stabilitätsgrenze zu bestehen. Die 2...c5-Bewertung wird durch einen lokalen Kandidatenvergleich nicht eröffnungstheoretisch entschieden.\n',
        '## Quellenunterschiede und Widersprüche\n','| ID | Art / konkrete Frage | Behandlung |','| --- | --- | --- |']
    for d in DISAGREEMENTS:
        lines.append(f"| {d['id']} – {d['kind']} | {d['issue']} | {d['resolution']} Status: {d['status']} |")
    lines += ['\nSieben Befunde sind dokumentiert, aber nicht sieben logische Widersprüche: D02 ist ein echter Bewertungsunterschied; D01 eine unterschiedliche Repertoireempfehlung; D03/D04/D06 sind eingegrenzte Quellen-/Kontextfragen; D05 eine Stilentscheidung; D07 betrifft die Verwendung eines illustrativen Zuges als mögliche Übungslösung. Ein künstlicher Konsens wird nicht erzwungen.\n',
        '## Offene fachliche Fragen\n','| ID | Priorität | Frage / Begründung | Blockiert |','| --- | --- | --- | --- |']
    for q in OPEN_QUESTIONS:
        lines.append(f"| {q['id']} | {q['priority']} | {q['question']} {q['reason']} | {'; '.join(q['blocks'])} |")
    lines += ['\n## Definition of Done\n','| Anforderung | Stand |','| --- | --- |',
        '| AP01 berücksichtigt | Baseline, alle 15 Pfade, acht Übungen, 30 Erweiterungen und technische Architektur übernommen |',
        '| Zugängliche Quellen erfasst | Alle Eingangsdateien rekursiv inventarisiert; ausgewählte fachliche Seiten transparent benannt; fehlende Buchkapitel nicht hinzuerfunden |',
        '| Strategie beider Farben / Bedrohungen | Stellungsgebundene Wissensbausteine mit getrennten Plänen, zeitlicher Bedrohungsabgrenzung und Quellen |',
        '| Bauern und Mechanismen | 13 Strukturansichten, zwölf Hebelprofile und 19 Mechanismen mit Transfergrenzen |',
        '| Variantenvergleich | Positive Zuordnungen nur mit Stellung/Quelle; nicht untersuchte Kontexte ausdrücklich offen |',
        '| Referenzen und Modellpartien | Historien, FEN/PGN und Metadaten verknüpft; vier vollständige Partien, zwei Abschnitte |',
        '| Übungen und Lektionsentscheidungen | 38 Kandidaten ohne Texteingabe; alle sechs Lektionen und 30 AP01-Aufträge zugeordnet |',
        '| Fachliche Validierung | Legalität/Referenzen und begrenzte Engineprüfungen ausgeführt; unabhängige Inhaltsfreigabe offen |',
        '| Produktionsinhalte / Fortschritte | Unverändert; keine produktiven Schreiboperationen |',
        '| AP03 vorbereitet | Handover mit Objekten, Mehrfachbeziehungen, Bedingungen, Evidenz, Versionierung und Freigabe vorhanden |\n',
        'AP02 liefert die abgegrenzte Quellenextraktion mit expliziten offenen Punkten. Eine vollständige Aufarbeitung nicht vorhandener Kapitel, eine Vollprüfung jedes Buchzuges oder eine Veröffentlichung der Kandidaten ist damit nicht erledigt. Die offenen Fragen bleiben Bestandteil der Übergabe.\n',
        'Reproduzierbare Strukturprüfung: `.venv/bin/python scripts/check_damengambit_ap02.py`. Dieser Prüfer berechnet keine neue Engineevidenz und schreibt keine Nutzerdaten.']
    (OUT/'AP02_Validierungsbericht.md').write_text('\n'.join(lines)+'\n')


def render_handover():
    text='''# AP02 → AP03 – Fachliche Anforderungen an das Eröffnungswissensmodell

Stand: 8. Dezember 2026. Diese Übergabe beschreibt Anforderungen, keine produktive Migration. Grundlage sind die AP01-Bestandsaufnahme und die AP02-Austauschdateien. Der bestehende Kurs bleibt Version 0.2.2.

## 1. Bestehende Architektur weiterverwenden

`OpeningModuleVersion` speichert Payload, Originalpaket, kompilierten Graph, Engineevidenz und Audit getrennt. `knowledge_schema.py`, `knowledge.py` und `knowledge_adapter.py` bilden den Importvertrag. Referenzen und legale Historien werden bereits geprüft. Die Kursoberfläche kann Halbzüge erklären und Zug-/Auswahlübungen ausführen. Private Fortschritte, Versuche und persönliche Lernpläne sind Inhaltsversionen zugeordnet.

AP03 soll diese Grenzen erhalten. Eine neue Struktur- oder Quellenbehauptung aus JSON darf keine Systemfreigabe erteilen. Eine Änderung veröffentlichter Inhalte braucht eine neue Inhaltsversion; bestehende Versuche behalten ihre ursprüngliche Version und Aufgabenfamilie.

## 2. Benötigte Wissensobjekte

| Objekt | Vorhandene Grundlage | Benötigte Ergänzung |
| --- | --- | --- |
| SourceWork | `Source` | Autor, Ausgabe, Werkidentität; N03/N09 sind ein Werk, zwei Dateien |
| SourceFile | URI und Nutzungsvermerk | Hash, Zugriffsmethode, Volltext/Auszug, Druck-/PDF-Seiten, tatsächlicher Bearbeitungsumfang |
| SourcePassage | `locator` als Freitext | Stabile Datei-/Seiten-/Textanker; belegte Aussage und verfügbare Kapitel unterscheiden |
| KnowledgeClaim | `Claim` | Aussageart: explizite Quellenparaphrase, Synthese, Interpretation, Hypothese; Quellenbeleg und Engineevidenz nicht vermischen |
| VariantContext | `Path.selection_reason` | Fachliche Varianten-ID, Unterfall, Perspektive, eingeschlossener Umfang und Ausschlüsse; mehrere Pfade dürfen denselben Kontext erreichen |
| MechanismDefinition | Nur Textfelder | Wiederverwendbare Funktion mit Bedingungen, Ziel, Unterstützern, Gegenspiel, Risiken, Alternativen und Transfergrenze |
| PlanApplication | `Move.counterplay/rule` | Mechanismus an konkreter Position, eigene/gegnerische Seite, Vorbereitung, Durchführung, Unterbrechung und Planwechsel |
| StructureProfile | `structures: list[dict]` | Typisiert, referenzgeprüft, mit Herkunft, tatsächlichen Bauern/Feldern und strukturellen Übergängen; Profile können überlappen |
| PawnBreak | Bisher in Kommentaren | Ausführender Bauer, Ausgangsstellung, Vorbereitung, Unterstützer, Gegenreaktionen und neue Struktur |
| ReferencePosition | `Position`, Wurzel, Pfadkontext | FEN plus vollständige Historie und Quelle; gleiche Position ist nicht automatisch gleicher Analysekontext |
| BoardAnnotation | Unmittelbare Schlagpfeile zur Laufzeit | Redaktionelle Richtung/Absicht, konkrete Angriffe, Figuren-/Hebelziele, schwache Felder, nummerierte Sequenz; zeitliche Gültigkeit |
| ModelGame / GameSection | Kein eigenes Kursobjekt | Spieler/Event/Jahr soweit belegt, Hauptlinie, Vollständigkeit, Resultat bekannt/unbekannt, Abschnitte und eigene Lehrkommentare |
| ExerciseCandidate | `Exercise` | Aussagewahl, Brettsequenz, Feld-/Pfeilauswahl ohne Texteingabe; plausible Ablenkantworten und alternative Lösungen mit eigenem Prüfstatus |
| ValidationRecord | Workerbeleg und Review | Typ, Zielobjekt, Eingabefassung/-hash, ausführender Prüfer, Budget, Status, Zeitpunkt und Reichweite |
| CoverageDecision | `coverage` | Je Variante und Wissensdimension konkrete Belege oder offener Bedarf; globale Modulschwellen bleiben davon getrennt |

Die Austausch-IDs W/ST/PB/M/R/G/UE sind fachliche IDs. AP03 sollte sie stabil mit produktiven IDs verbinden; sie sind noch kein verbindliches SQL- oder API-Schema.

## 3. Beziehungen und Mehrfachzuordnungen

| Beziehung | Kardinalität / Beispiel |
| --- | --- |
| Werk → Datei → Passage | 1:n:n; zwei Dateien derselben Dlugy-Leseprobe zählen nicht als unabhängige Bestätigung |
| Aussage ↔ Passage | n:m; eine Synthese nennt mehrere Quellen und macht die Schlussfolgerung explizit |
| Variante ↔ Mechanismus | n:m; jede positive Verbindung enthält Stellung, Quelle, Beziehungstyp und Transfergrenze |
| Mechanismus ↔ Plananwendung ↔ Referenz | Eine Definition kann in mehreren Stellungen unterschiedlich ausgeführt werden |
| Struktur ↔ Referenz | n:m; ST01 und ST13 sind überlappende Ansichten derselben Karlsbader Stellung |
| Modellpartie → Abschnitt → Referenz | Ein konkreter Halbzug und seine vollständige Historie müssen wiederauffindbar bleiben |
| Übung → Referenz, Lernziel, Mechanismus | Jede Aufgabe braucht mindestens eine gültige Stellung und einen fachlich überprüfbaren Schlüssel |
| Lektion ↔ Plan/Struktur/Mechanismus | Wissen gemeinsam nutzen, ohne gleiche Züge oder gleiche Spielrichtung zu behaupten |
| Validierung → Objektfassung | Kein Prüfergebnis gilt nach einer bedeutungsrelevanten Änderung automatisch weiter |

VG01/VG02 sind tatsächliche Zugumstellungen. VG03–VG09 sind Ähnlichkeiten, Unterschiede oder Übergänge, keine identischen Positionen. Ein gemeinsamer Eröffnungsname oder erster Zug reicht nicht als fachlicher Zuordnungsbeleg.

## 4. Stellungsabhängige Voraussetzungen

Teilweise maschinenprüfbar: Figur auf e4, freier Strahl f3–a8, Zugrecht, legale Rochaderechte, isolierter d-Bauer und tatsächlich vorhandene Nachbarbauern. Andere Voraussetzungen bleiben redaktionell: hinreichende Königssicherheit, günstiger Abtausch oder ein tragfähiger Königsangriff.

Beide Arten sollen getrennt gespeichert werden. Ein lesbarer Autorenkommentar ist kein ausführbares Prädikat. Freitext darf nicht als beliebiger Code, SQL oder Zugrechtstrick ausgeführt werden. Falls AP03 deklarative Bedingungen einführt, soll es eine begrenzte, versionierte Menge verständlicher Brettprädikate geben.

R023/R024 liefern den ersten konkreten Abnahmetest: Mit e3 ist die Diagonale nach Qf3 frei; mit e4 wird sie blockiert. Ein zukünftiger Plan darf nicht allein wegen ähnlicher Bauernzüge zusammengefasst werden. R009/R034 testen den Unterschied zwischen schwarzem c- und e-Restbauern.

## 5. Brettannotation und zeitliche Bedeutung

- Ein Richtungspfeil bezeichnet einen Plan, keinen bereits legalen oder guten Zug.
- Ein potenzieller Angriff braucht Bedingung, Seite und Zeitbezug. Nach einer gegnerischen Antwort wird er neu geprüft.
- Ein konkreter Zugkandidat muss im passenden Zugrecht legal sein. Bei Umwandlung gehört die Figur zur Identität des Zuges.
- Eine nummerierte Sequenz besitzt Zwischenstellungen; spätere Pfeile werden erst in diesen Zwischenstellungen gezeichnet.
- R040 zeigt die Angriffsrichtung gegen h7, beweist aber kein korrektes Opfer. R022 trennt Springerumwandlung mit Schach und Damenumwandlung ohne Schach.
- Sichtbarkeit ist Teil der Übung: erklärende Pfeile/Lösungen werden erst nach dem Versuch gezeigt oder als Hilfe protokolliert.

Die vorhandene Funktion `training.threats` listet unmittelbare gegnerische Schläge und aktuelle Schachgebote. Sie ersetzt weder redaktionelle langfristige Drohungen noch eine vollständige taktische Berechnung. Die API darf diese Bedeutungen nicht unter einem unspezifizierten Pfeiltyp vermischen.

## 6. Validierung und administrative Freigabe

Vier getrennte Prüfungen sind erforderlich: Struktur/Referenzen, legales Nachspielen, konkrete Engineprüfung und fachliches/didaktisches Review. Die Engine prüft keine deutsche Antwortsemantik und bestätigt keine allgemeine Strategie. Für statistische Begriffe braucht es belegte Autorenformulierungen oder eigene angemessen erhobene Daten; AP02 liefert keine Explorerfrequenzen.

Die bestehende Freigabekette `draft → researched → validated → reviewed → published` und Rückzug bleiben erhalten. Erweiterte Objekte müssen ebenso hash- und versionsgebunden geprüft werden. Eingehende JSON-Angaben wie „validiert“ sind Herkunftsinformationen, keine Systemberechtigung. Eigene Rekonstruktionen dürfen nach Legalitätsprüfung nicht als Autorvarianten erscheinen.

Vor einer Veröffentlichung müssen offene Inhalte geschlossen oder aus dem konkreten Umfang ausgegliedert werden. UE025 ist wegen EV06 ausdrücklich gesperrt. Die numerisch instabilen Kandidaten aus EV02/EV07/EV08/EV10 dürfen keine stabile Bestzugklasse aus dieser Teilprüfung erhalten. Bestehende Freigabebelege bleiben getrennt von AP02-Evidenz.

## 7. Übungen und Nutzerfortschritt

AP02 liefert 35 Auswahlfragen sowie eine geführte Brettsequenz, eine Feldwahl und eine Pfeilwahl. Alle kommen ohne Texteingabe aus. Auswahlfragen prüfen Aussagen; falsche Aussagen dürfen nicht zu pauschalen Urteilen über andere legale Schachzüge umgedeutet werden. Strategische Mehrdeutigkeit muss durch passende Antwortform oder mehrere akzeptierte Antworten erhalten bleiben.

UE022/023/027/028/029 sind Wiederverwendungen vorhandener Aufgaben. Ihre Familien und Expositionshistorie sind zu berücksichtigen. Keine in der Theorie gezeigte Stellung wird durch eine neue ID zu einem unbekannten Transferfall. Neue Transferaufgaben benötigen getrennte Familien-/Stellungsplanung und dokumentierte Exposition.

`ModuleLearningProgress` bezeichnet Bearbeitung, nicht Beherrschung. AP03 darf alte Fortschritte nicht löschen, auf eine neue Fassung umetikettieren oder aus gelesenem Planwissen einen bestandenen Transfer ableiten. Erweiterungen brauchen eine nachvollziehbare Beziehung zur bisherigen Inhaltsversion.

## 8. Anforderungen an spätere individuelle Partienanalyse

Persönliche Zuordnung benötigt Stellung, Farbe, konkrete Entscheidung, Historie und bestätigte aktuelle Analyse. Eine bloße Variantenklassifikation darf keine persönliche strategische Schwäche diagnostizieren. Strukturähnlichkeit kann eine thematische Empfehlung begründen, aber keinen exakten Fehlernachweis.

Die Auswertung soll belegte vorhandene Wissensobjekte priorisieren. Neue aus Partien vorgeschlagene Erklärungen bleiben redaktionelle Vorschläge mit Herkunft, Revision und Freigabe. Private Partien/Versuche werden nicht ohne bewusste redaktionelle Entscheidung zu allgemeinen Modellpartien oder öffentlichen Daten.

## 9. Reihenfolge und Abnahmevorschlag für AP03

1. Fachliche Austauschdateien einlesen und Querverweise prüfen, ohne Status aus ihnen zu übernehmen.
2. Werk/Datei/Passage, Variantenkontext, Mechanismus und Plananwendung getrennt modellieren.
3. R023/R024 sowie R009/R034 als Prüfung korrekter Voraussetzungen durch alle Schichten führen.
4. Ein vertikales Beispiel mit Plan, Gegenspiel, Struktur, Annotation und Aufgabe umsetzen, etwa CH04 mit G02.
5. Administrative Fassung, Review und spätere Veröffentlichung mit aktueller Engine-/Inhaltsevidenz verbinden.
6. Alte Modulversionen, IDs, Aufgabenversuche und Fortschritte nachweislich erhalten.

Die Entscheidungen F01–F09 und D01–D07 aus dem Validierungsbericht gehören zur Übergabe. Sie dürfen beim Import nicht verschwinden. Tarrasch, Halbslawisch und andere zusätzliche Systeme bleiben ohne hinreichenden Kapitelbeleg offene Erweiterungskontexte. AP03 soll keine Vollständigkeit aus der Existenz eines Variantenlabels ableiten.
'''
    (OUT/'AP02_AP03_Handover.md').write_text(text)


def build():
    assert digest(BASELINE)==BASELINE_SHA,'Published baseline changed; re-audit before regenerating.'
    raw=json.loads(BASELINE.read_text())
    ap01=json.loads((OUT/'AP01_Inventar.json').read_text())
    games,metadata=make_games()
    refs=annotate(make_references(raw,games))
    mechanisms=make_mechanisms(refs)
    knowledge=make_knowledge(refs,mechanisms)
    exercises=make_exercises(refs)
    matrix=make_matrix(refs,mechanisms)
    sources=make_sources(ap01)
    known_r={r['id']:r for r in refs}
    for source in sources['sources']:
        sid=source['id']
        source['content_variant_ids']=sorted({r['variant_id'] for r in refs if any(c['source_id']==sid for c in r['source_refs'])})
        source['course_gap_relevance']='See explicit AP01 extension decisions and passage-linked knowledge; not an assertion of complete variant coverage.'
    engine_path=OUT/'AP02_Enginepruefung.json'
    engine=json.loads(engine_path.read_text()) if engine_path.exists() else {}
    if engine:
        assert engine['baseline_sha256']==BASELINE_SHA
        for case in engine['cases']:
            assert case['fen']==known_r[case['reference_position_id']]['fen']
    for w in knowledge['items']:
        w['validation']['engine_evidence_ids']=[c['id'] for c in engine.get('cases',[]) if c['reference_position_id'] in w['reference_position_ids']]
        for side in ['white','black']:
            for kind in ['immediate','potential']:
                for item in w['threats'][side][kind]:
                    if not isinstance(item,dict):continue
                    board=chess.Board(known_r[w['reference_position_ids'][0]]['fen'])
                    for uci in item['conditional_sequence_uci']:board.push_uci(uci)
                    item['legal_sequence_checked']=True
    games,metadata=enrich_games(games,metadata,refs)
    # No book comment is copied; every comment was written specifically for AP02.
    (OUT/'AP02_Modellpartien.pgn').write_text('\n\n'.join(g.accept(chess.pgn.StringExporter(headers=True,variations=False,comments=True)) for g in games)+'\n')
    envelope=dict(schema_version='ap02-editorial-exchange-v1',version='0.1.0',audited_at=DATE,
        baseline_sha256=BASELINE_SHA,status='editorial_extraction_with_open_questions',production_import=False)
    write_json('AP02_Quelleninventar.json',dict(envelope,**sources))
    write_json('AP02_Wissensextraktion.json',dict(envelope,**knowledge,disagreements=DISAGREEMENTS,open_questions=OPEN_QUESTIONS))
    write_json('AP02_Mechanismenbibliothek.json',dict(envelope,items=mechanisms))
    write_json('AP02_Variantenmatrix.json',dict(envelope,**matrix))
    write_json('AP02_Referenzstellungen.json',dict(envelope,items=refs,model_games=metadata))
    write_json('AP02_Uebungskandidaten.json',dict(envelope,items=exercises))
    metrics=render_reports(sources,knowledge,mechanisms,matrix,refs,metadata,exercises,ap01,engine)
    render_lessons(ap01,refs,mechanisms,metadata,exercises)
    render_validation(metrics,engine)
    render_handover()
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    return metrics


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',action='store_true',help='Execute new bounded engine checks before rebuilding; never publishes.')
    args=parser.parse_args()
    if args.engine:
        course=json.loads(BASELINE.read_text());game_objects,_=make_games()
        run_engine(make_references(course,game_objects));deepen_engine()
    build()
