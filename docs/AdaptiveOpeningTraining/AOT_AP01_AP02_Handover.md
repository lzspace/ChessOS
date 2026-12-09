# AOT-AP01 – Verbindliche Übergabe an AOT-AP02

## Vertrag für das individuelle Wissensmodell

AP02 startet vom ORM und den Migrationen 0001–0013 auf `0a664381d7aa4ec521c9cf6e7ca0abb1cbb09ead`. Erfordert ein versioniertes Besitz-, Revisions- und Referenzmodell, das den MVP auf bestehende Engine-, Trainings-, Kurs- und Fortschrittswege aufsetzt. Review vor der ersten additiven Migration. Inhalte und Altnachweise behalten ihre IDs und Versionen. [Inventar](AOT_AP01_ComponentInventory.json) · [Logisches Modell](AOT_AP01_DataModelConcept.md)

| Zu entscheiden | Wiederverwendbare Entitäten | Verbindliches Resultat |
| --- | --- | --- |
| Partie und Eröffnungsanalyse | `Game/Move`, `OpeningCatalog/Opening/GameOpening`, `PersonalOpeningMatch`, `AnalysisRun` | `GameOpeningAnalysis` als versionierte Zuordnung, `CriticalPosition` als adressierbare Entscheidung inklusive Quellrevision. Spiel 1:n Positionen, Position 0:n Analysebelege und Gelegenheiten. Kein Ersatz der vorhandenen Katalogzuordnung. |
| Mechanismen und Diagnosen | `OpeningModuleVersion`, `PositionEvaluation`, `MoveClassification`, `MistakeEvent` | `MechanismOpportunity`, `UserMistake` (0..1 je eigene Quellentscheidung), Fehler- und Diagnoseversionen (1:n) und `MistakePattern` mit begründeter n:m-Mitgliedschaft. Regel-/Mechanismenbezug über Version und Local ID. |
| Übungen und Versuche | `TrainingTask/TrainingAttempt`, `ModuleExercise/ModuleLearningAttempt`, `StrategyPracticeAttempt` | `PersonalExercise` als privater Ursprung bzw. versionierte Zuordnung insgesamt 0:n je Fehler. `ExerciseAttempt` primär als lesbarer Vertrag für 0:n unveränderliche Versuche je Aufgabe. Original und Alternativzug, Outcome, Hilfe, Quellen und Status behalten. |
| Termine und Runden | `ReviewState`, `StudySession`, `StudyItem` | `ReviewSchedule` je Eigentümer und Lernzielschlüssel mit Policy, Version und Termin. `TrainingSession` verwaltet geordnete 1:n Items in einer gemeinsamen Runde. Bestehende S7-Familien und Termine weiter auflösbar. |
| Kompetenzen und Pfade | `ModuleLearningProgress`, `StrategyPracticeAttempt`, `PersonalLessonPlan`, `LearningEvidenceSnapshot` | `UserCompetency` als versionierte Evidenzsicht und `PersonalLearningPath` als erweiterter Plansnapshot. `TransferAssessment/PracticalAssessment` als fachliche Versuchsnachweise mit Ziel-/Positionsbezug und Exposition, keine zweite Schreibquelle für Versuchsdaten. |

## Identität, Lebenszyklen und Schnittstellen

