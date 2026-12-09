# Recherche, Variantenlandkarte und Kursplanung · 0.1.1

## EP01 – Architektur und Quellen

Vorlage: Quellenbasierte Erschließung und Integration der italian Eröffnung; Arbeitsanweisung für ChessOS-Eröffnungskurse und Recherchevorlage. Bestehende Verträge, Stockfish-Worker, Kapitel-Leitfäden, Vergleichs-, Modellpartien-, Übungs-, Fortschritts-, Personalisierungs- und Redaktionskomponenten wurden untersucht. Es wird kein zweites Kurssystem eingeführt.

Qualitätsprüfung: Vorhandene drei italienische Erkennungsstellungen im CC0-Startkatalog reichen aus. ECO-Rahmen: C50–C59 für Grundstellung bis Zweispringerspiel; einzelne Nebenwege und Zugumstellungen können weitere Familien berühren. Kein vollständiger externer ECO-Abgleich.

## EP02 – Quellenbasierte Erschließung

Neun PDF-Dateien inventarisiert, sieben unmittelbar als Inhaltsquellen eingesetzt. Buchauszüge werden nach tatsächlich verfügbaren Seiten ausgewertet. Jede Zugkante besitzt Zweck, Brettveränderung, Aufmerksamkeitspunkt, gegnerische Antwort, Alternativen, Zeitpunkt, Fehlerhinweis und Prüfroutine. Fachliche Interpretation und Quellenfolge sind kenntlich; Teilpfade besitzen eine ausdrücklich begrenzte Abbruchbedingung.

Qualitätsprüfung: Alle aufgenommenen Zugfolgen parsergeprüft, Referenzen berechnet. Fehlerhafte Notation aus Webausdrucken wurde nicht wörtlich übernommen. Es gibt keine erfundenen Nutzerdaten oder Variantenhäufigkeiten.

## Variantenlandkarte

Grundstellung: 1.e4 e5 2.Nf3 Nc6 3.Bc4. Unter …Bc5 folgen ruhiges c3/d3, sofortiges d4 und b4. Unter …Nf6 folgen d3, Ng5, d4 und Nc3. Unter …Be7 beziehungsweise …d6 stehen eigene Raum- und Entwicklungsentscheidungen; …Nd4 dient als taktisches Gegenbeispiel.

