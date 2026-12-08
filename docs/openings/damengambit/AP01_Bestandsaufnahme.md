# AP01 – Bestandsaufnahme und Gap-Analyse des Damengambitkurses

Stand: **8. Dezember 2026**. Analysebasis: `damengambit-basis-both`, Inhaltsversion **0.2.2**. AP01 ist eine Bestandsaufnahme mit Erweiterungsauftrag; die beschriebenen Kurserweiterungen sind noch nicht umgesetzt.

## 1. Ergebnis und Prüfmaßstab

Der Kurs enthält sechs Lektionen, 15 Pfade und acht Übungen. Die Zugfolgen und ihre unmittelbaren Erklärungen sind deutlich weiter entwickelt als die strategische Anwendung: Es fehlen ausgearbeitete Übergänge ins Mittelspiel, Modellpartien und systematische Vergleiche zwischen Varianten. Die regulären Linien des angenommenen Damengambits und der reguläre Albin-Aufbau besitzen keine eigene Übung zum jeweiligen Lernziel. Der größere Teil der Zugaufgaben behandelt taktische Sonderfälle.

Für **jede der sechs bestehenden Lektionen** steht in Abschnitt 9 eine konkrete Erweiterungsliste mit Kennung, Priorität und Abnahmekriterium. Abschnitt 4 bewertet jeden der 15 bestehenden Pfade einzeln. Zugumstellungen, Fehlerbeispiele und Vergleichsaufgaben werden dabei ausdrücklich von eigenständigen Repertoirevarianten unterschieden.

### Verifizierter Bestand

| Gegenstand | Tatsächlicher Bestand 0.2.2 | Beleg |
| --- | --- | --- |
| Lektionen / Lernziele | 6 / 9 | `chapters`, `objectives` der Importfassung |
| Stellungen / kommentierte Zugkanten | 94 / 95 | Direkt gezählt; mit Kurscompiler legal nachgespielt |
| Lernpfade | 15, davon 14 im Erklärmodus | P09 hat `role=exercise` und bleibt dort verborgen |
| Halbzugvorkommen über alle Pfade | 201 | Gemeinsame Präfixe mehrfach gezählt; keine 201 verschiedenen Züge |
| Übungen | 8: 4 Zugaufgaben, 3 Einfachauswahlen, 1 Mehrfachauswahl | X01–X08 |
| Explizite Fehlermuster / Abgleichregeln | 2 / 2 | E01/E02 und MR01/MR02 |
| Strukturdatensätze | 3 | BS01 Karlsbad, BS02 QGA-Zentralspannung, BS03 Albin-Keil |
| Quellen / Aussagen | 16 / 16 | S01–S11, T01–T05; C01–C11, CT01–CT05 |
| Neue PDFs im Damengambitordner | 7 Dateien, zusammen 132 PDF-Seiten | N01–N07 in Abschnitt 8; keine im Quellenfeld des Kurses |
| Modellpartien im Kurs | 0 | Kein entsprechender Datensatz; historische PGN enthält Lehrvarianten |
| Häufigkeitsstatistiken | 0 | `statistics=[]`; ausdrücklich begrenzter Kursumfang |

Die [Importfassung](../../../backend/data/knowledge/damengambit-0.2.2.json) stimmt inhaltlich mit dem gespeicherten `payload` der lokal veröffentlichten Version 0.2.2 überein. Die lokale Datenbank enthält außerdem die veröffentlichte Vorgängerversion 0.2.1. Der Paketstatus `draft` ist Teil des Importvertrags; den tatsächlichen Status `published` führt das System separat. Der [Freigabenachweis](Freigabe_0.2.2.json) dokumentiert dies ebenfalls.

Das [maschinenlesbare Inventar](AP01_Inventar.json) enthält Dateihashes, alle Lektions-/Pfad-/Übungszuordnungen, Zugfolgen, Quellenmetadaten und die aufgedeckten Zählerabweichungen. Der Baseline-Dateihash lautet `70373c19786bbcc02929eb7007d08c493595100b728199b204d675de4b6a5a9a`; der System-Inhaltshash lautet `82ff9441c3daa37ebdcee8e3598225075d19d8f2ea37863d0b15ad06806d5cf9`. Unterschiedliche Serialisierungen erklären die unterschiedlichen Hashes.

### Bewertungsregeln

- **V = vorhanden:** Für den ausdrücklich abgegrenzten Pfad liegen zugängliche, stellungsbezogene Erklärungen bzw. eine ausführbare Zugfolge vor. V bedeutet keine vollständige Abdeckung der gesamten Eröffnung.
- **U = unvollständig:** Thema wird genannt, nur an einem Sonderfall gezeigt, ausschließlich als Rohdatensatz archiviert oder ohne ausreichende Anwendung, Bedingungen und Gegenbeispiel behandelt.
- **F = fehlend:** Kein entsprechender Kursinhalt vorhanden. Eine Buchüberschrift oder ein externer Quellenhinweis zählt nicht als Kursinhalt.

Bewertet werden **Zugfolgen, Grundidee, strategische Pläne, Bedrohungen, Bauernstrukturen, Modellpartien und Wissenstransfer**. Bedrohungen meint konkrete gegnerische Absichten einschließlich ihrer Voraussetzungen und einer angemessenen Reaktion; eine Liste legaler Schlagzüge genügt dafür nicht. Wissenstransfer meint das begründete Übertragen oder Verwerfen einer Idee bei geänderter Stellung, insbesondere zwischen Varianten. Ein vorhandener Aufgabentag belegt keine gemessene Transferwirkung.

## 2. Lektionsverzeichnis

| Lektion | Titel | Lernziele | Pfade | Übungen | Zentrale Lücke |
| --- | --- | --- | --- | --- | --- |
| CH01 | Zentrum und Varianten unterscheiden | O01 | P15 | X01 | Nur Einstieg bis 2.c4; Antworten werden noch nicht vergleichend geprüft |
| CH02 | Abgelehntes Damengambit und Karlsbader Struktur | O02 | P01, P11 | X08 | Pläne werden benannt, aber nicht bis zur Durchführung und Gegenreaktion geübt |
| CH03 | Angenommenes Damengambit | O03 | P02, P14 | keine | Beide Zugfolgen münden in dieselbe Stellung; reguläres Spiel bleibt ungeübt |
| CH04 | Slawische Verteidigung | O04 | P03 | X05 | Erklärt a4 und Rückgewinn; endet vor dem eigentlichen Mittelspielplan |
| CH05 | Konkrete Gelegenheit statt Routinezug | O06, O09 | P05, P12, P13, P10 | X02, X07 | Gute lokale Mustergrenze, aber kein ausgearbeiteter Vergleich mit korrektem gegnerischem Aufbau |
| CH06 | Albin: Entwicklung, Bauernschach und Umwandlung | O05, O07, O08 | P04, P06, P07, P08, P09 | X03, X04, X06 | Taktische Lasker-Sequenz dominiert; der reguläre Aufbau O05 wird nicht geprüft |

Alle Kapitel- und Lernzielvoraussetzungen sind derzeit leer. Die Reihenfolge ist damit redaktionell angeordnet, jedoch nicht als inhaltliche Abhängigkeit modelliert. X01 verweist auf das Präfix von P01 statt auf den Kapitelpfad P15. Das ist legal und ausführbar, erschwert aber die eindeutige Zuordnung. Die ersten drei gemeinsamen Zugkanten sind O02 zugeordnet, auch wenn sie in CH01 das Lernziel O01 erklären.

## 3. Varianten- und Pfadverzeichnis

Notation: internationale SAN wie im Kurs (`N` Springer, `B` Läufer, `R` Turm, `Q` Dame). Die vollständigen SAN- und UCI-Folgen stehen im Inventar.

