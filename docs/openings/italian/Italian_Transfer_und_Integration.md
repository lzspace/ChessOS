# Transfer und technische Integration · 0.1.1

## Wiederverwendung

Die vorhandene Architektur bindet Strategiedefinitionen an unveränderliche Modulversionen. Es existiert keine getrennte globale Mechanismentabelle. Der Italienischkurs verwendet deshalb die vorhandenen Definitionen mit denselben fachlichen Kennungen und dokumentiert ihre Herkunft aus Damengambit 0.3.0 über Fundstelle und Dateihash. Die veröffentlichte Damengambitfassung wird nicht verändert. Das vermeidet einen zweiten Import- oder Kompetenzvertrag, behauptet aber keine globale automatische Zusammenführung von Fortschritten.

| Kennung | Wiederverwendeter Mechanismus | Italienische Anwendung | Übertragungsgrenze |
|---|---|---|---|
| M05 | Dynamik des isolierten Damenbauern | Offenes Italienisch, P06; Emms–Greet nach cxd4 | Gleiche Struktur bedeutet keine gleichen Opfer oder Figurenfelder. |
| M06 | Blockade und Vereinfachung gegen den Isolani | Schwarze Kontrolle des Feldes vor d4 | Nur bei ausreichender Kontrolle und ohne taktische Widerlegung tauschen. |
| M09 | Springerstützpunkte und Umgruppierung | Nbd2–f1–g3; bedingtes Ziel f5 | f1 muss geräumt sein; ein vertreibbarer Springer ist kein dauerhafter Vorposten. |
| M10 | Offene und halboffene Linien | f-Linie nach fxe3; offene Linien im Evans | Eine Linie ohne erreichbaren Turm und ausreichende Zeit bringt keinen automatischen Vorteil. |
| M12 | Königsangriff aus Figurenaktivität | Druck auf f7 und Emms–Flear | f7-Druck allein rechtfertigt kein Figurenopfer. |
| M15 | Funktionale Figurenabtausche | Strukturwechsel bei …Bxe3 und Isolani-Auflösung | Tausch nach Funktion, Aktivität und Königsstand bewerten. |
| M16 | Forcierte Tempi vor Materialgewinn | Evans-Tempi, Gegenschachs im Traxler, Legal-Motiv | Eine konkrete Schachfolge ersetzt keine allgemeine Repertoireempfehlung. |
| M17 | Liniengeometrie und Blockade | …d5 unterbricht c4–f7; Qb3-Motiv; Blackburne-Falle | Linien und Blockaden müssen in der tatsächlichen Stellung geprüft werden. |
| M18 | Gegenspiel und rechtzeitiger Planwechsel | …d5 gegen langsames Manövrieren; Übergang ins Endspiel | Ein anderer Plan ist ohne bestätigten Analyseverlust kein Fehler. |
| M19 | Prophylaxe mit erkennbarem Preis | h3 gegen …Ng4 im Pianissimo | h3 kostet ein Tempo und kann eine Angriffsmarke schaffen. |
| ITM01, neu | d4/…d5 im offenen e-Spiel | Zusammenspiel von e4/e5, Entwicklung und Zentralöffnung | Funktional eigenständig gegenüber …c5 gegen d4 im Damengambit. |

Die Quelle `T14` bezeichnet die versionierte Projektbibliothek. Die italienischen Anwendungen besitzen zusätzliche lokale Quellenpassagen, Referenzstellungen und Vergleichsfragen. Es gibt **zehn Wiederverwendungen, eine neue Definition und keine Änderung bestehender Definitionen**.

Ein ausdrücklich negatives Transferbeispiel ist der Karlsbader Minderheitsangriff: Bei weißen Bauern c3/d3/e4 ohne schwarzes Ziel c6 liegt die erforderliche Karlsbader Struktur nicht vor. Das wird in zwei getrennt zurückgehaltenen Aufgabenstellungen geprüft. Die Variantenmatrix enthält außerdem die exakte Zugumstellung P02/P03; vollständige Historien bleiben erhalten, obwohl Figurenstellung, Zugrecht, Rochaderechte und legales En-passant-Recht identisch sind.

## Vorhandene Komponenten

