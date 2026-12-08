# AP02 – Quellenanalyse und strukturierte Wissensextraktion

Stand: 2026-12-08. Fachliche Austauschfassung 0.1.0 für den Kurs `damengambit-basis-both` 0.2.2. Grundlage sind [AP01](AP01_Bestandsaufnahme.md), das [AP01-Inventar](AP01_Inventar.json) und der Arbeitsauftrag in `docs/AP02 – Quellenanalyse und strukturierte Wissensextraktion.md`.

Die Quellenbasis ist in verknüpfte Wissens-, Mechanismen-, Stellungs- und Übungskandidaten überführt. Die Daten sind **Redaktionsmaterial für AP03**. Sie sind kein neues veröffentlichtes Kursmodul und kein produktives Datenbankschema.

## Ergebnis

48 stellungsgebundene Wissensbausteine, 19 Mechanismen, 48 legale Referenzstellungen und 38 Übungskandidaten stehen für die Erweiterung aller sechs Lektionen bereit. Von den Übungen sind fünf ausdrücklich Wiederverwendungen vorhandener Aufgaben. Vier Modellpartien sind bis zum gedruckten Partieende vorhanden; zwei Datensätze sind Abschnitte mit unbekanntem Partieausgang und `Result "*"`.

Die stärkste neue fachliche Ergänzung ist Buckleys *Easy Guide* (1998): Isolani-Dynamik, Blockade, Abtäusche, Springerfelder und Gegenchancen sind dort zusammenhängend erläutert. Die zweite Dlugy-Datei liefert dieselbe 17-seitige Leseprobe wie `QGA.pdf`, keinen Vollzugriff auf weitere Kapitel. Nach AP01 sind damit zwei PDF-Dateien, aber nur ein zusätzliches unabhängiges Werk hinzugekommen.

## Dateien und Einstieg

| Datei | Inhalt |
| --- | --- |
| [AP02_Quelleninventar.json](AP02_Quelleninventar.json) | Alle Eingangsdateien, Werkidentitäten, Herkunft, Bearbeitungsstatus und Abdeckungsgrenzen |
| [AP02_Wissensextraktion.json](AP02_Wissensextraktion.json) | 48 Wissensbausteine, 13 überlappende Strukturprofile, zwölf konkrete Hebelprofile |
| [AP02_Mechanismenbibliothek.json](AP02_Mechanismenbibliothek.json) | 19 Mechanismen mit Bedingungen, Gegenspiel, Risiken und Transfergrenzen |
| [AP02_Variantenmatrix.json](AP02_Variantenmatrix.json) | Alle 44 erfassten Varianten-/Strukturkontexte; jede positive Zuordnung mit Stellung und Quelle |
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
| N01 | Damian Lemos | 16 | relevant_passages_analyzed | Eigenständiges Werk |
| N02 | Luis Rodi | 26 | relevant_passages_analyzed | Eigenständiges Werk |
| N03 | Max Dlugy | 17 | relevant_passages_analyzed | Eigenständiges Werk |
| N04 | Jerzy Konikowski, Uwe Bekemann | 15 | relevant_passages_analyzed | Eigenständiges Werk |
| N05 | Andrew Martin | 15 | relevant_passages_analyzed | Eigenständiges Werk |
| N06 | Jerzy Konikowski, Uwe Bekemann | 22 | methodological_sections_analyzed | Eigenständiges Werk |
| N07 | Alexei Kornev | 21 | relevant_passages_analyzed | Eigenständiges Werk |
| N08 | Graeme Buckley | 65 | relevant_passages_analyzed | Eigenständiges Werk |
| N09 | Max Dlugy | 17 | duplicate_content_verified | N03 |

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

