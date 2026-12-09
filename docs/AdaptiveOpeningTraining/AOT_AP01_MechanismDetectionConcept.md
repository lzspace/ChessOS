# AOT-AP01 – Eröffnung und strategische Mechanismen erkennen

## Fünf unterschiedliche Zuordnungen

| Ebene | Identität oder Ähnlichkeit | Ausgabe und Grenze |
| --- | --- | --- |
| Exakte schachliche Position | Legaler Replay aus Start-FEN und UCI-Präfix. Kanonischer Stellungsschlüssel aus Aufstellung, Zugrecht, Rochaderechten, legalem en passant. Ergänzend Halbzugzähler und relevante Wiederholungshistorie für Remis-/Terminalzustand. | `board_key` für Index, `history_key` und Enginekontext für regel- und suchgenaue Aussagen. Zugnummer bleibt Anzeige. Ein identischer EPD-Schlüssel kann unterschiedliche Wiederholungsrechte haben. |
| Eröffnungsvariante | Versionierte Katalogendpunkte, Modulpfade und freigegebene Referenzen mit bekanntem Halbzug/Kurskanten. | Kandidaten mit Evidenz, exakter Kante bzw. Umstellung, letztem belegten Ply und Matchstatus. |
| Bauernstruktur | Getrennte Bitmaps je Farbe, offene/halboffene Linien, Ketten/Mehrheiten, Isolani, hängende Bauern und Spannungen. Ähnlichkeit nur zu für das Profil definierten Merkmalen. | Strukturtyp und Feature-Nachweise, Ausnahmen und Unbekanntstatus. Farbe, Flügel und Remisrechte bleiben separat. |
| Strategische Ähnlichkeit | Übereinstimmung entscheidungsrelevanter Ziele, Rollen, Räume, Hebel, Figurenunterstützung, zeitlichem Fenster und gegnerischen Ressourcen. | Begründeter Vergleich mit Unterschieden. Farben spiegeln nur bei explizit geprüfter Semantik. |
| Anwendbarkeit | Konkreter Pflicht-/Ausschlusscheck dieser Stellung plus relevante Gegenzüge und geeignete Linie. | Geltungsbereich, Konfidenz, Gegenbeleg und Evidenz. Ein Katalognamen- oder Strukturtag ist ein Kandidatensignal. |

## Eröffnungsbezogene Partienanalyse AOT-AP03

1. Verwende den gültigen Replay und das Besitzmodell aus S1. Bei fehlerhafter/abgelaufener Quelle bleibt die besondere Parse- bzw. Quellenmeldung. Lies optionale PGN-Header als Anbieterhinweise und erhalte abweichende Werte in den Metadaten.
2. Ermittle je Vor- und Nachzugstellung Matches gegen Starterkatalog sowie freigegebene Pfade und Referenzen. Speichere evidenzbehaftete Kandidaten nach Quellenrolle. Theoriekanten, exakt per Umstellung erreichte Stellungen und fortbestehende Familienzuordnung erhalten eigene Evidenzarten. Nebenlinien und reservierte Beispiele werden entsprechend ihrer Rollen behandelt.
3. Priorisiere den längsten belegten kohärenten Abschnitt, bei Gleichstand direkte Pfad-/Kantenbelege und nachvollziehbare spezifische Referenzen. Mehrere verbleibende plausible Varianten als Kandidaten ausgeben. `matched`, `ambiguous`, `family_only`, `uncovered`, `invalid_source` und `pending` sind unterschiedliche Zustände. Ein freigegebener, exakt passender Theorieabschnitt darf auch bei offener Katalogvariante verwendbar sein. Persistiere keine fingierte Varianten-ID.
4. Vermerke letzten belegten Theorieply, erste unbelegte Kante und später erreichte Referenz. Eine unbekannte Fortsetzung im Katalog ist fachlich neutral. Ein Kursende bezeichnet Wissensabdeckung. Nach dem Theorieabschnitt bleibt Mechanismensuche möglich, solange relevante Lernentscheidungen vorliegen und freigegebene Mechanismenprofile passen. Eine verspätete ähnliche Stellung erzeugt keine rückwirkende Theoriezuordnung.

[Positionsindex](../../backend/app/openings.py) · [Kurs-Compiler](../../backend/app/knowledge.py) · [Privater Bedarf](../../backend/app/knowledge_recommendations.py)

## Auswertungsvertrag AOT-AP04

Ein Regelprofil referenziert stabile Mechanismus-ID, Inhaltsfassung und Quellenpassagen, Ausführungsseite und Positions-/Variantenbereich. Ergänzend enthält es eine versionierte Merkmalsdefinition mit Pflichtbedingungen (`all`), expliziten Alternativen (`any`), unterstützenden Merkmalen und Ausschlüssen. Messbare Prädikate erhalten typisierte Argumente und ein erwartetes Ergebnis. Beispielfelder sind `pawn_mask_contains`, `file_open_for_side`, `piece_supports_square`, `is_legal_break`, `opponent_has_forcing_reply`. Ein negatives Prüfergebnis ist von fehlenden Eingangsdaten unterscheidbar. Kriterien nennen Nachprüffenster, erlaubte Zuginversionen, Material-/Strukturziel und Abbruchbedingungen. Regeln erhalten positives, negatives und unentscheidbares Referenzmaterial. Freitext, Ziele und Belege verbleiben in AP04-Objekten. Kleine AP11-Regelsätze mit Kandidaten-/Fehlzugliste eignen sich als Adapter. [Schema](../../backend/app/knowledge_strategy_schema.py) · [AP11](../../backend/app/personal_strategy.py)

