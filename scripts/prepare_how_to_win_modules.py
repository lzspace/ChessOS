"""Author bounded, original German study drafts inspired by the supplied PDF.

No book text, diagrams, publication status or imported engine attestations are
copied. Rebuilding is deterministic; actual Stockfish evidence is produced by
check_how_to_win_modules.py, separately from the immutable import documents.
"""
import hashlib
import json
import sys
from pathlib import Path

import chess

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'backend'))
from app.knowledge import compile_package, editorial_gaps
from app.knowledge_schema import DraftPackage

OUTPUT = PROJECT / 'backend/data/knowledge/how-to-win'
DOCS = PROJECT / 'docs/learning/how-to-win'
PDF = PROJECT / 'How to Win at Chess_ The Ultimate Guide fo - Levy Rozman.pdf'
VERSION = '0.1.0'


def game(sans):
    board = chess.Board()
    for san in sans.split():
        board.push_san(san)
    return board


def at(value):
    return value.copy(stack=True) if isinstance(value, chess.Board) else chess.Board(value)


QUEEN = '6k1/5ppp/8/3q4/8/8/5PPP/3R2K1 w - - 0 1'
KNIGHT = '6k1/5ppp/8/1r6/3N4/8/5PPP/6K1 w - - 0 1'
FORK = '1q6/4kppp/8/4N3/8/8/5PPP/6K1 w - - 0 1'
BACKRANK = '6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1'
MATE = 'k7/2Q5/2K5/8/8/8/8/8 w - - 0 1'
LADDER = '7k/R7/8/8/8/8/8/5RK1 w - - 0 1'
SQUARE = '8/8/3k4/7P/8/8/8/K7 w - - 0 1'
ESCORT = '4k3/8/4K3/4P3/8/8/8/8 w - - 0 1'
ROOKPAWN = 'k7/P7/K7/8/8/8/8/8 w - - 0 1'
PLAN = '4r1k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1'
OPENFILE = '6k1/pp3ppp/2p5/8/8/2P5/PP3PPP/R5K1 w - - 0 1'
BREAK = 'r4rk1/pp3ppp/2p1pn2/3p4/3P4/2PBPN2/PP3PPP/R4RK1 w - - 0 1'


class Author:
    def __init__(self, number, slug, title, pages, goals, introductions, prerequisites=()):
        self.number = number
        self.slug = 'htw-' + slug
        self.filename = f'{number:02d}-{slug}-{VERSION}.json'
        self.chapter_paths = [[], []]
        self.counter = 0
        self.data = dict(
            schema_version='opening-knowledge-draft-v1',
            module=dict(id=self.slug, version=VERSION, title=title, locale='de-DE',
                perspective='both', status='draft',
                target_group='Spieler mit Kenntnis der legalen Züge, von Schach, Matt und algebraischer Brettnotation; Grundlagen bis frühes Mittelstufenniveau.',
                scope='Abgegrenzte Lerneinheit mit eigenen deutschen Erklärungen, legalen Lehrbeispielen und sechs Aufgaben. ' + goals[0],
                exclusions=['Keine vollständige Buchzusammenfassung und kein offizieller Kurs des Autors.',
                    'Keine übernommenen Buchdiagramme oder Textpassagen; Lehrstellungen sind eigens ausgewählte Konstruktionen und allgemein bekannte Zugfolgen.',
                    'Keine empirisch nachgewiesene Trainingswirkung, keine Behauptung über persönliche Schwächen oder wiederkehrende Motive.',
                    'Nur Einzelzug- und Auswahlantworten; keine mehrzügige interaktive Prüfung.',
                    'Entwurf: keine Systemfreigabe, kein abgeschlossenes unabhängiges fachliches oder didaktisches Review.']),
            catalog_mappings=[],
            sources=[dict(id='S_BOOK', uri=PDF.name, title='How to Win at Chess: The Ultimate Guide for Beginners and Beyond',
                author='Levy Rozman', locator=f'Ten Speed Press, 2023; E-Book ISBN 9781984862082; PDF-Seiten {pages} (1-basiert, nicht Druckseiten). SHA-256 {hashlib.sha256(PDF.read_bytes()).hexdigest()}',
                accessed_at='2026-12-08', access='fulltext', role='analysis', usage='open',
                usage_note='Vom Nutzer bereitgestellte PDF als Themenquelle. Nur eigene Erläuterungen und ausgewählte allgemeine Schachkonzepte; keine Text-/Bildübernahme. Redaktionelle Nutzungsentscheidung für Veröffentlichung noch offen.')],
            claims=[dict(id=f'C{i+1}', text=goal,
                context='Didaktisch eingegrenzte Eigenformulierung; Bezug zum oben lokalisierten Buchabschnitt. Die konkreten eigenen Zugbeispiele werden getrennt geprüft.',
                source_ids=['S_BOOK'], kind='editorial_judgment', status='pending') for i, goal in enumerate(goals)],
            objectives=[dict(id=f'O{i+1}', text=goal, prerequisites=[] if i == 0 else ['O1'] if i == 1 else ['O1', 'O2']) for i, goal in enumerate(goals)],
            chapters=[dict(id=f'CH{i+1}', title=title_, objective_ids=['O1','O2'] if i == 0 else ['O3'],
                path_ids=[], prerequisite_ids=[] if i == 0 else ['CH1'], introduction=intro)
                for i, (title_, intro) in enumerate(introductions)],
            roots=[], positions=[], moves=[], paths=[], error_patterns=[], exercises=[], structures=[], statistics=[], validations=[], matching_rules=[],
            personalization_status='not_evaluated',
            coverage=dict(module_order=number, recommended_module_prerequisites=list(prerequisites),
                source_pdf_pages=pages, source_page_system='1-based PDF page index',
                material='Eigenständige Auswahl; kein Ersatz für das Buch.',
                positions='Eigene Lehrkonstruktionen / allgemeine legale Eröffnungsfolgen; keine aus der PDF extrahierten Diagramme.',
                theory='Vier begrenzte illustrative Lernpfade; keine Behauptung einer erzwungenen Hauptvariante.',
                exercises='Sechs Aufgaben; near_transfer bezeichnet nur eine in diesem Modul vorher nicht erklärte Vergleichsstellung, keinen empirischen Transfernachweis.',
                choice_review='Antwortschlüssel redaktionell entworfen; unabhängiges Fachreview ausstehend.',
                engine_evidence='Separater lokaler Vorprüfbericht; validations bleibt leer. Die Freigabepipeline führt ihre eigene Prüfung aus.',
                recognition='Kein ECO-Mapping und kein automatisches Matching allgemeiner Strukturähnlichkeit auf Nutzerpartien.'),
            open_questions=['Unabhängiges fachliches und didaktisches Review einschließlich Auswahlantworten, Hinweise und Anfängerverständlichkeit durchführen.',
                'Nutzungsentscheidung dokumentieren und den geltenden Quellenumfang für Veröffentlichung ergänzen; das Buch zählt als eine Quelle.',
                'Aktuelle Freigabepipeline mit tatsächlicher Engineprüfung nach Abschluss der redaktionellen Arbeit ausführen.'],
            review_checklist=['Sind Ziele, Voraussetzungen und Grenzen in jedem Kapitel verständlich?',
                'Passen Quellenfundstellen zu den Ideen, ohne fremde Darstellung zu übernehmen?',
                'Sind Lösung, stärkste Gegenantwort und akzeptierte Alternativen geprüft?',
                'Bleiben Antworten und Hilfen vor dem Versuch im Aufgabenmodus verborgen?',
                'Sind Versionsnummer, Quellhash und tatsächliche Prüfart dokumentiert?'])

    def context(self, board, kind, chapter=0, moves=(), notes=(), reason='Eigenes begrenztes Lehrbeispiel.'):
        board = at(board)
        assert board.is_valid(), board.fen()
        self.counter += 1
        tag = f'{self.counter:02d}'
        rid, pid, node = f'R{tag}', f'P{tag}', f'N{tag}_0'
        # Preserve a known game's history rather than silently resetting its counters.
        root = board.root()
        self.data['roots'].append(dict(id=rid, initial_fen=root.fen(), history=[m.uci() for m in board.move_stack]))
        self.data['positions'].append(dict(id=node, fen=board.fen()))
        start, edges = node, []
        for i, san in enumerate(moves):
            before = board.copy(stack=True)
            move = before.parse_san(san)
            board.push(move)
            nxt, mid = f'N{tag}_{i+1}', f'M{tag}_{i+1}'
            self.data['positions'].append(dict(id=nxt, fen=board.fen()))
            purpose, attention, rule = notes[i]
            capture = before.is_capture(move)
            victim = before.piece_at(move.to_square)
            change = f'{before.san(move)}: {"Weiß" if before.turn else "Schwarz"} zieht von {chess.square_name(move.from_square)} nach {chess.square_name(move.to_square)}.'
            if capture:
                change += ' Dabei wird ' + ('ein Bauer en passant' if before.is_en_passant(move) else dict(p='ein Bauer',n='ein Springer',b='ein Läufer',r='ein Turm',q='eine Dame')[victim.symbol().lower()]) + ' geschlagen.'
            if before.is_castling(move):
                change += ' Der König und der zugehörige Turm führen die Rochade aus.'
            if board.is_checkmate():
                change += ' Die resultierende Stellung ist Schachmatt.'
            elif board.is_stalemate():
                change += ' Die resultierende Stellung ist Patt.'
            elif board.is_check():
                change += ' Die Gegenseite steht im Schach.'
            alternatives = [before.san(m) for m in before.legal_moves if m != move][:3]
            counterplay = f'Im Beispiel folgt {moves[i+1]}; diese Antwort wird veranschaulicht, nicht als einzig mögliche Verteidigung behauptet.' if i+1 < len(moves) else (
                'Das Spiel endet hier durch Matt oder Patt.' if board.is_game_over() else 'Hier endet das Lehrbeispiel. Die Gegenseite kann weiterziehen; Drohungen und legale Antworten müssen neu geprüft werden.')
            self.data['moves'].append(dict(id=mid, from_node=node, to_node=nxt, uci=move.uci(), san=before.san(move),
                purpose=purpose, change=change, attention=attention, counterplay=counterplay,
                alternatives='Andere legale Kandidaten: '+', '.join(alternatives)+'. Ihre Legalität bedeutet keine Gleichwertigkeit.' if alternatives else 'Es gibt hier keinen weiteren legalen Kandidaten.',
                why_now=attention+' '+purpose,
                typical_error='Nur den eigenen Plan betrachten und die konkrete Antwort übersehen. '+rule,
                rule=rule, objective_id='O2' if chapter == 0 else 'O3', claim_ids=['C2' if chapter == 0 else 'C3'], role='illustration'))
            edges.append(mid)
            node = nxt
        self.data['paths'].append(dict(id=pid, root_id=rid, start_node=start, move_ids=edges, role=kind,
            selection_reason=reason, end_condition='Nach der letzten dargestellten Brettveränderung endet das Beispiel; keine vollständige Variante oder allgemeine Ergebnissicherung.' if moves else 'Nur die Aufgabenstellung; Lösung bleibt im Aufgabenmodus verborgen.'))
        if kind != 'exercise':
            self.chapter_paths[chapter].append(pid)
        return start, pid

    def line(self, board, sans, notes, chapter=0, reason=''):
        kind = 'mainline' if not any(self.chapter_paths) else 'branch'
        assert len(sans.split()) == len(notes)
        return self.context(board, kind, chapter, sans.split(), notes, reason)

    def exercise(self, board, prompt, explanation, hints, *, sans=(), options=(), correct=(), transfer='original', objective='O2', family=None):
        b = at(board)
        node, path = self.context(b, 'exercise')
        eid = f'X{len(self.data["exercises"])+1}'
        row = dict(id=eid, objective_id=objective, chapter_id='CH2' if objective == 'O3' else 'CH1', node_id=node, path_id=path, ply=0,
            type='multiple_choice' if len(correct) > 1 else 'single_choice' if options else 'move_choice',
            prompt=prompt, solutions=[b.parse_san(san).uci() for san in sans],
            options=[dict(id=chr(65+i), text=text_) for i, text_ in enumerate(options)], correct_option_ids=list(correct),
            hints=list(hints), explanation=explanation, claim_ids=['C'+objective[1:]], transfer=transfer,
            family=family or f'{self.slug}_{eid}')
        self.data['exercises'].append(row)
        return node, path

    def error(self, board, bad, better, reply, explanation, objective='O2'):
        b = at(board)
        node, path = self.context(b, 'exercise')
        wrong = b.parse_san(bad)
        solutions = [b.parse_san(san).uci() for san in better]
        b.push(wrong)
        refutation = []
        for san in reply.split():
            m = b.parse_san(san)
            refutation.append(m.uci()); b.push(m)
        self.data['error_patterns'].append(dict(id=f'E{len(self.data["error_patterns"])+1}', node_id=node, path_id=path, ply=0,
            move=wrong.uci(), better_moves=solutions, refutation=refutation, objective_id=objective,
            chapter_id='CH2' if objective == 'O3' else 'CH1', relationship='general_skill', claim_ids=['C'+objective[1:]], explanation=explanation))

    def finish(self):
        for i, ids in enumerate(self.chapter_paths):
            self.data['chapters'][i]['path_ids'] = ids
        package = DraftPackage.model_validate(self.data)
        compiled = compile_package(package)
        data = package.model_dump()
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / self.filename).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
        return dict(file=self.filename, module_id=self.slug, title=data['module']['title'], version=VERSION,
            sha256=hashlib.sha256((OUTPUT / self.filename).read_bytes()).hexdigest(),
            source_pdf_pages=data['coverage']['source_pdf_pages'], prerequisites=data['coverage']['recommended_module_prerequisites'],
            nodes=len(compiled['nodes']), theory_paths=4, exercises=len(data['exercises']),
            move_exercises=sum(x['type']=='move_choice' for x in data['exercises']), error_patterns=len(data['error_patterns']),
            import_status='draft', editorial_gaps=editorial_gaps(data, compiled))


