# AP02 – Validierungsbericht

Stand: 2026-12-08. Eigenständige redaktionelle Extraktion mit tatsächlichem Legalitäts-/Referenztest und lokalen Engineprüfungen. Kein unabhängiges menschliches Fachreview.

## Prüfstand

| Bereich | Ergebnis / Reichweite |
| --- | --- |
| Referenzstellungen | 48 vollständige legale Historien; PGN/FEN/Zugrecht werden gegengeprüft |
| Modellmaterial | 4 vollständige Partien, 2 Abschnitte; alle gelieferten Hauptzüge legal, keine vervollständigten Lücken |
| Quellen | 9 PDF-Dateien, 8 Werke; N03/N09 dieselbe Ausgabe/Leseprobe. Autoren/Jahre aus Titelei/Impressum; ungesicherte Jahre bleiben offen |
| OCR | Tesseract für N02/N08/N09; Figurenbuchstaben und Spalten nicht blind übernommen. N08: 11.Rc1 und 25.Qe4 Qxe4 26.Bxe4 der Pinchuk-Partie visuell korrigiert |
| Rekonstruktionen | R004/R011/R012/R013/R029 ausdrücklich eigene legale Strukturillustrationen; keine Autor-Hauptvarianten |
| Annotationen | Ausgangs-/Zielfelder sowie vorhandene Ausgangsfiguren geprüft; Richtung/Absicht und konkrete Zugsequenz getrennt |
| Übungsantworten | 35 Einfachauswahlen mit Lösung/Feedback; eine Brettsequenz, eine Feldwahl, eine Pfeilwahl. Antwortsemantik braucht fachliches Review |
| Produktionsdaten | Baseline-Hash 0.2.2 unverändert; Generator/Prüfer führen keinen Kursimport, keine Migration und keine Fortschrittsänderung aus |
| Empirische Wirkung | Nicht gemessen; kein Beleg unbekannten Transfers oder erworbener Beherrschung |

## Tatsächliche Engineevidenz

69 Suchen, 10 Stellungen, 14 Kandidaten. Stockfish 17.1, gepinnte Binär-/NNUE-Identität, ein Thread und 64 MiB Hash. Standard 100.000/1.000.000 Knoten; gezielte Vertiefung bis 8.000.000. Tiefe ist gemessen, nicht vorgegeben. Vollständige Resultate stehen in `AP02_Enginepruefung.json`.

Bewertung in Weißsicht; Verlust aus Sicht der ziehenden Seite. WDL-Erwartungsverlust ist keine persönliche Gewinnwahrscheinlichkeit. Die Stabilität vergleicht die zwei zuletzt gemessenen Budgets je Kandidat mit einer Grenze von 0,01 Erwartungspunkten. Negative gemessene Verluste bleiben als unabhängige Suchschwankung sichtbar.

| Fall / Stellung | Kandidat | Letzte Knoten | Tiefe | Verlust cp | Erwartungsverlust | Drift | Zahlenstabil |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EV01 / R023 | Qf3 | 1000000 | 23 | 2 | 0.0000 | 0.0000 | ja |
| EV01 / R023 | Nf3 | 1000000 | 25 | 286 | 0.4645 | 0.0010 | ja |
| EV02 / R024 | Qf3 | 3000000 | 25 | 316 | 0.6250 | 0.0155 | nein |
| EV03 / R021 | fxe3 | 3000000 | 28 | -5 | -0.0035 | 0.0055 | ja |
| EV03 / R021 | Bxb4 | 3000000 | 23 | 540 | 0.4965 | 0.0080 | ja |
| EV04 / R022 | fxg1=N+ | 1000000 | 21 | -25 | 0.0000 | 0.0000 | ja |
| EV04 / R022 | fxg1=Q | 1000000 | 25 | 547 | 0.5090 | 0.0050 | ja |
| EV05 / R035 | Bg4+ | 1000000 | 22 | -25 | 0.0000 | 0.0000 | ja |
| EV06 / R026 | Bxc4 | 8000000 | 28 | 145 | 0.3650 | 0.0125 | nein |
| EV07 / R017 | Nc5 | 8000000 | 31 | -2 | -0.0085 | 0.0275 | nein |
| EV08 / R018 | f5 | 8000000 | 30 | 0 | -0.0040 | 0.1165 | nein |
| EV09 / R008 | d5 | 8000000 | 30 | 35 | 0.0310 | 0.0025 | ja |
| EV10 / R036 | Qh5 | 1000000 | 22 | 2 | 0.0065 | 0.0400 | nein |
| EV10 / R036 | Qc7 | 1000000 | 21 | 6 | 0.0150 | 0.0225 | nein |