| Pfad | Kapitel | Variante / Quellenkontext | Vollständige SAN-Folge | Rolle |
|---|---|---|---|---|
| P01 | CH01 | Grundstellung | `e4 e5 Nf3 Nc6 Bc4` | repertoire |
| P02 | CH02 | Giuoco Pianissimo | `e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Nbd2 a6 Bb3 Ba7 h3 h6 Re1 Re8 Nf1 Be6 Ng3 Qd7 Bc2 d5` | repertoire |
| P03 | CH02 | Zugumstellung aus …Nf6 | `e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Bc5 c3 d6 O-O O-O` | repertoire |
| P04 | CH03 | Verfrühtes …d5 ohne Rochade | `e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d5 exd5 Nxd5 Qb3` | illustration, repertoire |
| P05 | CH03 | Vorbereitetes …d5 mit Rochade | `e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 a6 Bb3 Ba7 Nbd2 O-O Nc4 d5 exd5 Nxd5 O-O f6` | repertoire |
| P06 | CH04 | Offenes Italienisch mit Bd2 | `e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Bd2 Bxd2+ Nbxd2 d5 exd5 Nxd5 O-O O-O` | repertoire |
| P07 | CH04 | Möller-Angriff | `e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 Nxe4 O-O Bxc3 d5 Bf6 Re1 Ne7 Rxe4` | illustration, repertoire |
| P08 | CH05 | Evans angenommen | `e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O Nge7 cxd4 d5` | repertoire |
| P09 | CH05 | Evans abgelehnt | `e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bb6 a4 a6 Nc3 Nf6` | repertoire |
| P10 | CH05 | Evans: Lasker-Verteidigung | `e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 O-O d6 d4 Bb6 dxe5 dxe5 Qxd8+ Nxd8 Nxe5 Be6` | illustration, repertoire |
| P11 | CH06 | Polerio mit …Na5 | `e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Na5 Bb5+ c6 dxc6 bxc6 Be2 h6 Nf3 e4 Ne5 Bd6 d4 exd3 Nxd3` | repertoire |
| P12 | CH06 | Fried Liver: exponierter König | `e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7 Kxf7 Qf3+ Ke6 Nc3` | illustration, repertoire |
| P13 | CH06 | Traxler: Gegenschach vor Material | `e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Bc5 Nxf7 Bxf2+ Kf1 Qe7 Nxh8 d5` | illustration, repertoire |
| P14 | CH07 | Ruhig mit …Be7 | `e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 a4` | repertoire |
| P15 | CH07 | Schottisches Gambit | `e4 e5 Nf3 Nc6 Bc4 Nf6 d4 exd4 O-O Nxe4 Re1 d5 Bxd5 Qxd5 Nc3 Qa5 Nxe4` | repertoire |
| P16 | CH08 | Ungarische Verteidigung | `e4 e5 Nf3 Nc6 Bc4 Be7 d4 d6 Nc3 Nf6` | illustration, repertoire |
| P17 | CH08 | Pariser Verteidigung | `e4 e5 Nf3 Nc6 Bc4 d6 O-O Be7 d4 Nf6` | repertoire |
| P18 | CH08 | Vier Springer: …Nxe4 und …d5 | `e4 e5 Nf3 Nc6 Bc4 Nf6 Nc3 Nxe4 Nxe4 d5 Bd3 dxe4 Bxe4 Bd6 O-O` | repertoire |
| P19 | CH08 | Blackburne-Falle als Gegenbeispiel | `e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#` | illustration, repertoire |
| P20 | CH09 | Offene f-Linie nach …Bxe3 | `e4 e5 Nf3 Nc6 Bc4 Bc5 d3 d6 Be3 Bb6 Nbd2 h6 Nf1 Nf6 h3 Ne7 Ng3 c6 Bb3 Bxe3 fxe3` | illustration, repertoire |
| P21 | CH08 | Legal-Motiv: Matt vor Damengewinn | `e4 e5 Nf3 Nc6 Bc4 d6 Nc3 Bg4 h3 Bh5 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#` | example_error, illustration, repertoire |
| P22 | CH08 | Redaktionelles Gegenbeispiel: ungedeckte Dame | `e4 e5 Nf3 Nc6 Bc4 Qh4 Nxh4` | example_error, illustration, repertoire |

## Ausgelassene Äste und Priorisierung

| Einstieg / Ast | Bearbeitungsgrenze und nächster Prüfschritt |
|---|---|
| 3…Nf6 4.Ng5 d5 5.exd5 Nd4 / …b5 | Fritz/Ulvestad kartiert; tiefere Literaturpassagen fehlen. Mit vollständigem Fachmaterial und Engineprüfung ergänzen. |
| Traxler 4…Bc5 | Nur Gegenschach-Beispiel, keine vollständige Verteidigungsrepertoireempfehlung. Moderne Hauptalternativen separat recherchieren. |
| 4.d4 / Max-Lange | Schottischer Übergang bis Rückgewinn auf e4; 5…Bc5 und Max-Lange nicht vertieft. |
| Evans mit …Be7 / …Bf8 | Genannt und in Quellen lokalisiert; der Kurs vertieft …Ba5, Ablehnung und historische Lasker-Verteidigung. |
| Frühes a4, Na3/c2 und …Nh5 | Im Quelleninventar erfasst; kein vollständiger moderner a4-Repertoirebaum. Volltextkapitel erforderlich. |
| 3…g6 / …f5 / …h6; Jerome, Deutz, Rosentreter, Bird | Als Nebenwege bekannt; kein eigener vertiefter Repertoirepfad. Konkrete Repertoirepriorität erst anhand belastbarer eigener Partiedaten. |
| Spezielle italienische Endspiele | Die entsprechenden Buchkapitel fehlen. Der Kurs zeigt den tatsächlichen Endspielübergang in Emms–Greet, keine umfassende Endspieltheorie. |