def openings():
    a = Author(1, 'eroeffnung-mit-plan', 'Eröffnung: Zentrum, Entwicklung und Königssicherheit', '72–78; 113–120', [
        'Zentrum, Figurenentwicklung und Königssicherheit als zusammenhängende Eröffnungsziele erklären.',
        'Vor einem Entwicklungszug eine unmittelbare gegnerische Mattdrohung prüfen.',
        'Eine Eröffnungsregel von einer konkret begründeten Ausnahme unterscheiden.'], [
        ('Drei Ziele statt langer Zuglisten', 'Besetze oder kontrolliere das Zentrum, bringe Leichtfiguren ins Spiel und bereite einen sicheren Königsstand vor. Die folgenden kurzen Zugfolgen zeigen unterschiedliche Umsetzungen. Sie sind keine vollständigen Repertoires. Frage nach jedem Halbzug: Welche Figur wird aktiv, welches zentrale Feld wird beeinflusst und was droht die Gegenseite?'),
        ('Konkrete Drohung vor Faustregel', 'Ein nützlicher Entwicklungszug kann einen Angriff übersehen. Prüfe vor dem Ziehen gegnerische Schachgebote und direkte Schlagdrohungen. Auch wiederholte Figurenbewegungen oder frühe Damenbewegungen können konkret begründet sein. Die Stellung entscheidet; aus einem Lehrbeispiel folgt kein allgemeines Zugverbot.')])
    a.line(chess.Board(), 'e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Bc5 O-O', [
        ('Der Bauer beansprucht e4 und öffnet Dame und Läufer f1.', 'Schwarz erhält einen eigenen Zentralzug.', 'Zentralraum braucht Entwicklung.'),
        ('Schwarz besetzt ebenfalls das Zentrum.', 'Der Bauer e5 wird ein mögliches Angriffsziel.', 'Den gegnerischen Aufbau mitdenken.'),
        ('Der Springer entwickelt sich mit Angriff auf e5.', 'Der Angriff verpflichtet nicht sofort zum Schlagen.', 'Entwicklung mit konkreter Wirkung verbinden.'),
        ('Der Springer deckt e5 und entwickelt sich.', 'c6 ist nun durch eine Figur besetzt.', 'Verteidigen kann Entwicklung unterstützen.'),
        ('Der Läufer wird aktiv und blickt auf f7.', 'Ein angegriffenes Feld ist noch kein erzwungener Gewinn.', 'Angriffe mit gegnerischen Antworten prüfen.'),
        ('Schwarz entwickelt den Königsspringer und greift e4 an.', 'Weiß muss den eigenen Zentralbauern beachten.', 'Eigene Entwicklung und Gegenspiel zusammen betrachten.'),
        ('Weiß deckt e4 mit einem Bauern.', 'Der Läufer c1 bekommt eine Diagonale.', 'Das Zentrum vor der Rochade stabilisieren.'),
        ('Schwarz entwickelt den Königsläufer.', 'Beide Königsflügel sind nun beweglich.', 'Die Rochade vorbereiten, ohne Drohungen zu übersehen.'),
        ('Weiß bringt den König nach g1 und den Turm nach f1.', 'Rochade ist nur bei erfüllten Legalitätsbedingungen möglich.', 'Königssicherheit ist ein Ziel, kein automatischer Zwang.')], reason='Allgemein bekannte ruhige Entwicklungsfolge als selbst kommentiertes Lehrbeispiel.')
    a.line(chess.Board(), 'd4 d5 c4 e6 Nc3 Nf6', [
        ('Weiß beansprucht d4.', 'Der eigene König bleibt zunächst im Zentrum.', 'Raum mit Entwicklung ergänzen.'),
        ('Schwarz stellt einen Bauern ins Zentrum.', 'c4 kann diesen Bauern angreifen.', 'Zentralspannung zulassen.'),
        ('Der c-Bauer greift d5 an.', 'c4 ist kein unmittelbarer Mattangriff.', 'Ein Flankenbauer kann dem Zentrum dienen.'),
        ('Schwarz deckt d5 mit e6.', 'Der Läufer c8 wird vorübergehend eingeschränkt.', 'Jeder Aufbau hat Folgekosten.'),
        ('Der Springer erhöht die Kontrolle über d5 und e4.', 'Der c-Bauer steht bereits vor dem Springer.', 'Zugfolgen an der Bauernstruktur ausrichten.'),
        ('Schwarz entwickelt und kontrolliert e4.', 'Die Entwicklung ist noch nicht abgeschlossen.', 'Nicht nur Bauern ziehen.')], reason='Vergleich mit einem Damenbauernzentrum; kein spezielles ECO-Mapping.')
    a.line(game('e4 e5 Qh5 Nc6 Bc4'), 'g6 Qf3 Nf6', [
        ('g6 unterbricht die Diagonale h5–f7 und greift die Dame an.', 'Weiß kann die Mattdrohung durch Qf3 erneuern.', 'Eine direkte Drohung zuerst beantworten.'),
        ('Die Dame stellt die Batterie gegen f7 wieder her.', 'Die Entwicklung des Königsflügels kostet ein weiteres Tempo.', 'Eine erneuerte Drohung erneut prüfen.'),
        ('Der Springer unterbricht die f-Linie zwischen Dame und f7.', 'Die konkrete Stellung macht Entwicklung hier gleichzeitig zur Verteidigung.', 'Verteidigung und Entwicklung verbinden.')], chapter=1, reason='Eigene Darstellung eines allgemein bekannten Mattmotivs; gegnerische Beispielantworten sind nicht optimalitätsbestätigt.')
    a.line(game('e4 e5 Nf3 Nc6 Bb5 a6'), 'Bxc6 dxc6', [
        ('Weiß tauscht den bereits entwickelten Läufer gegen den Springer.', 'Der Läufer zieht erneut, aber mit konkretem Abtausch.', 'Eine Faustregel ist kein absolutes Verbot.'),
        ('Schwarz schlägt zurück und verändert die Bauernstruktur.', 'Die Doppelbauern allein beweisen keinen weißen Vorteil.', 'Abtausch nach Stellung und Aktivität beurteilen.')], chapter=1, reason='Grenze der Regel, dieselbe Figur nicht mehrfach zu ziehen.')
    a.exercise(game('e4 e5 Qh5 Nc6 Bc4'), 'Schwarz am Zug: Verhindere die unmittelbare Mattdrohung gegen f7.',
        'g6 greift die Dame an und unterbricht h5–g6–f7. Ein beliebiger Entwicklungszug wie Nf6 übersieht Qxf7#. Weitere legale Verteidigungen sind gesondert nachzuprüfen.',
        ['Untersuche den gemeinsamen Angriff von Dame und Läufer.', 'f7 ist das Ziel; ein Tempo gegen die Dame kann helfen.', 'Ziehe den Bauern g7 nach g6.'], sans=['g6'])
    a.exercise(game('f3 e5 g4'), 'Schwarz am Zug: Nutze die ungeschützte Diagonale zum weißen König.',
        'Qh4# ist Matt. Der f-Bauer hat f2 geräumt, der g-Bauer kann den Angriff nicht mehr auf g3 blockieren. Königssicherheit hat hier Vorrang vor weiterer Entwicklung.',
        ['Prüfe zuerst Schachgebote.', 'Die Diagonale h4–e1 ist geöffnet.', 'Die Dame zieht von d8 nach h4.'], sans=['Qh4#'], transfer='near_transfer', objective='O3')
    a.exercise(game('c4 e5 Nc3 Nf6'), 'Welche Aussage über c4 ist hier richtig?',
        'Der Bauer c4 kontrolliert d5. Ein Zug mit einem Flankenbauern kann also ein Zentralziel erfüllen; die konkrete Feldkontrolle ist entscheidend.',
        ['Untersuche Bauernangriffe.', 'Ein weißer Bauer greift schräg nach vorn.', 'c4 kontrolliert b5 und d5.'],
        options=['c4 kontrolliert d5 und kann einem Zentralplan dienen.', 'c4 kontrolliert e5.', 'Jeder c-Bauernzug widerspricht dem Zentralprinzip.'], correct=['A'], objective='O1')
    a.exercise(game('e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Bc5'), 'Welche Aussagen sind richtig? Wähle alle zutreffenden.',
        'Weiß hat Springer g1 und Läufer f1 entwickelt; e1 ist aktuell nicht angegriffen, f1 und g1 sind frei und die Rochaderechte bestehen. Daher ist O-O legal. Das allein beweist keinen eindeutigen Bestzug.',
        ['Betrachte den weißen Königsflügel.', 'Prüfe freie Felder, Rochaderechte und Angriffe.', 'O-O ist legal; ein Qualitätsurteil benötigt mehr als Legalität.'],
        options=['Die kurze weiße Rochade ist legal.', 'Der weiße König steht bereits auf g1.', 'Nf3 und Bc4 sind bereits entwickelte Leichtfiguren.', 'Jeder legale Rochadezug ist zwingend der beste Zug.'], correct=['A','C'], objective='O1')
    a.exercise(game('e4 e5 Qh5 Nc6 Bc4'), 'Weshalb reicht 3...Nf6 in dieser Stellung nicht als Verteidigung?',
        'Nf6 greift zwar Qh5 an, doch Qxf7# beendet das Spiel sofort. Eine eigene Drohung löst eine gegnerische Mattdrohung nur, wenn sie diese konkret verhindert.',
        ['Vergleiche Angriff und sofortiges Matt.', 'Eine angegriffene Dame darf noch einen stärkeren Zug ausführen.', 'Nach Nf6 folgt Qxf7#.'],
        options=['Weil Nf6 illegal ist.', 'Weil Weiß mit Qxf7# mattsetzt.', 'Weil Springer in der Eröffnung grundsätzlich nicht entwickelt werden dürfen.'], correct=['B'], transfer='counterexample', objective='O3')
    a.exercise(game('e4 e5 Nf3 Nc6 Bb5 a6'), 'Warum kann Bxc6 trotz eines erneuten Läuferzuges sinnvoll zu untersuchen sein?',
        'Bxc6 ist ein konkreter Abtausch und verändert nach dxc6 die Bauernstruktur. Die allgemeine Tempoheuristik ersetzt die stellungsbezogene Abwägung nicht. Ein Vorteil wird hier nicht behauptet.',
        ['Eine Regel beschreibt häufig nützliches Verhalten.', 'Unterscheide zielloses Umherziehen von einem konkreten Abtausch.', 'Bxc6 tauscht den Läufer gegen den Springer.'],
        options=['Weil nach Bxc6 bereits Matt vorliegt.', 'Weil wiederholte Figurenbewegungen immer gut sind.', 'Weil der Zug einen konkreten Abtausch mit strukturellen Folgen ausführt.'], correct=['C'], objective='O3')
    a.error(game('e4 e5 Qh5 Nc6 Bc4'), 'Nf6', ['g6'], 'Qxf7#', 'Der Entwicklungszug beantwortet die Mattdrohung nicht; g6 unterbricht zunächst die Angriffslinie.')
    a.error(game('f3 e5'), 'g4', ['e3'], 'Qh4#', 'Der zweite Königsflügelbauernzug lässt ein unmittelbares Matt zu. e3 erhält den Bauern g2 als mögliche Sperre der Diagonale; damit ist f3 nicht allgemein empfohlen.', 'O3')
    return a