Alle protokollierten Suchen sind hinsichtlich Budget/Score und Bound einzeln nachprüfbar. Numerische Stabilität ist weder fachliche Quellenbestätigung noch Publikationsfreigabe. Bereits freigegebene Kurstaktiken behalten ihre originale Evidenz; diese neue Teilprüfung ersetzt deren Freigabe nicht.

**Wichtiger Befund EV06:** Nach 12...Bc5 wird 13.Bxc4 mit der freien Suche verglichen. Die eingeschränkte Suche nach Bxc4 liegt 145 cp bzw. 0.3650 Erwartungspunkte unter der freien Suche; Drift der letzten zwei Budgets: 0.0125. Bevorzugter Zug der letzten freien Suche: Ne5. Lemos nennt Bxc4 einen anschaulichen Angriffsversuch, nicht nachweislich den einzigen besten Zug. Das rechtfertigt ein historisches Beispiel, aber keine eindeutige richtige Zuglösung. UE025 ist bis zur fachlichen Entscheidung gesperrt.

**Weitere Grenzen:** ...Nc5 in R017 und ...f5 in R018 stehen in der höchsten freien Suche an erster Stelle, doch die unabhängigen eingeschränkten Verlustvergleiche bleiben numerisch instabil. d5 in R008 ist ein dynamischer Quellenversuch und bei der letzten Suche spielbar, aber kein belegter Bestzug. Qf3 im e4-Gegenbeispiel bleibt deutlich nachteilig, ohne in dieser frischen Budgetfolge die Stabilitätsgrenze zu bestehen. Die 2...c5-Bewertung wird durch einen lokalen Kandidatenvergleich nicht eröffnungstheoretisch entschieden.

## Quellenunterschiede und Widersprüche

