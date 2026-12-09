# AOT-AP02 – Übergabe an AOT-AP03

## Vertrag für die eröffnungsbezogene Partienanalyse

- Starte für eine private Verarbeitung mit `aot.learning_write(db, user_id)`. Übergib die konkrete eigene Partie über `game_id` und ihren erwarteten `analysis.source_hash(game)`. Nur verarbeitbare, legal nachspielbare Stellungen werden neu als kritische eigene Entscheidung angelegt. Die Zugnummer in der Anzeige kommt aus der FEN. Halbzug `ply` ist 1-basiert und bezeichnet den tatsächlich gespielten Zug. Die Entscheidung beginnt am Brett nach `ply - 1`.
- Verwende `GameOpening` für die bestehende Katalogzuordnung und `PersonalOpeningMatch` für die bisherige Kurs-/Positionsübereinstimmung. Für AP03 können mehrere Katalog-/Kurskandidaten mit belegtem Matchply, Zugpfad und letztem Theorienachweis abgelegt oder projiziert werden. Bestehende Katalog- und Dashboardpfade behalten ihre Datenverträge. Katalogfamilie und konkrete Kursvariante erhalten getrennte, versionierte Referenzen.
- Reuse `AnalysisRun`, `PositionEvaluation`, `MoveClassification` und `MistakeEvent`. Ein neuer Ablaufkontext braucht eine neue `configuration_key`- oder Quellrevision. Bei neuem Lauf derselben Partie und desselben Quellhashs bleibt der Fehleranker stabil. Schreibzugriff auf Befunde nur über `aot.observe_decision` und seine bestätigten Vergleichspaare, damit die gegnerische Entscheidung, ungeprüfte oder illegale Linien ausscheiden.
- Speichere oder überprüfe die kritische Stellung früh genug, damit eine Providerkorrektur den historischen Replay nicht verlieren lässt. Bei `source_changed` bleibt ein bereits gesicherter Replay lesbar. Ein neuer Quellenhash erhält eigene Entscheidungspunkte. Normalisierter EPD-basierter `position_key` unterstützt Vergleich und Zugumstellungen. Suchkontext und Replay berücksichtigen getrennt Roh-FEN, Rechte, Zähler und UCI-Pfad.
- Vergib Mechanismen- und Struktur-IDs nur im Versions-/Rollenbezug eines freigegebenen Wissensobjekts. `AotKnowledgeLink` unterstützt eine exakte versionierte Theoriepassage. Es übernimmt keine beliebige Varianten- oder Mechanismusrichtung aus einem Katalognamen. Bei ungeklärtem Match bleibt der Kursbezug offen. Für die spätere Gelegenheitserkennung sind Merkmale, Gegenbelege und Regeln als eigenes Datenobjekt geplant.

[Persistenzverträge](AOT_AP02_Implementation.md) · [AP01-Erkennungsverfahren](AOT_AP01_MechanismDetectionConcept.md)

## Konkrete Reuse-Punkte

| Benötigte Funktion | Implementierter Anschluss |
| --- | --- |
| Partie, Zug und AnalysisRun | `Game`, `Move`, `GameOpening`, `PersonalOpeningMatch`, `AnalysisRun`, `PositionEvaluation`, `MoveClassification` |
| Position, Fehler und Historie | `CriticalPosition → UserMistake → MistakeObservation`. Methoden `save_position`, `observe_decision`, `game_history`. Status und Quellen-/Enginekonfiguration im Rückgabemodell. |
| Theorie, Hypothesen und Muster | `AotKnowledgeLink`, `MistakeDiagnosis`, `MistakePattern`, `MistakePatternMember`; `link_theory`, `diagnose`, `diagnosis_feedback`, `save_pattern`. |
| Übung, Versuch, Fälligkeit | `PersonalExercise`, `AotAttemptLink` mit `TrainingTask`/ `TrainingAttempt`, `ReviewState`/ `StudySession`/ `StudyItem`; `bind_exercise` und vorhandene Training-/Study-Services. |
| Private API | `GET /v1/games/{game_id}/learning-history`, `PUT /v1/learning-diagnoses/{id}/feedback` und vorhandene Spiele-, Analyse-, Versuch- und Tagesrouten. |

## Prüffälle und offene Entscheidungen

Der E01-Fall des freigegebenen Damengambit-Pilots 0.2.2 wird in einer isolierten Datenbank mit einer technischen Partie und deterministischem Engine-Adapter als kompletter Datenfluss geprüft. Reimport/Quellkorrektur, paralleles Speichern, fremde IDs, freigabewidrige Quelle und ältere Kursstände sind Regressionseinstiege. AP03 sollte getrennte Fälle für Zugumstellungen, gleich plausible Zuordnungen, unbekannte Eröffnungen, später verlorene Theorierelevanz und fehlende Analysedeckung ergänzen.

Die fachliche Pilotabnahme bleibt offen. Der technische S4-Beobachtungsadapter wird durch echte strategische Kriterien ergänzt, sobald deren Versions- und Freigabegrundlage belastbar ist. Keine neue verbindliche Zuordnung von Katalogvariante zu Mechanismus allein über EPD oder Namen. AP04 entscheidet die Ursachen- und Konfidenzregeln. AP06 verantwortet die fachlich freigegebenen Passagen. Für AP08 bleiben Mechanismenfamilien, prioritätsgestützte Wiederholung und Reviewübernahme zwischen zusätzlichen Aufgabenrevisionen offen. Vollständiges Kompetenzmodell und Transferauswertung folgen erst mit ihren Evidenzverträgen. [Technischer Pilot](AOT_AP02_TestReport.md) · [Roadmap](AOT_ROADMAP.md)