def safety():
    a = Author(2, 'figurensicherheit', 'Figurensicherheit: Angreifer, Verteidiger und Abtausch', '232–246; 283–285', [
        'Angriffe und Verteidigungen aus der tatsächlichen Brettgeometrie bestimmen.',
        'Eine ungeschützte gegnerische Figur legal und ohne unmittelbaren Materialrückverlust schlagen.',
        'Den Unterschied zwischen angegriffen, gedeckt und gefesselt an konkreten Stellungen erklären.'], [
        ('Vor dem Zug: Was hängt?', 'Suche zunächst ungedeckte Figuren beider Seiten. Ziehe jede beabsichtigte Schlagfolge auf dem Brett gedanklich nach und prüfe das Rückschlagen. Materialwerte sind nur eine Orientierung; Matt, Fesselung und Zwischenzüge können einen einfachen Zählvergleich überlagern.'),
        ('Zählen reicht nicht immer', 'Eine scheinbar vorhandene Verteidigung kann wegen einer Fesselung nicht ausführbar sein. Umgekehrt bedeutet eine Fesselung nicht automatisch Materialgewinn. Unterscheide absolute Fesselung an den König von relativer Fesselung an eine wertvolle Figur.')], ['htw-eroeffnung-mit-plan'])
    a.line(QUEEN, 'Rxd5', [('Der Turm schlägt die ungedeckte Dame.', 'Der schwarze König g8 kann d5 nicht in einem Zug erreichen.', 'Vor einem Schlagzug das mögliche Rückschlagen prüfen.')], reason='Eigene reduzierte Stellung für eine klare Angreifer-Verteidiger-Beziehung.')
    a.line(KNIGHT, 'Nxb5', [('Der Springer schlägt den ungedeckten Turm.', 'Der schwarze König g8 ist zu weit vom Zielfeld entfernt.', 'Springerangriffe überspringen Zwischenfelder.')], reason='Eigene Vergleichsstellung: andere Figur, dieselbe Sicherheitsprüfung.')
    a.line(game('e4 e5 Nf3 Nc6'), 'Nxe5 Nxe5', [
        ('Weiß schlägt absichtlich einen gedeckten Bauern.', 'Der Springer c6 kann auf e5 zurückschlagen.', 'Vor dem Materialgewinn alle gegnerischen Verteidiger prüfen.'),
        ('Schwarz schlägt den weißen Springer und erhält eine Figur für einen Bauern.', 'Die Antwort ist hier legal; es besteht keine Fesselung an den schwarzen König.', 'Den Verteidiger nicht bloß übersehen.')], chapter=1, reason='Absichtliches Fehlerbeispiel, keine Empfehlung für Weiß.')
    a.line(game('d4 d5 c4 e6 Nc3 Nf6'), 'Bg5 Be7', [
        ('Der Läufer stellt eine relative Fesselung des Springers gegen die Dame her.', 'Der Springer f6 steht nicht zwischen Läufer und König.', 'Eine relative Fesselung macht einen Springerzug nicht automatisch illegal.'),
        ('Schwarz entwickelt den Läufer und unterbricht die Linie zur Dame.', 'Der Springer ist danach nicht mehr in derselben relativen Fesselung.', 'Brettbeziehungen nach jedem Zug neu prüfen.')], chapter=1, reason='Allgemein bekannte Zugfolge als Kontrast zwischen absoluter und relativer Fesselung.')
    a.exercise(QUEEN, 'Weiß am Zug: Gewinne die ungeschützte Dame.', 'Rxd5 gewinnt die Dame. Auf d5 kann keine schwarze Figur den Turm unmittelbar zurückschlagen. Erst das konkrete Brettbild macht den Schlagzug sicher.',
        ['Suche nach einer gegnerischen Schwerfigur ohne Verteidiger.', 'Der Turm auf d1 hat eine freie d-Linie bis d5.', 'Spiele Rd1xd5.'], sans=['Rxd5'])
    a.exercise(at(KNIGHT).mirror(), 'Schwarz am Zug: Gewinne die ungeschützte weiße Schwerfigur.', 'Nxb4 schlägt den ungedeckten weißen Turm. Die umgekehrte Brettorientierung verändert die Springerbewegung nicht.',
        ['Suche einen Springerschlagzug.', 'Der schwarze Springer d5 erreicht b4.', 'Spiele Nd5xb4.'], sans=['Nxb4'], transfer='near_transfer', objective='O3')
    a.exercise(QUEEN, 'Wer verteidigt die schwarze Dame auf d5 unmittelbar?', 'Keine schwarze Figur verteidigt d5. Der König g8 und die Bauern f7, g7, h7 greifen d5 nicht an.',
        ['Verfolge schwarze Angriffe auf d5.', 'Bauern schützen nur ihre diagonalen Schlagfelder.', 'Es gibt hier keinen schwarzen Verteidiger von d5.'],
        options=['Der König g8.', 'Der Bauer f7.', 'Keine schwarze Figur.'], correct=['C'], objective='O1')
    a.exercise(game('e4 e5 Nf3 Nc6'), 'Welche Aussagen über e5 sind richtig?', 'Der Springer f3 greift e5 an, und der Springer c6 verteidigt e5. Nach Nxe5 Nxe5 verliert Weiß daher einen Springer für einen Bauern.',
        ['Prüfe Springerangriffe beider Farben.', 'f3–e5 und c6–e5 sind Springersprünge.', 'Angreifer und Verteidiger sind jeweils ein Springer.'],
        options=['Der weiße Springer f3 greift e5 an.', 'Der schwarze Springer c6 verteidigt e5.', 'Der schwarze Bauer e5 ist ungedeckt.', 'Der weiße Bauer e4 deckt e5.'], correct=['A','B'], objective='O1')
    absolute = '4k3/4n3/8/8/8/8/5PPP/4R1K1 b - - 0 1'
    a.exercise(absolute, 'Darf der schwarze Springer e7 nach c6 ziehen?', 'Nein. Ne7–c6 würde die e-Linie zwischen Re1 und Ke8 öffnen und den eigenen König im Schach lassen. Das ist eine absolute Fesselung.',
        ['Betrachte die e-Linie.', 'Der König steht hinter dem Springer.', 'Ein Zug darf den eigenen König nicht im Schach lassen.'],
        options=['Ja, weil Springer andere Figuren überspringen.', 'Nein, weil der Zug den eigenen König dem Turm aussetzt.', 'Nein, weil Springer nie rückwärts ziehen dürfen.'], correct=['B'], transfer='counterexample', objective='O3')
    a.exercise(game('d4 d5 c4 e6 Nc3 Nf6 Bg5'), 'Welche Fesselung liegt auf f6 vor?', 'Der Läufer g5 blickt über f6 und e7 auf die Dame d8. Ein Springerzug ist rechtlich möglich, kann aber die Dame angreifbar machen. Das ist eine relative Fesselung.',
        ['Verfolge die Diagonale g5–d8.', 'Hinter dem Springer steht eine Dame.', 'Der König steht auf e8 und nicht auf dieser Diagonale.'],
        options=['Eine absolute Fesselung an den König.', 'Eine relative Fesselung an die Dame.', 'Eine Fesselung an den Turm a8.'], correct=['B'], objective='O3')
    a.error(QUEEN, 'h3', ['Rxd5'], 'Qxd1+', 'Der Wartezug lässt die eigene Schwerfigur auf d1 fallen, statt die ungedeckte Dame zu gewinnen.')
    a.error(KNIGHT, 'Nb3', ['Nxb5'], 'Rxb3', 'Der Springer zieht auf die offene Linie des gegnerischen Turms und wird dort ungeschützt geschlagen.')
    return a