| Pfad | Variante / Unterfall | Entscheidender Abschnitt oder Endpunkt | Einordnung |
| --- | --- | --- | --- |
| P15 | Gemeinsamer Einstieg | 1.d4 d5 2.c4 | Orientierung, keine eigenständige Variante |
| P01 | QGD-Abtausch mit Nf3 | 3.Nc3 Nf6 4.cxd5 exd5; bis 10.O-O | Kernlinie; Karlsbader Struktur |
| P11 | Zugumstellung zu P01 | 1.d4 Nf6 2.c4 e6 3.Nc3 d5 | Gleiche Stellung nach sechs Halbzügen; keine zusätzliche strategische Variante |
| P02 | QGA mit 3.e3 und regulärer Entwicklung | 3.e3 Nf6 4.Bxc4 e6 5.Nf3 c5 6.O-O a6 | Positive Grundlinie |
| P14 | QGA mit 3.Nf3 und späterem e3 | 3.Nf3 Nf6 4.e3 e6 5.Bxc4 c5 6.O-O a6 | Gleiche Endstellung wie P02; eigene Zugreihenfolge |
| P03 | Slawisch mit ...dxc4, a4 und ...Bf5 | 3.Nf3 Nf6 4.Nc3 dxc4 5.a4 Bf5 6.e3 e6 7.Bxc4 | Positive Grundlinie |
| P04 | Albin mit Nf3 und Fianchetto | 3.dxe5 d4 4.Nf3 Nc6 5.g3 Nge7 6.Bg2 | Positive Grundlinie |
| P05 | QGA 3.e3, Festhalten am Bauern: ...Nc6 | 3...b5 4.a4 c6 5.axb5 cxb5 6.Qf3 Nc6; bis 8.Qa6 | Taktisches Lehrbeispiel mit ungünstigem schwarzem Aufbau |
| P12 | Derselbe QGA-Aufbau: ...a6 | Nach 6.Qf3 a6 7.Qxa8 Qc7 | Alternativer Verteidigungs-/Kompensationsfall zu P05 |
| P13 | Derselbe QGA-Aufbau: Gelegenheit verpasst | Statt 6.Qf3: 6.Nf3 e6 | Fehler-/Vergleichspfad E01 |
| P10 | QGA 3.e4: gesperrte Diagonale | 3.e4 b5 4.a4 c6 5.axb5 cxb5 6.Qf3 | Absichtlich nachteiliger Musterübertrag; keine positive 3.e4-Lektion |
| P06 | Albin, Lasker-Sequenz mit Springerumwandlung | 4.e3 Bb4+ 5.Bd2 dxe3 6.Bxb4 exf2+ 7.Ke2 fxg1=N+ | Taktische Lehrfolge; nicht durchgehend optimale Verteidigung |
| P07 | Albin: Korrektur des Materialgriffs | Nach 5...dxe3: 6.fxe3 | Korrekturpfad zu E02 |
| P08 | Albin: automatische Damenumwandlung | Statt 7...fxg1=N+: 7...fxg1=Q 8.Qxd8+ Kxd8 9.Rxg1 | Gegenbeispiel, keine schwarze Repertoireempfehlung |
| P09 | Albin: nach der Unterverwandlung aktiv bleiben | Nach 7...fxg1=N+ 8.Rxg1 Bg4+ 9.Ke1 Bxd1 | Reservierter Übungspfad; X06 |

**Zählregel:** 15 Pfade sind weder 15 unabhängige Eröffnungsvarianten noch 15 gleichwertige Repertoireempfehlungen. Fehler- und Gegenbeispielpfade bleiben eigene Prüfzeilen, weil auch für diese konkrete Erweiterungen erforderlich sind.

## 4. Gap-Matrix je bestehendem Pfad

Z = Zugfolgen, G = Grundidee, P = strategische Pläne, D = Bedrohungen, S = Bauernstrukturen, M = Modellpartien, T = Wissenstransfer.

| Pfad / konkreter Unterfall | Z | G | P | D | S | M | T | Befund / Erweiterungsbezug |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P15 – Einstieg | V | V | U | U | U | F | F | Antwortvergleich und Folgen für Zentrum/Läufer fehlen; CH01-A/B |
| P01 – Abtausch Nf3 | V | V | U | U | U | F | U | Minderheitsangriff nur als Plan; keine Ausführung, kein Reaktionstest; CH02-A/B/D |
| P11 – Abtausch-Zugumstellung | V | V | U | U | U | F | U | Gleiche Struktur demonstriert, Erkennung und Grenzen nicht geprüft; CH02-C |
| P02 – QGA 3.e3 | V | V | U | U | U | F | U | ...c5/...a6 erklärt, Umgang mit Spannung und Strukturwechsel nicht geübt; CH03-A/B/D |
| P14 – QGA 3.Nf3 | V | V | U | U | U | F | U | Gleiche Endstellung wie P02; eigenständige frühe ...a6-/...b5-Systeme fehlen; CH03-B/C |
| P03 – Slawisch ...Bf5 | V | V | U | U | U | F | U | a4 verstanden; e4-Aufbau, Läuferaktivität und schwarze Hebel nicht ausgearbeitet; CH04-A/B/C |
| P04 – Albin Nf3/g3 | V | V | U | U | U | F | F | Kein regulärer Mittelspielübergang und keine O05-Aufgabe; CH06-A |
| P05 – QGA ...Nc6 | V | V | U | V | U | F | U | Qf3-Motiv konkret; Überleitung nach Materialgewinn und Vergleich mit solider Verteidigung fehlen; CH05-A/B |
| P12 – QGA ...a6 | V | V | U | V | U | F | U | Kompensation wird genannt; selbstständiger Vergleich zu ...Nc6 fehlt; CH05-A |
| P13 – QGA 6.Nf3 | V | V | U | V | U | F | U | Verpasste Gelegenheit belegt; Reaktionstest ohne vorheriges Motivsignal fehlt; CH05-C |
| P10 – QGA 3.e4/Qf3 | V | V | U | V | U | F | U | Gutes Gegenbeispiel, aber kein sinnvoller positiver Ersatzplan; CH05-B und CH03-C |
| P06 – Albin Springerumwandlung | V | V | U | V | U | F | U | Bauernschach und Tempo erklärt; Trennung vom regulären Aufbau und Alternativreaktionen ausbauen; CH06-B/C |
| P07 – Albin 6.fxe3 | V | V | U | V | U | F | U | Unmittelbare Gefahr beseitigt; Entwicklung nach der Korrektur fehlt; CH06-B |
| P08 – Albin Damenumwandlung | V | V | U | V | U | F | U | Lokaler Tempounterschied vorhanden; neue unabhängige Umwandlungsstellung fehlt; CH06-C |
| P09 – Albin Bg4+ | V | V | U | V | U | F | U | Ein reservierter Nahtransfer; noch keine breite oder gemessene Transferabdeckung; CH06-C |

Die U-Wertung der Strukturen berücksichtigt, dass es drei Rohdatensätze und Strukturhinweise im Text gibt. Die separate Struktursektion wird jedoch weder als eigenes Lernobjekt validiert noch über den Kurskapitel-Endpunkt ausgegeben. BS01 trägt zudem `review_status=pending`. Die vorhandenen taktischen D-Wertungen gelten jeweils nur für die konkret dargestellte Folge.

### Benannte, aber noch nicht als positive Lektion vorhandene Varianten