Priorität beruht auf Quellenumfang, eigenständigen Entscheidungen und didaktischer Funktion. Frequenz in eigenen Partien ist unbekannt. Die Zahlen des 365Chess-Ausdrucks werden wegen fehlender Populationsfilter und uneinheitlicher Darstellung nicht als Repertoirebedarf oder Zugqualität interpretiert.

## EP03 – Strukturen und Mechanismen

Fünf Strukturprofile verbinden Pläne beider Farben, Hebel, Risiken und Referenzstellungen. Zehn Definitionen aus der vorhandenen Projektbibliothek werden wiederverwendet; ITM01 ergänzt die eigenständige Zentralspannung im offenen e-Spiel. Keine vorhandene veröffentlichte Definition wird geändert. Qualitätsprüfung: FEN, Bauernherkunft und Verweise parsergeprüft; funktionale Übertragbarkeit und Gegenbeispiele separat dokumentiert.

## EP04 / EP05 – Didaktik und Pilot

Pilot ist das Pianissimo-Kapitel: Referenz R02, Orientierung Weiß, klar getrenntes Zugrecht. Vor der ersten Aufgabe werden die relevanten Züge der Hauptvariante gezeigt. Re1 räumt f1, danach wird Nf1–g3 sichtbar gespielt. Der Leitfaden nennt …Ng4, …d5 und die Grenzen von h3. Emms–Flear ergänzt ein abweichendes Manöver und die Funktion aktiver Figuren.

Die Etappen der vorhandenen Oberfläche sind etwa 2–5 Minuten lang. Die Kursdauer wird aus Etappen geschätzt; sie ist keine gemessene Lernzeit. Die Erstaufgabe prüft eine erklärte Entscheidung, anschließend folgen Feldauswahl, eine geführte Sequenz und Variantenvergleich. Ein falscher Versuch erhält Quellenfeedback; Wiederholung und Unterstützung bleiben erfasst.

Qualitätsprüfung: Lehrstellung und Erstaufgabe haben dieselbe vollständige Historie. Unbekannte Transferstellungen sind nicht in den Lehrabschnitten enthalten. Pfeile unterscheiden aktuellen Angriff, künftigen Plan und Zielfeld.

## EP06 – Erweiterter Kurs

Neun Kapitel enthalten jeweils elf kurze, stellungsgebundene Abschnitte. 22 Theoriepfade (21 Quellenfolgen und ein gekennzeichnetes redaktionelles Gegenbeispiel) behandeln ruhiges und offenes Spiel, Gambitentscheidungen, schwarze Gegenpläne und Nebenwege. Drei vollständige Quellenpartien wurden in sieben Lernphasen gegliedert. Qualitätsprüfung: Alle Partien legal bis zum dokumentierten letzten Halbzug, Ergebnisse und Quellenfundstellen beibehalten; konstruierte Fallen werden nicht als Meisterpartien ausgegeben.

## EP07 – Integration

Bestehender JSON-Import, drei Katalogmappings, private Sitzungen, fortlaufende strategische Übungen, Kompetenzprofile und redaktionelle Revisionen. Individuelle Empfehlungen verwenden ausschließlich gespeicherte passende Belege; Strukturzuordnung bleibt schwächer als exakte Fehlerzuordnung. Die Details stehen im Integrationsbericht.

## EP08 – Prüfung und Freigabevorbereitung

Legalität und referenzielle Integrität sind ausgeführt. Engine-Nachweise, Tests, Browserbefunde und verbleibende Freigabeschritte stehen im Abnahmebericht. Recherchepakete bleiben Entwürfe. Ein unabhängiges menschliches Fachreview wird nicht durch eine KI-Attestierung ersetzt.