def calculation():
    a = Author(3, 'kandidaten-und-antworten', 'Variantenrechnung: Schach, Schlagen, Drohung', '512–514; 533; 536; 640–641', [
        'Schachgebote, Schlagzüge und konkrete Drohungen für beide Seiten als Kandidaten sammeln.',
        'Eine kurze forcierte Variante mit legaler gegnerischer Antwort nachrechnen.',
        'Eine Suchreihenfolge von einer automatischen Zugempfehlung unterscheiden.'], [
        ('Kandidaten systematisch finden', 'Beginne mit gegnerischen Drohungen und eigenen Schachgeboten, Schlagzügen und direkten Angriffen. Untersuche die gegnerische Antwort ebenso sorgfältig. Diese Suchroutine schränkt Kandidaten ein; sie beweist nicht, dass jeder Schachzug gut ist.'),
        ('Nach der ersten Antwort weiterdenken', 'Ein Doppelangriff wirkt nur, wenn die angegriffenen Ziele nach der Verteidigung noch erreichbar sind. Rechne mindestens bis zum erwarteten Materialgewinn oder bis zur Auflösung der Drohung. Das Modul prüft Einzelzüge; mehrzügiges Mitspielen ist kein Bestandteil dieser Importfassung.')], ['htw-figurensicherheit'])
    a.line(BACKRANK, 'Re8#', [('Der Turm setzt auf der Grundreihe matt.', 'Die Bauern f7, g7 und h7 versperren dem schwarzen König die Flucht.', 'Schachgebote zuerst prüfen, anschließend ihre tatsächliche Wirkung.')], reason='Eigene reduzierte Grundreihenstellung.')
    a.line('3k4/5ppp/8/3q4/8/8/5PPP/3R2K1 w - - 0 1', 'Rxd5+', [('Der Turm gewinnt die Dame mit Schach.', 'Der gegnerische König muss auf das Schach reagieren.', 'Schlagzug und Schach können sich verbinden.')], reason='Eigener Vergleich: derselbe Schlagzug erhält durch den Königsort zusätzlich Schach.')
    a.line(FORK, 'Nc6+ Kd6 Nxb8', [
        ('Der Springer greift König e7 und Dame b8 gleichzeitig an.', 'Der König steht im Schach; eine Damenrettung allein genügt nicht.', 'Zwei Ziele und eine erzwungene Reaktion gemeinsam suchen.'),
        ('Der König weicht dem Schach aus.', 'Dies ist eine legale Beispielverteidigung, nicht die einzig mögliche.', 'Auch den Verteidigungszug legal nachspielen.'),
        ('Der Springer schlägt die Dame auf b8.', 'Der Materialgewinn tritt erst nach dem zweiten weißen Zug ein.', 'Bis zum Ergebnis rechnen, nicht beim ersten Schach aufhören.')], chapter=1, reason='Eigene Springergabel mit legaler Beispielverteidigung.')
    bad_check = '6k1/5ppp/8/8/2B5/8/5PPP/6K1 w - - 0 1'
    a.line(bad_check, 'Bxf7+ Kxf7', [
        ('Weiß gibt absichtlich ein unzureichend begründetes Schach.', 'Der König g8 kann den Läufer auf f7 schlagen.', 'Ein Schachgebot rechtfertigt kein beliebiges Opfer.'),
        ('Schwarz schlägt den ungeschützten Läufer.', 'Der König zieht dabei auf kein weiß angegriffenes Feld.', 'Nach dem Schach die stärkste Antwort suchen.')], chapter=1, reason='Gegenbeispiel zu einem mechanischen Schachgebot; kein weißer Lösungsvorschlag.')
    a.exercise(FORK, 'Weiß am Zug: Finde den forcierten Doppelangriff.', 'Nc6+ greift den König e7 und die Dame b8 an. Nach einer legalen Königsantwort folgt Nxb8. Die Dame kann nicht einfach wegziehen, weil zunächst das Schach beantwortet werden muss.',
        ['Prüfe zuerst Springerschachgebote.', 'Ein Zielfeld greift e7 und b8 zugleich an.', 'Spiele Ne5–c6+.'], sans=['Nc6+'])
    a.exercise(at(BACKRANK).mirror(), 'Schwarz am Zug: Finde den sofortigen Abschluss auf der Grundreihe.', 'Re1# ist Matt: Die weiße Grundreihe wird beherrscht, während f2, g2 und h2 die Flucht des Königs einschränken.',
        ['Prüfe Turmschachgebote.', 'Die gegnerische Grundreihe ist schwach.', 'Ziehe den Turm von e8 nach e1.'], sans=['Re1#'], transfer='near_transfer', objective='O3')
    a.exercise(FORK, 'Welche zwei schwarzen Figuren greift der Springer nach Nc6+ an?', 'Ein Springer auf c6 greift e7 und b8 an: dort stehen der König und die Dame. Andere Ziele ersetzen diesen konkreten Doppelangriff nicht.',
        ['Verfolge die acht möglichen Springersprünge von c6.', 'e7 und b8 sind erreichbar.', 'Gesucht sind König und Dame.'],
        options=['König e7 und Dame b8.', 'König e7 und Bauer h7.', 'Dame b8 und Bauer f7.'], correct=['A'], objective='O1')
    a.exercise(game('e4 e5 Nf3 Nc6 Bc4 Nf6'), 'Was muss vor einem ruhigen weiteren weißen Entwicklungszug geprüft werden?', 'Beide Seiten haben Angriffsoptionen. Der Springer f6 greift e4 an. Das ist kein Beweis, dass Weiß nur einen Zug hat; es ist ein konkreter Prüfpunkt vor der Entscheidung.',
        ['Betrachte den letzten schwarzen Zug.', 'Der Springer f6 erreicht e4.', 'Frage nach gegnerischen Drohungen und eigenen forcierten Kandidaten.'],
        options=['Nur der eigene Plan, denn Schwarz hat bereits gezogen.', 'Gegnerische Drohungen, darunter der Angriff auf e4, und eigene forcierte Kandidaten.', 'Ausschließlich die nominellen Figurenwerte.'], correct=['B'], objective='O1')
    a.exercise(bad_check, 'Warum ist Bxf7+ hier kein begründeter Materialgewinn?', 'Nach Bxf7+ kann der schwarze König den Läufer legal mit Kxf7 schlagen. Weiß gibt einen Läufer für einen Bauern. Ein Schachgebot ist ein Kandidat, kein Qualitätsbeweis.',
        ['Spiele den Schachzug gedanklich aus.', 'Wer kann den Läufer auf f7 schlagen?', 'Der König g8 kann nach f7 ziehen.'],
        options=['Weil Läufer niemals mit Schach schlagen dürfen.', 'Weil nach Kxf7 der Läufer für einen Bauern verloren geht.', 'Weil Bxf7+ Patt setzt.'], correct=['B'], transfer='counterexample', objective='O3')
    a.exercise(FORK, 'Welche Aussagen zur Variante Nc6+ Kd6 Nxb8 sind richtig?', 'Kd6 ist eine legale Königsantwort. Nxb8 gewinnt anschließend die Dame. Das Lehrbeispiel macht Kd6 nicht zur einzigen legalen Antwort und beweist noch keine Wirkung des Trainings auf neue Stellungen.',
        ['Trenne Legalität, Materialgewinn und Allgemeinbehauptung.', 'Die Dame bleibt nach Kd6 auf b8.', 'Die Variante zeigt ein konkretes Ergebnis, keine universelle Regel.'],
        options=['Kd6 ist eine legale Antwort auf das Schach.', 'Nxb8 schlägt anschließend die Dame.', 'Kd6 ist die einzige legale Antwort.', 'Die Variante beweist einen Gewinn durch jedes Springerschach.'], correct=['A','B'], objective='O3')
    a.error(FORK, 'Nf3', ['Nc6+'], 'Qb1+', 'Der ruhige Springerzug verpasst den unmittelbar gewinnenden forcierten Doppelangriff; Schwarz erhält ein sicheres Schach mit der Dame.')
    a.error(bad_check, 'Bxf7+', ['Kf1'], 'Kxf7', 'Das bloße Schachgebot kostet den Läufer. Kf1 dient als konkrete erhaltende Vergleichsoption, nicht als allgemeines strategisches Gebot.')
    return a


