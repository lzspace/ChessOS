# Damengambit: Recherche und Lernmodul

Stand: **1. Dezember 2026** · Modul `damengambit-basis-both` · Inhaltsversion `0.1.0` · Status **draft**.

Erstellt nach der [Recherchevorlage](../../Eroeffnungen_Recherchevorlage.md) und dem [Integrationskonzept](../../Eroeffnungswissen_Konzept.md). Die Recherche, die unten dokumentierten Parserläufe und ausgewählte Engineprüfungen sind ausgeführt. Eine fachliche Veröffentlichung, Produktintegration oder unabhängige menschliche Begutachtung ist nicht erfolgt.

## A. Kurzüberblick, Auftrag und Grenzen

**Gegenstand:** Damengambit nach **1.d4 d5 2.c4**. Trainingsperspektive: beide Farben. Zielgruppe: ambitionierte Anfänger mit Regelkenntnis; es wird kein bestimmtes Rating und keine individuelle Schwäche vorausgesetzt. Fokus: Blitz und Rapid.

Die Kernlinie behandelt die Abtauschstruktur im abgelehnten Damengambit bis zur abgeschlossenen weißen Rochade. Drei weitere Antworten werden abgegrenzt untersucht: angenommenes Damengambit, Slawische Verteidigung und Albins Gegengambit. Weitere Pfade erläutern Fehler, Korrekturen, Gegenbeispiele und eine Zugumstellung. Jede enthaltene Lernzugfolge beginnt an der Standardanfangsstellung.

Das Paket enthält **13 Pfade, 90 verschiedene kommentierte Zugkanten, 186 Halbzugvorkommen und acht Aufgabenentwürfe**. Gemeinsame Abschnitte werden im JSON über stabile Stellungs- und Zugkennungen verbunden. Im Bericht werden sie zum Nachspielen erneut angezeigt.

**Rechercheplan und ausgeführte Schritte:** Grundstellung und Katalogbezug prüfen; die vier Antworten kartieren; eine quellenbelegte Kernlinie und eine Slawische Linie übernehmen und eigenständig erklären; die angenommenen und Albin-Aufbauten didaktisch begrenzen; zwei konkrete Fehlentscheidungen und Gegenbeispiele mit Kandidatenvergleichen prüfen; Aufgaben und genaue Zuordnungsregeln erzeugen; anschließend Legalität und Verweise kontrollieren.

Die folgende Auswahl ist ein pädagogisch begrenztes Basismodul. Eine empirische Rangfolge der häufigsten Antworten der Zielgruppe konnte nicht erhoben werden. Das Damengambit ist insgesamt deutlich umfangreicher; insbesondere Halbslawisch, Tarrasch/Halb-Tarrasch, Ragosin, Wiener Variante, Tartakower, Lasker-System und Tschigorin sind keine ausgearbeiteten Repertoireäste dieses Pakets. Albins Gegengambit ist eine scharfe zusätzliche Antwort; seine Aufnahme ist keine Behauptung, es sei ähnlich häufig wie die drei anderen Systeme.

## B. Rechercheprotokoll und Quellen

Die verwendeten Webseiten wurden geöffnet und die angegebenen Abschnitte gelesen. Maschinenprüfungen stammen aus tatsächlich ausgeführten lokalen Läufen. Strategische Erläuterungen sind eigenständige didaktische Deutungen; Quellen werden nach ihrer tatsächlichen Aussagekraft verwendet. Insbesondere wurde kein kostenpflichtiger Kurs als vollständig gelesen ausgegeben.

