"""Build the source-bound Italian course with the existing knowledge contract.

Run with the project virtualenv. No database or publication state is changed.
PDF page numbers below refer to the supplied files, not a missing complete book.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import chess
import chess.pgn

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'backend'))
from app.knowledge import compile_package, editorial_gaps
from app.knowledge_schema import DraftPackage
from app.openings import position_key

OUT = PROJECT / 'docs/openings/italian'
PACKAGE = PROJECT / 'backend/data/knowledge/italian-0.1.1.json'
ITALIAN_BASELINE = PROJECT / 'backend/data/knowledge/italian-0.1.0.json'
BASE = PROJECT / 'backend/data/knowledge/damengambit-0.3.0.json'
DATE = '2026-12-09'
VERSION = '0.1.1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


# title, author, year, exact file, pages, inspected pages, limitations
SOURCES = [
    ('S01', 'Modern Chess Openings, 15th edition', 'Nick de Firmian', 2008,
     'docs/openings/modern-chess-openings-15th-edition-0-15nbsped-0812936825-9780812936827_compress.pdf',
     766, [2, 3, 4, *range(34, 50), 170],
     'Ältere Theorie; Tabellen und Figurenschrift teils fehlerhaft extrahiert. Nur ausgewählte italienische Seiten ausgewertet.'),
    ('S02', 'Winning with the Slow (but Venomous!) Italian', 'Karsten Müller; Georgios Souleidis', 2016,
     'docs/openings/italian/italian-chess.pdf', 22, list(range(1, 23)),
     'Auszug: Inhaltsverzeichnis, Vorwort, Konzept S. 11–13 und Kapitel 3 S. 26–40; Strategie- und Endspielkapitel fehlen.'),
    ('S03', 'The Modernized Italian Game for White', 'Alexander Kalinin; Nikolai Kalinichenko', 2021,
     'docs/openings/italian/Modernized-Italian-Game.pdf', 18, list(range(1, 19)),
     '18-seitige Leseprobe, kein Vollbuch. Kapitel 2–4 nur im Inhaltsverzeichnis. Steinitz–Zukertort bricht ab.'),
    ('S04', 'Battling the Aggressive Italian Game: Calm Precision Against Fierce Attacks', 'Milos Pavlovic', 2025,
     'docs/openings/italian/BATTLING-THE-AGGRESSIVE-ITALIAN.pdf', 15, list(range(1, 16)),
     'Leseprobe bis S. 15. Figurensymbole fehlen im Text; Hauptlinie auf PDF-S. 12–13 zusätzlich visuell kontrolliert.'),
    ('S05', 'Beating 1 e4 e5', 'John Emms', 2010,
     'docs/openings/italian/Microsoft Word - Beating 1 e4 e5 typeset.doc.pdf', 13, list(range(1, 14)),
     'Auszug mit Einleitung und Kapitel 2 S. 49–56. Zweispaltige Extraktion benötigt manuelle Zuordnung; keine vollständige Theorie.'),
    ('S06', 'Italian Game: Complete Opening Guide & Variations', 'Federico Vinas / 365Chess', 2026,
     'docs/openings/italian/Italian Game_ Complete Opening Guide & Variations.pdf', 39,
     [*range(1, 5), *range(8, 40)],
     'Webausdruck vom 08.12.2026. Teils illegale oder fehlerhaft bezeichnete Züge (z. B. „…ed5“, Bb5 ohne Schachzeichen). Modellpartien abgeschnitten; keine vollständigen PGNs oder verlässlichen Populationsfilter.'),
    ('S07', 'Italian Game Table Repertoire 2025 (F)', None, None,
     'docs/openings/italian/Italian Game Table Repertoire 2025 (F).pdf', 25, [1, 2, 3, 4, 25],
     'Autor und Erscheinungsjahr nicht verifiziert; „2025“ ist nur Teil des Dateinamens. Tabellen ohne ausreichende Planerklärungen. Inventarquelle, keine alleinige Theoriebegründung.'),
    ('S10', 'Italienische Partie: kompletter Leitfaden und Strategie', 'WhyThisMove; Einzelautor nicht ausgewiesen', None,
     'docs/openings/italian/Italienische Partie_ kompletter Leitfaden und Strategie _ WhyThisMove.pdf', 15,
     [1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15],
     'Während der Bearbeitung hinzugekommener Webausdruck vom 09.12.2026. Nur ergänzende Orientierung: pauschale Vorteilsaussagen und f7-Erklärungen ohne konkrete Evidenz, keine nachprüfbaren Enginebudgets. Keine alleinige Grundlage für Kursbehauptungen.'),
    ('S11', 'The Chess “Italian Game” Handbook: Traps for White', 'Ihechikara Abba / freeCodeCamp', 2026,
     'docs/openings/italian/The Chess _Italian Game_ Handbook_ Traps for White.pdf', 50,
     [*range(1, 8), *range(32, 38), *range(45, 50)],
     'Webausdruck vom 09.12.2026, Artikel vom 16.02.2026. Konstruierte Fallen, ausdrücklich keine Meisterpartien. Wertungen und Häufigkeitsaussagen ohne ausreichende Nachweise nicht übernommen.'),
]

# passage id, source, PDF pages, printed book pages, precise context
PASSAGES = [
    ('T01', 'S01', [34, 35, 36, 37], '18–21', 'Giuoco Piano, Zentrum mit c3/d4, Bd2 und Möller-Angriff'),
    ('T02', 'S02', [3, 4, 5, 6, 7], '9–13', 'Konzept: d3, Nbd2–f1–g3, h3, Re1, …d5 und Ausnahmen'),
    ('T03', 'S03', [12, 13], '12–13', 'Italienische und spanische Stellung vergleichen; keine Stellungsidentität behauptet'),
    ('T04', 'S03', [14, 15], '14–15', 'Mason–Winawer, Vienna 1882, vollständige Hauptlinie bis 44.Bc8+ 1–0'),
    ('T05', 'S04', [12, 13, 14], '12–14', '4.Ng5 d5 5.exd5 Na5, …c6 und …bxc6 als Entwicklungskompensation'),
    ('T06', 'S01', [42, 43], '26–27', 'Evans: Annahme mit …Ba5, Ablehnung …Bb6 und Lasker-Verteidigung'),
    ('T07', 'S02', [8, 9, 10], '26–28', 'Zweispringerspiel 4.d3 Be7; 4…h6 und vorbereiteter Zentralvorstoß'),
    ('T08', 'S05', [6, 7, 8, 9, 10], '49–53', 'Emms–Flear, Southend 2009, …g5, N×g5 und Turmschwenk'),
    ('T09', 'S05', [10, 11, 12, 13], '53–56', 'Emms–Greet, Douglas 2005, …d5/…f6, Isolani und Endspiel'),
    ('T10', 'S01', [46, 47, 48, 49], '30–33', 'Zweispringerspiel: 4.Ng5, 4.d4 und 4.Nc3; Gegenstoß …d5'),
    ('T11', 'S06', [25, 26, 27, 28, 29, 31, 33], None, 'Fried Liver, Vier-Springer, Scotch-Gambit, Nebenwege und ersticktes Matt'),
    ('T12', 'S01', [170], '154', 'Ungarisch 3…Be7 mit d4/d6 und Pariser Verteidigung 3…d6'),
    ('T13', 'S06', [9, 10, 19, 20, 21, 22], None, 'Evans angenommen und abgelehnt; …Bf8 als eigener Nebenweg'),
    ('T15', 'S11', [32, 33, 34, 35, 36, 37], None, 'Game #3 – Legal’s Mate: 6.Nxe5 Bxd1 7.Bxf7+ Ke7 8.Nd5#; konstruierte Fallenfolge'),
]


# Each chapter teaches the decision used by its first guided task.
CHAPTERS = [
    ('CH01', 'Italienisch erkennen: Zentrum und f7',
     'Ich erkenne die Grundstellung und unterscheide einen bestehenden Angriff auf f7 von einem tragfähigen Opfer.',
     ['P01'], 'Nach 1.e4 e5 2.Nf3 Nc6 3.Bc4 schaust du zuerst auf Zentrum, Entwicklung und König. Der Läufer greift f7 an; daraus folgt noch kein Figurenopfer.'),
    ('CH02', 'Giuoco Pianissimo: entwickeln und umgruppieren',
     'Ich bereite d3–d4 vor und prüfe vor Re1 und Nf1 das schwarze Gegenspiel.',
     ['P02', 'P03'], 'c3 stützt einen späteren Vorstoß d4, d3 hält e4. Spiele die Entwicklung und das Manöver Nbd2–f1–g3 am Brett nach. Vergleiche anschließend die Zugumstellung aus dem Zweispringerspiel.'),
    ('CH03', 'Schwarz spielt …d5: den Zeitpunkt beurteilen',
     'Ich unterscheide den verfrühten Gegenstoß ohne Rochade von einem vorbereiteten …d5 mit aktiven Figuren.',
     ['P04', 'P05'], '…d5 ist ein Befreiungshebel, dessen Wirkung von Entwicklung und Königssicherheit abhängt. Vergleiche die offene Diagonale nach exd5 mit einer Stellung, in der Schwarz rochiert hat.'),
    ('CH04', 'Offenes Italienisch: Schachgebote und Isolani',
     'Ich beantworte …Bb4+ bewusst und erkenne Aktivität und Blockade beim isolierten d-Bauern.',
     ['P06', 'P07'], 'Nach c3 und d4 wird das Zentrum sofort geöffnet. Spiele beide Schläge und …Bb4+ einzeln nach. Bd2 führt zu anderen Figuren und Risiken als Nc3 mit einem Bauernangebot.'),
    ('CH05', 'Evans-Gambit: Tempi gegen einen Bauern',
     'Ich erkläre die Funktion von b4 und c3 und unterscheide Annahme, Ablehnung und Rückgabe des Gambitbauern.',
     ['P08', 'P09', 'P10'], 'b4 greift den Läufer c5 an. Nach …Bxb4 gewinnt c3 ein Entwicklungstempo; die folgende Zentralöffnung verlangt weiterhin konkrete Rechnung. Schwarz kann ablehnen oder Material zugunsten der Entwicklung zurückgeben.'),
    ('CH06', 'Zweispringerspiel: f7 und aktives Gegenspiel',
     'Ich erkenne nach Ng5 die Funktion von …d5 und …Na5 und bewerte die Initiative getrennt vom Mehrbauern.',
     ['P11', 'P12', 'P13'], 'Mit …Nf6 greift Schwarz e4 an. 4.Ng5 verschärft das Spiel gegen f7. Der zentrale Gegenstoß …d5 unterbricht die Läuferdiagonale; …Na5 greift den Läufer an und nimmt ein Bauernopfer in Kauf.'),
    ('CH07', 'Ruhiges Zweispringerspiel und schottischer Übergang',
     'Ich entscheide zwischen einem d3-Aufbau und einer sofortigen Zentralöffnung, ohne beide Varianten zu vermischen.',
     ['P14', 'P15'], '4.d3 stützt e4. Nach …Bc5 ist eine Zugumstellung möglich; …Be7 führt zu einem eigenen Aufbau. 4.d4 öffnet das Zentrum und kann in das Schottische Gambit übergehen.'),
    ('CH08', 'Nebenwege und taktische Gegenbeispiele',
     'Ich prüfe gegnerische Schachs und Doppelangriffe vor einem Bauerngewinn und reagiere auf ruhige Nebenverteidigungen mit Entwicklung.',
     ['P16', 'P17', 'P18', 'P19', 'P21', 'P22'], 'Ungarisch und Paris lassen Weiß Raum für d4. Im Vier-Springer-Aufbau kann …Nxe4 mit …d5 verbunden werden. Gegen …Nd4 und im Legal-Motiv müssen beide Seiten vor Materialgewinn die Schachs prüfen. Ein ausdrücklich konstruiertes Gegenbeispiel ergänzt die Kontrolle angegriffener Figuren.'),
    ('CH09', 'Modellpartien, Strukturwandel und Transfer',
     'Ich erkenne nach einem Strukturwechsel den neuen Plan und prüfe die Grenzen von Königsangriff, Isolani und Springerumgruppierung.',
     ['P20'], 'Mason–Winawer zeigt die offene f-Linie und einen späteren Zentralstoß; Emms–Flear einen Figurenangriff; Emms–Greet den Übergang in ein Endspiel. Das Ergebnis erklärt nicht automatisch die Qualität jedes früheren Zuges.'),
]

# id, SAN from standard start, chapter, source passage, variant name, move role
LINES = [
    ('P01', 'e4 e5 Nf3 Nc6 Bc4', 'CH01', 'T02', 'Grundstellung', 'repertoire'),
    ('P02', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Nbd2 a6 Bb3 Ba7 h3 h6 Re1 Re8 Nf1 Be6 Ng3 Qd7 Bc2 d5', 'CH02', 'T02', 'Giuoco Pianissimo', 'repertoire'),
    ('P03', 'e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Bc5 c3 d6 O-O O-O', 'CH02', 'T02', 'Zugumstellung aus …Nf6', 'repertoire'),
    ('P04', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d5 exd5 Nxd5 Qb3', 'CH03', 'T02', 'Verfrühtes …d5 ohne Rochade', 'illustration'),
    ('P05', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 a6 Bb3 Ba7 Nbd2 O-O Nc4 d5 exd5 Nxd5 O-O f6', 'CH03', 'T09', 'Vorbereitetes …d5 mit Rochade', 'repertoire'),
    ('P06', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Bd2 Bxd2+ Nbxd2 d5 exd5 Nxd5 O-O O-O', 'CH04', 'T01', 'Offenes Italienisch mit Bd2', 'repertoire'),
    ('P07', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 Nxe4 O-O Bxc3 d5 Bf6 Re1 Ne7 Rxe4', 'CH04', 'T01', 'Möller-Angriff', 'illustration'),
    ('P08', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O Nge7 cxd4 d5', 'CH05', 'T06', 'Evans angenommen', 'repertoire'),
    ('P09', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bb6 a4 a6 Nc3 Nf6', 'CH05', 'T06', 'Evans abgelehnt', 'repertoire'),
    ('P10', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 O-O d6 d4 Bb6 dxe5 dxe5 Qxd8+ Nxd8 Nxe5 Be6', 'CH05', 'T06', 'Evans: Lasker-Verteidigung', 'illustration'),
    ('P11', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Na5 Bb5+ c6 dxc6 bxc6 Be2 h6 Nf3 e4 Ne5 Bd6 d4 exd3 Nxd3', 'CH06', 'T10', 'Polerio mit …Na5', 'repertoire'),
    ('P12', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7 Kxf7 Qf3+ Ke6 Nc3', 'CH06', 'T11', 'Fried Liver: exponierter König', 'illustration'),
    ('P13', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Bc5 Nxf7 Bxf2+ Kf1 Qe7 Nxh8 d5', 'CH06', 'T11', 'Traxler: Gegenschach vor Material', 'illustration'),
    ('P14', 'e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 a4', 'CH07', 'T07', 'Ruhig mit …Be7', 'repertoire'),
    ('P15', 'e4 e5 Nf3 Nc6 Bc4 Nf6 d4 exd4 O-O Nxe4 Re1 d5 Bxd5 Qxd5 Nc3 Qa5 Nxe4', 'CH07', 'T11', 'Schottisches Gambit', 'repertoire'),
    ('P16', 'e4 e5 Nf3 Nc6 Bc4 Be7 d4 d6 Nc3 Nf6', 'CH08', 'T12', 'Ungarische Verteidigung', 'illustration'),
    ('P17', 'e4 e5 Nf3 Nc6 Bc4 d6 O-O Be7 d4 Nf6', 'CH08', 'T12', 'Pariser Verteidigung', 'repertoire'),
    ('P18', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Nc3 Nxe4 Nxe4 d5 Bd3 dxe4 Bxe4 Bd6 O-O', 'CH08', 'T11', 'Vier Springer: …Nxe4 und …d5', 'repertoire'),
    ('P19', 'e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#', 'CH08', 'T11', 'Blackburne-Falle als Gegenbeispiel', 'illustration'),
    ('P20', 'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 d6 Be3 Bb6 Nbd2 h6 Nf1 Nf6 h3 Ne7 Ng3 c6 Bb3 Bxe3 fxe3', 'CH09', 'T04', 'Offene f-Linie nach …Bxe3', 'illustration'),
    ('P21', 'e4 e5 Nf3 Nc6 Bc4 d6 Nc3 Bg4 h3 Bh5 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#', 'CH08', 'T15', 'Legal-Motiv: Matt vor Damengewinn', 'illustration'),
    ('P22', 'e4 e5 Nf3 Nc6 Bc4 Qh4 Nxh4', 'CH08', 'T02', 'Redaktionelles Gegenbeispiel: ungedeckte Dame', 'illustration'),
]

# Context-sensitive explanations supplement the piece-specific narration below.
NOTES = {
    ('P01', 5): 'Der Läufer entwickelt sich auf die freie Diagonale c4–d5–e6–f7. f7 ist vom König gedeckt; ein Angriff ist noch kein Beweis für ein gutes Opfer.',
    ('P02', 7): 'c3 stützt d4, nimmt dem Springer b1 aber das Feld c3. Der Aufbau verlangt deshalb eine andere Springerroute.',
    ('P02', 9): 'd3 stützt e4, öffnet c1–e3 und hält die Zentralspannung. d4 wird als spätere Entscheidung vorbereitet.',
    ('P02', 13): 'Nbd2 entwickelt den Damenspringer und hält die Route d2–f1–g3 offen. Zuerst muss f1 geräumt sein.',
    ('P02', 15): 'Bb3 bewahrt den Läufer und schafft Abstand zum möglichen …Na5. Sein Wert hängt von der offenen Diagonale und dem Zentrum ab.',
    ('P02', 17): 'h3 kontrolliert g4. Schwarz hat bereits rochiert; die Risiken eines frühen …g5 bei unklarem Königsstand werden dadurch anders gewichtet.',
    ('P02', 19): 'Re1 stützt e4 und räumt f1 für den Springer. Vorher ist zu prüfen, ob …Ng4 oder ein Zentralstoß stärker droht.',
    ('P02', 21): 'Nf1 setzt die Umgruppierung fort. Es ist kein unmittelbarer Angriff; g3 und das Zentrum bestimmen den nächsten Einsatz.',
    ('P02', 23): 'Ng3 bringt den Springer an e4, f5 und h5 heran. Ein Vorposten auf f5 ist erst dauerhaft, wenn gegnerische Bauern ihn nicht vertreiben können.',
    ('P02', 26): '…d5 fordert das weiße Zentrum heraus. Nach Entwicklung und Rochade muss Weiß neu rechnen, statt automatisch einen Flügelangriff fortzusetzen.',
    ('P04', 10): 'Das frühe …d5 öffnet das Zentrum vor der schwarzen Rochade. Nach exd5 kann die Diagonale a2–g8 für die Dame und den Läufer wirksam werden.',
    ('P04', 13): 'Qb3 stellt Druck auf f7 und b7 her. Das funktioniert hier bei unrochiertem König; übertrage das Motiv nicht auf jede …d5-Stellung.',
    ('P05', 16): '…d5 nutzt die abgeschlossene Rochade und die Entwicklung. Der Gegenstoß verlangt eine konkrete Antwort, obwohl Weiß e5 mehrfach angreift.',
    ('P05', 20): '…f6 stützt e5 und nimmt der Diagonale des Läufers kurzfristig Raum. Der König kann anschließend nach h8 ausweichen; die Bauernschwächung ist eine bewusste Abwägung.',
    ('P06', 11): 'cxd4 stellt einen zweiten weißen Zentralbauern nach d4. Gleichzeitig wird die c-Linie geöffnet und …Bb4+ möglich.',
    ('P06', 13): 'Bd2 beantwortet das Schach durch Entwicklung. Nach dem Läufertausch kann Nbxd2 folgen; der König behält das Rochaderecht.',
    ('P06', 18): '…Nxd5 lässt Weiß einen isolierten Bauern auf d4: weder ein c- noch ein e-Bauer kann ihn stützen. Aktivität und Blockade werden jetzt zu den zentralen Themen.',
    ('P07', 13): 'Nc3 entwickelt unter einer absoluten Fesselung gegen den König. Der Bauer e4 ist taktisch anders gesichert als in der Bd2-Linie.',
    ('P08', 7): 'b4 bietet einen Flügelbauern an und greift den Läufer c5 an. Die Gegenleistung soll in Entwicklung und Zentralspiel entstehen.',
    ('P08', 9): 'c3 greift den Läufer b4 mit Tempo an und stützt d4. Weiß nutzt die gewonnene Zeit zur Öffnung des Zentrums.',
    ('P09', 8): '…Bb6 lehnt den Bauern ab und bewahrt Materialgleichheit. Weiß besitzt Raum am Damenflügel, aber keinen automatisch gewonnenen Angriff.',
    ('P10', 12): '…d6 stützt e5, ohne sofort einen zweiten Bauern zu nehmen. Die Lasker-Verteidigung bereitet die Rückgabe des Mehrbauern und Vereinfachung vor.',
    ('P10', 16): '…Bb6 lässt dxe5 zu. Schwarz stellt Entwicklung und Entlastung vor das Festhalten am Mehrbauern.',
    ('P11', 7): 'Ng5 verstärkt den Druck gegen f7. Weiß zieht eine entwickelte Figur erneut und muss dafür das konkrete schwarze Zentralspiel akzeptieren.',
    ('P11', 8): '…d5 greift e4 und den Läufer c4 an; der Bauer auf d5 unterbricht zugleich die Diagonale nach f7.',
    ('P11', 10): '…Na5 greift den Läufer c4 an. Schwarz verzichtet auf den sofortigen Rückgewinn auf d5, um mit Tempo weiterzuspielen.',
    ('P11', 14): '…bxc6 nimmt den vorgeschobenen weißen Bauern und öffnet die b-Linie. Schwarz bleibt materiell zurück, erhält aber Zentralspiel und aktive Entwicklung.',
    ('P11', 18): '…e4 greift den Springer f3 an und gewinnt ein Tempo. Weiß darf seinen Mehrbauern nicht mit einem Entwicklungsvorteil verwechseln.',
    ('P11', 22): '…exd3 ist en passant: Der weiße Bauer ist gerade von d2 nach d4 gezogen. Der e4-Bauer schlägt ihn auf d3 und öffnet das Zentrum.',
    ('P12', 11): 'Nxf7 opfert den Springer und bringt nach …Kxf7 den schwarzen König aus seiner Deckung. Die Folge ist ein konkretes Lehrbeispiel, keine allgemeine Opferregel.',
    ('P13', 10): '…Bxf2+ ist ein Gegenschach. Weiß muss den Königszug beantworten, bevor der angegriffene schwarze Turm genommen werden kann.',
    ('P14', 8): '…Be7 entwickelt ruhig und bereitet die Rochade vor. Anders als bei …Bc5 ist die schwarze Läuferdiagonale nach f2 zunächst nicht aktiv.',
    ('P15', 12): '…d5 begegnet dem Druck auf e4 mit einem Zentraltempo gegen den Läufer. In offenen Stellungen zählt die Zugfolge mehr als ein Aufbau aus Gewohnheit.',
    ('P18', 10): '…d5 greift gleichzeitig den Läufer c4 und den Springer e4 an. Das ist die Gegenidee zum scheinbaren Bauernverlust nach …Nxe4.',
    ('P19', 9): 'Nxf7 jagt einen Turm, während die schwarze Dame auf g5 konkrete Drohungen hat. Prüfe gegnerische Schachs und Angriffe gegen g2 vor dem Materialzug.',
    ('P19', 14): '…Nf3 ist Matt: Der Springer gibt Schach, der Läufer e2 ist durch die Dame e4 gegen den König gefesselt, und eigene Figuren nehmen dem König Fluchtfelder.',
    ('P20', 21): 'fxe3 verdoppelt die e-Bauern und öffnet die f-Linie. Das ist eine Veränderung von Vor- und Nachteilen; erst aktive Türme und ein gesicherter König machen die Linie nutzbar.',
    ('P22', 6): 'Redaktionell konstruierter Fehler ab der belegten Grundstellung: …Qh4 stellt die Dame in den Angriff des Springers f3. Die Quelle empfiehlt diesen Zug nicht.',
}


GAMES = [
    ('G01', 'James Mason', 'Szymon Winawer', 'Vienna', 1882, '1-0', 'T04', 'CH09',
     'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 d6 Be3 Bb6 Nbd2 h6 Nf1 Nf6 h3 Ne7 Ng3 c6 Bb3 Bxe3 fxe3 Qb6 Qd2 a5 c3 a4 Bd1 Be6 O-O Qc7 Nh4 b5 Bc2 c5 Ngf5 Bxf5 Nxf5 Nxf5 Rxf5 Nd7 Raf1 f6 Bd1 a3 Bh5+ Ke7 b3 Rhf8 R5f3 Nb6 Rg3 Kd8 Bg4 Qe7 Be2 Kc7 d4 c4 Rb1 g5 bxc4 bxc4 Rb4 Qe6 d5 Qc8 Bxc4 Na4 Bb5 Nc5 Qe2 f5 exf5 e4 Bc6 Rb8 Qh5 Rf6 Rxg5 hxg5 Qh7+ Nd7 Bxd7 Qg8 Rb7+ Kxb7 Bc8+',
     [(5, 'Die Läuferentwicklung legt die italienische Diagonale fest.'),
      (21, 'Nach …Bxe3 und fxe3 besitzt Weiß Doppelbauern und eine halboffene f-Linie.'),
      (30, 'Die Rochade bringt den Turm f1 auf die Linie; die Stellung verlangt jetzt Koordination.'),
      (40, 'Nach mehreren Abtäuschen steht der Turm auf f5. Die Linie ist nun tatsächlich nutzbar.'),
      (56, 'Der schwarze König steht auf c7. Damenflügelbauern und Zentrum beeinflussen seine Sicherheit.'),
      (57, 'd4 öffnet das Zentrum gegen den exponierten König. Der Flügelplan wurde durch einen Zentralstoß ergänzt.'),
      (87, 'Bc8+ beendet den Quellenpartieverlauf mit Aufgabe. Das frühere …O-O war eine wichtige Verteidigungsalternative, die der Partieverlauf nicht widerlegt.')]),
    ('G02', 'John Emms', 'Glenn Flear', 'Jack Speigel Memorial, Southend', 2009, '1-0', 'T08', 'CH02',
     'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 a6 Bb3 Ba7 Nbd2 O-O Nc4 d6 Bg5 h6 Bh4 Be6 Ne3 g5 Nxg5 hxg5 Bxg5 Kg7 Qf3 Nb8 Nf5+ Bxf5 Qxf5 Nbd7 h4 Rg8 Rh3 Qe7 Rf3 Kh8 Ke2 Rg6 h5 Rxg5 Qxg5 Kh7 Rg3 Rg8 Qf5+ Kh8 Rxg8+ Kxg8 h6 Kh8 Rh1 c6 Rh3 Bb6 Rg3 Bd8 Rg7 d5 exd5 Nc5 dxc6 Nxb3 axb3 bxc6 g4 e4 d4 e3 fxe3 Qd6 g5 Qh2+ Kd3 Qh1 Kc2 Qe4+ Qxe4 Nxe4 Rxf7 Bxg5 Kd3',
     [(12, 'Der Läufer b3 bleibt auf der Diagonale zum Königsflügel.'),
      (20, 'Die Fesselung auf h4–d8 bindet den Springer f6 relativ an die Dame.'),
      (25, 'Bxg5 schließt die Opferfolge ab. Weiß hat eine Figur investiert und braucht fortdauernde Aktivität.'),
      (35, 'Rh3 nutzt den vorgerückten h-Bauern: Der Turm kann auf der dritten Reihe seitlich wechseln.'),
      (38, '…Kh8 weicht der Diagonale aus. Der Angriff muss neu organisiert werden.'),
      (53, 'Rh1 bringt den letzten Turm ins Spiel, während der König auf e2 steht.'),
      (83, 'Nach dem Damentausch und Rxf7 endet der Quellenverlauf 1–0. Das Beispiel zeigt gelungene Koordination, keinen erzwungenen Sieg seit dem frühen Opfer.')]),
    ('G03', 'John Emms', 'Andrew Greet', 'British Championship, Douglas', 2005, '1-0', 'T09', 'CH03',
     'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 a6 Bb3 Ba7 Nbd2 O-O Nc4 d5 exd5 Nxd5 O-O f6 Re1 Kh8 h3 Re8 Be3 Nxe3 Nxe3 Na5 Bc2 Be6 d4 exd4 Nxd4 Bg8 Qg4 Bxd4 cxd4 Nc6 d5 Ne5 Qh4 Qd6 Red1 Qf8 Rac1 Rad8 Bb1 Re7 Qb4 c6 dxc6 Nxc6 Qb6 Red7 Rxd7 Rxd7 Be4 Qd8 Qxd8 Nxd8 a3 g6 Rc8 Kg7 Kf1 Be6 Ke1 Kf7 Bf3 Ke7 Nc4 Rd1+ Kxd1 Bxc8 Kd2 Be6 Kc3 Kd7 Kd4 Bf7 Kc5 Kc7 Bd5 Ne6+ Bxe6 Bxe6 Nb6 g5 Nd5+ Bxd5 Kxd5 Kd7 g4 Ke7 Kc5 Kd7 Kb6 Kc8 a4 Kb8 b4 Kc8 Ka7 a5 b5 Kc7 Ka8',
     [(16, '…d5 nutzt die Entwicklung und stellt eine konkrete Zentralfrage.'),
      (20, '…f6 stützt e5; das ist eine bewusste strukturelle Konzession.'),
      (31, 'd4 fordert die schwarze Zentralstellung heraus.'),
      (37, 'cxd4 erzeugt einen isolierten d-Bauern. Die weißen Figuren brauchen Aktivität, bevor getauscht wird.'),
      (52, '…Nxc6 beseitigt den d-Bauern nach dxc6. Die Struktur ist nun symmetrisch; der Plan muss sich ändern.'),
      (60, 'Nach dem Damentausch ist Figurenaktivität und Königszentralisierung wichtiger als ein Angriff auf den König.'),
      (107, 'Ka8 beendet den Quellenverlauf. Der entfernte weiße König und die Bauernzüge haben eine konkrete Gewinnstellung geschaffen; Symmetrie hatte kein Remis garantiert.')]),
]


def parse(san):
    board = chess.Board()
    history = []
    for token in san.split():
        move = board.parse_san(token)
        history.append(move.uci())
        board.push(move)
    return history


def narration(board, uci):
    move = board.parse_uci(uci)
    piece = board.piece_at(move.from_square)
    side = 'Weiß' if board.turn else 'Schwarz'
    names = {chess.PAWN: 'Bauer', chess.KNIGHT: 'Springer', chess.BISHOP: 'Läufer',
             chess.ROOK: 'Turm', chess.QUEEN: 'Dame', chess.KING: 'König'}
    start, target = chess.square_name(move.from_square), chess.square_name(move.to_square)
    if board.is_castling(move):
        return f'{side} rochiert, bringt den König nach {target} und verbindet Königssicherheit mit der Aktivierung des Turms.'
    if board.is_en_passant(move):
        return f'{side} schlägt en passant auf {target}. Der gerade vorgerückte gegnerische Bauer verschwindet von der Nachbarlinie.'
    capture = board.is_capture(move)
    result = f'{side} ' + (f'schlägt mit dem {names[piece.piece_type]} von {start} auf {target}.' if capture
                            else f'zieht den {names[piece.piece_type]} von {start} nach {target}.')
    if piece.piece_type == chess.PAWN:
        controls = [chess.square_name(sq) for sq in chess.SquareSet(chess.BB_PAWN_ATTACKS[board.turn][move.to_square])]
        result += ' Der Bauer kontrolliert dort ' + ' und '.join(controls) + '.'
    elif piece.piece_type == chess.KNIGHT:
        targets = {chess.D4, chess.E4, chess.D5, chess.E5}
        central = [chess.square_name(sq) for sq in chess.SquareSet(chess.BB_KNIGHT_ATTACKS[move.to_square]) if sq in targets]
        if central:
            result += ' Von dort kontrolliert er im Zentrum ' + ', '.join(central) + '.'
    if board.gives_check(move):
        result += ' Das Schach muss vor jedem eigenen Plan beantwortet werden.'
    return result


def build():
    package = dict(schema_version='opening-knowledge-draft-v1', module=dict(id='italian-opening-both',
        version=VERSION, title='Italienische Eröffnung · Italian Opening', locale='de-DE', perspective='both',
        status='draft', target_group='Gestufter Einstieg für alle Spielstärken mit Kenntnis der Regeln; Vertiefungen für Vereinsspieler. Keine unbelegte Ratingzuordnung.',
        scope='Beide Farben: Pianissimo, offenes Italienisch, Evans, Zweispringerspiel, Nebenwege, Modellpartien und Transfer.',
        exclusions=['Keine vollständige ECO-Enzyklopädie oder aktuelle Turnierrepertoiregarantie.',
                    'Fritz, Ulvestad, Max-Lange, Rousseau, Jerome, Deutz, Rosentreter, frühe …g6/…f5 sowie die vollständige a4-Theorie sind kartiert, nicht vertieft trainiert.',
                    'Nicht gelieferte Strategie- und Endspielkapitel werden nicht als eingesehen ausgegeben.']),
        sources=[], claims=[], objectives=[], chapters=[], roots=[dict(id='ROOT')], positions=[], moves=[], paths=[],
        error_patterns=[], exercises=[], structures=[], statistics=[], validations=[], matching_rules=[],
        personalization_status='not_evaluated', coverage=dict(content_version=VERSION, review_kind='ai_assisted_editorial_pilot',
        scope_basis='Quellengebundener Grund- und Aufbaukurs mit offen bezeichneten Astgrenzen.',
        frequency='unknown', independent_human_review='pending', publication='requires_editorial_release'),
        open_questions=[], review_checklist=['Unabhängiges fachliches und didaktisches Review vor produktiver Freigabe.',
        'Tatsächliche module-engine-v3-Prüfung und Desktop-/Mobilabnahme dokumentieren.'])
    package['coverage'].update(editorial_constructions=['P22', 'E02'],
        qualitative_only_warnings=['P04: early …d5', 'P19: Nxf7 after …Qg5'],
        engine_scope='Repertoirequalität, Fehler und Lösungen; historische Illustrationen erhalten nur ausgeführte Bewertungen ohne Bestzugbehauptung.')
    passages = {row[0]: row for row in PASSAGES}
    for sid, title, author, _, file, _, pages, limitation in SOURCES:
        if sid in ('S07', 'S10'):
            continue
        package['sources'].append(dict(id=sid, uri=file, title=title, author=author,
            locator='PDF-Seiten ' + ', '.join(map(str, pages)), accessed_at=DATE,
            access='fulltext' if sid in ('S01', 'S06') else 'excerpt', role='analysis', usage='cleared',
            usage_note='Eigene Erklärungen und faktische Zugdaten; keine fremden Kommentare oder Seitenbilder übernommen. ' + limitation))
    package['sources'].append(dict(id='S08', uri='backend/data/openings/starter-1.0.0.json',
        title='ChessOS-Startkatalog chess-starter-1.0.0', author='ChessOS', locator='italian, italian-giuoco, italian-two-knights',
        accessed_at=DATE, access='fulltext', role='catalog', usage='cleared', usage_note='Projektkatalog unter CC0; keine Änderung am Katalog nötig.'))
    for cid, title, objective, paths_, introduction in CHAPTERS:
        oid = cid.replace('CH', 'O')
        package['objectives'].append(dict(id=oid, text=objective, prerequisites=[] if cid == 'CH01' else ['O01']))
        package['chapters'].append(dict(id=cid, title=title, objective_ids=[oid], path_ids=paths_,
            prerequisite_ids=[] if cid == 'CH01' else ['CH01'], introduction=introduction))
    nodes, edges, histories, edge_signatures = {}, {}, {}, {}

    def node(board):
        key = position_key(board.fen())
        nid = 'N' + hashlib.sha256(key.encode()).hexdigest()[:14]
        if nid not in nodes:
            nodes[nid] = dict(id=nid, fen=board.fen(), position_key=key)
        return nid

    for pid, san, cid, passage, name, role in LINES:
        history = parse(san)
        histories[pid] = history
        board = chess.Board()
        start = node(board)
        mids = []
        claim = 'C' + pid[1:]
        package['claims'].append(dict(id=claim, text=f'{name}: ' + ('redaktionell konstruierte Abweichung ab der belegten Grundstellung, keine Autorenempfehlung.' if pid == 'P22' else 'legale Quellzugfolge und eigenständig formulierte Erklärung ihrer Brettwirkung.'),
            context=f'{pid}; {passages[passage][4]}; PDF-S. {passages[passage][2]}. Repertoireempfehlung und Illustration sind je Zug gekennzeichnet.',
            source_ids=[passages[passage][1]], kind='editorial_judgment', status='supported'))
        for ply, uci in enumerate(history, 1):
            before, notation = node(board), board.san(chess.Move.from_uci(uci))
            desc = NOTES.get((pid, ply), narration(board, uci))
            # Share only edges with identical explanation, objective and role.
            # Distinct position histories remain in their respective paths.
            mid = f'M-{pid}-{ply:02}'
            move = board.parse_uci(uci)
            capture = board.is_capture(move)
            board.push(move)
            mid_role = role
            if ply <= 5:
                mid_role = 'repertoire'  # Shared, sound Italian identification prefix.
            if pid == 'P21' and ply == 12 or pid == 'P22' and ply == 6:
                mid_role = 'example_error'
            edges[mid] = dict(id=mid, from_node=before, to_node=node(board), uci=uci, san=notation,
                purpose=desc, change=narration(chess.Board() if ply == 1 else replay(history[:ply-1]), uci),
                attention=desc if (pid, ply) in NOTES else f'Prüfe nach {notation} zuerst Schachs, ungeschützte Figuren und die Zentralspannung.',
                counterplay='Die nächste Quellenantwort wird am Brett gezeigt: ' + (replay(history[:ply]).san(chess.Move.from_uci(history[ply])) if ply < len(history) else 'Am Astende beide Zentralhebel, aktive Figuren und Königssicherheit neu bewerten.'),
                alternatives='Diese Folge ist eine begrenzte Quellenfortsetzung. Andere legale Züge sind nicht allein wegen einer Repertoireabweichung falsch. Die Variantenkarte enthält die behandelten Abzweige.',
                why_now='Der Schlag verändert Material, Linien und Bauernstützen; spiele den gegnerischen Rückschlag sichtbar nach.' if capture else desc,
                typical_error='Konkrete geprüfte Fehlermuster E01/E02 separat beachten; für diesen einzelnen Halbzug wird keine Fehlerhäufigkeit behauptet.',
                rule='Vor jedem Plan die letzte Brettveränderung, gegnerische Drohungen und eigene Königssicherheit prüfen.',
                objective_id='O01' if ply <= 5 else cid.replace('CH', 'O'), claim_ids=[claim], role=mid_role)
            signature = json.dumps({k: v for k, v in edges[mid].items() if k not in ('id', 'claim_ids')}, sort_keys=True)
            if signature in edge_signatures:
                previous = edge_signatures[signature]
                edges[previous]['claim_ids'] = list(dict.fromkeys(edges[previous]['claim_ids'] + [claim]))
                del edges[mid]
                mids.append(previous)
            else:
                edge_signatures[signature] = mid
                mids.append(mid)
        package['paths'].append(dict(id=pid, root_id='ROOT', start_node=start, move_ids=mids,
            role='mainline' if pid == 'P02' else 'branch', selection_reason=name + '; ' + ('Konstruktion ab Grundstellung, kein Quellrepertoire. ' if pid == 'P22' else '') + passages[passage][4],
            end_condition='Quellengebundener Entscheidungspunkt; Fortsetzung über Planerklärung oder Modellpartie. Keine Behauptung vollständiger Theorie.'))
    package['positions'] = list(nodes.values())
    package['moves'] = list(edges.values())
    for opening, pid, ply in [('italian', 'P01', 5), ('italian-giuoco', 'P02', 6), ('italian-two-knights', 'P03', 6)]:
        package['catalog_mappings'] = package.get('catalog_mappings', []) + [dict(catalog_version='chess-starter-1.0.0',
            opening_id='chess-starter-1.0.0/' + opening, relation='includes', recognition_nodes=[node(replay(histories[pid][:ply]))])]
    add_teaching(package, histories, node)
    package['positions'] = list(nodes.values())
    package['strategy'] = strategy(package, histories)
    package['matching_rules'] = [dict(objective_id=error['objective_id'], node_id=error['node_id'],
        move=error['move'], chapter_id=error['chapter_id'], relationship='exact_position_and_move',
        requirement='Nur bestätigter Analysebefund derselben Stellung und desselben Fehlzugs; keine Diagnose aus bloßer Repertoireabweichung.')
        for error in package['error_patterns']]
    DraftPackage.model_validate(package)
    return package


def replay(history):
    board = chess.Board()
    for uci in history:
        board.push_uci(uci)
    return board


def add_teaching(package, histories, node):
    # (chapter, taught path/ply, prompt, correct statement, distractor, feedback)
    checks = [
        ('CH01', 'P01', 5, 'Was bedeutet der Läuferzug nach c4 in dieser Stellung?',
         'Der Läufer entwickelt sich und greift f7 an; ein Opfer braucht zusätzliche konkrete Gründe.',
         'Weil nur der König f7 deckt, gewinnt Bxf7+ immer.', 'f7 ist ein Angriffsziel, kein automatisch gewinnbares Feld.'),
        ('CH02', 'P02', 18, 'Was muss vor der Springerroute d2–f1–g3 vorbereitet sein?',
         'f1 muss frei sein; nach der Rochade kann Re1 das Feld räumen, sofern Gegenspiel geprüft ist.',
         'Der Springer kann über den Turm f1 hinweg nach g3 springen.', 'Der Springer muss auf jedem Zwischenfeld legal landen können; Re1 räumt f1.'),
        ('CH03', 'P04', 9, 'Warum ist das sofortige …d5 hier besonders kritisch?',
         'Schwarz hat noch nicht rochiert; exd5 und Qb3 können die Diagonale nach f7 ausnutzen.',
         '…d5 ist in jeder italienischen Stellung ein Fehler.', 'Der Vergleich mit P05 zeigt die Grenze: Rochade und Figurenaufstellung verändern den Hebel.'),
        ('CH04', 'P06', 12, 'Wie beantwortet die gezeigte Bd2-Linie das Schach?',
         'Bd2 entwickelt und stellt eine Figur zwischen Läufer b4 und König e1.',
         'Weiß kann zuerst rochieren und das Schach ignorieren.', 'Rochieren ist im Schach verboten. Bd2 beantwortet es und erhält grundsätzlich das Rochaderecht.'),
        ('CH05', 'P08', 8, 'Welchen Zweck erfüllt c3 nach Annahme des Evans-Gambits?',
         'Den Läufer b4 mit Tempo angreifen und d4 stützen.',
         'Den geopferten b-Bauern sofort zurücknehmen.', 'c3 gewinnt kein Material zurück. Das Tempo soll Entwicklung und Zentralspiel ermöglichen.'),
        ('CH06', 'P11', 9, 'Weshalb ist …Na5 eine eigenständige schwarze Idee?',
         'Der Springer greift den Läufer c4 an; Schwarz setzt auf Tempi und Entwicklung statt sofort auf Materialrückgewinn.',
         '…Na5 deckt f7 und gewinnt ohne weiteres Zutun einen Bauern.', 'Der Springer a5 deckt f7 nicht. Entscheidend ist der Angriff auf den Läufer.'),
        ('CH07', 'P14', 8, 'Was unterscheidet …Be7 von …Bc5 im ruhigen Aufbau?',
         'Schwarz entwickelt für die Rochade, ohne mit dem Läufer direkt auf f2 zu zielen.',
         'Beide Läuferzüge führen sofort in dieselbe Stellung.', 'Eine Zugumstellung verlangt identische Figuren, Zugrecht, Rochade- und legale En-passant-Rechte.'),
        ('CH08', 'P19', 8, 'Welche Prüfroutine hilft nach dem schwarzen Damenzug nach g5?',
         'Vor dem Turmangriff auf f7 die Drohungen gegen g2 und die möglichen Schachs prüfen.',
         'Den Turm gewinnen; der Gegner muss zuerst den Angriff auf die eigene Dame beantworten.', 'Die Dame g5 ist nicht angegriffen. Der Partieverlauf zeigt eine konkrete Mattgefahr.'),
        ('CH09', 'P20', 21, 'Wie verändert fxe3 die Pläne?',
         'Weiß erhält Doppelbauern und eine halboffene f-Linie; Türme und König müssen den Plan erst ermöglichen.',
         'Doppelbauern sind immer schlecht und jede Turmaktivität ist unwichtig.', 'Statische Schwächen und dynamische Linien müssen gemeinsam bewertet werden.'),
    ]
    for index, (cid, pid, ply, prompt, correct, wrong, feedback) in enumerate(checks, 1):
        board = replay(histories[pid][:ply])
        xid, practice_path = f'X{index:02}', f'XP{index:02}'
        # A zero-edge path has its own complete history, preserving the exact
        # source position and a constant board orientation for explanation/task.
        root = f'ROOT-X{index:02}'
        package['roots'].append(dict(id=root, history=histories[pid][:ply]))
        package['paths'].append(dict(id=practice_path, root_id=root, start_node=node(board), move_ids=[],
            role='exercise', selection_reason='Geführte Erstaufgabe auf der zuvor erklärten Referenzstellung.', end_condition='Eine begründete Auswahl.'))
        package['exercises'].append(dict(id=xid, objective_id=cid.replace('CH', 'O'), chapter_id=cid,
            node_id=node(board), path_id=practice_path, ply=0, type='single_choice', prompt=prompt,
            solutions=[], options=[dict(id='A', text=correct), dict(id='B', text=wrong)], correct_option_ids=['A'],
            hints=['Lies die Brettveränderung des letzten Zugs.', 'Vergleiche das Angriffsziel mit der Figurenstellung.', correct],
            explanation=feedback, claim_ids=['C' + pid[1:]], transfer='original', family=f'ITALIAN-AF{index:02}'))
    for eid, pid, ply, bad, better, reply, cid, explanation in [
        ('E01', 'P21', 11, 'h5d1', ['c6e5'], ['c4f7'], 'CH08', '…Bxd1 gewinnt die Dame, erlaubt aber Bxf7+ und anschließend Nd5#. Vor dem Materialzug muss Schwarz die gegnerischen Schachs berechnen; …Nxe5 ist die geprüfte Korrektur.'),
        ('E02', 'P22', 5, 'd8h4', ['g8f6'], ['f3h4'], 'CH08', 'Redaktionell konstruiertes Gegenbeispiel ab belegter Grundstellung: …Qh4 stellt die Dame auf ein vom Springer f3 angegriffenes Feld. Nxh4 gewinnt die Dame. …Nf6 entwickelt mit Angriff auf e4. Keine Häufigkeitsbehauptung oder Autorenempfehlung für …Qh4.'),
    ]:
        package['error_patterns'].append(dict(id=eid, path_id=pid, ply=ply, node_id=node(replay(histories[pid][:ply])),
            move=bad, better_moves=better, refutation=reply, objective_id=cid.replace('CH', 'O'), chapter_id=cid,
            relationship='opening_specific', claim_ids=['C' + pid[1:]], explanation=explanation))
    # A genuinely withheld position; the illustrative quiet move is not called
    # best. It changes no pawn structure and is never shown in explanations.
    hidden = histories['P14'] + parse_tail(histories['P14'], 'a6 Bb3 h6')
    root = 'ROOT-TRANSFER'
    board = replay(hidden)
    package['roots'].append(dict(id=root, history=hidden))
    package['paths'].append(dict(id='XP-TRANSFER', root_id=root, start_node=node(board), move_ids=[], role='exercise',
        selection_reason='Neue Vergleichsstellung, aus Quellenaufbau redaktionell fortgesetzt; zurückgehalten.', end_condition='Übertragungsgrenze erkennen.'))
    package['exercises'].append(dict(id='X10', objective_id='O07', chapter_id='CH07', node_id=node(board), path_id='XP-TRANSFER', ply=0,
        type='single_choice', prompt='Welcher Plan ist in dieser bisher nicht gezeigten Stellung strukturell begründet?',
        solutions=[], options=[dict(id='A', text='Zentrum und Entwicklung prüfen; d4 ist ein möglicher vorbereiteter Hebel, kein automatisches Opfer auf f7.'),
                               dict(id='B', text='Sofort einen Karlsbader Minderheitsangriff gegen einen Bauern auf c6 beginnen.')],
        correct_option_ids=['A'], hints=['Vergleiche die zentralen Bauern.', 'Ein schwarzer Bauer auf c6 fehlt.', 'Die d3/e4-Struktur verlangt eine Prüfung von d4.'],
        explanation='Der bekannte Zentralgedanke ist übertragbar. Ein Karlsbader c6-Ziel existiert hier nicht. Figuren und Königssicherheit entscheiden über das Tempo.',
        claim_ids=['C14'], transfer='near_transfer', family='ITALIAN-TRANSFER01'))
    # Same legal position, now explicitly a counterexample to a universal rule.
    ex = copy.deepcopy(package['exercises'][7])
    ex.update(id='X11', transfer='counterexample', family='ITALIAN-COUNTER01',
              prompt='Gegenbeispiel: Warum beweist der Angriff auf f7 hier keinen guten Materialzug?',
              options=[dict(id='A', text='Die schwarze Dame erzeugt eigene konkrete Drohungen; Schachs und Königssicherheit haben Vorrang.'),
                       dict(id='B', text='Ein Angriff auf f7 ist unabhängig von der Stellung stets entscheidend.')])
    package['exercises'].append(ex)


def parse_tail(history, san):
    board, moves = replay(history), []
    for token in san.split():
        move = board.parse_san(token)
        moves.append(move.uci())
        board.push(move)
    return moves


# Eleven short board-bound sections are generated from these chapter-specific
# notes. Optional detail remains in the existing collapsible guide reader.
GUIDES = {
    'CH01': [
        'Die Bauern e4 und e5 besetzen das Zentrum. Der schwarze d-Bauer steht noch auf d7; eine Karlsbader Struktur liegt nicht vor.',
        'Weiß verbindet Entwicklung und Rochade mit Druck auf f7. Schwarz entwickelt …Bc5 oder …Nf6 und prüft das Zentrum.',
        '…Nf6 greift e4 an; …Bc5 kontrolliert d4. Auf f7 steht ein gedeckter Bauer, kein frei gewinnbares Material.',
        'Nf3 kontrolliert e5 und d4; Bc4 wirkt über d5 und e6 nach f7. Beide Figuren tragen zur schnellen Rochade bei.',
        'c3 kann d4 stützen; d3 kann e4 stützen. Beide Züge haben einen Zeitpreis und verändern die Springerentwicklung.',
        'Spiele 1.e4 e5 2.Nf3 Nc6 3.Bc4. Ordne dann …Bc5 und …Nf6 nach ihrer Wirkung zu, bevor du Varianten lernst.',
        '„f7 ist schwach“ bedeutet nicht „Bxf7+ gewinnt“. Zähle Angreifer und Verteidiger und berechne die Königszüge.',
        'Die späteren Modellpartien zeigen, wie aus derselben Grundstellung unterschiedliche Pläne entstehen. Hier genügt die konkrete Ausgangsstellung.',
        'Angriffsgeometrie und forcierte Tempi sind aus anderen Kursen bekannt; ihre konkrete Anwendung hängt hier vom offenen Zentrum ab.',
    ],
    'CH02': [
        'Die weißen Bauern c3/d3/e4 erlauben einen späteren Vorstoß d4. Schwarz hält mit d6/e5 dagegen; Spannung und Raum sind noch nicht entschieden.',
        'Weiß verbessert den Springer über d2–f1–g3 und prüft d4. Schwarz hält die Mitte beweglich und sucht …d5 oder …Be6 gegen den italienischen Läufer.',
        'Vor Re1 und Nf1 sind …Ng4, …d5 und Angriffe gegen den Läufer zu prüfen. Ein langsames Manöver ist nur bei ausreichender Zeit sinnvoll.',
        'Re1 räumt f1. h3 kontrolliert g4, kostet aber ein Tempo und kann eine Angriffsmarke schaffen. Die Quelle empfiehlt es in ihrem konkreten Aufbau nach der schwarzen Rochade.',
        'd3–d4 braucht Unterstützung und eine Antwort auf …exd4. Der gegnerische Hebel …d5 kann einen Planwechsel erzwingen.',
        'Die Hauptlinie zeigt jeden Schritt bis 13…d5. P03 erreicht dieselbe Stellung wie P02 nach 6…O-O über eine andere Zuggeschichte.',
        'Das Schema ist kein Pflichtprogramm: Nach frühem …Nh5 oder einem Zentralstoß kann ein Springerzug nach c4 oder eine sofortige Reaktion sinnvoller sein.',
        'Emms–Flear zeigt einen anderen Springerweg und einen Figurenangriff. Der Text nennt ausdrücklich eigene Verteidigungsmöglichkeiten des Gegners.',
        'M09 wird als bedingte Umgruppierung wiederverwendet. Anders als in Karlsbad gibt es hier keinen automatischen Angriff gegen einen Bauern c6.',
    ],
    'CH03': [
        'In der ersten Stellung stehen die Könige noch zentral. In der zweiten ist Schwarz bereits rochiert; gleiche Bauernzüge erzeugen deshalb andere taktische Folgen.',
        'Schwarz will …d5 zur Aktivierung nutzen. Weiß prüft exd5 und die offenen Diagonalen; nach schwarzer Rochade kann das Entlastung statt Angriff bedeuten.',
        'Im frühen Beispiel kann Qb3 gegen f7 und b7 wirken. Die Damenbewegung ist ein bedingtes Motiv, keine Antwort auf jedes …d5.',
        'Ein gedeckter Zentralbauer und ein König außerhalb der Diagonale verändern die Funktion von …Nxd5 und …f6.',
        'Der Hebel …d5 muss nach Entwicklung, Königssicherheit und der möglichen Antwort exd5 beurteilt werden. Ein verzögerter Hebel kann dem Gegner mehr Raum lassen.',
        'P04 zeigt die kritische frühe Öffnung. P05 aus Emms–Greet zeigt …d5 mit Rochade und die anschließende Stabilisierung durch …f6.',
        '…d5 pauschal zu verbieten wäre ebenso falsch wie den Zug ohne Prüfung auszuführen. Die frühe Folge ist ein Vergleichsbeispiel; ihre Verlusthöhe wird nicht als stabile automatische Fehlerdiagnose ausgegeben.',
        'Emms–Greet verbindet den gelungenen schwarzen Befreiungszug mit einem späteren praktischen Fehler und dem Übergang in ein Endspiel.',
        'M17 erklärt die Liniengeometrie, M18 den Planwechsel. Die neue Anwendung des Zentralhebels ist nicht mit dem Damengambit-Hebel …c5 identisch.',
    ],
    'CH04': [
        'Nach cxd4 und später exd5 Nxd5 bleibt ein isolierter weißer d-Bauer. Er bietet Raum, benötigt aber Figurenschutz und kann auf d5 blockiert werden.',
        'Weiß sucht aktive Figuren und gegebenenfalls d5; Schwarz strebt Kontrolle vor dem Bauern und günstige Abtäusche an. Der genaue Wert hängt von Aktivität und König ab.',
        '…Bb4+ ist ein unmittelbares Schach. Nach Nc3 sind die absolute Fesselung und …Nxe4 konkret zu beachten; Bd2 verändert die Abtauschfolge.',
        'Nbxd2 nach dem Läufertausch entwickelt eine Figur ohne die Fesselung auf c3. Ein Tausch kann damit Entwicklung und die Struktur zugleich beeinflussen.',
        'd4 öffnet sofort, …d5 greift zurück. Ein späteres d5 des Isolani verlangt eine konkrete Prüfung von Blockade und Figurenkoordination.',
        'P06 führt zur Isolani-Stellung. P07 zeigt den taktischen Möller-Angriff als illustrierte Alternative, nicht als einziges Repertoire.',
        'Im Schach darf Weiß nicht einfach rochieren. Der scheinbar natürliche Springerzug kann taktische Voraussetzungen verändern.',
        'Emms–Greet zeigt einen anderen Weg zum Isolani und dessen Auflösung: Nach dxc6 Nxc6 bleibt eine symmetrische Struktur mit weiter bestehenden Aktivitätsunterschieden.',
        'M05 und M06 sind funktional aus dem Damengambit übertragbar. Ein konkretes Opfer aus einer anderen Isolani-Stellung wird dadurch nicht automatisch spielbar.',
    ],
    'CH05': [
        'Nach …Bxb4 fehlt Weiß ein Flügelbauer. c3 und d4 sollen die Mitte öffnen, bevor Schwarz seinen Materialvorteil konsolidiert.',
        'Weiß nutzt Tempi für Entwicklung und Zentralspiel. Schwarz kann solide entwickeln, Material zurückgeben oder das Gambit mit …Bb6 ablehnen.',
        '…d5 ist auch im Evans-Gambit ein Gegenschlag. Ein Mehrbauer rechtfertigt keinen Entwicklungsrückstand oder einen ungesicherten König.',
        'Der angegriffene Läufer muss ein Rückzugsfeld wählen. …Ba5, …Be7 oder …Bf8 erzeugen unterschiedliche Stellungen; der Kurs vertieft …Ba5.',
        'b4 ist ein Angebot gegen den Läufer, c3 ein Tempo mit Zentralstütze, d4 der eigentliche Zentralhebel. Diese Funktionen gehören zusammen.',
        'P08 zeigt Annahme mit …Ba5, P09 Ablehnung, P10 die Lasker-Verteidigung mit Bauernrückgabe und Damentausch.',
        'Den Gambitbauern um jeden Preis zurückzuholen kann den Sinn der Eröffnung aufgeben. Umgekehrt ist eine offene Linie ohne aktive Figuren keine ausreichende Kompensation.',
        'Die belegten Varianten dienen hier als kommentierte Partieabschnitte. Eine vollständige Evans-Modellpartie ist in den ausgewerteten Auszügen nicht enthalten.',
        'M16 priorisiert forcierte Tempi; M10 beschreibt die spätere Liniennutzung. Anders als beim Damengambit ist der geopferte Flügelbauer nicht bloß ein vorübergehendes Angebot gegen einen Zentralbauern.',
    ],
    'CH06': [
        'Nach …c6 dxc6 bxc6 hat Schwarz eine offene b-Linie und ein bewegliches Zentrum. Der weiße Mehrbauer steht einer Entwicklungskompensation gegenüber.',
        'Weiß bringt den König in Sicherheit und entwickelt weiter. Schwarz gewinnt Tempi gegen Läufer und Springer und nutzt …e4 oder …c5 zur Initiative.',
        '…d5 unterbricht c4–f7 und greift das Zentrum an. Im Traxler kann …Bxf2+ als Gegenschach wichtiger sein als der angegriffene Turm.',
        '…Na5 greift c4 an; der Springer am Rand erfüllt eine konkrete Tempoaufgabe. Daraus folgt keine allgemeine Empfehlung, Springer an den Rand zu stellen.',
        '…d5 muss unmittelbar berechnet werden. Nach späterem d2–d4 ist ein en-passant-Schlag …exd3 möglich; P11 spielt den tatsächlichen Übergang ab.',
        'P11 behandelt …Na5; P12 zeigt Fried Liver nach …Nxd5; P13 zeigt den Traxler als taktische Warnung und begrenzten Nebenast.',
        'f7-Druck mit einem erzwungenen Sieg zu verwechseln verkennt Gegenschachs und Entwicklung. Die Opferfolge wird als konkretes Beispiel gekennzeichnet.',
        'Pavlovics Leseprobe erläutert die Kompensation, enthält aber nicht alle angekündigten Hauptvarianten. Keine vollständige Partie aus abgeschnittenen Daten ergänzt.',
        'M12 und M16 betreffen aktive Figuren und Tempi. Der Mehrbauer bestimmt nicht allein die Stellung; M18 fordert bei einem Zentralstoß eine neue Bewertung.',
    ],
    'CH07': [
        'Mit d3 bleibt die e4/e5-Spannung bestehen. Nach d4 exd4 und Rochade wird das Zentrum sofort offen und die Reihenfolge der Schachs wichtiger.',
        'Weiß kann ruhig aufbauen oder die Mitte öffnen. Schwarz wählt …Be7 für Entwicklung und Rochade oder reagiert in offenen Linien mit …Nxe4 und …d5.',
        'Nach …Be7 fehlt der Läuferdruck auf f2; das bedeutet noch keine passive Gesamtstellung. Ein …d5 muss weiterhin vorbereitet oder beantwortet werden.',
        'Im ruhigen Aufbau können Re1 und a4 sinnvolle Rollen haben. Die Quelle verwendet a4 zur Raumgewinnung und zur Vorbereitung von Figurenfeldern am Damenflügel.',
        'd4 braucht in der ruhigen Stellung eine andere Begründung als im Gambit. Der Hebel öffnet Figurenlinien und verändert die Deckung von e4.',
        'P14 endet nach a4 als Planstellung. P15 endet nach dem Rückgewinn auf e4 im schottischen Übergang. Der Max-Lange-Komplex bleibt außerhalb des vertieften Umfangs.',
        'Die ruhige Route und den Gambitpfad zu vermischen kann ein Tempo verlieren. Eine Quellenpräferenz für Weiß ist kein Beweis, dass Schwarz objektiv schlechter steht.',
        'Emms–Greet dient im Kurs als Gegenbeispiel zur pauschalen Unspielbarkeit von …d5. Die beiden Lernpfade dieses Kapitels sind begrenzte Quellenfolgen.',
        'Der gemeinsame Zentralgedanke ist übertragbar; die konkrete Figurenstellung ist es nicht. Der Test hält eine neue Stellung zurück und fragt nach dieser Grenze.',
    ],
    'CH08': [
        'Ungarisch und Paris lassen zunächst weniger schwarzen Raum erkennen. Vier-Springer- und Blackburne-Stellungen verlangen dagegen sofortige Taktikprüfung.',
        'Weiß entwickelt und prüft d4 gegen ruhige Verteidigungen. Schwarz kann nach …Nxe4 mit …d5 einen Doppelangriff im Zentrum anstreben.',
        'Nach …Qg5 greifen Drohungen gegen g2 und den König in den weißen Materialplan ein. Die Mattfolge ist eine mögliche Fehlerfortsetzung, keine erzwungene Hauptvariante.',
        'Figurenentwicklung schützt nicht automatisch vor taktischen Schlägen. Prüfe, ob ein Läufer gefesselt ist und ob eigene Figuren Fluchtfelder blockieren.',
        '…d5 im Vier-Springer-Beispiel gewinnt ein Tempo gegen Läufer und Springer. Gegen …Be7 kann d4 zunächst Raum beanspruchen.',
        'Die Quellenpfade behandeln 3…Be7, 3…d6, 4.Nc3 im Zweispringerspiel, Blackburne und Legal. Ein redaktionell konstruierter Damenfehler ergänzt die Prüfroutine; er wird nicht einem Autor zugeschrieben.',
        'E01 betrifft das belegte Legal-Motiv, E02 den ausdrücklich konstruierten Damenfehler. Die Blackburne-Folge bleibt eine qualitative Warnung ohne automatische Fehlerdiagnose aus instabilen Verlustwerten.',
        'Die Fallenfolge ist ausdrücklich ein Lehrbeispiel ohne erfundene Spielernamen, Veranstaltung oder Ergebnis einer historischen Partie.',
        'M16 und M17 erklären Schachs, Tempo und Fesselung. Die Gegenbeispiele verhindern, dass das allgemeine Ziel f7 mechanisch angewendet wird.',
    ],
    'CH09': [
        'fxe3 öffnet die f-Linie und erzeugt Doppelbauern. Im zweiten Beispiel entsteht ein Isolani; nach dessen Auflösung kann eine symmetrische Struktur verbleiben.',
        'Mason aktiviert Türme auf der f-Linie und öffnet später das Zentrum. Emms nutzt im einen Beispiel einen Turmschwenk, im anderen aktive Figuren und den König im Endspiel.',
        'Ein nicht rochierter König kann trotz Materialvorteil angreifbar bleiben. Die Quelle nennt bei Mason–Winawer …O-O als Verteidigungsmöglichkeit; das Ergebnis beseitigt diese Alternative nicht.',
        'Nf1–g3 ist eine Umgruppierung, kein Sofortangriff. Türme müssen offene Linien tatsächlich erreichen; ein Zielpfeil allein erzeugt keine Kontrolle.',
        'd4 bei Mason–Winawer richtet sich gegen einen exponierten König. Nach strukturellen Abtäuschen muss das Angriffsziel neu bestimmt werden.',
        'Die drei vollständigen Quellenpartien sind legal nachspielbar, mit eigenen Kommentaren an sieben Entscheidungspunkten. Historische Züge sind keine pauschalen Engineempfehlungen.',
        'Doppelbauern automatisch abzulehnen oder Symmetrie mit Remis gleichzusetzen übersieht Figurenaktivität und konkrete Königszüge.',
        'Mason–Winawer (1882), Emms–Flear (2009), Emms–Greet (2005): gelungenes Spiel, gegnerisches Gegenspiel und Übergänge werden getrennt beurteilt.',
        'Aus dem Damengambit sind Linienaktivität und Isolani-Blockade bekannt. Der Karlsbader Minderheitsangriff ist bei c3/d3/e4 ohne schwarzes c6-Ziel nicht übertragbar.',
    ],
}

CH_MECHANISMS = {
    'CH01': ['M12', 'M16', 'M17'], 'CH02': ['M09', 'M18', 'M19', 'ITM01'],
    'CH03': ['M17', 'M18', 'ITM01'], 'CH04': ['M05', 'M06', 'M15', 'ITM01'],
    'CH05': ['M16', 'M10', 'M18', 'ITM01'], 'CH06': ['M12', 'M16', 'M18', 'ITM01'],
    'CH07': ['M09', 'M18', 'ITM01'], 'CH08': ['M16', 'M17', 'M18', 'ITM01'],
    'CH09': ['M09', 'M10', 'M12', 'M15', 'M18', 'ITM01'],
}

BLACK_PLANS = {
    'CH01': 'Mit …Bc5 oder …Nf6 entwickeln, e4 und d4 kontrollieren und den König sichern.',
    'CH02': 'Die Mitte mit …d6/e5 halten, Entwicklung vollenden und …d5 oder …Be6 im geeigneten Moment prüfen.',
    'CH03': '…d5 erst nach konkreter Prüfung von exd5, offenen Diagonalen und Königssicherheit ausführen; gegebenenfalls zuerst entwickeln.',
    'CH04': '…Bb4+ zur Entwicklung nutzen; gegen den Isolani d5 kontrollieren und Abtäusche nur ohne Verlust an Gegenspiel wählen.',
    'CH05': 'Den Mehrbauern nicht um jeden Preis halten: entwickeln, das Zentrum angreifen oder Material für Entlastung zurückgeben.',
    'CH06': 'Mit …d5 die Läuferdiagonale unterbrechen, nach …Na5 Tempi gegen c4 gewinnen und die Aktivität im Zentrum erhalten.',
    'CH07': 'Im …Be7-Aufbau rochieren und das Zentrum stabilisieren; gegen d4 die konkrete Antwortfolge statt eines ruhigen Schemas berechnen.',
    'CH08': 'Gegnerische Schachs und Angriffe auf eigene Figuren vor Materialgewinn prüfen; ruhige Verteidigungen durch Entwicklung und Zentralspiel ergänzen.',
    'CH09': 'Offene Linien und Zentralstöße des Gegners durch rechtzeitige Königssicherung und aktives Gegenspiel begrenzen; nach Abtäuschen das Endspiel neu bewerten.',
}


def strategy(package, histories):
    s = dict(schema_version='opening-strategy-draft-v1', base_version='0.1.0', baseline_sha256=sha(ITALIAN_BASELINE),
        artifacts={'prepare_italian.py': sha(Path(__file__)), 'damengambit-0.3.0.json': sha(BASE),
                   ITALIAN_BASELINE.name: sha(ITALIAN_BASELINE)},
        external_checks=[], works=[], files=[], passages=[], variants=[], mechanisms=[], claims=[], plan_applications=[],
        references=[], structures=[], pawn_breaks=[], model_games=[], candidates=[], coverage=[], comparisons=[],
        disagreements=[], open_questions=[], lessons=[], chapter_guides=[], transfer_cases=[], model_game_studies=[], practice_exercises=[])
    review = OUT / f'Italian_Review_{VERSION}.md'
    s['artifacts'][review.name] = sha(review)
    for sid, title, author, year, file, pages, inspected, limitation in SOURCES:
        s['works'].append(dict(id='W' + sid[1:], title=title, authors=author.split('; ') if author else [], publication_year=year))
        s['files'].append(dict(id='F' + sid[1:], work_id='W' + sid[1:], locator=file, sha256=sha(PROJECT / file),
            inspection_method='PDFKit-Textextraktion; manuelle Lektüre der angegebenen Seiten; S04 PDF-S.13 zusätzlich als Bild kontrolliert.',
            access='supplied_local_file', available_content=f'{pages} PDF-Seiten', analysis_scope='Nur die angegebenen Seiten; Leseprobe nicht als Vollbuch behandelt.',
            usage='Nur Fakten, Zugdaten und eigene Paraphrasen im Kurs; keine PDF-Verteilung.', pdf_pages=pages,
            analyzed_pdf_pages=inspected, limitations=[limitation]))
    s['works'].append(dict(id='W09', title='ChessOS-Mechanismenbibliothek Damengambit 0.3.0', authors=['ChessOS'], publication_year=2026))
    s['files'].append(dict(id='F09', work_id='W09', locator=str(BASE.relative_to(PROJECT)), sha256=sha(BASE),
        inspection_method='Strukturierte JSON-Profile und Transfergrenzen eingesehen.', analysis_scope='Wiederverwendete Definitionen mit unveränderten fachlichen Feldern.',
        available_content='Versionierte Strategiedefinitionen', usage='Projektinterne Wiederverwendung.', analyzed_pdf_pages=[]))
    for tid, sid, pages, printed, anchor in PASSAGES:
        s['passages'].append(dict(id=tid, file_id='F' + sid[1:], pdf_pages=pages, book_pages=printed, anchor=anchor,
            scope='Quellzugfolge bzw. eigene Paraphrase; wertende historische Kommentare sind keine neue Enginebestätigung.'))
    s['passages'].append(dict(id='T14', file_id='F09', pdf_pages=[], book_pages=None,
        anchor='/strategy/mechanisms', scope='Kanonische Definitionen M05/M06/M09/M10/M12/M15/M16/M17/M18/M19; Anwendung in Italienisch separat.'))
    baseline = json.loads(BASE.read_text())['strategy']
    needed = set(key for keys in CH_MECHANISMS.values() for key in keys) - {'ITM01'}
    for definition in baseline['mechanisms']:
        if definition['id'] in needed:
            row = copy.deepcopy(definition)
            row['passage_ids'] = ['T14']
            s['mechanisms'].append(row)
    s['mechanisms'].append(dict(id='ITM01', passage_ids=['T01', 'T02', 'T05', 'T09'], name='Zentralhebel d4/…d5 im offenen e-Spiel',
        description='Die d-Bauern verändern die e4/e5-Spannung und öffnen Linien; der Zeitpunkt hängt von Entwicklung, König und taktischen Zwischenzügen ab.',
        strategic_goal='Raum oder aktive Figuren gewinnen und gegnerische Flügelpläne durch Zentralspiel begrenzen.', executing_side='both',
        typical_direction='Zentrum; Folgen auf beiden Flügeln', relevant_pawn_structure='e4/e5 mit d3/d6 oder unmittelbar geöffnetem Zentrum',
        attack_target='Gegnerisches Zentrum und Figuren hinter der geöffneten Zentralspannung',
        application_prerequisites=['Legale Zentralöffnung und alle Schachs nach Abtausch berechnen.', 'Entwicklung und Königssicherheit beider Seiten vergleichen.'],
        supporting_pieces=['Springer f3/f6', 'Türme auf e- und d-Linien', 'Läufer c4/c5'],
        typical_sequences_and_maneuvers=['c3 und d3–d4', '…d5 exd5 …Nxd5', '…d5 im Zweispringerspiel unterbricht c4–f7'],
        opponent_counterplay=['Gegenschachs und Angriffe auf f7/f2', 'Blockade oder günstige Abtäusche'],
        risks=['Zu frühes Öffnen vor der Rochade', 'Zu langes Manövrieren bei drohendem Zentraldurchbruch'],
        alternative_plans=['Entwicklung abschließen und Spannung halten', 'Läufer erhalten und Flügelraum nutzen'],
        transfer_limits=['Nicht gleichbedeutend mit …c5 gegen d4 im Damengambit.', 'Gleiche Bauernzüge können bei anderem Königsstand taktisch verschieden wirken.']))
    lines = {row[0]: row for row in LINES}
    for pid, _, cid, passage, name, _ in LINES:
        s['variants'].append(dict(id='V-' + pid, name=name, existing_path_ids=[pid], scope='Begrenzter Quellpfad mit Entscheidungspunkt.', perspective='both'))
        board = replay(histories[pid])
        s['references'].append(reference('R-' + pid, name, board, histories[pid], 'V-' + pid, CH_MECHANISMS[cid], passage, path=pid))
        if pid == 'P22':
            s['references'][-1]['origin'] = 'editorial_reconstruction'
            s['variants'][-1]['scope'] = 'Redaktionell konstruiertes Gegenbeispiel ab der belegten italienischen Grundstellung; kein Quellenrepertoire.'
        for mechanism in CH_MECHANISMS[cid]:
            s['coverage'].append(dict(variant_id='V-' + pid, mechanism_id=mechanism, relationship='situational',
                reference_position_ids=['R-' + pid], passage_ids=[passage],
                limitation='Lernkontext und bedingte Anwendung; weder automatische Planerkennung noch gleiche taktische Durchführung in anderen Varianten.'))
    # Guided reference/task pairs share the exact history and visible orientation.
    for i, exercise in enumerate(package['exercises'][:9], 1):
        pid = 'P' + exercise['claim_ids'][0][1:]
        xp = next(path for path in package['paths'] if path['id'] == exercise['path_id'])
        root = next(root for root in package['roots'] if root['id'] == xp['root_id'])
        history = root['history']
        rid, cid, passage = f'R{i:02}', exercise['chapter_id'], lines[pid][3]
        s['references'].append(reference(rid, CHAPTERS[i-1][1], replay(history), history,
            'V-' + pid, CH_MECHANISMS[cid], passage, path=pid))
        candidate = dict(id=f'UE{i:02}', passage_ids=[passage], existing_chapter_id=cid,
            existing_objective_id=exercise['objective_id'], existing_exercise_id=None, existing_family=None,
            reference_position_id=rid, comparison_reference_ids=[], mechanism_ids=CH_MECHANISMS[cid],
            learning_objective=package['objectives'][i-1]['text'], prompt=exercise['prompt'],
            answer=dict(format='single_choice', options=[dict(**option, feedback=exercise['explanation']) for option in exercise['options']], correct_option_id='A'),
            rationale=exercise['explanation'], alternative_solution_scope='Eine eindeutig zutreffende Sachentscheidung; keine Bewertung sämtlicher legaler Schachzüge.',
            exposure_rule='Geführte Erstaufgabe auf bekannter Stellung; kein unbekannter Transfer.', transfer_status='original')
        s['candidates'].append(candidate)
        s['practice_exercises'].append(dict(id=f'IT-SE{i:02}', passage_ids=[passage], kind='plan', chapter_id=cid,
            objective_id=exercise['objective_id'], mechanism_ids=CH_MECHANISMS[cid], reference_id=rid, candidate_id=candidate['id'],
            continuation_uci=[], prompt=exercise['prompt'], hint=exercise['hints'][0], explanation=exercise['explanation'],
            answer=dict(format='choice', options=candidate['answer']['options'], correct_option_ids=['A'])))
    add_games(s)
    for pattern in package['error_patterns']:
        pid, ply = pattern['path_id'], pattern['ply']
        history = histories[pid][:ply]
        rid, cid = 'R-' + pattern['id'], pattern['chapter_id']
        s['references'].append(reference(rid, 'Fehlerkontext ' + pattern['id'], replay(history), history,
            'V-' + pid, CH_MECHANISMS[cid], lines[pid][3], path=pid))
        if pid == 'P22':
            s['references'][-1]['origin'] = 'editorial_reconstruction'
    topics = ['structure', 'plan', 'counterplay', 'development', 'pawn_breaks', 'theory', 'mistakes', 'model_games', 'mechanisms']
    for i, (cid, _, _, pids, introduction) in enumerate(CHAPTERS, 1):
        rid, passage = f'R{i:02}', lines[pids[0]][3]
        chapter_passages = list(dict.fromkeys(lines[pid][3] for pid in pids))
        game_ids = {'CH02': ['G02'], 'CH03': ['G03'], 'CH04': ['G03'], 'CH09': ['G01', 'G02', 'G03']}.get(cid, [])
        sections = [dict(topic='idea', text=introduction, reference_ids=[rid])]
        for topic, txt in zip(topics, GUIDES[cid], strict=True):
            refs = [rid]
            if topic == 'theory':
                refs = ['R-' + pid for pid in pids]
            if topic == 'model_games' and game_ids:
                refs = [next(game for game in s['model_games'] if game['id'] == gid)['reference_position_ids'][0] for gid in game_ids]
            if topic == 'mistakes':
                refs += ['R-' + error['id'] for error in package['error_patterns'] if error['chapter_id'] == cid]
            sections.append(dict(topic=topic, text=txt, reference_ids=refs, passage_ids=chapter_passages))
        sections.append(dict(topic='practice', text='Prüfe zuerst die bekannte Referenzstellung und begründe die Entscheidung anhand der Figuren.', reference_ids=[rid]))
        s['chapter_guides'].append(dict(chapter_id=cid, sections=sections, mechanism_ids=CH_MECHANISMS[cid],
            model_game_ids=game_ids, practice_candidate_id=f'UE{i:02}', practice_exercise_id=f'X{i:02}'))
        s['claims'].append(dict(id='SC-' + cid, passage_ids=chapter_passages, title=CHAPTERS[i-1][1], core_idea=GUIDES[cid][1],
            statement_kind='editorial_interpretation', origin_note='Eigenständige Quellenparaphrase und Anwendung am konkreten Brett.',
            variant_ids=['V-' + pid for pid in pids], reference_position_ids=[rid], mechanism_ids=CH_MECHANISMS[cid]))
        for side, plan_text in [('white', GUIDES[cid][1]), ('black', BLACK_PLANS[cid])]:
            s['plan_applications'].append(dict(id=f'PLAN-{cid}-{side}', claim_id='SC-' + cid, reference_position_ids=[rid],
                mechanism_ids=CH_MECHANISMS[cid], side=side, plan=plan_text, counterplay=GUIDES[cid][2],
                preparation=[GUIDES[cid][3]], maneuvers=[GUIDES[cid][4]],
                threats=dict(immediate=[], potential=[GUIDES[cid][2]], strategic=[GUIDES[cid][1]]),
                interrupt_conditions=['Gegnerisches Schach, Materialdrohung oder Zentralöffnung verlangt neue Berechnung.'],
                alternatives=['Entwicklung abschließen, bedrohte Figur sichern oder Spannung halten.'], transfer_limits=[GUIDES[cid][8]]))
    add_structures(s)
    add_comparisons(s)
    add_practice(s, histories)
    return s


def reference(rid, title, board, history, variant, mechanisms, passage, path=None, game=None):
    return dict(id=rid, title=title, variant_id=variant, fen=board.fen(), position_key=board.epd(), initial_fen=chess.STARTING_FEN,
        history_uci=history, side_to_move=chess.COLOR_NAMES[board.turn], origin='source_game_mainline' if game else 'source_sequence',
        existing_path_id=path, model_game_id=game, ply=len(history), description=title + ': Figuren, Zentrum und Zugrecht am Brett prüfen.',
        mechanism_ids=mechanisms, annotations=[], conditions=[], passage_ids=[passage])


def add_games(s):
    for gid, white, black, event, year, result, passage, cid, san, stages in GAMES:
        history = parse(san)
        rid = 'R-' + gid
        variant = 'V-P20' if gid == 'G01' else 'V-P02' if gid == 'G02' else 'V-P05'
        first = stages[1][0]
        mechanisms = CH_MECHANISMS[cid]
        s['references'].append(reference(rid, white + ' – ' + black, replay(history[:first]), history[:first], variant,
            mechanisms, passage, game=gid))
        s['model_games'].append(dict(id=gid, white=white, black=black, event=event, year=year, result=result, complete=True,
            variant_id=variant, mechanism_ids=mechanisms, initial_fen=chess.STARTING_FEN, mainline_uci=history,
            reference_position_ids=[rid], relevant_sections=[dict(start_ply=0, end_ply=len(history))],
            critical_decisions=[dict(ply=ply, note=txt) for ply, txt in stages], passage_ids=[passage],
            source_scope='Vollständige Hauptlinie im gelieferten Auszug. Aufgabe vor Brettmatt ist möglich. Historische Partie, keine Bestzugbehauptung.',
            didactic_use='Eigene Kurzkommentare zu Struktur, Plan, Vorbereitung, Gegenspiel, Umsetzung und Übergang.',
            opponent_counterplay='Quellenalternativen und Planwechsel im Lernablauf beachten; 1–0 beweist keine Fehlerfreiheit des weißen Spiels.'))
        topics = ['opening', 'structure', 'plan', 'preparation', 'counterplay', 'implementation', 'assessment']
        s['model_game_studies'].append(dict(game_id=gid, stages=[dict(topic=topic, ply=ply, commentary=text,
            mechanism_ids=mechanisms) for topic, (ply, text) in zip(topics, stages, strict=True)]))


def add_structures(s):
    definitions = [
        ('BS01', 'R-P02', 'c3/d3/e4 gegen d6/e5', 'ITM01', 'Flexible e-Bauernspannung; c3 bereitet d4 vor.',
         'Figuren verbessern, d4 vorbereiten und den Läufer erhalten.', '…d5 vorbereiten oder den Läufer durch …Be6 befragen.', ['d3–d4', '…d6–d5']),
        ('BS02', 'R-P06', 'Isolierter weißer d-Bauer', 'M05', 'Ein weißer Bauer d4 ohne weißen Bauern auf c- und e-Linie.',
         'Aktivität und Raum nutzen; d5 bei günstiger Figurenstellung prüfen.', 'd5 kontrollieren, blockieren und passende Figuren tauschen.', ['d4–d5']),
        ('BS03', 'R-P08', 'Evans-Zentrum mit Materialdefizit', 'ITM01', 'Weiß hat den b-Bauern geopfert und nutzt c-/d-Zentralzüge.',
         'Entwicklung und offene Linien rechtzeitig in Aktivität verwandeln.', 'Entwickeln und gegebenenfalls Material zur Entlastung zurückgeben.', ['d2–d4', '…d7–d5']),
        ('BS04', 'R-P11', 'Dynamische schwarze Zentralstellung', 'ITM01', 'Bauernabtäusche im Polerio-Zweig öffnen Linien; keine symmetrische Pianissimo-Struktur.',
         'König sichern und den materiellen Vorteil konsolidieren.', 'Mit Tempi und Figurenaktivität ausreichend Gegenspiel schaffen.', ['…e5–e4', '…c6–c5']),
        ('BS05', 'R09', 'Doppelbauern e3/e4 und halboffene f-Linie', 'M10', 'fxe3 öffnet die f-Linie und vermehrt den Einfluss auf zentrale Felder.',
         'König sichern und Türme auf die f-Linie bringen; d4 im richtigen Moment.', 'Die langsame Aktivierung durch Zentral- oder Flügelspiel unterbrechen.', ['d3–d4']),
    ]
    refs = {r['id']: r for r in s['references']}
    for sid, rid, name, mechanism, features, white, black, breaks in definitions:
        ref = refs[rid]
        s['structures'].append(dict(id=sid, passage_ids=ref['passage_ids'], name=name, reference_position_ids=[rid],
            mechanism_ids=[mechanism], identifying_features=features, white_plan=white, black_plan=black,
            strategic_risks='Plan nur bei passender Figurenkoordination und Königssicherheit anwenden; statische Merkmale ersetzen keine konkrete Rechnung.', pawn_breaks=breaks))
    # The annotation records distinguish a current attack from a future plan.
    for rid, kind, start, end, mech, label in [
        ('R01', 'concrete_attack', 'c4', 'f7', 'M12', 'Bestehender Läuferangriff; kein Opferbeweis'),
        ('R02', 'piece_target', None, 'g3', 'M09', 'Langfristiges Springerziel, kein unmittelbarer Zug'),
        ('R03', 'pawn_break', 'd7', 'd5', 'ITM01', 'Kritischer Hebel: vor der Rochade berechnen'),
        ('R-P06', 'key_square', None, 'd5', 'M06', 'Blockadefeld vor dem Isolani'),
        ('R05', 'pawn_break', 'c2', 'c3', 'ITM01', 'c3 greift den Läufer mit Tempo an'),
        ('R06', 'move_candidate', 'c6', 'a5', 'ITM01', 'Springerzug mit Tempo gegen c4'),
        ('R08', 'potential_threat', 'g5', 'g2', 'M17', 'Drohung der schwarzen Dame gegen g2'),
        ('R09', 'strategic_direction', 'f1', 'f8', 'M10', 'Nutzung der f-Linie erst nach Königssicherung und Turmaktivierung'),
    ]:
        refs[rid]['annotations'].append(dict(id='A-' + rid, kind=kind, from_square=start, to_square=end, mechanism_id=mech,
            label=label, display_stage='explanation_after_answer', executable_now=False, sequence_uci=[]))
    for bid, rid, side, start, end, prep in [
        ('PB01', 'R02', 'white', 'd3', 'd4', 'Figuren koordinieren und die schwarze Antwort auf die Zentralöffnung berechnen.'),
        ('PB02', 'R03', 'black', 'd7', 'd5', 'Negativbeispiel: König noch in der Mitte; exd5 und Qb3 beachten.'),
        ('PB03', 'R-P05', 'white', 'd3', 'd4', '…f6 stützt e5; Entwicklung und Königsposition vor dem Hebel neu bewerten.'),
    ]:
        s['pawn_breaks'].append(dict(id=bid, passage_ids=refs[rid]['passage_ids'], reference_position_id=rid, executing_side=side,
            pawn_from=start, pawn_to=end, strategic_goal='Zentralspannung verändern und Figurenlinien öffnen.',
            necessary_preparation=prep, supporting_pieces=['Zentralspringer und Türme'], favourable_conditions=['Ausreichende Entwicklung und berechnete Abtauschfolge.'],
            opponent_responses=['Schlag im Zentrum, Gegenhebel oder taktischer Zwischenzug.'], premature_push_risks=['Linien gegen den eigenen König öffnen.'],
            possible_structural_consequences='Abtäusche können offene Linien oder einen isolierten Bauern erzeugen.', mechanism_id='ITM01',
            execution_semantics='Bedingter Plan; keine unmittelbare Bestzugbehauptung.', is_negative_example=bid == 'PB02'))


def add_comparisons(s):
    refs = {r['id']: r for r in s['references']}
    pairs = [('CH01', 'R01', 'R06', 'M12'), ('CH02', 'R02', 'R07', 'M09'),
             ('CH03', 'R03', 'R-P05', 'ITM01'), ('CH04', 'R04', 'R-P07', 'ITM01'),
             ('CH05', 'R05', 'R-P09', 'ITM01'), ('CH06', 'R06', 'R01', 'M16'),
             ('CH07', 'R07', 'R-P15', 'ITM01'), ('CH08', 'R08', 'R01', 'M17'),
             ('CH09', 'R09', 'R-P06', 'M18')]
    for index, (cid, a, b, mech) in enumerate(pairs, 1):
        key = f'VG{index:02}'
        same = refs[a]['position_key'] == refs[b]['position_key']
        s['comparisons'].append(dict(id=key, kind='conditional_plan_comparison', references=[a, b], mechanisms=[mech],
            same_position=same, conclusion=GUIDES[cid][8]))
        s['transfer_cases'].append(dict(comparison_id=key, chapter_id=cid, reference_ids=[a, b], title='Plan und konkrete Stellung vergleichen',
            common='Entwicklung, Zentrum und König bestimmen den Wert des Plans.', difference=GUIDES[cid][0], boundary=GUIDES[cid][8],
            check=dict(prompt='Was muss vor der Übernahme eines bekannten Plans geprüft werden?',
                options=[dict(id='A', text='Figurenstellung, Zugrecht, Zentrum, Königssicherheit und konkrete Drohungen.', feedback='Die funktionalen Voraussetzungen entscheiden.'),
                         dict(id='B', text='Nur der Name der Eröffnung.', feedback='Gleiche Eröffnungsnamen garantieren keine gleichen Pläne.')], correct_option_id='A')))
    a, b = refs['R-P03'], copy.deepcopy(refs['R-P02'])
    history = parse(LINES[1][1])[:12]
    b.update(id='R-TRANSPOSE', fen=replay(history).fen(), position_key=replay(history).epd(), history_uci=history, ply=12,
             title='Pianissimo nach 6…O-O', annotations=[])
    s['references'].append(b)
    s['comparisons'].append(dict(id='VG10', kind='transposition', references=['R-P03', 'R-TRANSPOSE'], mechanisms=['ITM01'], same_position=True,
        conclusion='Beide Geschichten erreichen dieselbe Position einschließlich Zugrecht, Rochade- und legalem En-passant-Recht; Zähler und Historien bleiben separat.'))
    s['transfer_cases'].append(dict(comparison_id='VG10', chapter_id='CH02', reference_ids=['R-P03', 'R-TRANSPOSE'],
        title='Zwei Zugfolgen in dasselbe Pianissimo', common='Gleiche Figuren, Zugrecht und Sonderzugrechte.', difference='Die Entwicklung von Läufer und Springer sowie c3/d3 erfolgte in anderer Reihenfolge.',
        boundary='Nur die erreichte Stellung ist gleich. Die beiden vollständigen Zuggeschichten werden für Enginekontext und Wiederholungen erhalten.'))


def add_practice(s, histories):
    refs = {r['id']: r for r in s['references']}

    def task(key, rid, cid, kind, prompt, answer, explanation, continuation=None):
        ref = refs[rid]
        s['practice_exercises'].append(dict(id=key, passage_ids=ref['passage_ids'], kind=kind, chapter_id=cid,
            objective_id=cid.replace('CH', 'O'), mechanism_ids=ref['mechanism_ids'], reference_id=rid,
            continuation_uci=continuation or [], candidate_id=None, prompt=prompt,
            hint='Prüfe die tatsächlichen Figuren, legalen Felder und die letzte Brettveränderung.', explanation=explanation, answer=answer))

    task('IT-SE10', 'R01', 'CH01', 'threat', 'Markiere den bestehenden Angriff des italienischen Läufers auf den schwarzen f-Bauern.',
         dict(format='arrow_select', accepted_arrows=[dict(from_square='c4', to_square='f7')]),
         'Der Läufer c4 greift f7 über d5 und e6 an. Der König deckt f7; die Markierung beweist kein gutes Opfer.')
    task('IT-SE11', 'R02', 'CH02', 'key_square', 'Auf welchem Feld soll die gelehrte Springerroute d2–f1–… enden?',
         dict(format='square_select', accepted_squares=['g3']), 'g3 ist ein bedingtes Ziel. Vorher muss f1 frei sein und gegnerisches Gegenspiel geprüft werden.')
    task('IT-SE12', 'R06', 'CH06', 'development', 'Schwarz: Führe die gelehrte Entwicklung mit Tempo gegen den Läufer aus.',
         dict(format='move', moves=[dict(uci='c6a5', feedback='…Na5 greift den Läufer c4 an und setzt auf aktive Kompensation.')]),
         '…Na5 ist die in der Quelle behandelte Antwort; der sofortige Materialrückgewinn ist eine andere, taktisch kritische Variante.')
    history = histories['P02'][:18]
    s['references'].append(reference('R-MANEUVER', 'Vor Re1 und Nf1', replay(history), history, 'V-P02', CH_MECHANISMS['CH02'], 'T02', path='P02'))
    refs['R-MANEUVER'] = s['references'][-1]
    task('IT-SE13', 'R-MANEUVER', 'CH02', 'maneuver', 'Führe die erklärte Umgruppierung aus; die schwarzen Beispielantworten werden eingespielt.',
         dict(format='guided_board_sequence', accepted_sequence_uci=histories['P02'][18:23], learner_move_indices=[0, 2, 4]),
         'Re1 räumt f1. Nf1 und Ng3 verbessern den Springer. Die konkreten gegnerischen Antworten machen dies zu einer geführten Quellenfolge, nicht zu einem universellen Zwangsplan.')
    history = histories['P01'][:4]
    s['references'].append(reference('R-SPAR', 'Vor dem italienischen Läuferzug', replay(history), history, 'V-P01', CH_MECHANISMS['CH01'], 'T02', path='P01'))
    refs['R-SPAR'] = s['references'][-1]
    task('IT-SE14', 'R-SPAR', 'CH01', 'sparring', 'Entwickle den Läufer nach c4 und spiele die Entwicklung für zwei eigene Züge gegen Stockfish weiter.',
         dict(format='sparring', turns=2, goal_moves=['f1c4']),
         'Das Lernziel ist Bc4 und anschließende legale Entwicklung. Eine kurze Runde beweist keine praktische Beherrschung der gesamten Eröffnung.')
    tail = parse_tail(histories['P14'], 'a6 Bb3 h6 h3 Kh8')
    task('IT-SE15', 'R-P14', 'CH07', 'transfer', 'Welche Planübertragung ist auf dieser neuen Stellung begründet?',
         dict(format='choice', options=[
             dict(id='A', text='Zentralspiel mit d4 anhand von Entwicklung und Gegenspiel prüfen.', feedback='Der Zentralgedanke passt, der Zeitpunkt muss berechnet werden.'),
             dict(id='B', text='Den Karlsbader Minderheitsangriff gegen c6 unverändert übernehmen.', feedback='Ein schwarzer Bauer auf c6 fehlt; das klassische Angriffsziel ist nicht vorhanden.')], correct_option_ids=['A']),
         'Ein allgemeiner Zentralgedanke kann passen; das spezielle Karlsbader Angriffsziel existiert hier nicht.', continuation=tail)


def main():
    package = build()
    draft = DraftPackage.model_validate(package)
    compiled = compile_package(draft)
    gaps = editorial_gaps(draft.model_dump(), compiled)
    write(PACKAGE, package)
    write(OUT / 'Italian_Quelleninventar.json', dict(date=DATE, sources=package['strategy']['files'], works=package['strategy']['works'],
        source_count=len(SOURCES), content_sources=7, duplicate_policy='Leseproben nicht mit ihren vollständigen Werken doppelt zählen.',
        disagreements=[dict(issue='Emms bevorzugt nach 8.Nc4 das aktive …d5; das ältere ruhige Schema wird dadurch nicht pauschal widerlegt.', resolution='Voraussetzungen und Abzweige getrennt gelehrt.'),
                       dict(issue='365Chess verwechselt u. a. Figurfarbe/Bezeichnung und enthält „…ed5“ ohne legalen Sinn.', resolution='Keine ungeprüfte Übernahme; SAN/UCI/FEN vom Parser berechnet.')]))
    write(OUT / 'Italian_Referenzstellungen.json', package['strategy']['references'])
    write(OUT / 'Italian_Wissensextraktion.json', dict(claims=package['claims'], strategy_claims=package['strategy']['claims'],
        structures=package['strategy']['structures'], mechanisms=package['strategy']['mechanisms'], plans=package['strategy']['plan_applications'],
        pawn_breaks=package['strategy']['pawn_breaks'], exercises=package['exercises'], practice=package['strategy']['practice_exercises'],
        matching_rules=package['matching_rules']))
    write(OUT / 'Italian_Variantenmatrix.json', dict(variants=package['strategy']['variants'], coverage=package['strategy']['coverage'],
        comparisons=package['strategy']['comparisons'], transpositions=[dict(paths=['P02@12', 'P03@12'], equal_position=True, different_history=True)]))
    games = []
    for gid, white, black, event, year, result, passage, _, san, stages in GAMES:
        game = chess.pgn.Game()
        game.headers.update(Event=event, White=white, Black=black, Date=f'{year}.??.??', Result=result)
        game.headers['Source'] = passage
        board, parent = chess.Board(), game
        notes = dict(stages)
        for ply, uci in enumerate(parse(san), 1):
            move = board.parse_uci(uci)
            parent = parent.add_variation(move)
            parent.comment = notes.get(ply, '')
            board.push(move)
        games.append(game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True)))
    (OUT / 'Italian_Modellpartien.pgn').write_text('\n\n'.join(games) + '\n')
    summary = dict(module_id=package['module']['id'], version=VERSION, package_sha256=sha(PACKAGE),
        sources=len(SOURCES), source_documents_used=7, chapters=len(package['chapters']), paths=len(LINES),
        positions=len(package['positions']), moves=len(package['moves']), references=len(package['strategy']['references']),
        structures=len(package['strategy']['structures']), mechanisms=len(package['strategy']['mechanisms']),
        reused_mechanisms=len(package['strategy']['mechanisms'])-1, new_mechanisms=1, model_games=3,
        exercises=len(package['exercises']), strategy_exercises=len(package['strategy']['practice_exercises']),
        legal_replay='passed', structural_validation='passed', editorial_gaps=gaps,
        engine_validation='pending; run scripts/validate_knowledge_file.py', browser_validation='pending',
        human_review='pending', published=False)
    write(OUT / 'Italian_Strukturpruefung.json', summary)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()