| Variante / System | Aktueller Kursstand | Wissenslücke | Verfügbare Quelle und Grenze | Entscheidung für Folgearbeiten |
| --- | --- | --- | --- | --- |
| Abtausch mit Ne2/f3/e4 | Im Kapiteltext erwähnt; kein Pfad | Z F; G/P U; D/S/M/T F | T01; N02 PDF 9–11 bietet Einordnung, Hauptunterkapitel erst ab Buchseite 41 | CH02-B: eigener Vergleichsaufbau, vor neuen Repertoirebehauptungen konkret prüfen |
| QGA 3.e3 e5 | Nur allgemeine Erwähnung von Gegenspiel | Z/G/P/D/S/M/T F für diese Antwort | T04; N03 PDF 13–17 tatsächlich vorhanden | CH03-C: eigenständig von der ...Nf6-Grundlinie abgrenzen |
| QGA 3.e4 e5 | 3.e4 erwähnt; keine positive Linie | Z F; G U; P/D/S/M/T F | T01/T04; N03 nennt zentrale Systeme überwiegend nur im Inhaltsverzeichnis | CH03-C: positive Linie und Antwortvergleich recherchieren/prüfen |
| QGA 3.e4 Nc6 | Kein positiver Pfad | Z F; G U; P/D/S/M/T F | T01/T04; N01 erwähnt die Richtung, vollständiges Unterkapitel fehlt im Auszug | Erweiterungsbedarf CH03-C, keine vorhandene Theorieabdeckung behaupten |
| QGA 3.e4 Nf6 | Kein positiver Pfad | Z F; G U; P/D/S/M/T F | T04; N01 erwähnt die Richtung, zeigt im Auszug andere konkrete Partien | Erweiterungsbedarf CH03-C |
| QGA 3.e4 b5 mit sinnvoller Fortsetzung | P10 zeigt nur den nachteiligen Qf3-Transfer | Z/G/P/D/S U; M/T F für den positiven Aufbau | N01 PDF 5–13: 6.Nc3 und Modellpartien tatsächlich vorhanden | Positive Alternative zu P10, verbunden mit CH05-B |
| QGA mit frühem 3...a6 / ...b5 | P14 erreicht ...a6 erst im 6. Zug | Z/G/P/D/S/M/T F für das frühe System | T03; N03 PDF 3–4 nur Inhaltsübersicht, PDF 5–8 illustrative Einleitung | Nicht mit P14 gleichsetzen; optionaler eigener Ast |
| QGA frühes Nc3 | Keine eigene Lektion | Alle sieben Dimensionen F | N03 PDF 4: Kapitelüberschrift; entsprechendes Lehrkapitel nicht enthalten | Zunächst Umfang festlegen und Fachmaterial erschließen |
| QGA Rubinstein-System | Keine eigene Lektion | Alle sieben Dimensionen F | N03 PDF 4: Kapitelüberschrift; entsprechendes Lehrkapitel nicht enthalten | Eigener Ausbauast nach Quellenerschließung |
| QGA Zaltsman-System | Nur der oben separat bewertete 3.e4/...b5-Gegenbeispielfall P10 | Positive Fortsetzung U; vollständiger Systemkurs F | N03 PDF 4 nennt das Kapitel; N01 liefert ausgewählte positive ...b5-Beispiele | Mit dem positiven 3.e4/...b5-Ausbau koordinieren, nicht doppelt zählen |
| Slawisch 6.Ne5 | Kein Ast nach 5...Bf5 | Alle sieben Dimensionen F | N05 PDF 6–10, Buchseiten 127–131 | Optionale Vertiefung CH04-D; vom aktuellen 6.e3-Aufbau trennen |
| Slawisch 5...Na6 | Kein Ast | Alle sieben Dimensionen F | N05 PDF 13–15, Buchseiten 134–136 | Optionale Vertiefung CH04-D |
| Slawische Abtauschvariante | Kein Pfad | Alle sieben Dimensionen F | N04 nur Inhaltsverzeichnis, Kapitel ab Buchseite 65 nicht vorhanden | Eigene Lektion erst nach Quellenerschließung |
| Halbslawisch / Meraner | Explizit aus dem Pilotumfang ausgeschlossen | Alle sieben Dimensionen F | N05/N07 überwiegend Inhaltsverzeichnisse | Ausbauoption; keine Lücke der zugesagten begrenzten Kernlinie |
| Botwinnik-System | Kein Pfad | Alle sieben Dimensionen F | N04 Inhaltsübersicht; entsprechendes Lehrkapitel nicht enthalten | Eigene Ausbauentscheidung, nicht aus P03 ableiten |
| Moskauer Variante | Kein Pfad | Alle sieben Dimensionen F | N04 Inhaltsübersicht; entsprechendes Lehrkapitel nicht enthalten | Eigene Ausbauentscheidung; genaue Zugfolge und Benennung abgleichen |
| Anti-Meraner Systeme | Kein Pfad | Alle sieben Dimensionen F | N07 nennt einschlägige Literatur; kein entsprechendes Lehrkapitel im Auszug | Zusätzliche Quellenerschließung erforderlich |
| Tarrasch | Explizit ausgeschlossen | Alle sieben Dimensionen F | T02 kurze Einführung; N01/N04/N05/N07 listen Kapitel | Neue Lektion mit eigenem Struktur- und Planprofil erforderlich |
| Halb-Tarrasch | Explizit ausgeschlossen | Alle sieben Dimensionen F | N04/N05/N07 Inhaltsübersichten | Neue Lektion; nicht als Karlsbader Struktur behandeln |
| Orthodoxes QGD ohne frühen Abtausch | Kein eigener positiver Pfad | Alle sieben Dimensionen F | T01 erklärt einen klassischen Aufbau | Eigenständige Grundlinie vor weiteren Untervarianten sinnvoll |
| Tartakower | Explizit ausgeschlossen | Alle sieben Dimensionen F | T01 Aufbau mit ...b6/...Bb7; N04 Kapitelübersicht | Optionaler QGD-Ast; Quelle vor Übernahme konkret zuordnen |
| Lasker-Verteidigung im QGD | Explizit ausgeschlossen | Alle sieben Dimensionen F | T01 erwähnt; N04 Inhaltsübersicht | Eigene Lektion; nicht mit der Albin-Lasker-Falle verwechseln |
| Ragosin | Explizit ausgeschlossen | Alle sieben Dimensionen F | T01/T02 erwähnen; N04 Kapitelübersicht | Eigener Ast und konkrete Fesselungs-/Strukturfragen |
| Wiener Variante | Explizit ausgeschlossen | Alle sieben Dimensionen F | T01 erwähnt; N02/N04 Inhaltsübersicht | Zugfolge genau bestimmen; keine Gleichsetzung mit QGA |
| Cambridge-Springs | Kein Pfad | Alle sieben Dimensionen F | N02/N04 Inhaltsübersicht | Ausbauoption, Lehrkapitel im Auszug nicht vorhanden |
| Westphalia-Variante | Kein Pfad | Alle sieben Dimensionen F | N04 Inhaltsübersicht | Optionaler Ast, zuerst Quellenerschließung |
| Capablanca-Variante | Kein Pfad | Alle sieben Dimensionen F | N04 Inhaltsübersicht | Optionaler Ast, zuerst Quellenerschließung |
| Anti-Tartakower | Kein Pfad | Alle sieben Dimensionen F | N04 Inhaltsübersicht | Optionaler Ast, zuerst Quellenerschließung |
| Chigorin | Explizit ausgeschlossen | Alle sieben Dimensionen F | T02 kurze konkrete Einführung; N01/N05/N07 Inhaltsübersichten | Optionale eigene Lektion; keine Bauernstruktur aus QGD voraussetzen |
| Seltene Antwort 2...c5 | Kein Pfad | Alle sieben Dimensionen F | N07 PDF 10–15; N04 PDF 14–15 tatsächlich vorhandene Einführungen | Optionale Orientierung nach den Kernvarianten |
| Seltene Antwort 2...Bf5 | Kein Pfad | Alle sieben Dimensionen F | N07 PDF 16–21; N04 PDF 12–14 tatsächlich vorhandene Einführungen | Optionale Orientierung nach den Kernvarianten |
| Katalanisch | Kein Kursbestandteil | Alle sieben Dimensionen F | T01 Einführung; N02 Inhaltsübersicht | Angrenzendes Repertoirethema, gesonderter Umfang |

Ein fehlender Ausbauast ist **keine rückwirkende Fehlerbewertung des ausdrücklich begrenzten Pilotkurses**. Für eine umfassendere Damengambitausbildung bleibt er dennoch zu planen. Damengambitfremde Damenbauernsysteme aus N06 begründen keine zusätzlichen Pflichtlektionen dieses Kurses.

## 5. Strategische Wissensübersicht und Gemeinsamkeiten