| ID | Art / konkrete Frage | Behandlung |
| --- | --- | --- |
| D01 – different_repertoire_recommendations | Nach 3.e3 e5 4.Bxc4 exd4 5.exd4 betont Dlugy ...Bd6; Buckley untersucht hauptsächlich ...Bb4+. | Beide Autorenalternativen erhalten. Zeitstand und Repertoireziel unterscheiden sich; kein zwingendes einziges Läuferfeld ableiten. Status: alternatives_preserved_quality_review_open |
| D02 – genuine_evaluation_disagreement | Konikowski/Bekemann stellen 2...c5 bei genauer Fortsetzung als spielbar mit Ausgleichschancen dar; Kornev beurteilt die frühe Symmetrie für Schwarz ungünstig. | Beide erreichen R047. Danach untersucht N04 7.Nb3, N07 bevorzugt 7.g3. Die Abzweigungen getrennt prüfen; EV10 in R036 entscheidet nicht die ganze Eröffnung. Status: unresolved_opening_level_evaluation |
| D03 – source_overgeneralization_already_corrected_in_course | Die Transkriptformulierung legt nach Qf3 einen unvermeidlichen Turmverlust nahe. Der bestehende Kurs unterscheidet bereits ...Nc6, ...a6 und den Blockadebauern e4. | Die eingegrenzte Kursaussage zum Materialvorteil erhalten. Keine ungeprüfte pauschale Turmgewinnbehauptung übernehmen. Status: context_resolved |
| D04 – different_structures_not_a_contradiction | In beiden Stellungen steht ein weißer Isolani auf d4; Schwarz behält aber einen c- beziehungsweise e-Bauern. | Getrennte Strukturunterprofile und Zugfolgenkontexte. Die konkrete d5-Berechnung nicht automatisch übertragen. Status: context_resolved |
| D05 – repertoire_style_preference | Lemos wählt ein ambitioniertes weißes 3.e4-Repertoire. Buckley behandelt klassische Möglichkeiten und nennt persönliche Vorbehalte gegen frühes ...cxd4 mit Isolanispiel. | Objektive Behauptung, Repertoirewahl und Geschmack unterscheiden. Perspektiven erhalten, ohne künstlichen Konsens zu erzwingen. Status: style_difference_preserved |
| D06 – misleading_file_or_page_metadata | Der Lemos-Seitenkopf nennt stellenweise Chigorin trotz QGA-Inhalt. Die zweite Dlugy-Datei ist trotz langem Dateinamen kein Vollbuch. | Tatsächliche Zugfolge, Seiteninhalt und Werkidentität verwenden; N03/N09 deduplizieren. Status: metadata_resolved |
| D07 – source_illustration_vs_engine_candidate_quality | Lemos zeigt 13.Bxc4 als anschaulichen Angriffsversuch. Die neue begrenzte Engineprüfung bevorzugt eine andere Fortsetzung und stützt keine eindeutige richtige Zuglösung Bxc4. | Als tatsächliches Partieereignis mit eingeschränkter Erklärung erhalten; UE025 bis zur fachlichen Entscheidung sperren und unabhängige Suchbelege behalten. Status: editorial_quality_decision_open |

Sieben Befunde sind dokumentiert, aber nicht sieben logische Widersprüche: D02 ist ein echter Bewertungsunterschied; D01 eine unterschiedliche Repertoireempfehlung; D03/D04/D06 sind eingegrenzte Quellen-/Kontextfragen; D05 eine Stilentscheidung; D07 betrifft die Verwendung eines illustrativen Zuges als mögliche Übungslösung. Ein künstlicher Konsens wird nicht erzwungen.

## Offene fachliche Fragen