Alle Referenzhistorien und Modellzüge wurden mit python-chess legal nachgespielt und aus PGN wieder eingelesen. FEN, Zugrecht, Querverweise und platzierte Annotationen werden zusätzlich geprüft. 69 tatsächliche Stockfish-Suchen untersuchen zehn ausgewählte Kontexte bei 100.000/1.000.000 Knoten; instabile oder fachlich kritische Fälle wurden auf 3 bzw. 8 Millionen vertieft. Engineidentität, Tiefe, Nodebudget, Bounds, WDL und Varianten sind im Beleg erhalten. Die Engine prüft konkrete Kandidaten, keine allgemeine strategische Aussage und keine deutsche Antwortsemantik.

Der Vergleich 13.Bxc4 in G01 wird nicht als eindeutige Lösung übernommen. Quellenillustration und Kandidatenqualität sind im Validierungsbericht getrennt; UE025 bleibt für fachliches Review gesperrt. Negative gemessene Verluste werden als Suchschwankung ausgewiesen, nicht als Beweis eines besseren Bestzuges umgedeutet.

Offen bleiben insbesondere die reguläre Albin-Fortsetzung samt vollständiger Modellpartie, eine vollständige passende Karlsbader Modellpartie, nicht zugängliche Variantenkapitel und das unabhängige fachliche Freigabereview. Die Extraktion der **ausgewiesenen** Passagen ist abgeschlossen; eine vollständige schachliche oder didaktische Freigabe aller Kursinhalte wird nicht behauptet. Nutzerdaten und Kursfassung 0.2.2 bleiben unverändert.

## Kennzahlen

Die Zahlen zählen unterschiedliche Objekttypen getrennt; Strukturprofile überschneiden sich, und Partieabschnitte werden nicht als vollständige Partien gezählt.

| Kennzahl | Wert |
| --- | --- |
| Identifizierte PDF-Dateien | 9 |
| Unabhängige PDF-Werke | 8 |
| Zusätzliche Duplikatdateien | 1 |
| PDF-Blätter insgesamt | 214 |
| Lokale Transkriptdateien | 5 |
| Quellenkatalogeinträge einschließlich interner Historie | 44 |
| Fachlich ausgewertete Literatur-/Transkriptdateien ohne Methodik und Duplikat | 12 |
| Separat methodisch ausgewertete PDF-Quelle | 1 |
| Technisch zugängliche PDF-Dateien | 9/9 |
| Extrahierte Wissensbausteine | 48 |
| Überlappende Strukturprofile | 13 |
| Konkrete Hebelprofile | 12 |
| Strategische Mechanismen | 19 |
| Varianten- und Strukturkontexte | 44 |
| Belegte positive Varianten-Mechanismen-Zuordnungen | 95 |
| Matrixzellen einschließlich offener Zuordnungen | 836 |
| Referenzstellungen | 48 |
| Modellpartiendatensätze insgesamt | 6 |
| Vollständige Modellpartien | 4 |
| Ausdrücklich begrenzte Partieabschnitte | 2 |
| Übungskandidaten insgesamt | 38 |
| Neue Übungskandidaten | 33 |
| Wiederverwendete vorhandene Übungen | 5 |
| Zu erweiternde bestehende Lektionen | 6 |
| Vorgeschlagene eigenständige neue Lektionen | 0 |
| Dokumentierte Quellen-/Interpretationsunterschiede | 7 |
| Offene Autorenbewertungs-/Repertoirefragen | 2 |
| Offene fachliche Fragen insgesamt | 9 |
| Enginegeprüfte Stellungen | 10 |
| Enginegeprüfte Kandidaten | 14 |
| Tatsächlich ausgeführte Enginesuchen | 69 |
| Numerisch stabile Kandidatenvergleiche | 8 |
| Alle freien Suchen vollständig | ja |

## Reproduktion

```sh
.venv/bin/python scripts/prepare_damengambit_ap02.py
.venv/bin/python scripts/check_damengambit_ap02.py
```

Die Erstellung verwendet kuratierte Extraktionen und die bestehenden Enginebelege; sie publiziert nichts. Für eine ausdrücklich neue Prüfung kann `--engine` verwendet werden. Die zwischenzeitlichen PDF-Texte/OCR-Bilder gehören nicht zu den Ergebnisdateien und sind für die Erstellung der kuratierten Austauschdaten nicht erforderlich.