| Mechanik | Vorhandene Belege im Kurs | Fehlende Ausarbeitung / Grenze des Transfers |
| --- | --- | --- |
| Zentralspannung statt sofortigem Bauernrückgewinn | CH01; P02/P14; Hinweise in P03 | Entscheidungskette: Was droht konkret? Entwicklung, Spannung halten oder auflösen? Je eine positive und negative Vergleichsstellung |
| Bauernstütze b5 mit a4 angreifen | P05/P12/P13 und P03; X05 | QGA-Fehleraufbau und reguläre slawische Stellung nebeneinander erklären. ...b5 ist nach geeigneter Entwicklung nicht generell falsch |
| Schwarzer Hebel ...c5 gegen d4 | P02/P14; BS02; T03 | Voraussetzungen, weiße Antworten und tatsächlicher Übergang in Isolani/symmetrische Struktur fehlen; aus bloßer Eröffnungsbezeichnung keine Struktur ableiten |
| Läufer c8 und Zeitpunkt von ...e6 | CH01/CH04; P01 gegenüber P03 | Expliziter Vergleich: eingeschlossener Läufer, Entwicklung vor die Kette, verbleibende Felder und gegnerische Reaktion |
| Karlsbader Minderheitsangriff | CH02, BS01, X08 | Vorbereitung, Zielschwäche, schwarze Abwehr, Zentral-/Königsflügelreaktion und Abbruchbedingungen fehlen als nachspielbare Sequenzen; kein allgemeiner Damengambit-Flügelplan |
| Ne2/f3/e4 gegenüber Nf3 | CH02 und C04 | Zwei legale Aufbauten mit unterschiedlichen Voraussetzungen und Entscheidungsfrage; der Plan darf nicht aus dem Namen „Karlsbad“ automatisch folgen |
| Isolani: Aktivität gegenüber statischer Schwäche | CH03 erwähnt Entstehung erst nach Abtausch; CT03/CT05 | Tatsächliche Entstehungsstellung, Figurenaufstellung, Durchbruch, Blockade und Vereinfachung aus beiden Perspektiven fehlen |
| Hängende Bauern und Strukturwechsel | CT05, Titelhinweis aus T05 | Kein eigener Strukturdatensatz, keine Unterrichtsstellung, keine Übung. N04 PDF 7–10 bietet Grundlagen, aber keine fertige Kurszuordnung |
| Forcierte Tempi vor Materialgewinn | P06/P07/P08/P09; X03/X04/X06 | Bereits mehrere lokale Beispiele. Ergänzung um ein anderes Motiv und unabhängige Stellung erforderlich, bevor breiter Transfer behauptet werden kann |
| Linienöffnung nur bei freiem Strahl | P05 gegenüber P10; X02/X07 | Mustergrenze vorhanden; positiver Plan im 3.e4-Fall und Vergleich mit normalem schwarzem Spiel fehlen |

Die Quellen stützen das Lernen über **Struktur, Figurenaufstellung, Planbedingungen und konkrete gegnerische Antworten**. Sie stützen keine Regel, nach der alle Damengambitvarianten auf derselben Flanke gespielt werden. N04 behandelt verschiedene Strukturtypen ausdrücklich getrennt; N05 zeigt innerhalb Slawisch unterschiedliche Zentral- und Flügelreaktionen. Diese Unterschiede müssen Lerngegenstand werden.

## 6. Übungskatalog

| ID | Lektion / Ziel | Typ | Geprüfter Inhalt / hinterlegte Antwort | Klassifikation | Fehlende Ergänzung |
| --- | --- | --- | --- | --- | --- |
| X01 | CH01 / O01 | Einfachauswahl | Hauptzweck von 2.c4 | Grundidee, Originalstellung | Antworten ...e6/...dxc4/...c6/...e5 unterscheiden und begründen |
| X02 | CH05 / O06 | Zug | Qf3 im offenen Diagonalaufbau | Taktik, Originalstellung | Neue Stellung ohne vorgegebenes Motiv; schwarze Verteidigung vergleichen |
| X03 | CH06 / O07 | Zug | fxe3 statt Bxb4 | Gefahrenabwehr, Originalstellung | Anschlussentwicklung und Gegenbeispiel zu einem ungefährlichen Materialgewinn |
| X04 | CH06 / O07 | Zug für Schwarz | fxg1=N+ | Umwandlung/Tempo, Originalstellung | Andere Umwandlungsstellung, in der die Dame richtig ist |
| X05 | CH04 / O04 | Einfachauswahl | Zweck von a4 gegen die Stütze b5 | Lokale Zugidee, Originalstellung | Anschließender Plan und gegnerischer Hebel |
| X06 | CH06 / O08 | Zug für Schwarz | Bg4+ nach Rxg1 | Reservierter Nahtransfer, gleiche Motivfamilie | Neues Motiv / andere Struktur; bislang keine gemessene Transferwirkung |
| X07 | CH05 / O09 | Einfachauswahl | e4 blockiert Qf3–a8 | Gegenbeispiel zu X02 | Tragfähiger eigener Plan statt bloßer Ablehnung von Qf3 |
| X08 | CH02 / O02 | Mehrfachauswahl | Bedingte Pläne in der Karlsbader Stellung | Planwissen, Originalstellung | Konkrete Planausführung, Abwehr und unbekannte Vergleichsstellung |

**Verteilung:** CH01 1, CH02 1, CH03 0, CH04 1, CH05 2, CH06 3. O03 und O05 besitzen keine direkt zugeordnete Übung. Es gibt sechs `original`-Aufgaben, eine `near_transfer`-Aufgabe und ein `counterexample`. Die vier Zugaufgaben X02/X03/X04/X06 betreffen taktische Gelegenheiten bzw. Gefahren; reguläre strategische Zugentscheidungen werden nicht als Zugaufgabe geprüft.

Alle acht Aufgaben haben drei Hinweise und eine Erklärung. Auswahlaufgaben werden über exakte Antwortmengen bewertet; Zugaufgaben akzeptieren hinterlegte Lösungen und prüfen andere legale Antworten bei Bedarf mit der Engine. Hinweise, Theorieexposition und frühere Versuche werden berücksichtigt. Aufgaben werden als selbstständiger Modulmodus nacheinander angeboten. Es fehlt eine ausgewogene Folge aus Orientierung, Planwahl, gegnerischer Absicht, Strukturentscheidung, Anwendung und Transfer **pro Variante**.

## 7. Technische Bestandsaufnahme

| Bereich / Codebeleg | Vorhanden | Konkreter Erweiterungsbedarf |
| --- | --- | --- |
| `knowledge_schema.py`: Module, Chapter, Objective, Path, Move | Versioniertes Modul mit Kapiteln, Lernzielen, Pfadgraph und acht Erklärungsfeldern je Halbzug | Eigenständige Variantenidentität und Abdeckung je Wissensdimension; Varianten sind heute nur indirekt durch Pfad/Begründung benannt |
| `Source`, `Claim` | Quellen mit Fundstelle/Rolle/Nutzung; Aussagen mit Quellenverweisen; Züge und Aufgaben referenzieren Aussagen | Neue PDF-Fundstellen gezielt auf einzelne Pläne und Aufgaben beziehen; vorhandene breite CT-Verweise präzisieren |
| `structures: list[dict]` | Drei Rohdatensätze werden gespeichert | Typisierter Vertrag, Referenzprüfung, geprüfter Status, Figurenfelder/Hebel/Gegenspiel sowie eigene Anzeige. `compile_package` verarbeitet Strukturen nicht |
| Strategische Inhalte in `Move` | `purpose`, `attention`, `counterplay`, `alternatives`, `why_now`, `typical_error`, `rule`, `change` sind gefüllt | Kein eigener Plan mit Voraussetzungen, Ziel, Durchführung, gegnerischer Reaktion und Abbruchbedingung. Bei 75 von 95 Kanten ist `alternatives` derselbe allgemeine Text; bei 86 ist `typical_error` nur ein allgemeiner Verweis |
| `Exercise` und `knowledge_learning.py` | Zug, Einfach-/Mehrfachauswahl ausführbar; `opponent_response` wird wie eine einzelne Zugantwort geprüft | `plan` und `multi_move` im Schema benennbar, aber durch Publikationsprüfung gesperrt. Keine ausgeführte mehrzügige Entscheidungs-/Begründungsprüfung |
| `transfer`, `family` | Original/Nahtransfer/Gegenbeispiel und Motivfamilien; Schutz vor offen gezeigten Transferstellungen | Kein expliziter Vergleich zweier Varianten mit unveränderter Mechanik und veränderter Voraussetzung; Transferwirkung `not_measured` |
| `knowledge_api.py:exercise_help`, `training.py:threats`, `Training.tsx` | Bedrohungspfeile bei Zugübungen; legale unmittelbare gegnerische Schläge und aktuelle Schachgebote; Lösungspfeil nach Auswertung | Keine redaktionell verankerte mehrzügige Drohung/Planvisualisierung. Theoriebrett und Auswahlfragen verwenden `TheoryBoard` ohne diese Pfeile. Kein vollständiger Drohungsdetektor |
| Kursansicht `OpeningKnowledge.tsx`, Kapitel-API | Kapiteltext, Variantenwahl, Brett, Halbzugerklärungen, Quellen, Stockfish-Verknüpfung | Keine eigenen Struktur-/Plan-/Modellpartien-/Vergleichsbereiche; API liefert die separate Struktursektion nicht aus |
| `knowledge_progress.py` | Wiederaufnahme und Bearbeitungsfortschritt pro Inhaltsversion | Kapitel gilt nach einem vollständig gelesenen Pfad als bearbeitet. Kein Beherrschungsnachweis je Variante/Wissensdimension |
| Redaktion / `knowledge.py`, Worker | Importadapter, Legalitäts-/Referenzprüfung, Engineauftrag, Review, Veröffentlichung, Rückzug, Audit | Bestehende Publikationsschwellen gelten global für das Modul. `editorial_gaps=[]` beweist keine vollständige strategische Abdeckung je Variante |
| Eigene Partien / `knowledge_recommendations.py`, `personal_lessons.py` | Versionierte Empfehlungen und persönliche Lernpläne auf Basis belegter vorhandener Inhalte | Fehlende Lehrinhalte entstehen dadurch nicht. Keine automatische fachliche Vervollständigung oder Veröffentlichung neuer Theorie |
| S7-Wiederholung | Separater Studienbetrieb vorhanden | Modulübungen sind noch nicht als vollständiger Wiederholungszyklus des S7-Schedulers integriert; keine Beherrschungsbehauptung aus einfachem Abschluss |