def mates():
    a = Author(4, 'matt-ohne-patt', 'Gewinn abschließen: Matt geben, Patt vermeiden', '138–140; 149–156; 158–166; 219–223', [
        'Schachmatt und Patt anhand von Schachstatus und legalen Zügen unterscheiden.',
        'Ein unmittelbares Matt mit Schwerfiguren legal ausführen.',
        'Vor einem scheinbar einschränkenden Zug die gegnerischen Restzüge kontrollieren.'], [
        ('Schach und Fluchtfelder gemeinsam prüfen', 'Matt verlangt Schach und das Fehlen jeder legalen Abwehr. Ein König kann nicht nur fliehen; auch Schlagen und Dazwischenziehen sind zu prüfen. Zwei Schwerfiguren können Fluchtreihen abschneiden, während eine Figur das letzte Schach gibt.'),
        ('Den letzten gegnerischen Zug nicht versehentlich nehmen', 'Patt ist remis: Die Seite am Zug steht nicht im Schach und hat keinen legalen Zug. Gerade bei großem Materialvorteil prüfst du deshalb vor jedem ruhigen Damenzug die gesamte gegnerische Zugmenge. Die reduzierten Beispiele isolieren diesen Unterschied.')], ['htw-kandidaten-und-antworten'])
    a.line(MATE, 'Qb7#', [('Die gedeckte Dame setzt auf b7 matt.', 'Der König c6 schützt b7; a7 und b8 sind ebenfalls kontrolliert.', 'Matt vollständig prüfen: Schach und keine legale Abwehr.')], reason='Eigene reduzierte Damenmattstellung.')
    a.line(LADDER, 'Rf8#', [('Der Turm f1 setzt auf f8 matt.', 'Der Turm a7 kontrolliert die gesamte siebte Reihe.', 'Beim Treppenmotiv teilen die Türme Schach und Fluchtabschnitt auf.')], reason='Eigene Treppenmattstellung, keine übernommene Buchgrafik.')
    a.line(MATE, 'Qb6', [('Die Dame nimmt dem König absichtlich alle Restzüge ohne Schach.', 'Ka8 ist nicht im Schach, aber Schwarz hat keinen legalen Zug.', 'Keine legalen Züge ohne Schach bedeutet Patt, nicht Matt.')], chapter=1, reason='Absichtliches Pattgegenbeispiel zur Mattstellung.')
    a.line('4k3/8/4K3/8/8/8/8/7R w - - 0 1', 'Rh8#', [('Der Turm gibt Matt auf der achten Reihe.', 'Der eigene König e6 kontrolliert d7, e7 und f7.', 'Auch beim Turmmatt ist die Unterstützung des Königs entscheidend.')], chapter=1, reason='Eigener Vergleich: König und einzelner Turm statt zweier Türme.')
    a.exercise(MATE, 'Weiß am Zug: Setze sofort matt.', 'Qb7# setzt matt, weil die Dame Schach gibt, vom König c6 gedeckt ist und die Fluchtfelder kontrolliert. Alle hier vorhandenen Mattzüge werden als Lösung aufgenommen.',
        ['Prüfe ein Schach aus unmittelbarer Nähe.', 'Die Dame muss gegen Kxb7 gedeckt sein.', 'Spiele Qc7–b7#.'], sans=['Qb7#'])
    mirror = at(LADDER).mirror()
    a.exercise(mirror, 'Schwarz am Zug: Setze mit den beiden Türmen sofort matt.', 'Rf1# setzt matt. Der Turm a2 sperrt die zweite Reihe, während der andere Turm auf der ersten Reihe Schach gibt.',
        ['Ein Turm sperrt die Fluchtreihe.', 'Der Turm f8 kann auf die erste Reihe ziehen.', 'Spiele Rf8–f1#.'], sans=['Rf1#'], transfer='near_transfer', objective='O3')
    patt = at(MATE); patt.push_san('Qb6')
    a.exercise(patt, 'Schwarz am Zug: Wie endet diese Stellung?', 'Patt: Ka8 ist nicht im Schach und Schwarz hat keine legale Bewegung. Der Materialvorteil von Weiß ändert dieses Ergebnis nicht.',
        ['Steht der schwarze König im Schach?', 'Gibt es einen legalen schwarzen Zug?', 'Kein Schach und keine legalen Züge: Patt.'],
        options=['Weiß gewinnt durch Schachmatt.', 'Remis durch Patt.', 'Schwarz muss einen Bauern ziehen.'], correct=['B'], transfer='counterexample', objective='O3')
    a.exercise(LADDER, 'Welche Aufgaben übernehmen die Türme bei Rf8#?', 'Ra7 kontrolliert die Fluchtreihe, Rf8 gibt Schach. Das Zusammenspiel verhindert die Flucht nach g7 oder h7 und auf die Nachbarfelder der achten Reihe.',
        ['Betrachte die siebte und achte Reihe.', 'Ein Turm sperrt, der andere gibt Schach.', 'Ra7 sperrt Reihe 7; Rf8 gibt das letzte Schach.'],
        options=['Ra7 kontrolliert die siebte Reihe.', 'Rf8 gibt Schach auf der achten Reihe.', 'Ra7 greift den eigenen König an.', 'Beide Türme müssen auf derselben Linie stehen.'], correct=['A','B'], objective='O1')
    a.exercise(MATE, 'Warum darf Schwarz die Dame nach Qb7+ nicht einfach schlagen?', 'Der weiße König c6 greift b7 an. Kxb7 wäre ein Zug auf ein angegriffenes Feld und ist illegal.',
        ['Untersuche den weißen König.', 'c6 und b7 liegen diagonal nebeneinander.', 'Kc6 schützt b7.'],
        options=['Weil Könige grundsätzlich nicht schlagen dürfen.', 'Weil der weiße König c6 das Feld b7 kontrolliert.', 'Weil die Dame auf b7 unantastbar ist, unabhängig vom Brett.'], correct=['B'], objective='O1')
    a.exercise('4k3/8/4K3/8/8/8/8/7R w - - 0 1', 'Was macht Rh8 in dieser Stellung zum Matt?', 'Rh8 gibt Schach auf der achten Reihe. Der weiße König e6 deckt alle erreichbaren Ausweichfelder auf der siebten Reihe; der schwarze König kann weder den Turm schlagen noch das Schach blockieren.',
        ['Prüfe Schach und alle drei möglichen Felder auf Reihe 7.', 'Der weiße König deckt d7, e7 und f7.', 'Es bleibt keine legale Abwehr.'],
        options=['Nur der materielle Turmvorteil.', 'Der schwarze König steht nach Rh8 nicht im Schach.', 'Turmschach plus Kontrolle der Fluchtfelder durch den König.'], correct=['C'], objective='O3')
    a.error(MATE, 'Qb8+', ['Qb7#'], 'Kxb8', 'Das ungedeckte Schach Qb8+ verliert die Dame durch Kxb8 und führt zum Remis mit zwei Königen. Qb7# wäre dagegen Matt.', 'O3')
    a.error(at(MATE).mirror(), 'Qb1+', ['Qb2#'], 'Kxb1', 'Auch mit Schwarz braucht die Dame Deckung: Qb1+ verliert sie durch Kxb1; Qb2# wäre Matt. Die Pattgefahr wird getrennt in Lernpfad und Auswahlaufgabe geprüft.', 'O3')
    return a