| ID | Priorität | Frage / Begründung | Blockiert |
| --- | --- | --- | --- |
| F01 | P1 | Welche unabhängig belegte reguläre Fortsetzung und vollständige Modellpartie soll P04 nach 6.Bg2 ergänzen? Die neuen fachlichen Quellen behandeln vorwiegend QGA und Slawisch; Albin steht in den PDFs hauptsächlich im Inhaltsverzeichnis. | Reguläre Albin-Repertoireempfehlung; Vollständige reguläre Albin-Modellpartie |
| F02 | P1 | Welche vollständige Modellpartie passt zur gewählten Karlsbader ...Be7/Nf3-Kernlinie und zum Ne2-Vergleich? Der Rodi-Auszug enthält alternative Analysen, aber nicht den Abschnitt mit ausgewählten Partien. | Vollständige quellenpassende Karlsbader Modellpartienlektion |
| F03 | P2 | Welche zusätzlichen Systeme sollen tatsächlich in den begrenzten Kurs aufgenommen werden? Die meisten zusätzlichen Variantenkapitel fehlen in den vorliegenden Auszügen. | Vollständigkeitsanspruch eines Repertoires; Neue eigenständige Lektionen für unzureichend untersuchte Systeme |
| F04 | P2 | Wie soll die heutige Qualität der beiden Autorenempfehlungen zur frühen ...e5-Linie geprüft werden? D01 erhält unterschiedliche Repertoireentscheidungen; lokale Taktikprüfungen bestätigen keine vollständige Eröffnungstheorie. | Behauptung eines einzig zwingenden Läuferfelds |
| F05 | P2 | Lässt sich der Bewertungsunterschied zur gesamten 2...c5-Verteidigung durch vertieften Variantenvergleich auflösen? D02 enthält einen echten Bewertungsunterschied bei unterschiedlichen Folgeentscheidungen. | Eröffnungsweites Urteil zu 2...c5 |
| F06 | P1 | Wer führt das unabhängige fachliche und didaktische Freigabereview durch? AP02 ist eine KI-gestützte redaktionelle Extraktion. Legalität und Enginewerte prüfen keine Antwortsemantik oder Lernwirkung. | Produktive Veröffentlichung |
| F07 | P1 | Welche neuen Vergleichsstellungen bleiben von der Theorie getrennt und werden mit Expositionsnachweis geprüft? Die dokumentierten Referenzen sind nicht allein durch eine neue ID unbekannte Stellungen. | Behauptung gemessenen Wissenstransfers |
| F08 | P1 | Soll 13.Bxc4 nur als historischer Angriffsversuch bleiben oder ein kritisches Vergleichsbeispiel werden? EV06 zeigt bei acht Millionen Knoten einen deutlichen Abstand zur freien Suche; auch die numerische Stabilitätsgrenze wird verfehlt. | Freigabe UE025; Behauptung einer eindeutigen richtigen Lösung Bxc4 |
| F09 | P2 | Welche weiteren vollständigen Partien sollen insbesondere Minderheitsangriff und hängende Bauern abdecken? Mechanismenprofile und rekonstruierte Stellungen ersetzen keine vollständige gespielte Modellpartie. | Vollständige Modellpartienabdeckung jedes Mechanismus |

## Definition of Done

| Anforderung | Stand |
| --- | --- |
| AP01 berücksichtigt | Baseline, alle 15 Pfade, acht Übungen, 30 Erweiterungen und technische Architektur übernommen |
| Zugängliche Quellen erfasst | Alle Eingangsdateien rekursiv inventarisiert; ausgewählte fachliche Seiten transparent benannt; fehlende Buchkapitel nicht hinzuerfunden |
| Strategie beider Farben / Bedrohungen | Stellungsgebundene Wissensbausteine mit getrennten Plänen, zeitlicher Bedrohungsabgrenzung und Quellen |
| Bauern und Mechanismen | 13 Strukturansichten, zwölf Hebelprofile und 19 Mechanismen mit Transfergrenzen |
| Variantenvergleich | Positive Zuordnungen nur mit Stellung/Quelle; nicht untersuchte Kontexte ausdrücklich offen |
| Referenzen und Modellpartien | Historien, FEN/PGN und Metadaten verknüpft; vier vollständige Partien, zwei Abschnitte |
| Übungen und Lektionsentscheidungen | 38 Kandidaten ohne Texteingabe; alle sechs Lektionen und 30 AP01-Aufträge zugeordnet |
| Fachliche Validierung | Legalität/Referenzen und begrenzte Engineprüfungen ausgeführt; unabhängige Inhaltsfreigabe offen |
| Produktionsinhalte / Fortschritte | Unverändert; keine produktiven Schreiboperationen |
| AP03 vorbereitet | Handover mit Objekten, Mehrfachbeziehungen, Bedingungen, Evidenz, Versionierung und Freigabe vorhanden |

AP02 liefert die abgegrenzte Quellenextraktion mit expliziten offenen Punkten. Eine vollständige Aufarbeitung nicht vorhandener Kapitel, eine Vollprüfung jedes Buchzuges oder eine Veröffentlichung der Kandidaten ist damit nicht erledigt. Die offenen Fragen bleiben Bestandteil der Übergabe.

Reproduzierbare Strukturprüfung: `.venv/bin/python scripts/check_damengambit_ap02.py`. Dieser Prüfer berechnet keine neue Engineevidenz und schreibt keine Nutzerdaten.