### Daten- und Dokumentationsabweichungen

| Kennung | Tatsächlicher Befund | Auswirkung / erforderliche Korrektur |
| --- | --- | --- |
| TECH-01 | `coverage.path_count=13`, tatsächlich 15; `unique_positions=90`, tatsächlich 94; `unique_annotated_moves=90`, tatsächlich 95; `halfmove_occurrences=186`, tatsächlich 201 | Abdeckungszahlen künftig aus dem Graphen erzeugen; korrigierte Inhaltsfassung versionieren |
| TECH-02 | `coverage.engine_search_count=246` stammt aus der historischen Recherche; Freigabe 0.2.2 dokumentiert 211 Vergleiche und 325 Suchkontexte | Historische Rechercheevidenz und aktuellen Freigabelauf explizit trennen; nicht als gleichartige Zähler vergleichen |
| TECH-03 | `coverage.validation_status` beschreibt noch ausstehendes Review, obwohl Systemfreigabe existiert; BS01 ist separat `pending` | Herkunft und Bedeutung jedes Statusfelds festlegen. Systemfreigabe ersetzt keine bislang nicht ausgeführte Strukturprüfung |
| TECH-04 | `backend/data/knowledge/README.md` beschreibt weiterhin 0.2.1 als aktuellen Pilot | Einstieg auf 0.2.2 und AP01 verweisen; Versionshistorie erhalten |
| TECH-05 | Keine Abdeckungsmatrix, keine fachliche Varianten-ID im Vertrag | Strukturierte Variante–Lektion–Lernziel–Übung–Quelle-Zuordnung für Erweiterungen ergänzen |
| TECH-06 | Gemeinsame Einstiegskanten gehören O02, CH01-Ziel ist O01; X01 verweist auf P01 statt P15 | Mehrfach verwendbare Grundlagenziele bzw. kontextabhängige Lernzielzuordnung klären; keine bestehende Legalitätsstörung |

Die genannten Werte wurden für AP01 erhoben. Die unveränderliche Importfassung, ihre Freigabe und die Nutzerdaten wurden dabei nicht verändert.

## 8. Quellenverzeichnis und Quellen-Gaps

### 8.1 Bereits im Kurs verknüpfte Quellen

Die vollständigen URLs, Fundstellen und Nutzungsvermerke stehen im Inventar und im Kurs. Die folgende Bestandsaufnahme übernimmt deren dokumentierten Zugriffsstand vom 1. Dezember; die damaligen Webzugriffe wurden für AP01 nicht erneut ausgeführt.

| ID | Quelle | Rolle / Verwendung im Kurs | Grenze |
| --- | --- | --- | --- |
| S01 | Lokaler Startkatalog `starter-1.0.0.json` | Katalog: Damengambit, QGD, QGA, Slawisch | Identifikation, kein Strategiekurs |
| S02 | Andrew Martin: „Your Questions Answered“ | Analyse zum Minderheitsangriff; C03 | Begrenzter Artikel, keine vollständige Abtauschtheorie |
| S03 | Chess.com: „Slav Defense“ | Hauptlinie und Läuferentwicklung; C09 | P03, keine vollständige Slawischabdeckung |
| S04 | Chess.com: „Queen's Gambit Accepted“ | Grundstellung und Figurenspiel; BS02 | Kein eigenständiger Isolani-Lernpfad |
| S05 | Chess.com: „Albin Countergambit“ | d4-Keil/Fianchetto; BS03 | Kein vollständiges schwarzes Repertoire |
| S06 | Rustam Kasimdzhanov / ChessBase: Albin-Auszug | Lasker-Sequenz; C06/C07 | Verlagsauszug, kein vollständiger Kurszugriff |
| S07 | Eigene historische Legalitäts-/Engineprüfung | Prüfbeleg für konkrete Stellungen | Keine externe Strategiequelle; aktuelle Freigabe separat |
| S08 | Chess.com: „Carlsbad Pawn Structure“ | Definition/Struktur; BS01 | Strukturhinweis ersetzt keine Durchführung |
| S09 | Chess.com: „QGA: Old Variation“ | Katalogreferenz zu 3.e3 | Zugfolge, kein eigener Planbeleg |
| S10 | Chess.com: „Queen's Gambit“ | Ausgangsstellung/Antworten; C01 | Allgemeiner Einstieg |
| S11 | lichess-org/chess-openings | Katalog-/Lizenzreferenz | Vollständiger externer ECO-Abgleich nicht durchgeführt |
| T01 | `Das Damengambit Schacheröffnungen erklärt.md` | Abtausch, Nf3/Ne2, Hebel; CT01 | Originalvideo/Sprecher/Zeitmarken nicht dokumentiert |
| T02 | `How To Play The Queen's Gambit.md` | Grundlagen und Voraussetzungen; CT02 | Kurze weitere Varianten; keine vollständige Repertoiregrundlage |
| T03 | `Queen's Gambit Accepted - Mainlines with 3.Nf3, Plans & Strategies.md` | e5-Kontrolle, ...c5, ...a6, Isolani; CT03 | Bisher nur begrenzte Übernahme, insbesondere P14 |
| T04 | `Queen's Gambit Accepted - Mainlines without 3.Nf3.md` | e3/e4 und Gegenspiel; CT04 | Positive 3.e4- und frühe ...e5-Linien fehlen im Kurs |
| T05 | `Queen’s Gambit - Basic Ideas, Plans & Strategies.md` | Zentrum, Läufer c8, Isolani/hängende Bauern; CT05 | Strukturthemen überwiegend erwähnt, nicht als Lektionen ausgearbeitet |

Die fünf Transkripte sind bereits über Dateihash und Textanker im [Transkriptabgleich](Transkript_Abgleich_0.2.2.json) dokumentiert. Alle bestehen aus einer Textzeile; zur präzisen Wiederauffindbarkeit sind Zeichenposition und Suchanker geeigneter als eine scheinbar genaue Zeilennummer. ASR-Notation und pauschale Wertungen müssen weiter stellungsbezogen geprüft werden.

### 8.2 Neue PDFs im Damengambitordner

**N01–N07 sind AP01-Inventarkennungen, noch keine Kurs-Quellen-IDs.** PDF-Seiten zählen ab 1 innerhalb der vorliegenden Datei. Buchseiten sind die aufgedruckten Seiten und können abweichen. Sechs Dateien besitzen auslesbaren Text. N02 ist ein Bild-PDF; Titel, Impressum, Inhaltsübersichten und ausgewählte Inhaltsseiten wurden visuell geprüft. OCR war lokal nicht erfolgreich. Keine PDF-Zugfolge wurde in AP01 in den Kurs importiert oder neu enginegeprüft.