def pawn_endgames():
    a = Author(5, 'bauernendspiele', 'Bauernendspiele: Tempo, Quadrat und Königsunterstützung', '453–463', [
        'Das Zugrecht bei der Quadratregel ausdrücklich berücksichtigen.',
        'Einen freien Bauern rechtzeitig vorrücken oder mit dem König in sein Quadrat eintreten.',
        'Die Grenzen einer Faustregel bei gedeckten Bauern und Randbauern erkennen.'], [
        ('Das Wettrennen zählt Halbzüge', 'Das Quadrat des Bauern ist eine schnelle Orientierung, wenn ein König einen ungestützten Freibauern verfolgen muss. Zähle bis zur Umwandlung und berücksichtige das Zugrecht. Eine Bauernumwandlung nützt nichts, wenn die neue Figur sofort legal geschlagen wird. Die Beispiele beginnen bereits jenseits der Ausgangsreihe; ein anfänglicher Doppelschritt ist hier kein Sonderfall.'),
        ('König und Bauer arbeiten zusammen', 'Sobald der eigene König eingreift, reicht das bloße Quadrat nicht mehr. Die Königskontrolle verhindert Schläge und verschafft Einbruchsfelder. Opposition ist ein Mittel zum Erreichen solcher Felder, kein Selbstzweck. Beim Randbauern kann die vom Verteidiger erreichte Umwandlungsecke einen Gewinn verhindern.')], ['htw-matt-ohne-patt'])
    a.line(SQUARE, 'h6 Ke6 h7', [
        ('Der Freibauer beginnt rechtzeitig seinen Lauf.', 'Der schwarze König d6 ist außerhalb der rechtzeitig erreichbaren Umwandlungsroute.', 'Beim Bauernrennen zählt das Zugrecht.'),
        ('Der König nähert sich dem Bauern.', 'Nach dem bereits erfolgten h6 kommt er zu spät.', 'Nicht allein Entfernung auf dem Ausgangsbild zählen.'),
        ('Der Bauer erreicht die siebte Reihe.', 'h8 ist frei und wird vom König e6 nicht kontrolliert.', 'Vor der Umwandlung das Zielfeld und mögliche Schläge prüfen.')], reason='Eigenes Bauernrennen mit festgelegtem Zugrecht.')
    defender = at(SQUARE); defender.turn = chess.BLACK
    a.line(defender, 'Ke6 h6 Kf6 h7 Kg7', [
        ('Schwarz tritt rechtzeitig in das Bauernquadrat ein.', 'h8 bleibt über f6 und g7 erreichbar.', 'Ein gewonnenes Tempo kann das Ergebnis ändern.'),
        ('Weiß versucht dennoch zu laufen.', 'Der König darf jedes Tempo ebenfalls nutzen.', 'Beide Seiten abwechselnd rechnen.'),
        ('Der König kommt näher an h8.', 'Die gerade Linie des Bauern ist nun rechtzeitig abfangbar.', 'Keine gegnerischen Züge auslassen.'),
        ('Der Bauer erreicht h7.', 'Die Umwandlung allein garantiert noch keinen Gewinn.', 'Das Feld nach der Umwandlung prüfen.'),
        ('Der König erreicht g7 und kontrolliert h8.', 'Nach h8=Q folgt Kxh8.', 'Eine sofort verlorene Umwandlungsfigur löst das Problem nicht.')], reason='Gleiche Figuren, anderes Zugrecht: Verteidigung im Quadrat.')
    a.line(ESCORT, 'Kd6 Kd8 e6 Ke8 e7', [
        ('Der König räumt e6 und unterstützt den Bauern von d6.', 'Der Bauer darf nicht ungedeckt in den König laufen.', 'Aktiven König und Bauernfortschritt koordinieren.'),
        ('Schwarz hält sich vor dem Bauern.', 'Dies ist eine Beispielantwort, keine vollständige Verteidigungsanalyse.', 'Die tatsächlichen Königskontrollen beachten.'),
        ('Der Bauer rückt auf ein vom König gedecktes Feld vor.', 'Kd6 kontrolliert e6.', 'Gedecktes Vorrücken unterscheidet sich vom Sololauf.'),
        ('Der König weicht auf e8 aus.', 'd7 und e7 sind durch den weißen König eingeschränkt.', 'Die legalen Fluchtfelder des Verteidigers prüfen.'),
        ('Der Bauer erreicht gedeckt die siebte Reihe.', 'Die Umwandlung muss weiterhin vorbereitet werden.', 'Nicht vor dem erreichten Ergebnis aufhören zu rechnen.')], chapter=1, reason='Eigene Stellung zur Königsunterstützung, keine vollständige Endspieltheorie.')
    a.line(ROOKPAWN, 'Kb6', [('Der König nimmt dem Verteidiger den letzten legalen Zug.', 'Ka8 ist nicht im Schach; der Bauer a7 kann nicht vorziehen.', 'Randbauer und erreichte Umwandlungsecke können einen Gewinn verhindern.')], chapter=1, reason='Eigenes Randbauerngegenbeispiel: Patt trotz Bauernvorteil.')
    a.exercise(SQUARE, 'Weiß am Zug: Erhalte den Gewinn im Bauernrennen.', 'h6 hält den schwarzen König außerhalb der rechtzeitig erreichbaren Route. Nach h6 Ke6 h7 Kf6 h8=Q ist die Dame nicht sofort schlagbar. Ein Königszug wie Kb1 verschenkt das entscheidende Tempo.',
        ['Zähle die Bauernzüge bis h8.', 'Ein weißer Königszug hilft dem weit entfernten Bauern nicht rechtzeitig.', 'Spiele h5–h6.'], sans=['h6'])
    mirror_defender = defender.mirror()
    a.exercise(mirror_defender, 'Weiß am Zug: Halte den schwarzen Freibauern rechtzeitig auf.', 'Ke3 tritt in das Quadrat des schwarzen h-Bauern ein. Nach ...h3 Kf3 ...h2 Kg2 kann h1=Q mit Kxh1 beantwortet werden. Auch andere gleichwertige Königszüge benötigen Prüfung.',
        ['Du spielst hier den verteidigenden König.', 'Das Ziel ist h1; nähere dich über die dritte Reihe.', 'Ziehe Kd3–e3.'], sans=['Ke3'], transfer='near_transfer', objective='O3')
    a.exercise(SQUARE, 'Welche Änderung ist in dieser konkreten Stellung entscheidend für das Bauernrennen?', 'Mit Weiß am Zug kommt h6 rechtzeitig. Mit Schwarz am Zug erreicht ...Ke6 das Quadrat und erlaubt späteres Abfangen. Das Zugrecht ändert hier das Ergebnis.',
        ['Vergleiche denselben Aufbau mit vertauschtem Zugrecht.', 'Jede Seite benötigt für jeden Königsschritt einen Zug.', 'Wer zuerst zieht, gewinnt oder verliert ein entscheidendes Tempo.'],
        options=['Das Zugrecht.', 'Die optische Farbe der Brettfelder.', 'Ob das Brett aus weißer Sicht angezeigt wird.'], correct=['A'], objective='O1')
    after = at(defender)
    for san in 'Ke6 h6 Kf6 h7 Kg7'.split(): after.push_san(san)
    a.exercise(after, 'Warum gewinnt h8=Q hier nicht?', 'Der schwarze König g7 kontrolliert h8 und kann die Umwandlungsfigur sofort mit Kxh8 schlagen. Danach stehen nur noch die beiden Könige auf dem Brett.',
        ['Betrachte den König g7.', 'Er kann diagonal nach h8 schlagen.', 'Nach der Umwandlung folgt Kxh8.'],
        options=['Weil ein h-Bauer nicht umwandeln darf.', 'Weil Schwarz Kxh8 spielen kann.', 'Weil Weiß bereits im Schach steht.'], correct=['B'], objective='O1')
    a.exercise(ROOKPAWN, 'Was passiert nach Kb6?', 'Patt. Der schwarze König a8 steht nicht im Schach, a7 ist vom weißen König gedeckt, und b7 sowie b8 sind kontrolliert. Schwarz hat keine andere Figur.',
        ['Prüfe Schach und alle möglichen Königszüge.', 'Der Randbauer kontrolliert b8.', 'Nach Kb6 bleibt Schwarz ohne legalen Zug und ohne Schach.'],
        options=['Weiß setzt sofort matt.', 'Schwarz kann legal Kxa7 spielen.', 'Remis durch Patt.'], correct=['C'], transfer='counterexample', objective='O3')
    a.exercise(ESCORT, 'Welche Aussagen über die Unterstützung des e-Bauern sind richtig?', 'Ke6 besetzt zunächst e6, deshalb ist e5–e6 jetzt nicht legal. Nach Kd6 wird e6 frei und gleichzeitig vom König d6 gedeckt. Der König unterstützt den Fortschritt; der Bauer läuft nicht isoliert.',
        ['Vergleiche die Stellung vor und nach Kd6.', 'Ein eigener König blockiert ebenfalls ein Bauernfeld.', 'Kd6 räumt und schützt e6 zugleich.'],
        options=['e5–e6 ist in der Ausgangsstellung legal.', 'Der König e6 blockiert zunächst e6.', 'Nach Kd6 deckt der weiße König e6.', 'Könige dürfen im Endspiel direkt nebeneinander stehen.'], correct=['B','C'], objective='O3')
    a.error(SQUARE, 'Kb1', ['h6'], 'Ke6', 'Der Königszug verschenkt das entscheidende Tempo; Schwarz tritt in das Quadrat ein und fängt den Bauern bei korrekter Fortsetzung ab.')
    a.error(defender, 'Kc6', ['Ke6'], 'h6', 'Der König entfernt sich vom rechtzeitigen Abfangweg. Weiß beginnt den Lauf, während ...Ke6 das Remis erhalten hätte.')
    return a


