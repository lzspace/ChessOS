# AOT-AP01 – Fehlermodell und persönliche Fehlerbibliothek

S3 speichert bestätigte cp-/Matt-Vorfälle als `MistakeEvent` je Lauf/Ply, Zugqualität und Belege als `MoveClassification` und `PositionEvaluation`. S5 bindet deterministische Kandidaten an Motivscans, Kurs-`ErrorPattern` beschreibt Lehrbeispiele. AP11 verbindet wenige exakte Pilotstellungen mit Entscheidungsevidenz und erzeugt damit Hinweise in privaten Plansnapshots. Für eine dauerhafte Fehlerbibliothek ist eine stabile persönliche Entscheidung über Analysegenerationen nötig. [ORM](../../backend/app/db.py) · [Zugklassifikation](../../backend/app/classification.py) · [AP11](../../backend/app/personal_strategy.py)

## Belege und Hypothesen

| Ebene | Daten |
| --- | --- |
| Beobachtete Entscheidung | Eigentümer, Spiel, Quellrevision, Ply vor Zug, Zugnummer, Zugrecht, UCI/SAN, reproduzierbare Brettquelle. |
| Bewertung | Lauf und Vergleichs-IDs, Engine/NNUE/Policy, Farbperspektive, bestätigte Klasse, Scores, Verlust, Alternativen und Vollständigkeit. |
| Konsequenz | Spezifische legale Gegenvariante, überprüfbare Material-, Matt-, Struktur- oder Zieländerung und Zeitfenster. Eine nur denkbare PV wird als Möglichkeit gezeigt. |
| Kontext | Katalog-/Modul-/Varianten IDs mit Status, Strukturprofil, Mechanismus/Regelversion und beobachteter Anwendungszustand, freigegebene Wissensabschnitte. Mehrdeutiges Matching bleibt explizit. |
| Hypothese | F-Kategorie, konkrete Geltungsgrenze, unterstützende und widersprechende Belege, Konfidenz, didaktische Relevanz, passende Prüfaufgabe und Rückmeldung. |
| Rückmeldung | Private Antwortoptionen, etwa „Kannte ich“, „War mir neu“, „Anderer Grund“, „Unsicher“. Wiedertest nach Zeit bzw. Transfer auf unbekannter Stellung. Statusvorschläge `open / corroborated / challenged / disproved / superseded`, mit Ereigniszeit und Befundquelle. Eine Selbstauskunft ist eine eigene Evidenzform. |

## Katalog der Ursachenhypothesen