| ID / Datei | Verifiziertes Werk | Tatsächlich verfügbar | Relevanz und nächste Verwendung |
| --- | --- | --- | --- |
| N01 · [7987.pdf](7987.pdf), 16 S. | Damian Lemos: *Opening Repertoire: The Queen’s Gambit*; Vorwort Juli 2019 | PDF 1–4 Titelei/Übersicht; PDF 5–16 Buchseiten 134–145 zum QGA 3.e4. Partien 33–35 vollständig, Partie 36 beginnt nur | CH03/CH05: positiver 3.e4-Aufbau gegen ...b5, Aktivität statt reflexartigem Rückgewinn. Andere Kapitel stehen nur im Inhaltsverzeichnis |
| N02 · [QGD.pdf](QGD.pdf), 26 S. | Luis Rodi: *The Modernized Queen’s Gambit Declined – A Dynamic Repertoire for Black*, Thinkers Publishing, 2024; ISBN 9789464201970 | Bildauszug bis Buchseite 26; visuell geprüft u. a. PDF 1–7, 9–11, 17–18, 26. Beginn des Abtauschkapitels, Unterübersicht auf S. 18; viele Hauptunterkapitel erst ab S. 29/34/41 | CH02: schwarze Perspektive und anderer Aufbau mit ...c6/...Bd6. Nicht ungeprüft mit P01 (...Be7) verschmelzen. Hauptkapitel/ausgewählte Partien ab S. 65 nicht vorhanden |
| N03 · [QGA.pdf](QGA.pdf), 17 S. | Max Dlugy: *The Queen’s Gambit Accepted – A Modern Counterattack in an Ancient Opening*, 2. Auflage, Russell Enterprises, 2024 | PDF 1–12 Titelei/Einleitung mit Partiebeispielen; PDF 13–17 Kapitel „The Quiet Line 3.e3 e5“, Buchseiten 79–83 | CH03: konkretes frühes ...e5, schwarze aktive Verteidigung. Zentralvarianten, Rubinstein/Zaltsman und weitere Systeme überwiegend nur im Inhaltsverzeichnis |
| N04 · [Queens-gambit.pdf](Queens-gambit.pdf), 15 S. | Jerzy Konikowski / Uwe Bekemann: *Openings – The Queen’s Gambit: read – understand – play*, JBV | PDF 3–4 Inhaltsübersicht; PDF 7–10 Buchseiten 10–13 Strukturlehre; PDF 11–15 Beginn der Einführung, Buchseiten 14–18 | CH01/02/03 und gemeinsame Struktureinheit: Isolani, hängende Bauern, Karlsbad; Einordnung seltener Antworten. Die 18 aufgeführten Variantenkapitel sind nicht enthalten. Erscheinungsjahr aus Titelei nicht sicher belegt |
| N05 · [lomarqg.pdf](lomarqg.pdf), 15 S. | Andrew Martin: *First Steps: The Queen’s Gambit*, Everyman; Einleitung November 2016 | PDF 5–15 Kapitel Slawisch, Buchseiten 126–136. Partien 37–39 einschließlich Ende vorhanden | CH04: direkter Anschluss an P03 mit 6.e3; Vergleich zu 6.Ne5 und 5...Na6. Figurenaktivität und zentrale Hebel mit vollständigen Partiebeispielen |
| N06 · [preview-openings-queen-s-pawn-games.pdf](preview-openings-queen-s-pawn-games.pdf), 22 S. | Jerzy Konikowski / Uwe Bekemann: *Openings – Queen’s Pawn Games: read – understand – play*, JBV | Vorwort/Einführung, Trompowsky-Kapitel und Beginn einer Untervariante; Buchseiten 14–25 im Kapitelteil | Didaktische Orientierung: Zugzweck und Zeitpunkt erklären. Inhaltlich überwiegend Systeme ohne frühes c4; keine direkte Quelle für fehlende Damengambit-Hauptlinien. Erscheinungsjahr aus Titelei nicht sicher belegt |
| N07 · [tom1_preliminary_contents.pdf](tom1_preliminary_contents.pdf), 21 S. | Alexei Kornev: *A Practical White Repertoire with 1.d4 and 2.c4*, Bd. 1: *The Complete Queen’s Gambit*, Chess Stars, 2013 | PDF 5–6 Inhaltsübersicht; PDF 9–21 tatsächlicher Text zu seltenen Antworten 2...c5 und 2...Bf5, Buchseiten 9–21 | Variantenlandkarte und optionale seltene Antworten. Tarrasch/QGA/Slawisch/Abtausch sind als Kapitel verzeichnet, im vorliegenden Auszug jedoch nicht ausgearbeitet |

Bibliografische Autorennamen stammen aus Titelei/Impressum, nicht aus technisch irreführenden Metadaten wie „Byron“, „Hanon Russell“ oder „DAN KNIGHT“. Die Dateinamen sind keine hinreichende Inhaltsbeschreibung. Bei N01 trägt der laufende Seitenkopf teilweise „The Chigorin Defence“, obwohl der tatsächliche Inhalt QGA 3.e4 behandelt; für die Zuordnung gelten Zugfolge und Kapitelinhalt.

**Quellenintegration:** Keine der sieben Dateien steht in `sources` oder in einem Quellenverweis der Kursfassung 0.2.2. Vor einer Übernahme sind genaue Fundstellen, eigenständig formulierte Aussagen, konkrete Stellung, Nutzung und fachliche Prüfung zu dokumentieren. Eine vorhandene private Datei oder Leseprobe begründet keine pauschale Erlaubnis zur Übernahme von Buchkommentaren und Diagrammen. Die Bestandsaufnahme selbst übernimmt keine solchen Inhalte.

### 8.3 Weitere Dateien und Modellpartienkandidaten

`Damengambit_Recherche.md`, `Damengambit.draft.json`, `Damengambit_Varianten.pgn`, Prüfprotokolle und das ZIP-Recherchepaket dokumentieren die historische Fassung 0.1.0. Das ZIP enthält sechs Dateien dieses Recherchepakets; es ist keine zusätzliche unabhängige Theoriequelle. Die drei Importfassungen 0.2.0/0.2.1/0.2.2 sind Versionen desselben Moduls und werden nicht als drei Kurse gezählt. Das im Projektstamm vorhandene Rozman-PDF und die separat vorbereiteten „How to Win“-Module gehören nicht zum neuen PDF-Bestand des Damengambitordners und sind nicht als Inhalte dieses Kurses angerechnet.

| Kandidat, noch nicht im Kurs | Tatsächliche Fundstelle | Passende Erweiterung / Grenze |
| --- | --- | --- |
| Gofshtein–Sadler, Ischia 1996 | N05 PDF 10–13, Buchseiten 131–134; Partie 38 | CH04: beginnt mit dem P03-Aufbau und zeigt beide Pläne bis zum Partieende |
| Parligras–Solak, Kragujevac 2016 | N05 PDF 6–10, Buchseiten 127–131; Partie 37 | Slawisch 6.Ne5, Läuferaktivität/Zentralhebel; eigener Ast erforderlich |
| Berkes–Zhang, Taiyuan 2006 | N05 PDF 13–15, Buchseiten 134–136; Partie 39 | Slawisch 5...Na6; Fortgeschrittenenvergleich |
| Ponomariov–Sokolov, Zafra 2007 | N01 PDF 6–10, Buchseiten 135–139; Partie 33 | CH03/CH05: positive Fortsetzung des 3.e4/...b5-Aufbaus |
| Wagner–Smeets, Deutsche Liga 2018 | N01 PDF 10–13, Buchseiten 139–142; Partie 34 | Derselbe Strukturkomplex, andere Verteidigung |
| Dlugy–Barua, Embalse 1981 | N03 PDF 5–7 | Schwarze Aktivität im QGA; Einleitungsbeispiel, nicht dieselbe Zugfolge wie P02 |

Die Fundstellen enthalten benannte Partien, keine bereits importierten Modellpartien. Vor Verwendung sind die Hauptzüge legal zu erfassen, Metadaten und thematische Passung zu prüfen sowie eigene Lehrkommentare zu schreiben. Für die Abtausch-Kernlinie und den regulären Albin-Aufbau liegt hier noch keine konkret ausgewählte vollständige Modellpartie vor.

## 9. Konkrete Erweiterungsliste je bestehender Lektion