def planning():
    a = Author(6, 'stellungsplan', 'Stellungsplanung: offene Linien, Hebel und Gegenplan', '283–285; 557–559; 590–592; 640–641', [
        'Ein konkretes Stellungsmerkmal statt eines allgemeinen Angriffswunsches benennen.',
        'Eine offene Linie oder einen Bauernhebel als bedingten Plankandidaten begründen.',
        'Vor einer strategischen Verbesserung gegnerische Drohungen und taktische Folgen prüfen.'], [
        ('Vom Merkmal zum Plan', 'Beginne mit etwas Sichtbarem: eine offene Linie, eine blockierte Figur oder eine Bauernspannung. Nenne dann die beabsichtigte Verbesserung und die gegnerische Antwort. Das ist eine Planhypothese, kein gesicherter Vorteil. Die Aufgaben verwenden Auswahlantworten, weil mehrere Züge denselben sinnvollen Plan verfolgen können.'),
        ('Der Gegenplan gehört zur Entscheidung', 'Eine offene Linie ist wertlos, wenn ein taktischer Einbruch den eigenen König mattsetzt. Prüfe vor der Umsetzung jede forcierte gegnerische Antwort. Ein Bauernhebel verändert dauerhaft die Struktur; beurteile danach auch neu geöffnete Linien für den Gegner.')], ['htw-kandidaten-und-antworten'])
    a.line(OPENFILE, 'Re1', [('Der Turm gelangt auf eine offene Linie.', 'Die e-Linie enthält keinen Bauern beider Farben; der Nutzen eines Einbruchs muss noch geprüft werden.', 'Ein Stellungsmerkmal begründet einen Kandidaten, keinen garantierten Vorteil.')], reason='Eigene reduzierte Stellung mit mehreren offenen Linien.')
    a.line(BREAK, 'c4 dxc4 Bxc4', [
        ('Weiß stellt die Bauernspannung im Zentrum her.', 'Schwarz muss nicht automatisch schlagen; dxc4 ist eine Beispielantwort.', 'Vor einem Hebel Struktur und Rückschläge ansehen.'),
        ('Schwarz löst die Spannung durch einen Schlagzug auf.', 'Die d-Linie verliert dadurch ihren schwarzen Bauern.', 'Auch der Gegner entscheidet über die Struktur.'),
        ('Der Läufer schlägt zurück und wird auf der Diagonale aktiver.', 'Die neue Stellung muss einschließlich gegnerischer Türme neu beurteilt werden.', 'Ein Hebel kann Figuren aktivieren und zugleich gegnerische Linien öffnen.')], reason='Eigene einfache Zentralstellung zur Verbindung von Hebel und Figurenaktivität.')
    a.line(PLAN, 'Ra7 Re1#', [
        ('Weiß verfolgt absichtlich den aktiven Einbruch auf die siebte Reihe.', 'Der eigene König hat kein Fluchtfeld; die erste Reihe wird verlassen.', 'Aktivität rechtfertigt das Übersehen eines Matts nicht.'),
        ('Schwarz nutzt die geschwächte Grundreihe zum Matt.', 'f2, g2 und h2 nehmen dem König die Flucht.', 'Den stärksten gegnerischen Zug vor dem eigenen Plan berechnen.')], chapter=1, reason='Konkretes Gegenbeispiel: aktiver Turmplan scheitert an einer Mattdrohung.')
    a.line(PLAN, 'Rc1 Re1+ Rxe1', [
        ('Der Turm bleibt so auf der ersten Reihe, dass er einen Einbruch auf e1 schlagen kann.', 'Die Stellung wird dadurch nicht automatisch gewonnen.', 'Aktivität und Schutz der Grundreihe zusammen planen.'),
        ('Schwarz versucht den Einbruch auf e1 als Lehrbeispiel.', 'Dies ist nicht dieselbe Mattstellung wie nach Ra7.', 'Den Unterschied an der tatsächlich verbleibenden Verteidigung prüfen.'),
        ('Weiß schlägt den eingedrungenen Turm.', 'Das Schach wird durch einen legalen Schlagzug abgewehrt.', 'Eine Verteidigung muss nach der gegnerischen Antwort noch vorhanden sein.')], chapter=1, reason='Vergleichspfad: Rc1 erhält eine konkrete Abwehr gegen das vorgestellte Re1-Schach.')
    a.exercise(OPENFILE, 'Warum ist die e-Linie ein nachvollziehbarer Plankandidat für den Turm?', 'Auf der e-Linie stehen keine Bauern. Ein Turm könnte dort freie Felder kontrollieren. Das ist eine Begründung zur Untersuchung von Re1, kein Nachweis eines erzwungenen Einbruchs oder eindeutigen Bestzugs.',
        ['Untersuche die e-Linie auf Bauern.', 'Eine offene Linie enthält keinen Bauern beider Farben.', 'Re1 ist ein begründbarer Kandidat, dessen Folgen noch zu prüfen sind.'],
        options=['Weil auf der e-Linie keine Bauern stehen.', 'Weil Re1 sofort mattsetzt.', 'Weil nur die e-Linie offen ist.'], correct=['A'], objective='O1')
    a.exercise(BREAK, 'Welche konkrete Veränderung kann c4 dxc4 Bxc4 bewirken?', 'Der weiße Läufer gelangt von d3 nach c4, während der schwarze d-Bauer die d-Linie verlässt und geschlagen wird. Schwarz hätte auch andere Antworten; die Folge ist ein Beispiel, keine erzwungene Reaktion.',
        ['Verfolge Bauer c3 und Läufer d3.', 'Nach dem Abtausch gelangt der Läufer nach c4.', 'Die Bauernstruktur und die Läuferstellung ändern sich gleichzeitig.'],
        options=['Der weiße Läufer wird nach c4 gebracht.', 'Schwarz ist nach c4 zu dxc4 gezwungen.', 'Die d-Linie verliert ihren schwarzen Bauern.', 'Die Struktur bleibt vollständig unverändert.'], correct=['A','C'])
    near = at(OPENFILE).mirror()
    a.exercise(near, 'Schwarz am Zug: Welche Aussage zu ...Re8 ist als Planbegründung korrekt?', 'Die e-Linie ist bauernfrei. Daher ist ein Turmzug dorthin als Aktivierungsidee untersuchbar. Mehrere offene Linien und gegnerische Antworten schließen einen automatischen Bestzugschluss aus.',
        ['Betrachte die Bauern auf der e-Linie.', 'Es steht dort kein Bauer.', 'Eine offene Linie ist ein Merkmal, noch kein Gewinnbeweis.'],
        options=['...Re8 ist wegen der offenen e-Linie ein untersuchbarer Aktivierungsplan.', '...Re8 gewinnt zwangsläufig die Dame.', 'Schwarz besitzt keinen Turm.'], correct=['A'], transfer='near_transfer', objective='O3')
    a.exercise(PLAN, 'Warum scheitert der scheinbar aktive Zug Ra7?', 'Nach Ra7 folgt Re1#. Der weiße Turm kann das Grundreihenschach nicht mehr abwehren, und der König hat kein Fluchtfeld. Ein aktiver Einbruch ist hier taktisch unzureichend.',
        ['Prüfe das stärkste gegnerische Schach.', 'Die weiße erste Reihe wird verlassen.', 'Schwarz spielt Re1#.'],
        options=['Weil Türme nie die siebte Reihe betreten dürfen.', 'Weil Schwarz mit Re1# mattsetzt.', 'Weil Ra7 illegal ist.'], correct=['B'], transfer='counterexample', objective='O3')
    a.exercise(PLAN, 'Welche Fragen gehören vor einen Turmplan in dieser Stellung?', 'Die gegnerische Grundreihendrohung und die vorhandene Antwort auf ...Re1 sind konkret zu prüfen. Ein allgemeines Aktivitätsprinzip ersetzt diese Rechnung nicht.',
        ['Prüfe den König vor dem Raumgewinn.', 'Untersuche ...Re1 und eine mögliche Abwehr.', 'Gegnerischer Einbruch und eigene Antwort gehören zusammen.'],
        options=['Hat der weiße König ein Fluchtfeld?', 'Kann der eigene Turm nach einem Einbruch auf e1 noch schlagen?', 'Darf ich gegnerische Schachgebote ignorieren, wenn ich aktiv spiele?'], correct=['A','B'], objective='O3')
    a.exercise(BREAK, 'Welche Aussage beschreibt einen Bauernhebel sachlich?', 'Ein Bauernhebel stellt Bauernspannung her oder löst sie auf und kann Linien öffnen. Ob das günstig ist, hängt von Figurenstellung und gegnerischen Antworten ab. Die bloße Legalität oder das Wort Hebel genügt nicht.',
        ['Ein Bauernzug verändert Linien dauerhaft.', 'Auch der Gegner kann geöffnete Linien nutzen.', 'Der Plan braucht eine konkrete stellungsbezogene Begründung.'],
        options=['Jeder Bauernhebel gewinnt Material.', 'Ein Hebel ist eine bedingte Strukturänderung, deren Folgen für beide Seiten zu prüfen sind.', 'Ein Bauernhebel lässt die Bauernstruktur unverändert.'], correct=['B'], objective='O1')
    a.error(PLAN, 'Ra7', ['Rc1'], 'Re1#', 'Aktivität auf der siebten Reihe wird vor der konkreten Königssicherheit priorisiert und erlaubt Matt.', 'O3')
    a.error(PLAN, 'Re1', ['Rc1'], 'Rxe1#', 'Die offene e-Linie wird mechanisch besetzt; der gegnerische Turm schlägt mit Matt. Rc1 erhält gegen ...Re1 dagegen eine Schlagabwehr.', 'O3')
    return a


def build():
    return [fn().finish() for fn in (openings, safety, calculation, mates, pawn_endgames, planning)]


if __name__ == '__main__':
    rows = build()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / 'manifest.json').write_text(json.dumps(dict(schema_version='how-to-win-module-bundle-v1',
        status='draft', source=PDF.name, modules=rows, total_exercises=sum(r['exercises'] for r in rows)), ensure_ascii=False, indent=2)+'\n')
    for row in rows:
        print(f'{row["module_id"]}: {row["nodes"]} Knoten, {row["exercises"]} Aufgaben, {len(row["editorial_gaps"])} offene Freigabekriterien')