| ID | Quelle und Fundstelle | Zugang/Rolle | Grenze |
|---|---|---|---|
| S01 | [Chess-Startkatalog chess-starter-1.0.0](../../../backend/data/openings/starter-1.0.0.json) — Chess-Projekt; Einträge queens-gambit, queens-gambit-declined, queens-gambit-accepted, slav | local_file_read / catalog | Eigene Zusammenfassung; keine fremden Kommentare übernommen. |
| S02 | [Your Questions Answered By Andrew Martin](https://www.chess.com/article/view/your-questions-answered-by-andrew-martin---nov-24-2008) — IM Andrew Martin; Frage von Eric Raunig: Minderheitsangriff; Anfangslinie bis 10.O-O | public_article_text / authored_analysis | Ältere didaktische Analyse; keine aktuelle Vollrepertoiretheorie. |
| S03 | [Slav Defense](https://www.chess.com/openings/Slav-defense) — Chess.com, Redaktion ohne ausgewiesenen Einzelautor; Starting Position; Main Line bis 7.Bxc4 | public_article_text / opening_reference | Ungefilterte Popularitäts- und Ergebnisangaben nicht übernommen. |
| S04 | [Queen's Gambit Accepted](https://www.chess.com/openings/Queens-Gambit-Accepted) — Chess.com, Redaktion ohne ausgewiesenen Einzelautor; Grundstellung und Beschreibung des freien Figurenspiels | public_page_text / opening_reference | Keine vollständige Zugkommentierung des späteren Aufbaus. |
| S05 | [Queen's Gambit Declined: Albin Countergambit](https://www.chess.com/openings/Queens-Gambit-Declined-Albin-Countergambit) — Chess.com, Redaktion ohne ausgewiesenen Einzelautor; Beschreibung des d4-Raumgewinns und der Fianchettoidee | public_page_text / opening_reference | Eigene Zusammenfassung; keine fremden Kommentare übernommen. |
| S06 | [Albin’s Countergambit](https://shop.chessbase.com/en/products/albins_countergambit) — GM Rustam Kasimdzhanov; Verlagsbeschreibung ChessBase; Öffentlich abgedruckte Lasker-Sequenz bis fxg1=N+ | public_product_description_only / publisher_excerpt | Der kostenpflichtige Videokurs wurde nicht eingesehen; nur der offene Beschreibungstext ist Quelle. |
| S07 | [Eigene Legalitäts- und Engineprüfung](Damengambit_Pruefprotokoll.json) — Chess Trainer research run; Validations und Engineidentität | locally_executed / executed_validation | Suchergebnis mit begrenztem Budget; kein menschliches Review. |
| S08 | [Carlsbad Pawn Structure](https://www.chess.com/terms/carlsbad-pawn-structure-chess) — Chess.com, Redaktion ohne ausgewiesenen Einzelautor; Definition, halboffene Linien und Bauernmehrheiten | public_article_text / structure_reference | Belegt Strukturideen, nicht jeden einzelnen redaktionellen Zugkommentar. |
| S09 | [Queen's Gambit Accepted: Old Variation](https://www.chess.com/openings/Queens-Gambit-Accepted-Old-Variation) — Chess.com; Zugfolge bis 3.e3 | public_page_text / catalog_reference | Eigene Zusammenfassung; keine fremden Kommentare übernommen. |
| S10 | [Queen's Gambit](https://www.chess.com/openings/Queens-Gambit) — Chess.com; Starting Position und Variations | public_article_text / opening_reference | Schreibfehler cxd4 im QGA-Fließtext nicht übernommen; legale Grundfolge ist dxc4. Keine Statistikübernahme. |
| S11 | [Chess opening names](https://github.com/lichess-org/chess-openings) — lichess-org; Felder und CC0-Hinweis | public_repository_readme / catalog_reference | d.tsv konnte nicht direkt abgerufen werden; kein aktueller externer ECO-Abgleich für jede Untervariante. |


Alle Quellen wurden am 1. Dezember 2026 eingesehen. S01 ist der lokale CC0-Faktenkatalog; sein Hash steht im JSON. Die gesonderte aktuelle Lichess-Datei `d.tsv` konnte nicht heruntergeladen werden. Die externe Feinklassifikation jeder Untervariante bleibt deshalb offen.

Die zugängliche Verlagsbeschreibung zu Kasimdzhanovs Albin-Kurs belegt nur die dort abgedruckte Lasker-Sequenz. Der Videokurs selbst ist nicht Bestandteil der Recherche. Die öffentlich dargestellte Hauptlinie von Andrew Martin dient dem Aufbau; sie ersetzt keine aktuelle vollständige theoretische Untersuchung.

**Nicht übernommene Angaben und Quellenkritik:** Die Übersichtsseite S10 enthält im QGA-Fließtext den Schreibfehler `cxd4`; die korrekte, legal nachgespielte Folge lautet `dxc4`. Pauschale Aussagen, Schwarz könne den Mehrbauern unter keinen Umständen halten, wurden nicht übernommen. Ein entdecktes Fallenportal behauptet vereinfacht einen Turmgewinn nach Qf3. Der geprüfte Variantenbaum zeigt unterschiedliche Verteidigungen; deshalb wird hier nur die jeweils belegte Materialfolge beschrieben. Dessen Prozentangaben wurden nicht verwendet.

**Statistikversuch:** Eine gefilterte Lichess-Explorerabfrage zur Stellung nach `d2d4,d7d5,c2c4` wurde versucht, mit `standard`, `blitz,rapid`, Ratinggruppen `1200,1400,1600` und Zeitraum Januar bis November 2026. Der Endpunkt war über den Webzugriff nicht zugänglich; der direkte Abruf scheiterte an der Namensauflösung. Es liegt kein gültiger Antwortdatensatz vor. `statistics` bleibt daher leer; weder Häufigkeiten noch Erfolgsaussichten werden geschätzt. Wiederholte Versuche, eine Sperre zu umgehen, wurden nicht durchgeführt.

## C. Steckbrief, Lernziele und Grundideen

Mit c4 greift Weiß den Bauern d5 an. Nach dxc4 steht der schwarze d-Bauer am Flügel; Weiß kann den Rückgewinn mit Entwicklung verbinden. Schwarz kann stattdessen d5 mit e6 oder c6 stützen oder mit e5 ein Gegengambit anbieten. Diese Antworten verlangen unterschiedliche Pläne. Die Bezeichnung „Damengambit“ ist keine Aufforderung, einen Bauern auf unbestimmte Zeit zu verschenken, und kein Nachweis eines erzwungenen Rückgewinns in jeder beliebigen Zugfolge. [S01, S03–S05, S10]

Im abgelehnten Damengambit mit cxd5 exd5 entstehen typische halboffene Linien und die Karlsbader Struktur. Im angenommenen Damengambit steht zunächst die Verbindung von Entwicklung und Materialrückgewinn im Vordergrund. Slawisch hält den Läufer c8 zunächst beweglich und verändert die Behandlung der Bauernstütze b5. Im Albin-System verlangt der Bauer d4 besondere Aufmerksamkeit für Schachgebote und Zugreihenfolge. [S02–S06, S08]

Die ersten Entwicklungszüge enthalten nicht alle eine konkrete Drohung. „Idee“, „tatsächlicher Angriff“, „stärkster Zug“ und „einziger legaler Zug“ werden getrennt behandelt. Auch ruhige Alternativen können gut sein. Dieses Basismodul legt keine Einzugpflicht für alle aufgenommenen Stellungen fest.

| Ziel | Beobachtbare Fähigkeit |
|---|---|
| O01 | Zentralspannung im Damengambit erklären und Antworten unterscheiden. |
| O02 | Karlsbader Struktur und bedingte Mittelspielpläne erkennen. |
| O03 | Im angenommenen Damengambit Entwicklung und Rückgewinn koordinieren. |
| O04 | In der Slawischen Hauptlinie die Stütze b5 vor Bxc4 berücksichtigen. |
| O05 | Gegen Albins d4-Keil entwickeln und konkrete Zwischenzüge prüfen. |
| O06 | Eine geöffnete Diagonale erkennen und eine konkrete Gelegenheit vor Routineentwicklung prüfen. |
| O07 | Vor Materialgewinn gegnerische Schachgebote und bei Umwandlung alle Figuren prüfen. |
| O08 | Das Prinzip forcierter Tempi an einer anderen Stellung anwenden. |
| O09 | Ein vertrautes Motiv auf seine tatsächlichen Linienvoraussetzungen prüfen. |


## D. Variantenkarte und Abdeckung

```mermaid
flowchart TD
  A["1.d4 d5 2.c4"] --> B["2...e6: Abgelehnt"]
  A --> C["2...dxc4: Angenommen"]
  A --> D["2...c6: Slawisch"]
  A --> E["2...e5: Albin"]
```

Die Darstellung beschreibt Antwortmöglichkeiten, keine gemessenen Häufigkeiten. Die vollständigen enthaltenen Pfade sind:

| Pfad | Thema | PGN | Auswahl und Grenze |
|---|---|---|---|
| P01 | Kernlinie: Abgelehntes Damengambit, Abtauschstruktur | 1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. cxd5 exd5 5. Bg5 Be7 6. e3 c6 7. Bd3 O-O 8. Qc2 Nbd7 9. Nf3 Re8 10. O-O | lesson; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P02 | Angenommenes Damengambit: ruhige Entwicklung | 1. d4 d5 2. c4 dxc4 3. e3 Nf6 4. Bxc4 e6 5. Nf3 c5 6. O-O a6 | lesson; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P03 | Slawische Verteidigung: Entwicklung vor Bauernrückgewinn | 1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 dxc4 5. a4 Bf5 6. e3 e6 7. Bxc4 | lesson; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P04 | Albins Gegengambit: mit Entwicklung gegen den d4-Keil | 1. d4 d5 2. c4 e5 3. dxe5 d4 4. Nf3 Nc6 5. g3 Nge7 6. Bg2 | lesson; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P05 | Beispielverteidigung im angenommenen Damengambit | 1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Qf3 Nc6 7. Qxc6+ Bd7 8. Qa6 | worked_error_example; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P06 | Lasker-Motiv: das erzwungene Tempo prüfen | 1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+ | worked_error_example; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P07 | Korrektur: nach dxe3 zuerst den Bauern nehmen | 1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. fxe3 | repair_line; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P08 | Gegenbeispiel zur automatischen Damenumwandlung | 1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=Q 8. Qxd8+ Kxd8 9. Rxg1 | counterexample; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P09 | Reservierte Vergleichsaufgabe: nach dem Rückschlag aktiv werden | 1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+ 8. Rxg1 Bg4+ 9. Ke1 Bxd1 | exercise_only; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P10 | Gegenbeispiel: mit einem Bauern auf e4 ist die Diagonale gesperrt | 1. d4 d5 2. c4 dxc4 3. e4 b5 4. a4 c6 5. axb5 cxb5 6. Qf3 | counterexample; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P11 | Zugumstellung zur Kernlinie | 1. d4 Nf6 2. c4 e6 3. Nc3 d5 4. cxd5 exd5 5. Bg5 Be7 6. e3 c6 7. Bd3 O-O 8. Qc2 Nbd7 9. Nf3 Re8 10. O-O | transposition; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P12 | Andere Verteidigung: Turm gegen Kompensation | 1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Qf3 a6 7. Qxa8 Qc7 | defense_comparison; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |
| P13 | Verpasste Gelegenheit: routinemäßige Entwicklung reicht hier nicht | 1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Nf3 e6 | mistake_comparison; Didaktisch abgegrenzte Entscheidung beziehungsweise Struktur; kein vollständiges Repertoire. |


P01 endet nach der weißen Rochade: Struktur und ein plausibler Entwicklungsaufbau sind erreicht. P02 endet vor weiterer Auflösung der Zentralspannung. P03 endet mit dem Bauernrückgewinn. P04 endet mit dem weißen Fianchetto. Die übrigen Endpunkte zeigen eine abgegrenzte taktische Entscheidung. Sie sind keine vollständigen Gewinnverfahren.

P05 zeigt mit ...Nc6 eine mögliche blockierende Verteidigung, nicht die stärkste aus den Suchläufen. P12 stellt eine andere Behandlung gegenüber. P06 ist die klassische Lasker-Lehrsequenz; 7.Ke2 ist darin eine dargestellte, keine einzig legale oder durchgehend enginebeste Königsantwort. P09 wird für eine spätere Vergleichsaufgabe zunächst aus dem normalen Lernpfad zurückgehalten. Für eine echte Transfertestung muss die Anwendung prüfen, ob der Nutzer die Zielstellung oder Lösung bereits gesehen hat.

## E. Zug für Zug: Zweck, Aufmerksamkeit und Entscheidungsregel

Die Notation ist englisches SAN (`N` Springer, `B` Läufer, `R` Turm, `Q` Dame, `K` König). Alle enthaltenen Züge wurden mit python-chess legal nachgespielt. Vollständige FEN-Werte, UCI, Position Keys, Zugpfade, Quellen- und Prüfverweise stehen im JSON.

Die folgenden Zugzwecke und Regeln sind eigenständig formuliert und benötigen vor der Kursfreigabe ein Fachreview. Eine legale Folge allein beweist weder einen langfristigen Plan noch die Überlegenheit eines Zugs. Gezeigte Antworten sind Beispiele, sofern kein konkreter Kandidatenvergleich angegeben ist. Die Quellen stützen besonders die Identifikation, die ausgewählten Quelllinien und die Grundpläne; sie sind nicht als wörtliche Herkunft jeder Formulierung zu verstehen.


### P01: Kernlinie: Abgelehntes Damengambit, Abtauschstruktur

`1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. cxd5 exd5 5. Bg5 Be7 6. e3 c6 7. Bd3 O-O 8. Qc2 Nbd7 9. Nf3 Re8 10. O-O`

Quellenbezug: S02, S08. Zugeordnete Fähigkeit: O02.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e6 | Der e-Bauer deckt d5 und gibt dem Läufer f8 eine Diagonale. | Der Läufer c8 bleibt zunächst durch e6 eingeschränkt. | Solide Deckung hat einen Entwicklungsgegenwert. |
| 3.Nc3 | Der Springer entwickelt sich nach c3 und verstärkt d5 sowie e4. | Sein möglicher weiterer Weg hängt von der Bauernstruktur ab. | Entwickle Figuren auf Felder mit konkretem Zentralbezug. |
| 3...Nf6 | Der Springer entwickelt sich nach f6 und kontrolliert e4 sowie d5. | Ein späterer Läufer auf g5 kann ihn an die Dame binden. | Vor einem Schlagzug auch Fesselungen und Linien prüfen. |
| 4.cxd5 | Weiß tauscht den c-Bauern gegen den schwarzen d-Bauern. | Die Rücknahme entscheidet über die entstehende Struktur. | Ein Abtausch ist eine Strukturentscheidung, keine allgemeine Verbesserung. |
| 4...exd5 | Der e-Bauer nimmt auf d5 zurück; die e-Linie wird für Schwarz halboffen. | Weiß besitzt nun eine halboffene c-Linie. | Bestimme nach Bauernabtauschen neu die offenen Linien. |
| 5.Bg5 | Der Läufer entwickelt sich nach g5 und bindet den Springer f6 relativ an die Dame d8. | Der König steht nicht hinter dem Springer; es ist keine absolute Fesselung. | Eine relative Fesselung macht gegnerische Züge nicht illegal. |
| 5...Be7 | Der Läufer f8 entwickelt sich nach e7 und unterbricht die Bindung an die Dame. | Ein späteres Bxf6 wäre ein bewusster Abtausch, kein kostenloser Figurengewinn. | Nach einer Entfesselung die alte taktische Annahme neu prüfen. |
| 6.e3 | e3 deckt d4 und öffnet dem Läufer f1 den Weg nach d3. | Der Läufer c1 ist hier schon entwickelt; e3 sperrt ihn nicht ein. | Zugreihenfolge kann Entwicklungsnachteile vermeiden. |
| 6...c6 | c6 stützt d5 und bildet die Karlsbader Bauernstruktur mit a7, b7 und c6. | Ein späteres c5 verändert das Zentrum und muss vorbereitet werden. | Bauernketten nach ihren Hebeln und möglichen Zielen beurteilen. |
| 7.Bd3 | Der Läufer entwickelt sich nach d3 und blickt über e4 und f5 nach h7. | Die Diagonale ist noch kein Beweis für einen Mattangriff. | Angriffsideen brauchen Figuren, offene Linien und konkrete Berechnung. |
| 7...O-O | Die kurze Rochade bringt den König nach g8 und den Turm nach f8. | Taktische Möglichkeiten bleiben trotz vollzogener Rochade zu prüfen. | Königssicherheit erleichtert aktives Gegenspiel. |
| 8.Qc2 | Die Dame unterstützt auf c2 den Läufer d3 und die spätere Turmkoordination. | Eine Batterie Richtung h7 ist ein Motiv, keine sofortige Gewinnkombination. | Dame und Läufer koordinieren, ohne einen Angriff zu erzwingen. |
| 8...Nbd7 | Der Springer b8 entwickelt sich nach d7 und deckt unter anderem f6. | Der Läufer c8 braucht weiterhin einen Entwicklungsplan. | Die Entwicklung einer Figur löst nicht automatisch alle Figurenprobleme. |
| 9.Nf3 | Der Springer g1 entwickelt sich nach f3, kontrolliert e5 und ermöglicht die Rochade. | Die Route Ne2 wäre in anderen Aufbauten eine eigenständige Wahl. | Wähle einen zusammenhängenden Aufbau und kenne Alternativen. |
| 9...Re8 | Der Turm besetzt e8 auf der halboffenen e-Linie und räumt f8 für Manöver. | Ein späteres Nf8 ist möglich, aber nicht erzwungen. | Linienbesetzung und Figurenmanöver gemeinsam planen. |
| 10.O-O | Weiß rochiert kurz und verbindet Entwicklung mit Königssicherheit. | Vor dem Minderheitsangriff auch schwarzes Zentral- und Königsflügelspiel beachten. | Nach der Entwicklung folgt ein stellungsgerechter Plan, kein Automatismus. |


### P02: Angenommenes Damengambit: ruhige Entwicklung

`1. d4 d5 2. c4 dxc4 3. e3 Nf6 4. Bxc4 e6 5. Nf3 c5 6. O-O a6`

Quellenbezug: S04, S09. Zugeordnete Fähigkeit: O03.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...dxc4 | Schwarz schlägt auf c4 und gibt den Zentralbauern d5 für den c-Bauern ab. | Das Mehrmaterial ist zunächst vorübergehend; Entwicklung bleibt wichtig. | Beim Annehmen des Gambits den Entwicklungsvorsprung des Gegners berücksichtigen. |
| 3.e3 | e3 öffnet die Diagonale f1-e2-d3-c4 zum Bauernrückgewinn. | Vor dem Schlagen prüfen, ob der c4-Bauer gedeckt wurde. | Eine geöffnete Diagonale schafft eine Möglichkeit, keine Pflicht zum sofortigen Schlag. |
| 3...Nf6 | Der Springer entwickelt sich nach f6 und kontrolliert e4. | Schwarz gibt dem c4-Bauern damit keine zusätzliche Deckung. | Entwicklung kann sinnvoller sein als Materialfesthalten. |
| 4.Bxc4 | Der Läufer nimmt den ungedeckten Bauern auf c4; die Materialbilanz ist ausgeglichen. | Die Dame d8 und der c-Bauer ermöglichen später Druck gegen d4. | Nach dem Rückgewinn den Entwicklungsplan fortsetzen. |
| 4...e6 | e6 öffnet den Läufer f8 und kontrolliert d5. | Der Läufer c8 braucht danach eine andere Route als direkt über e6. | Deckung, Entwicklung und Figurenwege zusammen betrachten. |
| 5.Nf3 | Nf3 entwickelt den Springer und deckt d4. | Ein Zentrum bleibt auch nach Materialausgleich angreifbar. | Zentrale Bauern mit Figuren unterstützen. |
| 5...c5 | c5 greift d4 an und schafft eine neue Zentralspannung. | cxd4 kann abhängig von der Rücknahme einen isolierten d-Bauern ergeben. | Eine strukturelle Schwäche entsteht erst nach den konkreten Abtäuschen. |
| 6.O-O | Weiß rochiert kurz, bevor die Spannung im Zentrum weiter verändert wird. | Nicht jeder Bauernzug verdient Vorrang vor Königssicherheit. | Wenn keine konkrete Drohung besteht, die Entwicklung abschließen. |
| 6...a6 | a6 kontrolliert b5 und schafft die Möglichkeit b5 mit Tempo gegen den Läufer c4. | b5 ist hier eine vorbereitete Idee; seine konkrete Ausführung bleibt zu prüfen. | Derselbe Bauernzug kann bei anderer Entwicklung anders bewertet werden. |


### P03: Slawische Verteidigung: Entwicklung vor Bauernrückgewinn

`1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 dxc4 5. a4 Bf5 6. e3 e6 7. Bxc4`

Quellenbezug: S03. Zugeordnete Fähigkeit: O04.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...c6 | c6 deckt d5, ohne die Diagonale des Läufers c8 durch e6 zu schließen. | Der Springer b8 kann zunächst nicht nach c6. | Die Wahl eines Deckungsbauern verändert die Entwicklung. |
| 3.Nf3 | Nf3 entwickelt sich und verstärkt d4 sowie e5. | Schwarz kann Spannung erhalten oder später auf c4 schlagen. | Nicht ausschließlich mit der eigenen Wunschvariante rechnen. |
| 3...Nf6 | Nf6 kontrolliert e4 und unterstützt die Zentralstellung. | Weiß kann Nc3 anschließen. | Figurenkontrolle kann einen Zentralvorstoß erschweren. |
| 4.Nc3 | Nc3 entwickelt die zweite weiße Leichtfigur und kontrolliert d5 sowie e4. | Nach dxc4 unterscheiden sich Rückgewinn und Bauernexpansion von der Abtauschvariante. | Auf die aktuelle Antwort reagieren statt die Zugfolge blind fortzusetzen. |
| 4...dxc4 | Schwarz nimmt auf c4 und gibt zunächst den Zentralstützpunkt d5 auf. | b5 könnte den Mehrbauern stützen. | Beim Bauernrückgewinn die gegnerische Bauernstütze berücksichtigen. |
| 5.a4 | a4 kontrolliert b5 und erschwert die stabile Verteidigung des c4-Bauern mit b5. | a4 macht b5 nicht illegal; die anschließende Schlagmöglichkeit ist der Punkt. | Eine gegnerische Stütze kann vor dem eigentlichen Rückgewinn angegriffen werden. |
| 5...Bf5 | Der Läufer c8 entwickelt sich nach f5, bevor e6 seinen Weg einschränkt. | Weiß kann e3 und Bxc4 vorbereiten. | Den Läufer außerhalb der Bauernkette entwickeln, wenn es konkret möglich ist. |
| 6.e3 | e3 öffnet f1-e2-d3-c4 und stützt d4. | Der Bauer c4 ist in dieser konkreten Stellung noch zurückzugewinnen. | Vor jedem Rückschlag Deckung und Zwischenzüge prüfen. |
| 6...e6 | e6 öffnet den Läufer f8; der Läufer c8 ist bereits aktiv entwickelt. | Andere schwarze Entwicklungszüge bleiben möglich. | Die richtige Reihenfolge kann eine sonst eingeschlossene Figur aktiv halten. |
| 7.Bxc4 | Bxc4 gewinnt den Bauern zurück und entwickelt den Läufer. | Für Schwarz folgen Figurenentwicklung und Königssicherheit. | Materialrückgewinn ist ein Zwischenziel, kein Abschluss der Partie. |


### P04: Albins Gegengambit: mit Entwicklung gegen den d4-Keil

`1. d4 d5 2. c4 e5 3. dxe5 d4 4. Nf3 Nc6 5. g3 Nge7 6. Bg2`

Quellenbezug: S05, S06. Zugeordnete Fähigkeit: O05.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e5 | Schwarz bietet mit e5 einen eigenen Zentralbauern an. | Nach dxe5 ist d4 als Raumgewinn möglich. | Ein Gegengambit verlangt eine neue konkrete Prüfung. |
| 3.dxe5 | Weiß nimmt den e-Bauern und verlagert den d-Bauern nach e5. | Der Weg d5-d4 wird frei. | Materialgewinn gegen gegnerische Aktivität abwägen. |
| 3...d4 | d4 besetzt Raum und kontrolliert c3 sowie e3. | Der Springer b1 kann nicht ohne Weiteres auf sein übliche Feld c3. | Bauernkeile nach ihren kontrollierten Feldern beurteilen. |
| 4.Nf3 | Nf3 entwickelt eine Figur und kontrolliert d4. | Ein vorschnelles e3 kann die Diagonale für Bb4+ öffnen. | Gegen einen Keil erst Entwicklung und konkrete Zwischenzüge prüfen. |
| 4...Nc6 | Nc6 entwickelt und deckt d4; außerdem wird e5 angegriffen. | Weiß muss den e5-Bauern nicht um jeden Preis halten. | Kompensation kann wichtiger sein als ein einzelner Mehrbauer. |
| 5.g3 | g3 bereitet das Fianchetto vor und lässt den e-Bauern zunächst auf e2. | d4 bleibt ein Hemmnis, das nicht sofort geschlagen werden muss. | Einen gegnerischen Vorposten mit Koordination statt reflexartigem Angriff behandeln. |
| 5...Nge7 | Nge7 entwickelt den Springer g8 und schafft eine mögliche Route nach g6. | Der Läufer f8 braucht nun gegebenenfalls weitere Vorbereitung. | Auch weniger natürliche Entwicklungsfelder können einem konkreten Plan dienen. |
| 6.Bg2 | Bg2 vollendet das Fianchetto; die lange Diagonale wirkt über f3 und e4. | Der Springer f3 steht vor dem Läufer; Wirkung ist teilweise latent. | Eine langfristige Linie ist noch kein unmittelbarer Figurengewinn. |


### P05: Beispielverteidigung im angenommenen Damengambit

`1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Qf3 Nc6 7. Qxc6+ Bd7 8. Qa6`

Quellenbezug: S04, S07. Zugeordnete Fähigkeit: O06.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...dxc4 | Schwarz schlägt auf c4 und gibt den Zentralbauern d5 für den c-Bauern ab. | Das Mehrmaterial ist zunächst vorübergehend; Entwicklung bleibt wichtig. | Beim Annehmen des Gambits den Entwicklungsvorsprung des Gegners berücksichtigen. |
| 3.e3 | e3 öffnet die Diagonale f1-e2-d3-c4 zum Bauernrückgewinn. | Vor dem Schlagen prüfen, ob der c4-Bauer gedeckt wurde. | Eine geöffnete Diagonale schafft eine Möglichkeit, keine Pflicht zum sofortigen Schlag. |
| 3...b5 | b5 deckt den Bauern c4 mit einem weiteren Bauern. | Die Bauernkette kann durch a4 angegriffen werden. | Das Festhalten von Mehrmaterial kostet Züge und schafft Angriffspunkte. |
| 4.a4 | a4 greift die Deckung auf b5 an. | Vor jeder Rücknahme die entstehenden Diagonalen ansehen. | Die Basis einer Bauernkette kann taktisch empfindlich sein. |
| 4...c6 | c6 deckt b5 erneut, verstellt aber c6 auf der langen Diagonale. | Nach cxb5 sind c6 und das bereits geräumte b7 beide frei. | Nicht nur gedeckte Felder, sondern nachfolgend geräumte Linien prüfen. |
| 5.axb5 | axb5 entfernt den schwarzen b-Bauern. | Ein cxb5 öffnet f3-e4-d5-c6-b7-a8. | Ein vorbereitender Abtausch kann eine Linie öffnen. |
| 5...cxb5 | cxb5 nimmt zurück, öffnet aber die lange Diagonale zum Turm a8. | Weiß kann Qf3 spielen; beste Verteidigung muss trotzdem berücksichtigt werden. | Vor einer Rücknahme die Folgen der geräumten Felder prüfen. |
| 6.Qf3 | Qf3 nutzt die jetzt freie lange Diagonale und greift a8 an. | Nicht jede Verteidigung verliert denselben Materialtyp. | Ein konkretes Linienmotiv berechnen statt pauschal einen Turmgewinn behaupten. |
| 6...Nc6 | Nc6 blockiert die Diagonale mit einem Springer. | Die blockierende Figur ist von der Dame schlagbar. | Auch eine blockierte Drohung kann Material kosten. |
| 7.Qxc6+ | Qxc6+ nimmt den Springer und gibt Schach auf der Diagonale c6-d7-e8. | Schwarz hat verschiedene Schachabwehren; Bd7 ist die dargestellte Beispielantwort. | Nach dem Gewinn einer Figur zuerst gegnerische Tempi prüfen. |
| 7...Bd7 | Bd7 stellt einen Läufer zwischen Dame und König und greift zugleich die Dame c6 an. | Weiß muss auf den Damenangriff reagieren. | Eine Schachabwehr kann gleichzeitig eine Drohung sein. |
| 8.Qa6 | Qa6 weicht dem Läuferangriff aus und sichert zunächst den Springergewinn. | Qxb5 wäre hier keine sichere Flucht, weil der Läufer d7 auch b5 angreift. | Nach taktischem Gewinn eine tatsächlich sichere Rückzugsstellung berechnen; dies ist keine Behauptung des einzigen besten Zugs. |


### P06: Lasker-Motiv: das erzwungene Tempo prüfen

`1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+`

Quellenbezug: S06. Zugeordnete Fähigkeit: O07.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e5 | Schwarz bietet mit e5 einen eigenen Zentralbauern an. | Nach dxe5 ist d4 als Raumgewinn möglich. | Ein Gegengambit verlangt eine neue konkrete Prüfung. |
| 3.dxe5 | Weiß nimmt den e-Bauern und verlagert den d-Bauern nach e5. | Der Weg d5-d4 wird frei. | Materialgewinn gegen gegnerische Aktivität abwägen. |
| 3...d4 | d4 besetzt Raum und kontrolliert c3 sowie e3. | Der Springer b1 kann nicht ohne Weiteres auf sein übliche Feld c3. | Bauernkeile nach ihren kontrollierten Feldern beurteilen. |
| 4.e3 | e3 stellt den e-Bauern zum Abtausch des Keils bereit. | Der Zug räumt e2 und öffnet die Diagonale b4-c3-d2-e1. | Vor einem thematischen Hebel alle Schachgebote prüfen. |
| 4...Bb4+ | Bb4+ entwickelt den Läufer mit Schach auf den König e1. | d2 ist frei und c3 unbesetzt; die Diagonale ist tatsächlich offen. | Konkrete offene Linien gehen allgemeinen Entwicklungsregeln voraus. |
| 5.Bd2 | Bd2 blockiert die Schachlinie und entwickelt den Läufer c1. | Der Bauer d4 kann nun auf e3 schlagen. | Nach der Schachabwehr die nächste gegnerische Drohung prüfen. |
| 5...dxe3 | dxe3 nimmt den e-Bauern und greift von e3 aus f2 an. | Der Läufer b4 kann geschlagen werden, aber f2 wird zum taktischen Hebel. | Ein angebotener Läufer ist kein sicherer Gewinn, wenn ein Bauernschach folgt. |
| 6.Bxb4 | Bxb4 nimmt den Läufer, lässt aber die Bauernkette e3-f2-g1 taktisch wirken. | exf2+ erzwingt eine Königsreaktion und bereitet eine Umwandlung vor. | Vor einem Materialgewinn zuerst gegnerische Schachgebote berechnen. |
| 6...exf2+ | exf2+ nimmt auf f2 mit Schach gegen e1. | Der Bauer kontrolliert e1 und g1; die weiße Dame steht auf der offenen d-Linie. | Bauernschachs können eine forcierte Zugreihenfolge erzeugen. |
| 7.Ke2 | Ke2 weicht dem Bauernschach aus und hält zunächst die Dame auf d1. | Kxf2 ist ebenfalls legal; diese historische Beispielroute ist nicht die einzige Königsreaktion. | Legal, erzwungen und optimal sind unterschiedliche Aussagen. |
| 7...fxg1=N+ | fxg1=N+ nimmt den Springer und wandelt mit Schach in einen Springer um. | Eine Damenumwandlung gäbe hier kein Schach und erlaubte Qxd8+. | Bei einer Umwandlung alle Figuren und die Reihenfolge der Schachgebote prüfen. |


### P07: Korrektur: nach dxe3 zuerst den Bauern nehmen

`1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. fxe3`

Quellenbezug: S07. Zugeordnete Fähigkeit: O07.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e5 | Schwarz bietet mit e5 einen eigenen Zentralbauern an. | Nach dxe5 ist d4 als Raumgewinn möglich. | Ein Gegengambit verlangt eine neue konkrete Prüfung. |
| 3.dxe5 | Weiß nimmt den e-Bauern und verlagert den d-Bauern nach e5. | Der Weg d5-d4 wird frei. | Materialgewinn gegen gegnerische Aktivität abwägen. |
| 3...d4 | d4 besetzt Raum und kontrolliert c3 sowie e3. | Der Springer b1 kann nicht ohne Weiteres auf sein übliche Feld c3. | Bauernkeile nach ihren kontrollierten Feldern beurteilen. |
| 4.e3 | e3 stellt den e-Bauern zum Abtausch des Keils bereit. | Der Zug räumt e2 und öffnet die Diagonale b4-c3-d2-e1. | Vor einem thematischen Hebel alle Schachgebote prüfen. |
| 4...Bb4+ | Bb4+ entwickelt den Läufer mit Schach auf den König e1. | d2 ist frei und c3 unbesetzt; die Diagonale ist tatsächlich offen. | Konkrete offene Linien gehen allgemeinen Entwicklungsregeln voraus. |
| 5.Bd2 | Bd2 blockiert die Schachlinie und entwickelt den Läufer c1. | Der Bauer d4 kann nun auf e3 schlagen. | Nach der Schachabwehr die nächste gegnerische Drohung prüfen. |
| 5...dxe3 | dxe3 nimmt den e-Bauern und greift von e3 aus f2 an. | Der Läufer b4 kann geschlagen werden, aber f2 wird zum taktischen Hebel. | Ein angebotener Läufer ist kein sicherer Gewinn, wenn ein Bauernschach folgt. |
| 6.fxe3 | fxe3 entfernt den gefährlichen Bauern e3 und deckt d4 mit dem f-Bauern. | Der Läufer b4 bleibt vorerst stehen; die e-Bauern sind nun verdoppelt. | Eine strukturelle Konzession kann einen konkreten taktischen Verlust vermeiden. |


### P08: Gegenbeispiel zur automatischen Damenumwandlung

`1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=Q 8. Qxd8+ Kxd8 9. Rxg1`

Quellenbezug: S07. Zugeordnete Fähigkeit: O07.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e5 | Schwarz bietet mit e5 einen eigenen Zentralbauern an. | Nach dxe5 ist d4 als Raumgewinn möglich. | Ein Gegengambit verlangt eine neue konkrete Prüfung. |
| 3.dxe5 | Weiß nimmt den e-Bauern und verlagert den d-Bauern nach e5. | Der Weg d5-d4 wird frei. | Materialgewinn gegen gegnerische Aktivität abwägen. |
| 3...d4 | d4 besetzt Raum und kontrolliert c3 sowie e3. | Der Springer b1 kann nicht ohne Weiteres auf sein übliche Feld c3. | Bauernkeile nach ihren kontrollierten Feldern beurteilen. |
| 4.e3 | e3 stellt den e-Bauern zum Abtausch des Keils bereit. | Der Zug räumt e2 und öffnet die Diagonale b4-c3-d2-e1. | Vor einem thematischen Hebel alle Schachgebote prüfen. |
| 4...Bb4+ | Bb4+ entwickelt den Läufer mit Schach auf den König e1. | d2 ist frei und c3 unbesetzt; die Diagonale ist tatsächlich offen. | Konkrete offene Linien gehen allgemeinen Entwicklungsregeln voraus. |
| 5.Bd2 | Bd2 blockiert die Schachlinie und entwickelt den Läufer c1. | Der Bauer d4 kann nun auf e3 schlagen. | Nach der Schachabwehr die nächste gegnerische Drohung prüfen. |
| 5...dxe3 | dxe3 nimmt den e-Bauern und greift von e3 aus f2 an. | Der Läufer b4 kann geschlagen werden, aber f2 wird zum taktischen Hebel. | Ein angebotener Läufer ist kein sicherer Gewinn, wenn ein Bauernschach folgt. |
| 6.Bxb4 | Bxb4 nimmt den Läufer, lässt aber die Bauernkette e3-f2-g1 taktisch wirken. | exf2+ erzwingt eine Königsreaktion und bereitet eine Umwandlung vor. | Vor einem Materialgewinn zuerst gegnerische Schachgebote berechnen. |
| 6...exf2+ | exf2+ nimmt auf f2 mit Schach gegen e1. | Der Bauer kontrolliert e1 und g1; die weiße Dame steht auf der offenen d-Linie. | Bauernschachs können eine forcierte Zugreihenfolge erzeugen. |
| 7.Ke2 | Ke2 weicht dem Bauernschach aus und hält zunächst die Dame auf d1. | Kxf2 ist ebenfalls legal; diese historische Beispielroute ist nicht die einzige Königsreaktion. | Legal, erzwungen und optimal sind unterschiedliche Aussagen. |
| 7...fxg1=Q | Die Umwandlung in eine Dame nimmt den Springer, gibt aber gegen Ke2 kein Schach. | Weiß kann zuerst die schwarze Dame auf d8 mit Schach nehmen. | Die stärkste neue Figur ersetzt nicht das entscheidende Tempo. |
| 8.Qxd8+ | Qxd8+ nimmt die schwarze Dame und erzwingt eine Schachabwehr. | Erst danach kann Weiß die Umwandlungsfigur schlagen. | Bei zwei bedrohten Damen zuerst den forcierten Zwischenzug prüfen. |
| 8...Kxd8 | Kxd8 nimmt die weiße Dame zurück und verliert das Rochaderecht. | Die neue schwarze Dame auf g1 bleibt angreifbar. | Ein Abtausch kann dem Gegner ein weiteres Tempo für Materialgewinn geben. |
| 9.Rxg1 | Rxg1 nimmt die umgewandelte Dame; die gezeigte Umwandlung hat den Gewinn verdorben. | Die Könige müssen weiter sicher geführt werden; es folgt keine automatische Remisbehauptung. | Berechne die vollständige Tauschfolge und bilanziere danach neu. |


### P09: Reservierte Vergleichsaufgabe: nach dem Rückschlag aktiv werden

`1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+ 8. Rxg1 Bg4+ 9. Ke1 Bxd1`

Quellenbezug: S07. Zugeordnete Fähigkeit: O08.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...e5 | Schwarz bietet mit e5 einen eigenen Zentralbauern an. | Nach dxe5 ist d4 als Raumgewinn möglich. | Ein Gegengambit verlangt eine neue konkrete Prüfung. |
| 3.dxe5 | Weiß nimmt den e-Bauern und verlagert den d-Bauern nach e5. | Der Weg d5-d4 wird frei. | Materialgewinn gegen gegnerische Aktivität abwägen. |
| 3...d4 | d4 besetzt Raum und kontrolliert c3 sowie e3. | Der Springer b1 kann nicht ohne Weiteres auf sein übliche Feld c3. | Bauernkeile nach ihren kontrollierten Feldern beurteilen. |
| 4.e3 | e3 stellt den e-Bauern zum Abtausch des Keils bereit. | Der Zug räumt e2 und öffnet die Diagonale b4-c3-d2-e1. | Vor einem thematischen Hebel alle Schachgebote prüfen. |
| 4...Bb4+ | Bb4+ entwickelt den Läufer mit Schach auf den König e1. | d2 ist frei und c3 unbesetzt; die Diagonale ist tatsächlich offen. | Konkrete offene Linien gehen allgemeinen Entwicklungsregeln voraus. |
| 5.Bd2 | Bd2 blockiert die Schachlinie und entwickelt den Läufer c1. | Der Bauer d4 kann nun auf e3 schlagen. | Nach der Schachabwehr die nächste gegnerische Drohung prüfen. |
| 5...dxe3 | dxe3 nimmt den e-Bauern und greift von e3 aus f2 an. | Der Läufer b4 kann geschlagen werden, aber f2 wird zum taktischen Hebel. | Ein angebotener Läufer ist kein sicherer Gewinn, wenn ein Bauernschach folgt. |
| 6.Bxb4 | Bxb4 nimmt den Läufer, lässt aber die Bauernkette e3-f2-g1 taktisch wirken. | exf2+ erzwingt eine Königsreaktion und bereitet eine Umwandlung vor. | Vor einem Materialgewinn zuerst gegnerische Schachgebote berechnen. |
| 6...exf2+ | exf2+ nimmt auf f2 mit Schach gegen e1. | Der Bauer kontrolliert e1 und g1; die weiße Dame steht auf der offenen d-Linie. | Bauernschachs können eine forcierte Zugreihenfolge erzeugen. |
| 7.Ke2 | Ke2 weicht dem Bauernschach aus und hält zunächst die Dame auf d1. | Kxf2 ist ebenfalls legal; diese historische Beispielroute ist nicht die einzige Königsreaktion. | Legal, erzwungen und optimal sind unterschiedliche Aussagen. |
| 7...fxg1=N+ | fxg1=N+ nimmt den Springer und wandelt mit Schach in einen Springer um. | Eine Damenumwandlung gäbe hier kein Schach und erlaubte Qxd8+. | Bei einer Umwandlung alle Figuren und die Reihenfolge der Schachgebote prüfen. |
| 8.Rxg1 | Rxg1 beseitigt den Umwandlungsspringer und beendet das Schach, verschärft aber im Suchvergleich den weißen Nachteil. | Die Diagonale c8-d7-e6-f5-g4 und die weiße Dame d1 sind entscheidend. | Nach einem Rückschlag alle neu verfügbaren Schachgebote prüfen; dieser Zug ist Teil eines Fehlerbeispiels. |
| 8...Bg4+ | Bg4+ entwickelt den Läufer mit Schach auf der Linie g4-f3-e2-d1. | Nach dem Wegzug des Königs ist die Dame d1 angegriffen. | Ein Schach kann einen dahinterstehenden wertvollen Stein freilegen. |
| 9.Ke1 | Ke1 verlässt die Schachlinie, stellt den König aber auf e1. | Die Dame d1 bleibt angegriffen; andere Königsreaktionen sind möglich. | Ein taktischer Verlust verschwindet nicht durch jede legale Schachabwehr. |
| 9...Bxd1 | Bxd1 nimmt die weiße Dame mit dem Läufer und erhält die eigene Dame d8. | Kxd1 ist illegal, weil die schwarze Dame d8 den Läufer entlang der offenen d-Linie schützt. | Vor einem Rückschlag die Deckung der schlagenden Figur prüfen. |


### P10: Gegenbeispiel: mit einem Bauern auf e4 ist die Diagonale gesperrt

`1. d4 d5 2. c4 dxc4 3. e4 b5 4. a4 c6 5. axb5 cxb5 6. Qf3`

Quellenbezug: S07. Zugeordnete Fähigkeit: O09.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...dxc4 | Schwarz schlägt auf c4 und gibt den Zentralbauern d5 für den c-Bauern ab. | Das Mehrmaterial ist zunächst vorübergehend; Entwicklung bleibt wichtig. | Beim Annehmen des Gambits den Entwicklungsvorsprung des Gegners berücksichtigen. |
| 3.e4 | e4 besetzt ein zweites Zentralfeld und deckt d5 sowie f5. | Der eigene Bauer steht nun auf der Diagonale f3-e4-d5-c6-b7-a8. | Die gleiche Dame auf f3 kann bei anderer Bauernstellung etwas anderes leisten. |
| 3...b5 | b5 stützt c4; Weiß hat diesmal bereits e4 gespielt. | Die frühere Qf3-Idee darf nicht unverändert übertragen werden. | Prüfe bei einem bekannten Motiv jedes Feld der Linie. |
| 4.a4 | a4 greift b5 an und erzeugt eine konkrete Bauernspannung. | Ein geöffneter Damenflügel allein räumt den eigenen e4-Bauern nicht weg. | Ein Vorbereitungsmotiv funktioniert nur mit vollständigen Voraussetzungen. |
| 4...c6 | c6 deckt den Bauern b5. | Nach dem Abtausch bleibt e4 weiterhin besetzt. | Auch bei ähnlicher Bauernkette alle Blockaden beachten. |
| 5.axb5 | axb5 entfernt den b-Bauern und verlagert den eigenen a-Bauern. | Der Gegner kann mit dem c-Bauern zurücknehmen. | Ein bekannt aussehender Abtausch garantiert kein identisches Taktikmotiv. |
| 5...cxb5 | cxb5 nimmt zurück und räumt c6 sowie b7. | Der weiße Bauer e4 versperrt weiterhin die lange Diagonale. | Die eigene Figur oder der eigene Bauer kann eine scheinbar offene Linie blockieren. |
| 6.Qf3 | Qf3 stellt die Dame auf das bekannte Feld, greift aber a8 wegen e4 nicht an. | Nc6 kann mit Entwicklung und Druck auf d4 antworten. | Ein Muster erst anwenden, wenn seine Linien tatsächlich frei sind. |


### P11: Zugumstellung zur Kernlinie

`1. d4 Nf6 2. c4 e6 3. Nc3 d5 4. cxd5 exd5 5. Bg5 Be7 6. e3 c6 7. Bd3 O-O 8. Qc2 Nbd7 9. Nf3 Re8 10. O-O`

Quellenbezug: S07. Zugeordnete Fähigkeit: O02.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...Nf6 | Nf6 entwickelt eine Figur und kontrolliert e4. | d5 ist eine mögliche, keine bereits gespielte Antwort. | Die frühe Zugfolge legt noch nicht die Verteidigung fest. |
| 2.c4 | c4 kontrolliert d5 und schafft Raum. | Auf d5 steht noch kein gegnerischer Bauer. | Zugzweck aus der aktuellen Stellung erklären. |
| 2...e6 | e6 öffnet den Läufer f8 und bereitet verschiedene Aufbauten vor. | d5 und andere Verteidigungen bleiben möglich. | Mögliche Zugumstellungen sind noch keine erfolgten Übergänge. |
| 3.Nc3 | Nc3 entwickelt die Figur und kontrolliert e4 sowie d5. | d5 und Bb4 würden zu unterschiedlichen Eröffnungsstellungen führen. | Auf den tatsächlichen Aufbau reagieren. |
| 3...d5 | d5 erreicht dieselbe Stellung wie P01 nach 3...Nf6. | Die Stellung stimmt überein; die Vorgeschichte bleibt unterschiedlich. | Stellungserkennung und Analysehistorie getrennt behandeln. |
| 4.cxd5 | Weiß tauscht den c-Bauern gegen den schwarzen d-Bauern. | Die Rücknahme entscheidet über die entstehende Struktur. | Ein Abtausch ist eine Strukturentscheidung, keine allgemeine Verbesserung. |
| 4...exd5 | Der e-Bauer nimmt auf d5 zurück; die e-Linie wird für Schwarz halboffen. | Weiß besitzt nun eine halboffene c-Linie. | Bestimme nach Bauernabtauschen neu die offenen Linien. |
| 5.Bg5 | Der Läufer entwickelt sich nach g5 und bindet den Springer f6 relativ an die Dame d8. | Der König steht nicht hinter dem Springer; es ist keine absolute Fesselung. | Eine relative Fesselung macht gegnerische Züge nicht illegal. |
| 5...Be7 | Der Läufer f8 entwickelt sich nach e7 und unterbricht die Bindung an die Dame. | Ein späteres Bxf6 wäre ein bewusster Abtausch, kein kostenloser Figurengewinn. | Nach einer Entfesselung die alte taktische Annahme neu prüfen. |
| 6.e3 | e3 deckt d4 und öffnet dem Läufer f1 den Weg nach d3. | Der Läufer c1 ist hier schon entwickelt; e3 sperrt ihn nicht ein. | Zugreihenfolge kann Entwicklungsnachteile vermeiden. |
| 6...c6 | c6 stützt d5 und bildet die Karlsbader Bauernstruktur mit a7, b7 und c6. | Ein späteres c5 verändert das Zentrum und muss vorbereitet werden. | Bauernketten nach ihren Hebeln und möglichen Zielen beurteilen. |
| 7.Bd3 | Der Läufer entwickelt sich nach d3 und blickt über e4 und f5 nach h7. | Die Diagonale ist noch kein Beweis für einen Mattangriff. | Angriffsideen brauchen Figuren, offene Linien und konkrete Berechnung. |
| 7...O-O | Die kurze Rochade bringt den König nach g8 und den Turm nach f8. | Taktische Möglichkeiten bleiben trotz vollzogener Rochade zu prüfen. | Königssicherheit erleichtert aktives Gegenspiel. |
| 8.Qc2 | Die Dame unterstützt auf c2 den Läufer d3 und die spätere Turmkoordination. | Eine Batterie Richtung h7 ist ein Motiv, keine sofortige Gewinnkombination. | Dame und Läufer koordinieren, ohne einen Angriff zu erzwingen. |
| 8...Nbd7 | Der Springer b8 entwickelt sich nach d7 und deckt unter anderem f6. | Der Läufer c8 braucht weiterhin einen Entwicklungsplan. | Die Entwicklung einer Figur löst nicht automatisch alle Figurenprobleme. |
| 9.Nf3 | Der Springer g1 entwickelt sich nach f3, kontrolliert e5 und ermöglicht die Rochade. | Die Route Ne2 wäre in anderen Aufbauten eine eigenständige Wahl. | Wähle einen zusammenhängenden Aufbau und kenne Alternativen. |
| 9...Re8 | Der Turm besetzt e8 auf der halboffenen e-Linie und räumt f8 für Manöver. | Ein späteres Nf8 ist möglich, aber nicht erzwungen. | Linienbesetzung und Figurenmanöver gemeinsam planen. |
| 10.O-O | Weiß rochiert kurz und verbindet Entwicklung mit Königssicherheit. | Vor dem Minderheitsangriff auch schwarzes Zentral- und Königsflügelspiel beachten. | Nach der Entwicklung folgt ein stellungsgerechter Plan, kein Automatismus. |


### P12: Andere Verteidigung: Turm gegen Kompensation

`1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Qf3 a6 7. Qxa8 Qc7`

Quellenbezug: S07. Zugeordnete Fähigkeit: O06.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...dxc4 | Schwarz schlägt auf c4 und gibt den Zentralbauern d5 für den c-Bauern ab. | Das Mehrmaterial ist zunächst vorübergehend; Entwicklung bleibt wichtig. | Beim Annehmen des Gambits den Entwicklungsvorsprung des Gegners berücksichtigen. |
| 3.e3 | e3 öffnet die Diagonale f1-e2-d3-c4 zum Bauernrückgewinn. | Vor dem Schlagen prüfen, ob der c4-Bauer gedeckt wurde. | Eine geöffnete Diagonale schafft eine Möglichkeit, keine Pflicht zum sofortigen Schlag. |
| 3...b5 | b5 deckt den Bauern c4 mit einem weiteren Bauern. | Die Bauernkette kann durch a4 angegriffen werden. | Das Festhalten von Mehrmaterial kostet Züge und schafft Angriffspunkte. |
| 4.a4 | a4 greift die Deckung auf b5 an. | Vor jeder Rücknahme die entstehenden Diagonalen ansehen. | Die Basis einer Bauernkette kann taktisch empfindlich sein. |
| 4...c6 | c6 deckt b5 erneut, verstellt aber c6 auf der langen Diagonale. | Nach cxb5 sind c6 und das bereits geräumte b7 beide frei. | Nicht nur gedeckte Felder, sondern nachfolgend geräumte Linien prüfen. |
| 5.axb5 | axb5 entfernt den schwarzen b-Bauern. | Ein cxb5 öffnet f3-e4-d5-c6-b7-a8. | Ein vorbereitender Abtausch kann eine Linie öffnen. |
| 5...cxb5 | cxb5 nimmt zurück, öffnet aber die lange Diagonale zum Turm a8. | Weiß kann Qf3 spielen; beste Verteidigung muss trotzdem berücksichtigt werden. | Vor einer Rücknahme die Folgen der geräumten Felder prüfen. |
| 6.Qf3 | Qf3 nutzt die jetzt freie lange Diagonale und greift a8 an. | Nicht jede Verteidigung verliert denselben Materialtyp. | Ein konkretes Linienmotiv berechnen statt pauschal einen Turmgewinn behaupten. |
| 6...a6 | Die Beispielantwort a6 lässt Qxa8 zu; Schwarz erhält danach Gelegenheit zur Damenaktivität. | Weiß muss nach dem Turmschlag auch den Rückweg der Dame beachten. | Materialgewinn und sichere Rückführung gemeinsam berechnen. |
| 7.Qxa8 | Qxa8 nimmt den ungeschützten Turm. | Die schwarze Dame kann mit Qc7 Spiel gegen die weit vorgedrungene Dame organisieren. | Nach einem großen Materialgewinn den gegnerischen Aktivitätsgewinn berücksichtigen. |
| 7...Qc7 | Qc7 aktiviert die Dame und erhält Entwicklungsmöglichkeiten am Damenflügel. | Weiß muss den Damenrückzug und die Entwicklung koordinieren. | Ein gewonnener Turm beendet die Berechnung nicht. |


### P13: Verpasste Gelegenheit: routinemäßige Entwicklung reicht hier nicht

`1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Nf3 e6`

Quellenbezug: S07. Zugeordnete Fähigkeit: O06.


| Zug | Zweck und Veränderung | Worauf achten? | Prüfroutine und Grenze |
|---|---|---|---|
| 1.d4 | Weiß besetzt d4 und kontrolliert c5 sowie e5. | Vor dem nächsten Bauernzug die schwarze Zentralantwort ansehen. | Ein Zentrum gewinnt an Wert durch Entwicklung und Schutz. |
| 1...d5 | Schwarz stellt einen Bauern auf d5 und kontrolliert c4 sowie e4. | Der Bauer kann mit c4 angegriffen werden. | Eine Zentralspannung muss nicht sofort aufgelöst werden. |
| 2.c4 | Der c-Bauer greift d5 an; Weiß bietet Flügelmaterial gegen Zentralspiel an. | Nach dxc4 den Rückgewinn und die Entwicklung zusammen planen. | Bauernangebot und dauerhafter Materialverlust sind getrennt zu prüfen. |
| 2...dxc4 | Schwarz schlägt auf c4 und gibt den Zentralbauern d5 für den c-Bauern ab. | Das Mehrmaterial ist zunächst vorübergehend; Entwicklung bleibt wichtig. | Beim Annehmen des Gambits den Entwicklungsvorsprung des Gegners berücksichtigen. |
| 3.e3 | e3 öffnet die Diagonale f1-e2-d3-c4 zum Bauernrückgewinn. | Vor dem Schlagen prüfen, ob der c4-Bauer gedeckt wurde. | Eine geöffnete Diagonale schafft eine Möglichkeit, keine Pflicht zum sofortigen Schlag. |
| 3...b5 | b5 deckt den Bauern c4 mit einem weiteren Bauern. | Die Bauernkette kann durch a4 angegriffen werden. | Das Festhalten von Mehrmaterial kostet Züge und schafft Angriffspunkte. |
| 4.a4 | a4 greift die Deckung auf b5 an. | Vor jeder Rücknahme die entstehenden Diagonalen ansehen. | Die Basis einer Bauernkette kann taktisch empfindlich sein. |
| 4...c6 | c6 deckt b5 erneut, verstellt aber c6 auf der langen Diagonale. | Nach cxb5 sind c6 und das bereits geräumte b7 beide frei. | Nicht nur gedeckte Felder, sondern nachfolgend geräumte Linien prüfen. |
| 5.axb5 | axb5 entfernt den schwarzen b-Bauern. | Ein cxb5 öffnet f3-e4-d5-c6-b7-a8. | Ein vorbereitender Abtausch kann eine Linie öffnen. |
| 5...cxb5 | cxb5 nimmt zurück, öffnet aber die lange Diagonale zum Turm a8. | Weiß kann Qf3 spielen; beste Verteidigung muss trotzdem berücksichtigt werden. | Vor einer Rücknahme die Folgen der geräumten Felder prüfen. |
| 6.Nf3 | Nf3 entwickelt eine Figur, lässt aber die konkrete Gelegenheit Qf3 aus. | Der Springer steht nun selbst auf f3; die Dame kann nicht gleichzeitig dort stehen. | Vor einem Routinezug auf neu entstandene konkrete Chancen prüfen. |
| 6...e6 | e6 entwickelt den Aufbau und öffnet den Läufer f8. | Weiß hat den klaren taktischen Vorteil der Ausgangsstellung nicht genutzt. | Ein Entwicklungstempo kann eine zuvor verfügbare Gelegenheit verändern. |


## F. Strukturen, Pläne und Übergänge

### F1. Karlsbader Struktur

In P01 haben Weiß' c-Bauer und Schwarz' ursprünglicher d-Bauer das Brett verlassen. Weiß hat damit eine halboffene c-Linie, Schwarz eine halboffene e-Linie. Die Minderheitsidee besteht darin, mit vorbereiteten Flügelbauernzügen strukturelle Ziele zu schaffen, insbesondere ein mögliches Ziel auf c6. Der Plan ist ein Rahmen: aktive gegnerische Figuren, Königssicherheit und Zentralreaktionen müssen vorher geprüft werden. Der Beispieldatensatz enthält keinen vollständig berechneten Minderheitsangriff und keine Behauptung, b4 sei im Endpunkt von P01 der einzige oder beste nächste Zug. [S02, S08]

Für Schwarz gehören Figurenkoordination und Aktivität auf der e-Linie zum Gegenplan. Ein späterer zentraler Befreiungszug verändert die Struktur. Die Möglichkeit eines vorbereiteten weißen e4 bleibt als weiterführende redaktionelle Planidee gekennzeichnet; konkrete Manöver und ihre Variantenprüfung sind im Basismodul offen. [S07, redaktionelle Beurteilung]

### F2. Angenommenes Damengambit

P02 zeigt einen ruhigen Aufbau, in dem Weiß den c4-Bauern ohne Verlust einer Figur zurücknimmt und Schwarz mit c5 neue Spannung gegen d4 schafft. Nach weiteren Abtäuschen kann ein isolierter d-Bauer entstehen; P02 selbst stellt noch keine solche Endstruktur her. Bauernrückgewinn, Königssicherheit und Entwicklung müssen koordiniert werden. Die Variante mit e3 darf nicht mit dem Gegenbeispiel e4 vertauscht werden. [S04, S07]

### F3. Slawisch und Albin

In P03 erklärt die Reihenfolge ...Bf5 vor ...e6 den aktiven Läufer. a4 richtet sich gegen eine stabile Bauernstütze b5; es verbietet den Zug nicht. Im Albin-Aufbau P04 kontrolliert der Bauer d4 c3 und e3. Weiß entwickelt deshalb mit einem konkreten Blick auf den Keil und seine taktischen Möglichkeiten. Das bedeutet keine allgemeine Regel, e3 dürfe im gesamten Albin-System niemals gespielt werden. [S03, S05, S07]

## G. Fehlerkatalog und konstruktive Korrektur

Die Beispiele sind schachlich konkret belegt. Ihre Häufigkeit im Amateur- oder persönlichen Spielerkollektiv ist nicht gemessen. Aus den gezeigten Zügen wird keine tatsächliche Denkweise eines Spielers abgeleitet.


### E01: Konkrete Gelegenheit durch Routineentwicklung ausgelassen

Ausgang: P05 nach 10 Halbzügen; white zieht. FEN:

```text
rnbqkbnr/p3pppp/8/1p6/2pP4/4P3/1P3PPP/RNBQKBNR w KQkq - 0 6
```

Fehlzug: `g1f3`. Anfangs bestätigte Korrekturkandidaten: `d1f3`. Ziel: O06; Kapitel: CH05. Einordnung: eröffnungsspezifischer Kontext; keine Diagnose menschlicher Absicht.

Der Springerzug ist legal, nutzt aber die frei gewordene Diagonale nicht. Prüfe Qf3 vor der routinemäßigen Entwicklung.

Künftige Prüfroutine: **Vor einem Routinezug prüfen: Welche Linie wurde durch den letzten Bauernzug geöffnet?**


| Nodes je Suche | Bestes E | E nach Fehlzug | Verlust | cp-Verlust | Evidenz |
|---|---|---|---|---|---|
| 100.000 | 1,0000 | 0,5345 | 0,4655 | 272 | V009 / V011 |
| 1.000.000 | 1,0000 | 0,5355 | 0,4645 | 286 | V012 / V014 |
| 3.000.000 | 1,0000 | 0,5475 | 0,4525 | 278 | V081 / V083 |


Die grobe Verlustklasse bleibt in allen drei Budgets gleich. Der Verlust driftet zwischen den beiden höchsten Budgets um 0,0120. 
Damit wird die strenge numerische Starttoleranz von 0,01 nicht eingehalten. Die Größenordnung des Fehlers ist belegt; eine automatische Freigabe mit behaupteter numerischer Stabilität erfolgt nicht.


### E02: Läufer genommen, Bauernschach übersehen

Ausgang: P06 nach 10 Halbzügen; white zieht. FEN:

```text
rnbqk1nr/ppp2ppp/8/4P3/1bP5/4p3/PP1B1PPP/RN1QKBNR w KQkq - 0 6
```

Fehlzug: `d2b4`. Anfangs bestätigte Korrekturkandidaten: `f2e3`. Ziel: O07; Kapitel: CH06. Einordnung: eröffnungsspezifischer Kontext; keine Diagnose menschlicher Absicht.

Nach Bxb4 folgt exf2+ mit einer Umwandlungsidee. fxe3 beseitigt den gefährlichen Bauern, auch wenn dadurch Doppelbauern entstehen.

Künftige Prüfroutine: **Vor einem Schlagzug zuerst alle gegnerischen Schachgebote und mögliche Umwandlungen prüfen.**


| Nodes je Suche | Bestes E | E nach Fehlzug | Verlust | cp-Verlust | Evidenz |
|---|---|---|---|---|---|
| 100.000 | 0,4765 | 0,0000 | 0,4765 | 471 | V015 / V016 |
| 1.000.000 | 0,4885 | 0,0000 | 0,4885 | 512 | V018 / V019 |
| 3.000.000 | 0,4965 | 0,0000 | 0,4965 | 540 | V084 / V085 |


Die grobe Verlustklasse bleibt in allen drei Budgets gleich. Der Verlust driftet zwischen den beiden höchsten Budgets um 0,0080. 
Das liegt innerhalb der numerischen Starttoleranz von 0,01. Fachliches Review, Aufgabenschwierigkeit und Alternativenabdeckung bleiben trotzdem offen.


**Einordnung der Werte:** E ist ein enginebasierter Punkterwartungswert `P(Sieg) + 0,5 × P(Remis)`, keine individuell kalibrierte Gewinnwahrscheinlichkeit. Ein WDL-Wert an der Grenze 0 oder 1 ist kein Beweis, dass ein Mensch die Stellung sicher gewinnt oder verliert. Matt wird getrennt von Centipawnwerten behandelt.

**Warum nicht jeder ungünstige schwarze Zug gleich eingestuft wird:** In P05 ist Schwarz vor 5...cxb5 bereits deutlich schlechter. Der zusätzliche Erwartungsverlust kann deshalb trotz weiterer Materialgefahr klein ausfallen. Das eigentliche Trainingsbeispiel E01 ist die danach ausgelassene weiße Gelegenheit. Unterschiedliche Ausgangslagen dürfen nicht durch denselben Bauernwertverlust gleichgesetzt werden.

**Konstruktiver Ablauf:** Eigene bestätigte Fehlentscheidung zeigen, zunächst selbst suchen lassen, die konkrete Antwort nachspielen, die passende Erklärung öffnen und dann eine andere Aufgabe zum selben Lernziel anbieten. Die Originalstellung nach gezeigter Lösung zu wiederholen ist sinnvoll, zählt aber nicht als unabhängiger Transfererfolg.

## H. Acht Aufgabenentwürfe und Lernpfad

Alle Aufgaben haben legal rekonstruierbare Ausgangsstellungen, stabile IDs und Hinweise. Zugaufgaben besitzen tatsächlich geprüfte Anfangslösungen. Die Auswahl ist nicht vollständig für alle gleichwertigen legalen Alternativen; solche Antworten müssen später serverseitig nachgeprüft werden. Auswahl- und Planfragen werden anhand strukturierter Optionen beurteilt. Alle Aufgaben bleiben Entwürfe mit ausstehendem Fach- und Didaktikreview.


### X01: Entscheidung 1

**Frage:** Welche Aussage beschreibt den Zweck von 2.c4 am genauesten?

Ausgang: P01, nach 2 Halbzügen, white; Ziel O01; Form `single_choice`.


- A: Den Bauern d5 angreifen und nach einem Schlag auf c4 Zentralspiel gewinnen.

- B: Ein unmittelbares Matt drohen.

- C: Den Bauern c4 ohne jede Gegenleistung verschenken.


**Lösung:** A.


**Rückmeldung:** Das Angebot richtet sich gegen den schwarzen Zentralbauern. Der Rückgewinn hängt von der konkreten Antwort ab.


**Hinweise:** Sieh dir an, welches Feld c4 kontrolliert. → Vergleiche c4 und d5. → Der schwarze d-Bauer ist das Angriffsziel.


**Auswertung:** `original`; Aufgabenfamilie `X01`. Quellen-/Aussagenbezug: C01.


### X02: Entscheidung 2

**Frage:** Wähle einen Zug, der die soeben entstandene konkrete Gelegenheit nutzt.

Ausgang: P05, nach 10 Halbzügen, white; Ziel O06; Form `move`.


**Geprüfter Anfangskandidat:** `d1f3`.


Engineevidenz: V010, V013, V082.


**Rückmeldung:** Qf3 greift a8 entlang der frei gewordenen Diagonale an. Rechne auch Verteidigungen; ein Turmverlust ist nicht für jede Antwort identisch erzwungen.


**Hinweise:** Welche Linien hat der letzte Bauernzug geöffnet? → Verfolge die Diagonale zwischen a8 und dem Königsflügel. → Qf3 greift den Turm a8 an.


**Auswertung:** `original`; Aufgabenfamilie `AF_QGA_OPEN_DIAGONAL`. Quellen-/Aussagenbezug: C05.


### X03: Entscheidung 3

**Frage:** Wie behandelst du die gegnerische Aktivität, bevor du weiteres Material nimmst?

Ausgang: P06, nach 10 Halbzügen, white; Ziel O07; Form `move`.


**Geprüfter Anfangskandidat:** `f2e3`.


Engineevidenz: V017, V020, V086.


**Rückmeldung:** fxe3 entfernt den gefährlichen Bauern. Bxb4 erlaubt dagegen exf2+ und die weitere taktische Folge.


**Hinweise:** Welche gegnerischen Züge gäben nach deinem Schlagzug Schach? → Der Bauer e3 kann auf f2 schlagen. → Mit fxe3 entfernst du den Bauern.


**Auswertung:** `original`; Aufgabenfamilie `AF_ALBIN_FORCING`. Quellen-/Aussagenbezug: C06.


### X04: Entscheidung 4

**Frage:** Wähle eine konkrete Fortsetzung für Schwarz und prüfe dabei die gegnerische Antwort.

Ausgang: P06, nach 13 Halbzügen, black; Ziel O07; Form `move`.


**Geprüfter Anfangskandidat:** `f2g1n`.


Engineevidenz: V022, V025, V088.


**Rückmeldung:** Die Springerumwandlung gibt Schach auf e2. Eine neue Dame gäbe kein Schach und erlaubte Qxd8+.


**Hinweise:** Du kannst auf g1 schlagen und umwandeln. → Welche Umwandlungsfigur gibt dem König e2 Schach? → fxg1=N+ erhält das entscheidende Tempo.


**Auswertung:** `original`; Aufgabenfamilie `AF_ALBIN_FORCING`. Quellen-/Aussagenbezug: C07.


### X05: Entscheidung 5

**Frage:** Was ist in dieser Stellung der Zweck von a4 vor dem Bauernrückgewinn?

Ausgang: P03, nach 8 Halbzügen, white; Ziel O04; Form `single_choice`.


- A: b5 kontrollieren und die stabile Unterstützung des Bauern c4 erschweren.

- B: b5 zu einem illegalen Zug machen.

- C: Sofort ein Matt auf der a-Linie drohen.


**Lösung:** A.


**Rückmeldung:** a4 erlaubt einen Schlag auf b5, falls Schwarz den Bauern dorthin zieht. Der Zug verhindert b5 nicht regeltechnisch.


**Hinweise:** Wie könnte Schwarz c4 mit einem Bauern decken? → Betrachte das Feld b5. → Der Bauer a4 kann auf b5 schlagen.


**Auswertung:** `original`; Aufgabenfamilie `X05`. Quellen-/Aussagenbezug: C09.


### X06: Entscheidung 6

**Frage:** Finde für Schwarz eine aktive Antwort, die den weißen König zu einer Reaktion zwingt.

Ausgang: P09, nach 15 Halbzügen, black; Ziel O08; Form `move`.


**Geprüfter Anfangskandidat:** `c8g4`.


Engineevidenz: V028, V030, V091.


**Rückmeldung:** Bg4+ nutzt die freie Diagonale. Nach einem Königszug bleibt die Dame d1 angegriffen. Andere gute Züge werden nicht ohne Prüfung ausgeschlossen.


**Hinweise:** Prüfe alle legalen Schachgebote. → Welcher schwarze Läufer kann mit Tempo ins Spiel kommen? → Bg4+ öffnet nach dem Königszug den Angriff auf d1.


**Auswertung:** `near_transfer_candidate`; Aufgabenfamilie `AF_ALBIN_FORCING`. Quellen-/Aussagenbezug: C10.


P09 darf vor diesem Vergleichstest nicht bereits im Lernmodus gezeigt worden sein. Das Beispiel prüft einen anderen Zeitpunkt desselben übergeordneten Prinzips. Es ist ein Kandidat für nahen Transfer, kein empirisch validierter Transfertest; Aufgabenfamilie und Vorerfahrung müssen berücksichtigt werden.


### X07: Entscheidung 7

**Frage:** Würde Qf3 hier den Turm a8 unmittelbar angreifen?

Ausgang: P10, nach 10 Halbzügen, white; Ziel O09; Form `single_choice`.


- A: Ja, die bekannte Diagonale ist vollständig frei.

- B: Nein, der eigene Bauer auf e4 blockiert die Diagonale.

- C: Nein, weil eine Dame nicht diagonal ziehen darf.


**Lösung:** B.


**Rückmeldung:** e4 ist der entscheidende Unterschied zum e3-Beispiel. Die Engineprüfung zeigt zusätzlich, dass Qf3 hier nachteilig ist.


**Hinweise:** Gehe die Felder von f3 nach a8 einzeln durch. → Was steht auf e4? → Der weiße e-Bauer ist ein Hindernis.


**Auswertung:** `counterexample`; Aufgabenfamilie `AF_QGA_OPEN_DIAGONAL`. Quellen-/Aussagenbezug: C08.


### X08: Entscheidung 8

**Frage:** Welche Aussagen beschreiben mögliche Pläne und deren Bedingungen sinnvoll?

Ausgang: P01, nach 19 Halbzügen, black; Ziel O02; Form `multi_choice`.


- A: Weiß kann einen vorbereiteten Minderheitsangriff anstreben und dabei schwarzes Gegenspiel prüfen.

- B: Schwarz kann die e-Linie und vorbereitete zentrale Befreiung als Gegenplan berücksichtigen.

- C: Weiß muss sofort b4 spielen, unabhängig von schwarzen Drohungen.

- D: Die Bauernstruktur beweist bereits einen weißen Sieg.


**Lösung:** A, B.


**Rückmeldung:** Die Struktur liefert Orientierungen. Die konkrete Stellung entscheidet über Reihenfolge und Durchführbarkeit. Kein einzelner Zug wird aus dem Plannamen erzwungen.


**Hinweise:** Betrachte die halboffenen c- und e-Linien. → Welche Schwäche könnte nach b4-b5 entstehen? → Ein Plan gilt nur unter passenden taktischen Bedingungen.


**Auswertung:** `original`; Aufgabenfamilie `X08`. Quellen-/Aussagenbezug: C03, C04.


Lernfolge: Orientierung und X01 → Kernlinie oder passender Antwortast → erklärter Versuch → Rückmeldung → verwandte Aufgabe → verzögerte Wiederholung. Für unbekannte neue Inhalte darf ein Lösungsbeispiel vor dem ersten Versuch stehen. Bedrohungspfeile, Hinweise und bereits gezeigte Lösungen werden als Hilfen protokolliert. Die Beispieltitel verraten weder Gabel, Fesselung noch Umwandlung als vorgegebenes Suchmotiv.

## I. Persönlicher Abgleich und Empfehlungen

Es liegen keine ausgewählten individuellen Partiedaten vor; `personalization_status` lautet `not_evaluated`. Es werden keine persönlichen Eröffnungshäufigkeiten oder Fehlerraten behauptet.

Für E01 und E02 enthält das JSON exakte Stellungsschlüssel, ziehende Farbe, Fehlzug, Lernziel und Kapitel. Die spätere Anwendung darf eine konkrete Fehlerlektion nur bei passender Stellung, eigenem Zug und aktueller bestätigter Analyse verbinden. Die relevante Zughistorie bleibt für Engineprüfungen erhalten. Eine ähnliche Bauernstruktur allein erzeugt eine Themenempfehlung, keine übertragene Widerlegung.

Die Modulgrundstellungen sind im lokalen Startkatalog nachgewiesen. Das Basismodul umfasst mehrere dort getrennte Eröffnungsfamilien; es ersetzt deren Katalogkennungen nicht. Für die Zählung persönlicher Modulhäufigkeiten werden erreichte Positionen pro Partie dedupliziert und Eltern-/Kindvarianten nicht zusammenaddiert. Die Entscheidung bis zum eigenen 12. Zug bleibt für die vorhandene frühe Fehlerkennzahl maßgeblich; spätere eröffnungstypische Motive werden separat ausgewiesen.

Häufiges Spielen kann ein Grundlagenkapitel empfehlen, ein wiederkehrender bestätigter Fehler das spezifische Kapitel CH05 oder CH06. Dafür gelten die versionierten Regeln des Integrationskonzepts. Dieses Recherchepaket aktiviert weder Vorschläge noch Trainingsaufgaben in der laufenden Anwendung.

## J. Aussagenregister und ausgeführte Prüfungen

| ID | Aussage | Art / Status | Belege |
|---|---|---|---|
| C01 | Damengambit nach 1.d4 d5 2.c4; Antworten e6, dxc4, c6 und e5 führen zu unterschiedlichen Aufbauten. | source_fact / supported | S01, S03, S04, S05, S10 |
| C02 | Zugzwecke und Prüfroutinen sind eigenständig formulierte didaktische Deutungen der legal nachgespielten Stellungen. | editorial_judgment / pending_expert_review | S07 |
| C03 | Im Karlsbader Aufbau können b4-b5 und Druck gegen c6 sinnvoll sein; Vorbereitung und Gegenspiel bestimmen den Zeitpunkt. | source_supported_plan / supported_with_conditions | S02, S08 |
| C04 | Ein vorbereitetes zentrales e4 ist ein weiterer möglicher Plan, aber in diesem F3-Aufbau kein sofortiger Automatismus. | editorial_judgment / pending_expert_review | S07 |
| C05 | Nach dem e3-Aufbau und 5...cxb5 erzielt Qf3 einen klaren Vorteil; Nf3 lässt die Gelegenheit weitgehend aus. | engine_supported / executed_budget_evidence | S07; V009, V012, V081, V010, V013, V082, V011, V014, V083 |
| C06 | Nach Albins 5...dxe3 ist 6.Bxb4 gegenüber 6.fxe3 schwer nachteilig. | engine_supported / executed_budget_evidence | S06, S07; V015, V018, V084, V016, V019, V085, V017, V020, V086 |
| C07 | Nach 7.Ke2 ist fxg1=N+ stark, während fxg1=Q Qxd8+ erlaubt und den Gewinn auslässt. | engine_supported / executed_budget_evidence | S06, S07; V021, V024, V087, V022, V025, V088, V023, V026, V089 |
| C08 | Im e4-Gegenbeispiel blockiert der eigene Bauer e4 die Diagonale von f3 nach a8; Qf3 ist hier taktisch ungünstig. | engine_supported_and_board_fact / executed_budget_evidence | S07; V039, V042, V096, V040, V043, V097 |
| C09 | Die Slawische Hauptlinie nutzt a4 gegen die stabile Bauernstütze b5 und entwickelt Bf5 vor e6. | source_fact / supported | S03; V032, V036, V093 |
| C10 | Nach 8.Rxg1 ist Bg4+ ein konkret starkes Schach mit anschließendem Angriff auf d1. | engine_supported_and_board_fact / executed_budget_evidence | S07; V027, V029, V090, V028, V030, V091 |
| C11 | P01 und P11 erreichen nach je sechs Halbzügen dieselbe Stellung bei verschiedener Zugreihenfolge. | board_fact / parser_verified | S07 |


### Technischer Prüflauf

- Parser: python-chess **1.11.2**, Python **3.13.2**.
- Engine: **Stockfish 17.1**, Quellcommit `03e27488f3d21d8ff4dbf3065603afa21dbd0ef3`; Architektur `arm64`.
- Binärhash: `d182b9b04fa4e65e4142199f7bf96a0e858aab1194880eb6a60dba48479c8da2`.
- Optionen: `{"Threads": 1, "Hash": 64, "UCI_LimitStrength": false, "Skill Level": 20, "UCI_ShowWDL": true}`.
- NNUE: `nn-1c0000000000.nnue, nn-37f18f62d772.nnue`; vollständige Prüfsummen im Protokoll.
- **246 tatsächliche Suchläufe**: 183 mit 100.000, 40 mit 1.000.000 und 23 mit 3.000.000 angeforderten Nodes.
- Tatsächlich gemeldete Gesamtknoten: **127,326,167**; die Werte können das jeweilige Anforderungslimit geringfügig überschreiten.
- Gemeldete Suchtiefen: **13 bis 36**; Tiefe ist kein universeller Qualitätsnachweis.
- Alle gespeicherten Suchläufe sind nach den technischen Rückgabefeldern vollständig und ohne Such-Bound. Das beweist keine mathematisch exakte Stellungslösung.

Die Suchen vergleichen Kandidaten aus derselben Ausgangsstellung mit gleichem Nodebudget und vollständigem Partiepfad. Die Vergleichsläufe wurden mit frischem Spielkontext ausgeführt. Angeforderte Budgets, tatsächliche Nodes/Tiefe, WDL, Score, Bound und legal nachgespielte PV sind je Suche dokumentiert. Diese Evidenz-PVs sind keine zusätzlichen kommentierten Lernpfade. Nicht jede Stellung des 13-Pfade-Pakets wurde tief bewertet; selektive Engineevidenz und vollständige Legalitätsprüfung sind ausdrücklich getrennt.

Zusätzlich berechnet der Parser, dass P01 und P11 nach sechs Halbzügen dieselbe Stellung erreichen, obwohl ihre Zughistorien verschieden sind. Die Paketprüfung spielt alle Pfade, bekannte Aufgabenlösungen und gespeicherten PVs erneut legal nach und kontrolliert die Verknüpfungen. Das maschinenlesbare Ergebnis liegt im Prüfprotokoll.

## K. Strukturierter Entwurf und Lieferdateien

| Datei | Inhalt |
|---|---|
| [Damengambit.draft.json](Damengambit.draft.json) | Modulmetadaten, Quellen, Aussagen, Ziele, Kapitel, berechnete Stellungen, kommentierte Züge, Pfade, Strukturen, Fehler, acht Aufgaben, Suchnachweise und exakte Matchingregeln |
| [Damengambit_Varianten.pgn](Damengambit_Varianten.pgn) | 13 legal nachgespielte, eigenständig kommentierte Lehrvarianten; keine erfundenen realen Spieler oder Partieergebnisse |
| [Damengambit_Pruefprotokoll.json](Damengambit_Pruefprotokoll.json) | tatsächliche Engineidentität, Messwerte, Kandidatenvergleiche, Stabilitätsgrenzen und Paketprüfung |
| [README.md](README.md) | Paketübersicht und Manifest |

Das JSON erfüllt den vereinbarten fachlichen Top-Level-Vertrag. Es ist ein **Entwurf**, weder ein bereits getesteter Produktimport noch ein veröffentlichtes Kursmodul. Das konkrete ausführbare Importschema und der Importer sind noch umzusetzen. Alle Inhalte bleiben versioniert; Lösungen sind Importdaten und dürfen nicht ungefiltert über die Test-API ausgegeben werden.

## L. Abschlussprüfung, offene Punkte und Fortsetzung

| Prüffrage | Ergebnis |
|---|---|
| Eine Kernlinie und drei zusätzliche Antworten bearbeitet? | Ja: P01 und P02–P04. |
| Jeder enthaltene Lernhalbzug erklärt? | Ja: 90 eindeutige Zugkanten, 186 Vorkommen. Strategische Qualität braucht Fachreview. |
| Alle Lernpfade legal nachgespielt? | Ja, inklusive Rochaden, Schachabwehren und Unterumwandlung. |
| Mindestens zwei konkrete Fehlermuster? | Ja: E01 und E02, mit tatsächlich ausgeführten Kandidatenvergleichen. |
| Sechs Aufgaben einschließlich Vergleichsstellung und Gegenbeispiel? | Acht Entwürfe; X06 als zurückgehaltener Transferkandidat, X07 als Gegenbeispiel. |
| Aktuelle passend gefilterte Häufigkeitsdaten? | Nein; keine Ersatzschätzungen. |
| Engineprüfungen tatsächlich ausgeführt? | Ja, selektiv; Rohwerte und Grenzen dokumentiert. |
| Vollständige numerische Stabilität aller Vergleiche? | Nein; unter anderem E01 driftet leicht über die Starttoleranz. Keine automatische Freigabe. |
| Alle gleichwertigen Zuglösungen abschließend erfasst? | Nein; bekannte Kandidaten vorhanden, weitere Antworten brauchen Prüfung. |
| Unabhängiges Fach-/Didaktikreview und empirischer Transfertest? | Ausstehend. |
| Individueller Bedarf festgestellt? | Nicht ausgewertet; keine persönlichen Daten verwendet. |
| Produktimport oder Veröffentlichung erfolgt? | Nein; Status draft. |

**Nächste Schritte:**

1. Quellen- und fachliches Review der eigenständig formulierten Zugkommentare; insbesondere zeitabhängige Pläne, tatsächliche Alternativen und Formulierungen zu Kompensation prüfen.
2. Gefilterte Explorerstatistiken für die Zielgruppe nachholen und die Variantenpriorität entsprechend korrigieren. Den aktuellen vollständigen ECO-Abgleich ergänzen.
3. E01 vor einer strikten numerischen Freigabe weiter stabilisieren; gute Aufgabenalternativen systematisch ergänzen. Für strategische Fragen Rubrik und Niveau erproben.
4. Import-Schema, Aufgabenursprung und Sitzungsansicht implementieren. Private Partiefehler nur mit exakter kompatibler Stellung und aktueller Analyse verbinden.
5. Zur Erweiterung der Familie zuerst einen eigenen Halbslawisch-/Tarrasch-Teilauftrag abgrenzen. Nicht behandelte Varianten bleiben sichtbar offen.

Das abgegrenzte Basispaket ist recherchiert und technisch dokumentiert. Es liefert Material für den nächsten fachlichen Prüfschritt; eine vollumfängliche Damengambit-Theorie oder bereits nachgewiesene Trainingswirkung wird nicht behauptet.