Prioritäten: **P0** = Datenkonsistenz/Zuordnung; **P1** = bestehende Lektion didaktisch vervollständigen; **P2** = zusätzlicher Variantenumfang. Die Zahlen bei neuen Aufgaben sind vorgeschlagene Mindestabnahmen für Folgearbeiten, keine behaupteten wissenschaftlichen Schwellenwerte.

### CH01 – Zentrum und Varianten unterscheiden

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH01-A | P1 | Vier Antwortkarten zu ...e6, ...dxc4, ...c6, ...e5 mit Zentralwirkung, Figurenfolge und gegnerischer Absicht | Jede Karte nennt eine eigene und eine gegnerische Idee sowie die verknüpfte Folgelektion CH02/03/04/06; C01, T01/T05, N04 Einführung |
| CH01-B | P1 | Vergleichsübung statt bloßer Wiederholung des Zwecks von c4 | Mindestens zwei neue Aufgaben: Antwort anhand Stellung erkennen; passende nächste Prüffrage wählen. X01 bleibt erhalten |
| CH01-C | P1 | Einheitliche Entscheidungsroutine an einem Beispiel erklären | Anwenden von: unmittelbare Gefahr → Zentrum/Entwicklung → Kandidat → gegnerische Antwort; mindestens ein Gegenbeispiel gegen automatischen Bauernrückgewinn |
| CH01-D | P0 | Einstieg und Lernzielzuordnung bereinigen | P15/X01/O01 sind nachvollziehbar verknüpft; gemeinsame Einstiegskanten nicht ohne Erklärung ausschließlich Karlsbad-Ziel O02 zugeordnet; TECH-06 |

### CH02 – Abgelehntes Damengambit und Karlsbader Struktur

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH02-A | P1 | P01 über die reine Entwicklungsstellung hinaus als Planlektion ausbauen | Eine legal geprüfte Lehrsequenz zeigt Vorbereitung und Ziel des Minderheitsangriffs; eine zweite schwarze Reaktion erklärt, wann anzupassen ist. Quelle S02/S08, N04 PDF 10 |
| CH02-B | P1 | Nf3 und Ne2/f3/e4 als bedingte Alternativen vergleichen | Zwei getrennte legale Aufbauten; je Voraussetzungen, Ziel, Risiko und Abbruchbedingung. Mindestens eine Frage verhindert blinden Plantransfer. T01/C04; N02 Einführung als Gegenperspektive |
| CH02-C | P1 | P11 als Zugumstellung prüfen, nicht als weitere unabhängige Theorie zählen | Eine Erkennungsaufgabe mit gleicher Stellung bei anderer Reihenfolge und ein abweichender Vergleich; Rochade-/Zugrecht berücksichtigen |
| CH02-D | P1 | Strukturiertes Karlsbad-Profil und Anwendungsaufgaben ergänzen | BS01 fachlich prüfen und anzeigen; Zielschwäche, offene Linien, Figurenfelder, Hebel und Gegenspiel beider Seiten. Zusätzlich zu X08 mindestens eine Plan-, eine Gegenplan- und eine Vergleichsaufgabe |
| CH02-E | P1 | Vollständige Modellpartie auswählen und auf P01 beziehen | Mindestens drei eigene Entscheidungskommentare: Planbeginn, gegnerische Reaktion, Strukturwechsel. Passende Partie muss noch recherchiert werden; N02 listet Partien erst ab nicht enthaltener Buchseite 65 |
| CH02-F | P2 | Zusätzlichen schwarzen Aufbau ...c6/...Bd6 aus N02 getrennt bewerten | Eigenständiger Ast nur nach vollständigem Stellungs-/Quellenabgleich; nicht als Fortsetzung derselben P01-Stellung ausgeben |

### CH03 – Angenommenes Damengambit

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH03-A | P1 | Reguläres Spiel nach P02/P14 fortsetzen | Mindestens zwei Entscheidungen zur Spannung ...c5–d4 und zu Entwicklung/Rückgewinn; klare schwarze Absicht. Keine Pflichtvariante aus bloßem ...a6 ableiten. T03, BS02 |
| CH03-B | P1 | O03 erstmals direkt prüfen und e3/Nf3 vergleichen | Mindestens drei neue O03-Aufgaben: Zugreihenfolge, Umgang mit ...c5, Wahl zwischen Entwicklung und Rückgewinn. Gleiche Endstellung von P02/P14 ausdrücklich zeigen |
| CH03-C | P1/P2 | Bisher nur erwähnte e3/e4-Antworten sichtbar abgrenzen und priorisiert ausarbeiten | P1: positiver 3.e4/...b5-Fall als Ersatzplan zum P10-Gegenbeispiel und 3.e3 e5 anhand N03. P2: weitere ...e5/...Nc6/...Nf6-Äste und frühes ...a6; für jeden aufgenommenen Ast eigener Plan, Gegenplan, Quelle und Aufgabe. N01 PDF 5–13; N03 PDF 13–17; T03/T04 |
| CH03-D | P1 | Isolani und alternative Struktur tatsächlich entstehen lassen | Je eine konkrete Abtauschfolge zum Isolani und zu einer anderen Struktur; Eigentümer, Figurenfelder, Hebel und Vereinfachungsfolgen aus beiden Perspektiven. Strukturvergleich als Aufgabe; N04 PDF 7–9 |
| CH03-E | P1 | Modellpartie und Transfer zu Slawisch ergänzen | Eine vollständige passende Partie, z. B. aus N01 nach Abgleich; Vergleichsfrage zur Stütze b5/a4 mit P03 und zu Entwicklungsvoraussetzungen. Keine pauschale Gleichbewertung aller ...b5-Züge |

### CH04 – Slawische Verteidigung

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH04-A | P1 | P03 mit einem Mittelspielplan fortführen | e4-Vorbereitung und schwarze Reaktion an konkreter Linie; Figurenaktivität des Läufers f5 sowie Hebel ...c5/...e5 nur unter passenden Voraussetzungen. N05 PDF 10–13 |
| CH04-B | P1 | Eigenes slawisches Struktur-/Figurenprofil ergänzen | Ausgangsstruktur, Felder, Rückgewinn, beide Pläne und mindestens eine Änderung nach Zentralabtausch dokumentieren; bisher kein entsprechender BS-Datensatz |
| CH04-C | P1 | Von der lokalen a4-Frage zur Entscheidungspraxis übergehen | Zusätzlich zu X05 mindestens eine gegnerische Absicht, eine Planentscheidung und eine Vergleichsstellung QGA/Slawisch prüfen. Zeigen, weshalb der Läufer vor ...e6 anders steht |
| CH04-D | P2 | 6.Ne5 und 5...Na6 als getrennte optionale Äste anlegen | Je Ast eigener Einstieg, Unterschiede zur P03-Linie, Plan und überprüfbare Aufgabe; N05 Partien 37 und 39. Slawische Abtauschvariante braucht weitere Kapitelquelle |
| CH04-E | P1 | Modellpartie Gofshtein–Sadler didaktisch erschließen | Hauptlinie legal erfassen; drei Entscheidungsstellen zu Zentrum, Läuferaktivität und unpassendem Flügelvorstoß. N05 PDF 10–13 |

### CH05 – Konkrete Gelegenheit statt Routinezug

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH05-A | P1 | Schwarze Verteidigungen in P05 und P12 ausdrücklich vergleichen | Mindestens eine Aufgabe unterscheidet Figurenverlust und Turm gegen Kompensation; eigene Kommentare nennen, was wirklich erzwungen ist. C05, vorhandene aktuelle Prüfbelege |
| CH05-B | P1 | P10 ein positives 3.e4-Beispiel gegenüberstellen | Lernender wählt nach gesperrter Diagonale eine begründete Entwicklungsidee, statt nur Qf3 abzulehnen. N01 PDF 5–13 zeigt passenden positiven Strukturkomplex; mit CH03-C verknüpfen |
| CH05-C | P1 | Mustererkennung ohne vorherige Lösungsvorgabe prüfen | Eine neue freie Diagonale und eine anders blockierte Diagonale; Motivfamilie und Sichtbarkeit so führen, dass bereits erklärter Inhalt kein unbekannter Transfer ist |
| CH05-D | P1 | Drohung, Plan und unsoliden Gegneraufbau trennen | In jeder Lehrfolge Auslöser, Drohziel, stärkste berücksichtigte Antwort und Grenze des allgemeinen Prinzips angeben; keine Verallgemeinerung „Qf3 gewinnt immer den Turm“ |
| CH05-E | P1 | Übergang vom taktischen Gewinn ins weitere Spiel zeigen | Kurzer eigener Anschluss zu Entwicklung/Königssicherheit nach P05/P12; Querverweis auf vollständig geprüfte Modellpartie aus CH03 statt doppelter unabhängiger Partieanforderung |