| Stufe | Eingabe und Ausgabe |
| --- | --- |
| Deterministisch | Variablen aus legalem Brettzustand berechnen. Drohungspotenziale, Schlüsselbereiche, offene Linien und legale Hebel als Merkmalswerte mit Farbe, Typ, Koordinaten und Feature-Version ausgeben. Bewerter trennen geometrische Angriffe, gefesselte Figuren und legale Aktionen. |
| Wissensbasiert | Freigegebene Profile indizieren. Regeln zu Pflichten, Gegenspiel, Planalternativen, Transfergrenzen und Referenzen auswerten. Geometrie reduziert Kandidaten; ein Modellspiel liefert eine illustrative Vergleichslinie. |
| Enginebasiert | Nur verbleibende Lernsituationen mit Grenzbudget prüfen. Ungezwungene Suche und eingeschränkte Suche je vorgeschlagenem Rootzug am gleichen Brett und mit gleicher Spielerperspektive bestätigen. Spielzug, mindestens eine plausible Alternative und stärkste gegnerische Widerlegung am festgelegten Zeitfenster prüfen. Für mehrzügige Pläne definierte Fortsetzungen gegen mehrere relevante Antworten bewerten. Eine Angriffskarte oder ein hypothetischer Zugwechsel dient als Illustration; die Drohung erhält einen legalen Nachweis aus dem richtigen Zugrecht. |
| Didaktisch/optional KI | Erkennbare Merkmale, belegte Linien und freigegebene Fundstellen zu verständlichen Erklärungen verbinden. Hypothesen mit belegten und fehlenden Voraussetzungen ausgeben. Keine Änderung von Legalität, Enginebefund, Regelstatus oder Freigabe. Modellantworten gegen IDs und Status prüfen und bei Ausfall auf deterministische Texte zurückfallen. |

## Zustände und Konfidenz

| Zustand | Minimale Feststellung |
| --- | --- |
| Grundsätzlich vereinbar | Profilbereich, Spielseite und grundlegende Struktur stimmen. |
| Voraussetzungen teilweise erfüllt | Mindestens eine Pflicht fehlt und es gibt eine plausible Vorbereitung ohne bestätigten Ausschluss. |
| Konkrete Anwendungsmöglichkeit | Relevante Pflichten sind erfüllt, Ausschlüsse geprüft und mindestens eine belegte Fortsetzung ist im Zeitfenster vertretbar. |
| Tatsächlich umgesetzt | Ausgeführter legaler Zug oder beobachtete Sequenz initiiert oder realisiert den Mechanismus. |
| Erfolgreich umgesetzt | Beobachtete Sequenz erreicht das vorab definierte Ziel gegen das tatsächlich gespielte Gegenspiel bei bestätigter Bewertung. |
| Fehlerhaft umgesetzt | Versuch ist beobachtet und eine relevante konkrete Verschlechterung oder Widerlegung ist belegt. Ein Fehler der Reihenfolge kann eine eigene Hypothese sein. |
| Aufgrund konkreter Umstände nicht anwendbar | Nachprüfbarer Ausschluss oder dominante zwingende Gegenressource. |
| Nicht ausreichend verifizierbar | Daten, Quellen oder Prüfung reichen für die Aussage nicht aus oder widersprechen sich. |

Pro Mechanismus, Seite und Zeitfenster getrennte Befunde für Gelegenheit und nachfolgende Handlung. Gelegenheit kann offen bleiben und eine andere gute Entscheidung kann sie beenden. Aus der Nichtanwendung entsteht kein Fehler. Regeln geben zuerst harte Ausschlüsse aus, danach beobachtete Handlungen und nur bei genügend Belegen deren Wirkung. Fehlende Entscheidungsevidenz verschlechtert die Hypothesenbasis, nicht die Spielerbewertung.

Konfidenz als nachvollziehbares Tupel `position, rule, engine, source, behavior`, jeweils `missing / weak / sufficient / strong / conflict`, mit Reason Codes. Kein pauschaler Prozentwert. Ein starker Befund für den MVP benötigt bekannte Quelle und Historie, freigegebenen Referenzregelstand und zwei stabile Suchen ohne Gegenbeleg. Bei widersprüchlicher Regel, instabiler Bewertung oder unklarer Abdeckung bleibt ein Befund zur Prüfung möglich. Schwellen mit getrennten Beispiel- und Prüfsätzen kalibrieren, Precision und Enthaltungsanteil pro Mechanismus, Seite und Variante berichten. Fachreview bewertet Grenzfälle und Gegenbeispiele einschließlich plausibler gleichwertiger Alternativen. [Referenztests](AOT_AP01_TestStrategy.md) · [MVP-Fallback](AOT_AP01_MVP.md)