| ID und Kategorie | Indiz und Abgrenzung | Geeignete Gegenprobe |
| --- | --- | --- |
| F01 Mögliches Theoriedefizit | Konkrete belegte theoretische Antwort fehlt bei relevanter bestätigter Verschlechterung. | Gleichwertiger Nichtbuchzug widerspricht der Zugdiagnose. Danach Wiedererkennung und zeitversetzte Abfrage gezielt prüfen. |
| F02 Übersehene taktische Bedrohung | Konkrete forcierende Gegenfolge wird durch die Entscheidung zugelassen; sichere Antworten existieren. | Vergleich mit einer Verteidigung, die Drohung muss legal und relevant sein. Prüfe getrennt, ob der Nutzer die Drohung markieren kann. |
| F03 Ungünstige Figurenentwicklung | Figurenzug bindet, schwächt oder verpasst belegte notwendige Koordination. | Vergleich zweier Entwicklungszüge und ihrer Folgen, flexible gleichwertige Entwicklung akzeptieren. |
| F04 Ungeeigneter strategischer Spielplan | Erkennbarer Plan kollidiert mit konkreter Struktur und Gegenspiel. | Planwahl in Vergleichsstellungen, zusätzlich F12 prüfen, wenn der Plan vor dem Ausführungsfehler tragfähig war. |
| F05 Falsche Spielrichtung | Bereichswahl widerspricht belegter Hebel-, Raum- oder Zielkonstellation. | Flügel/Zentrum am Brett wählen, Gegenbeispiel mit vertauschter Schwerpunktlage. |
| F06 Fehlerhafter Bauernhebel | Konkreter Bauernvorstoß oder Tausch aktiviert nachweisbar Gegenspiel oder schwächt dauerhaft. | Vorbereiteten und verfrühten Hebel bei identischem Bauernskelett vergleichen. |
| F07 Fehlerhaftes Figurenmanöver | Ziel oder Ausführungsweg einer erkennbaren Figurenroute ist ungeeignet. | Alternative Zugfolge mit legalen Antworten prüfen, Reihenfolge separat testen. |
| F08 Ungünstige Strukturveränderung | Zug erzwingt oder erlaubt nachweisbare schädliche langfristige Strukturänderung. | Belegter Nutzen oder Kompensation in alternativer Linie widerspricht der Bewertung. |
| F09 Fehlende Prophylaxe | Belegter gegnerischer Plan wäre mit vertretbarem Zug zu unterbinden, Folgelinie zeigt Konsequenz. | Stellungsnaher Zwang der Kategorie F02 separat klassifizieren, konkrete prophylaktische Handlung prüfen. |
| F10 Strategisch ungünstiger Figurenabtausch | Abtausch löst belegtermaßen eine gegnerische Schwäche auf oder zerstört eigene Kontrolle. | Behalten und Abtausch bei realistischer Gegensequenz vergleichen. |
| F11 Fehlerhafter Wissenstransfer | Ein bekanntes Schema wurde in relevanten Details ungeeignet übertragen, mit belegter früherer Exposition und Anwendungshinweis. | Zurückgehaltene Kontraststellung und Rückmeldung. Ohne frühere Exposition bleibt Transferursache offen. |
| F12 Fehlerhafte Planumsetzung | Belegbarer Plan ist grundsätzlich tragfähig, beobachtete Ausführung scheitert an Vorbereitung oder Antwort. | Identischer Plan mit korrekter Ausführung, Gegnerreaktion und Zielzustand vergleichen. |
| F13 Fehlerhafte Zugreihenfolge | Gleiche Zielstellung wäre nur in einer legalen Reihenfolge gut erreichbar. | Vertauschte Folge gegen stärkste Antwort prüfen, harmlose Zugumstellung zulassen. |

Mehrere Hypothesen können denselben Zug erklären. Rollen wie Taktik oder Bauernhebel sind kontextuelle Befunde. Konfidenz für eine konkrete Ursache steigt durch unabhängige Partien, gezielte Prüfungen oder Selbstauskunft. Ein guter Alternativzug, ein aktiver Ausschluss oder fehlendes Review kann den Befund herabstufen. Didaktische Priorität kombiniert Schwere, Häufigkeit, Repertoirebezug und Lösbarkeit bei gesonderter Konfidenzuntergrenze.

## Deduplikation, Historisierung und Muster

`UserMistake` bezeichnet einen eigenen Entscheidungspunkt je `user_id, game_id, source_hash, decision_ply`. Historische Analysebelege über `AnalysisRun` und Klassifikations-/Evidenz-IDs hängen als Revisionen an diesem Schlüssel. Je eindeutiger Analyse- und Regelversion gibt es höchstens einen gleichartigen Befund. In einzelnen unvollständigen Läufen bleibt der bisherige Beleg erreichbar, mit sichtbarem Status der neuen Prüfung. Widerspricht eine vollständige neue Analyse, markiert sie den bisherigen Befund als überholt und pausiert unpassende Wiederholungen. Bei Quellkorrektur werden alte IDs historisch gehalten, aktuell bleiben neue Quellen. Ein explizit belegter Replay-Abgleich kann auf die Nachfolgerentscheidung verweisen.

`MistakePattern` gruppiert nach Eigentümer, Mechanismusfamilie, Entscheidungskontext, Ziel und plausibler Ursachenklasse. Ein versionierter Kontext trennt Farbe/Rolle, relevante Gegenbedingungen, taktische vs. langfristige Folgen und Ausführungsphase. Mehrere Züge derselben Partie zählen für Wiederkehr höchstens einmal. Für F01 ist die Theorie-Kante Teil des Kontexts; für F06 können Quellvarianten verschieden sein, wenn Hebel, Voraussetzungen und Folgen übereinstimmen. Zeige Musteranzahl und Nenner aus tatsächlich vergleichbaren Gelegenheiten. Ohne ausreichenden Beleg bleibt ein Muster Kandidat. Eine Hypothese kann nach Nutzer/Übung revidiert werden, während Partiebeobachtung und Versuche bestehen bleiben. [Logisches Modell](AOT_AP01_DataModelConcept.md) · [AOT-AP02-Übergabe](AOT_AP01_AP02_Handover.md)