### CH06 – Albin: Entwicklung, Bauernschach und Umwandlung

| Kennung | Prio | Erforderliche Erweiterung | Konkrete Abnahme / Quelle |
| --- | --- | --- | --- |
| CH06-A | P1 | Regulären P04-Aufbau und Ziel O05 ausarbeiten | Mittelspielübergang um den d4-Keil, gegnerisches Vorgehen und sinnvolle Unterminierung an geprüften Stellungen; mindestens zwei direkte O05-Aufgaben. BS03/S05 als Ausgangspunkt; vertiefende konkrete Quelle noch erforderlich |
| CH06-B | P1 | Lasker-Lehrfolge vom normalen Repertoire deutlicher abgrenzen | P06/P08 als taktische Fehler-/Vergleichsfolgen kennzeichnen; P07 mit Anschlussentwicklung. Alternative legale Königsreaktion nicht als widerlegt behaupten, ohne sie zu prüfen; bestehende C06/C07 |
| CH06-C | P1 | Transfer und Gegenbeispiel zur Umwandlung ergänzen | Neue unbekannte Umwandlungsstellung, in der die Dame richtig ist, plus anderes Beispiel forcierter Tempi. Bestehende X04/X06 bleiben lokale Evidenz; keine allgemeine Transferwirkung behaupten |
| CH06-D | P1 | Strukturprofil und Modellpartie des regulären Aufbaus ergänzen | BS03 prüfen/anzeigen; Figureneinschränkung, Rückgewinn/Keilabbau, beide Pläne und konkrete Abbruchbedingungen. Passende vollständige Modellpartie und Quelle müssen noch ausgewählt werden |
| CH06-E | P1 | Begriffe und Lernreihenfolge trennen | Erst P04-Orientierung, dann Fallenprävention, dann Umwandlungsvergleich/Nahtransfer. Albin-Lasker-Motiv und QGD-Lasker-Verteidigung erhalten eindeutige unterschiedliche Bezeichnungen |

### Gemeinsame Ergänzungen mit Abhängigkeiten

| Kennung | Prio | Erforderliche Arbeit | Abnahme / betrifft |
| --- | --- | --- | --- |
| GLOBAL-A | P0 | TECH-01 bis TECH-04 in neuer Inhalts-/Dokumentationsfassung bereinigen | Abdeckung automatisch konsistent; historische und aktuelle Evidenz getrennt; keine Änderung veröffentlichter Inhalte unter alter Versionsnummer |
| GLOBAL-B | P1 | Varianten- und Wissensdimensionen als überprüfbare Zuordnung führen | Jede aufgenommene Variante nennt Lektion, Plan, gegnerische Absicht, Struktur, Aufgabe und Beleg oder ausdrücklich offenen Bedarf; alle Kapitel |
| GLOBAL-C | P1 | Plan-, Struktur-, Vergleichs- und Modellpartienobjekte technisch ausführbar machen | Vertrag, Referenz-/Statusprüfung, API und Kursanzeige abgestimmt; zunächst ein vollständiger Durchlauf CH02 oder CH04 |
| GLOBAL-D | P1 | Bedrohungserklärungen am Theorie- und Aufgabenbrett darstellen | Redaktionell belegte Pfeile von kurzfristigen legalen Schlagmöglichkeiten unterscheiden; Hinweise/Lösungsanzeige erhalten ihre Expositionskennzeichnung |
| GLOBAL-E | P1 | Neue Quellen als belegte Aussagen und eigenständige Lehrtexte integrieren | Jede Übernahme mit PDF-/Buchseite, Quellen-ID, konkreter Stellung, Nutzungsvermerk und fachlicher Prüfung; Quellenüberschrift allein erfüllt keine Inhaltsabdeckung |
| GLOBAL-F | P1 | Wiederholung und Transfer gezielt planen | Variantenbezogene Aufgabenfamilien und unbekannte Vergleichsstellungen; Bearbeitungsfortschritt, selbstständige Lösung und nachgewiesenen Transfer getrennt erfassen |
| GLOBAL-G | P2 | Größeren Variantenumfang festlegen | Für jeden Ausbauast aus Abschnitt 4 Quelle, Tiefe, Farbe und Lernziel bestimmen; kein Vollständigkeitsversprechen durch bloße Aufnahme des Namens |

Empfohlene Reihenfolge: Datenkonsistenz → Lücken der bestehenden positiven Grundlinien CH02/03/04/06 → gemeinsame Mechanikvergleiche und Modellpartien → zusätzliche Eröffnungssysteme. Modellpartien können zwischen Lektionen geteilt werden, wenn die konkrete thematische Passung ausgewiesen ist.

## 10. Prüfungen, Grenzen und AP01-Abnahme

Am 8. Dezember ausgeführt: Schema-/Referenzprüfung und legales Nachspielen über den bestehenden Kurscompiler, Zählung aller Unterrichtsobjekte, Abgleich der Importfassung mit dem lokal gespeicherten veröffentlichten Payload, Prüfung der Quellenverknüpfung und Dateihashes. Die CLI-Prüfung lautet:

```sh
PYTHONPATH=backend .venv/bin/python -m app.knowledge check backend/data/knowledge/damengambit-0.2.2.json
```

Ergebnis: 94 Knoten, 15 Pfade, acht Übungen, keine technischen Publikationslücken nach dem aktuellen globalen Vertrag. Die CLI meldet dabei `published=false`, weil eine reine Dateiprüfung nicht veröffentlicht; der separat gelesene Systemstatus ist `published`.

Die vorhandene Freigabe 0.2.2 dokumentiert 211 Vergleichsprüfungen und 325 tatsächliche bzw. passend wiederverwendete Suchkontexte. Für AP01 wurden **keine neuen Enginesuchen und kein Browserdurchlauf** ausgeführt. Die fachliche Inhaltsbewertung ist eine redaktionelle Gap-Analyse, kein unabhängiges menschliches Schachreview. PDF-Inventarisierung und ausgewählte Inhaltsprüfung sind keine Vollprüfung der Bücher; insbesondere bleiben Bildnotation, nicht enthaltene Kapitel und neue Modellpartien vor Import gesondert zu prüfen. Aus den vorhandenen Daten wird keine Wirksamkeit des Trainings abgeleitet.

| AP01-Ergebnis | Abnahmebeleg |
| --- | --- |
| Bestehende Lektionen inventarisiert | Abschnitt 2: alle sechs Kapitel mit IDs, Lernzielen, Pfaden und Übungen |
| Varianten geprüft | Abschnitt 3/4: alle 15 Pfade einzeln sowie fehlende/erwähnte positive Systeme abgegrenzt |
| Strategische Inhalte analysiert | Abschnitt 4/5: sieben Wissensdimensionen und zehn gemeinsame Mechaniken mit Grenzen |
| Übungen klassifiziert | Abschnitt 6: alle acht Aufgaben, Typ, Lernziel, Transferstatus und konkrete Ergänzung |
| Datenmodell untersucht | Abschnitt 7: Vertrag, Ausführung, Anzeige, Fortschritt, Redaktion und sechs konkrete technische Befunde |
| Neue Quellen inventarisiert | Abschnitt 8: alle sieben PDFs mit Autor, tatsächlichem Umfang, Fundstellen und Integrationsstatus; bestehende Quellen separat |
| Fehlende Inhalte identifiziert | Abschnitt 9: konkrete Erweiterungen für jede bestehende Lektion und gemeinsame technische Abhängigkeiten |

**AP01-Abnahmekriterium erfüllt:** Für jede bestehende Lektion liegt eine konkrete Liste erforderlicher Erweiterungen vor. Die Umsetzung und fachliche Freigabe dieser Erweiterungen gehören in die folgenden Arbeitspakete.