| Funktion | Integration |
|---|---|
| Import und Versionierung | Bestehende Knowledge-CLI und Redaktions-API; kein neuer Schematyp oder Migrationsbedarf. |
| Brettlektionen | Neun Kapitel-Leitfäden mit elf Abschnitten, geprüften FEN/UCI-Historien und kontextgebundenen Annotationen. |
| Modellpartien | Vorhandene Modellpartienbibliothek mit sieben kommentierten Phasen je Partie; PGN-Export mit eigenen Kommentaren. |
| Übungen | Elf Modulaufgaben und 15 Aufgaben im eigenständigen Strategiemodus, darunter Pfeil, Feldauswahl, Zug, Sequenz und Engine-Runde. |
| Erstaufgabe | Erklärungsvariante vor Frage; gleiche Orientierung. Schachfarbe am Zug wird separat gezeigt. |
| Lösungsgeheimhaltung | Bestehende öffentliche Aufgabenpayloads ohne Antworten und Lösungspfeile; Feedback nach Versuch. |
| Stockfish | Bestehender gepinnter Adapter und `module-engine-v3`; keine behaupteten Prüfwerte im Rechercheimport. |
| Individueller Bedarf | Drei exakte Katalogmappings, zwei exakte Fehlermuster, private Modulversuche und vorhandene Lernplan-APIs. |
| Strategiefokus | Von einer festen Modulkennung auf den jeweiligen Kurs erweitert; Damengambit behält seine bestehenden kuratierten Regeln. |
| Redaktion | Bestehende Vorschläge, Quellenabgleich und neue Entwurfsrevisionen auch für Italienisch; keine automatische Veröffentlichung. |
| Dashboard und Fortschritt | Vorhandene versionierte Sitzungen und Kurskarten nach Veröffentlichung. Entwurfsvorschauen zählen nicht als produktiver Kursfortschritt. |

## Technische Erweiterungen

`personal_strategy.version_decision_rules` leitet für neue Kurse Regeln ausschließlich aus den exakten, im Modul hinterlegten Fehlermustern und öffentlich gelehrten Referenzstellungen ab. Für Damengambit bleiben die bisherigen Regeln und ihr Hash unverändert. Strukturzuordnungen verwenden die tatsächlich zum Kapitel gehörenden Strukturreferenzen. Eine strukturelle Ähnlichkeit bleibt eine thematische Zuordnung und wird nicht zum bestätigten Fehler umgedeutet.

Die lokale Redaktion enthielt beim abschließenden Einspielen bereits eine Zwischenfassung **0.1.0** als Entwurf. Sie wurde unverändert erhalten und als `italian-0.1.0.json` aus ihrem gespeicherten Originalpaket gesichert. Die geprüfte Fassung **0.1.1** verweist deshalb mit `base_version: 0.1.0` und dem SHA-256 der archivierten Quelldatei auf diesen tatsächlichen Vorgänger. Es wird keine bereits veröffentlichte italienische Vorgängerversion behauptet. Die externe Mechanismenherkunft bleibt unabhängig davon an Damengambit 0.3.0 gebunden.

Redaktionsvorschläge prüfen die Fähigkeiten der Modulversion statt einer festen Damengambitkennung. Die Oberfläche zeigt die Funktionen entsprechend den vorhandenen Daten. Beim generischen Lernpfad wird die zur ersten Frage gehörende Variante vorgeführt, auch wenn sie erst nach dem ersten Sechs-Halbzüge-Abschnitt liegt. Die Aufgabenausrichtung folgt der Kursausrichtung.

`module-engine-v3` ergänzt einen getrennten Fehlernachweis für ein **neu zugelassenes Zwangsmatt**. Die WDL kann schon in der Ausgangslage nahezu gesättigt sein; ein kleines zusätzliches Erwartungspunktdefizit verdeckt dann einen konkreten Mattfehler. Die neue Prüfung verlangt das Merkmal `allows_mate` in beiden vollständigen Suchen, unveränderten Mattgewinner und unveränderte Mattdistanz sowie die bestehende Stabilitätsprüfung. Bereits bestehendes gegnerisches Zwangsmatt erfüllt diese Ausnahme nicht. Die bisherigen cp-, Erwartungspunkt- und Driftgrenzen bleiben erhalten. Alte Prüfprotokolle und Damengambit-Veröffentlichungen werden nicht umetikettiert.

## Bewusste Grenzen

- Kompetenznachweise bleiben version- und nutzergebunden. Ein Damengambitnachweis wird nicht ohne Prüfung als Beherrschung italienischer Stellungen ausgegeben.
- Wiederholung im vorhandenen Kurs und Erfassung vorheriger Exposition sind unterstützt. Eine neue, globale S7-Wiederholungsplanung für Modulaufgaben wird nicht eingeführt.
- Die Engine-Runde prüft ein begrenztes Ziel über zwei eigene Züge. Sie belegt keine langfristige praktische Spielstärke.
- Keine Nutzerhäufigkeiten oder persönlichen Schwächen wurden erfunden. Ohne passende Daten wird ein gekennzeichneter Grundlagenplan angeboten.
- Quellenurteile über historische Partien und freie Textbedeutung brauchen redaktionelles Review; die Engine ersetzt es nicht.