- Jede Entscheidung erhält `game_id, source_hash, decision_ply` samt Eigentümerbindung. Farbe/Zugrecht, historische Start-FEN und UCI-Pfad müssen die Stellung rekonstruierbar machen. Besitz aus Partie oder angefügtem privatem Objekt prüfen. UUIDs für fachliche IDs, externe IDs und Versionen als getrennte Attribute. Gleiche lokale IDs aus anderen Modulversionen nicht still zusammenführen.
- Fehler beginnt nach bestätigter Bewertung als aktiver Befund oder prüfbedürftiger Kandidat. Prüfversionen append-only, alte Belege bleiben auflösbar, neue Ergebnisse aktualisieren den aktuellen Status. Geänderte Quelle oder Fachregel entwertet den aktiven Befund. Neue Aufgabe ist erst nach legaler, freigegebener Lösung verifizierbar. Bei Rücknahme, Quelle oder Lösungskonflikt pausiert die Aufgabe und erhält bei passender erneuter Freigabe eine nachprüfbare Revision. Historische Versuche samt Hilfen bleiben an der bisherigen Revision.
- Eindeutigkeit für Besitzer/Quellenrevision/Ply, dieselbe Belegversion, private Aufgabenrevision, Review-Lernziel und Attempt-Request. Indizes für private Fälligkeits- und Musterprojektionen, Quellenreplay, und Wissens-/Versuchsreferenzen. FK/CASCADE sollen Löschung und Ressourcengrenzen abbilden. Für JSON-Snapshots eigene Lösch-/Redaktionstests.
- Neue Daten additiv migrieren. Bestehende API-Response-Felder, Owner-/Editor-Gates, Sessionzustand und Fortschrittslogik bleiben kompatibel. Alte Resultate mit fehlender Evidenz als unbekannt behandeln. Backfill muss begrenzt, idempotent, unterbrechbar und versionsgebunden sein. Alembic upgrade/check und gemischte Daten auf SQLite und PostgreSQL prüfen. Gesonderte Testfälle ausführen für langen Idempotenzscope, Alt-Key-Replay und Profil-Löschung.
- API zuerst als private lesbare Projektionen aus Partie, Fehler und Review. Mutationen für Diagnosefeedback, Erzeugen/Verknüpfen der Übung und Versuch mit eigenem Idempotenzschlüssel und dokumentierten 404/409-Zuständen. Read-Scopes, Cursor, Löschung und Export explizit spezifizieren. Geschützte Antwortteile und reservierte Beispiele serverseitig kontrollieren.
- Privater Export nur für Eigentümer und ohne Kursvolltext. Löschung entzieht Zugriff auf abhängige Snapshots, private Quellbelege und Warterunden auch bei parallelem Worker. Allgemeine Kursversionen und deren Prüfbelege haben getrennte Lebenszyklen. AP12-Redaktion erhält geprüfte aggregierte Signale.

## Offene Architekturentscheidungen

| Entscheidung | Vorschlag für AP02 | Nachweis vor Umsetzung |
| --- | --- | --- |
| Historische Partiequelle | Bedarfsgerechter Snapshot für referenzierte Entscheidungen, UCI-Präfix begrenzen. | Reanalyse nach Quellkorrektur, persistenter Attempt und Löschung funktionieren zusammen. |
| Physische Datenform | Stabiler Fehleranker mit Evidenzrelation, optionale Projektionen für Muster/Kompetenzen. S4-Task zunächst referenzieren. | MVP-Use-Cases und Altpfade ohne Doppelhaltung. |
| Idempotenzscope | Ausreichend langer persistenter Scope oder stabiler kanonischer Schlüssel mit Alt-Key-Auflösung. | Bekannte PG-Regression, bestehende gespeicherte Keys und gleichzeitige Requests. |
| Familie und Exposition | Reviewziel von Brettähnlichkeit trennen. Mechanismenfamilien mit kuratierten Aliasregeln. | Identische FEN und anderes Lernziel, fremde Variante, Lektionsexposition und tatsächliche Spielstellung. |
| Private Historie nach Löschung | Umfang und Aufbewahrung personenbezogener bzw. sicher abstrahierter Nachweise festlegen. | Export, Profil-/Kontolöschung, erneute Analyse und öffentliche Aggregation ohne private Details. |
| Pilotregel und Freigabe | Pilotumfang mit AP04/06/16 konkretisieren, belegter öffentlicher Testfall mit zwei guten Antworten. | Referenz, Rechtsstatus, Gegenprobe und publizierbare Kursfassung. |

AP02-Abnahme liefert ein Datenartefakt- und API-Konzept mit Besitz-, Versions- und Eindeutigkeitsregeln, Migrations-/Testplan, dokumentierten Entscheidungen und Nachweis der Abwärtskompatibilität. Umsetzungsschritte richten sich nach dem Umfang von AOT-AP02. [Referenztests V03, V09–V15](AOT_AP01_TestStrategy.md) · [Roadmap](AOT_ROADMAP.md)
