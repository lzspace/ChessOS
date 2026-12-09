# AOT-AP01 – Logisches Datenmodell

Bestehende Tabellen bleiben die Quelle für Partie, Analyseevidenz, Modulinhalt und historische Lernversuche. Die folgenden Namen bezeichnen fachliche Sichten oder Aggregate. Physische Tabellen sind erst dort sinnvoll, wo Identität, Audit, Besitz oder Abfrageverhalten einen eigenen Lebenszyklus erfordern. [ORM](../../backend/app/db.py) · [Übergabe](AOT_AP01_AP02_Handover.md)

| Konzept | Identität und Inhalt | Entscheidung zur Wiederverwendung |
| --- | --- | --- |
| GameOpeningAnalysis | Spiel, Quellhash, Katalog-/Inhalts-/Matching-Version, Kandidaten, letzter Theorienachweis, Abdeckung. | `GameOpening` für bestehendes Repertoire weiter, `PersonalOpeningMatch` und `AnalysisRun` als Belege. Neue versionierte Projektion für die Kandidatenhistorie. |
| CriticalPosition | Spielrevision + Entscheidungs-Ply, FEN davor, Historienbezug, legaler Spielzug, Zugrecht, Gründe, Abdeckung. | Ansicht über `Game/Move/AnalysisDecision`; historische Replayreferenz bzw. privater Snapshot bei Bedarf. Keine universelle Stellungstabelle erforderlich. |
| MechanismOpportunity | Entscheidung, Mechanismus- und Regelrevision, Seite, Zustandsverlauf, Merkmale, Gegenbelege, Konfidenz, Geltungsbereich. | Neuer versionierter Analysebefund mit Versionsbezug in `OpeningModuleVersion`. |
| UserMistake | UUID plus eindeutige eigene Entscheidung; alternativer UCI-Satz, Position und Partie, Bewertungen und Konsequenzen, Klassifikations-, Kontext- und Quellenbezüge, Lernrelevanz, Referenzen zu Theorie, Aufgaben und Reviews, Zeitstempel. | Neuer stabiler privater Anker über `MistakeEvent/MoveClassification`. Laufstände als unveränderliche Belegrevisionen, keine Kopie ganzer Engine-PVs im Fehlerregister. |
| MistakePattern | Nutzer + normalisierter Kontextschlüssel + Regelversion, Mitglieder, unabhängige Partien, Nenner, Zeitfenster und Status. | Neue abgeleitete Projektion und optional explizites Mitgliedschaftsmodell, Rekalkulation aus aktiven Befunden. |
| MistakeDiagnosis | Fehler-ID + Diagnoseversion, F-Kategorie, Belege und Gegenbelege, Lernrelevanz, Konfidenz, Bestätigung/Widerlegung. | Objektive Klassifikation separat. Privates Revisionsprotokoll mit Nutzerfeedback und Verweisen auf spätere Prüfungen. |
| PersonalExercise | Nutzer, Fehler/Gelegenheit, Aufgabe und Revision, UCI-Startkontext, Lernziel, Alternativen, Bewertungsprofil, Expositionsgrenze, Status und Entstehungsregel. | Originalstellung zunächst auf geeignetem `TrainingTask` aufbauen, mit AOT-generierter Zuordnung. Modulkatalog `ModuleExercise` und Strategie-Compiler liefern getrennte Inhalte und Antwortadapter. Erweiterbaren Ursprung erst bei weiteren Aufgabenformaten einführen. |
| ExerciseAttempt | Bestehende attemptspezifische ID + Ursprung, Aufgabenrevision, Antwort, Outcome/Hilfe, Exposition, Zeitpunkt und Prüfer. | Gemeinsames lesbares Ereignis aus `TrainingAttempt`, `ModuleLearningAttempt`, `StrategyPracticeAttempt`. Schreibt weiterhin nach Ursprung. Persistente Projektion erst bei Bedarf. |
| ReviewSchedule | Eigentümer + Zieltyp und Lernzielschlüssel, `due_at`, Stage/Status, Policy und Versionszähler, letzter Wertungsversuch. | `ReviewState`-Semantik und `study.advance` übernehmen. Neuer Namensraum bzw. additive Zielreferenz für unterschiedliche Lernziele, alte Schlüssel erhalten. |
| TrainingSession | Nutzer, Budget, Zone, Aufgabensnapshot, Item-Reihenfolge, Status und Ergebnisse. | `StudySession/StudyItem` und vorhandene Session-UI ausbauen. Modul- und Strategie-Sitzungen behalten ihre bisherige Semantik. |
| UserCompetency | Nutzer, Kompetenzachse, optionales Wissensziel/Mechanismus, Scope, Policyversion, Evidenzmenge, Frische und unbekannt. | Aus Versuchen, Transfer und Partiegelegenheiten ableiten. AP10-Aggregat mit getrennten Themen und Ebenen ergänzen, bei Bedarf read model. |
| PersonalLearningPath | Nutzer, versionierter Plansnapshot, geordnete Theorie-, Kontext- und Übungselemente mit Gründen und Versionsreferenzen. | `PersonalLessonPlan/LearningEvidenceSnapshot` um private Fehler- und Reviewreferenzen erweitern. Historische Snapshotfassungen behalten. |
| TransferAssessment | Outcome und Hilfe, Mechanismus-/Zielbezug, Vergleichsgruppe, vorherige Exposition und Prüfsatzversion. | Typisierte Sicht aus `StrategyPracticeAttempt` bzw. zukünftigem Attempt, getrennt von Lehrvergleich. |
| PracticalAssessment | Aufgabenversuch bzw. spätere Partieentscheidung, Gegnerkonfiguration, Ziel und Abbruch, replizierbare Episode mit Status. | Praktisches Sparring aus `StrategyPracticeAttempt`, spätere Partiebefunde über `CriticalPosition` und `MechanismOpportunity`. Kein doppelter Lernversuch. |

```mermaid
erDiagram
    USER ||--o{ GAME : besitzt
    GAME ||--o{ MOVE : enthaelt
    GAME ||--o{ ANALYSIS_RUN : analysiert
    ANALYSIS_RUN ||--o{ MOVE_CLASSIFICATION : klassifiziert
    ANALYSIS_RUN ||--o{ POSITION_EVALUATION : belegt
    GAME ||--o{ GAME_OPENING_ANALYSIS : ordnet_zu
    GAME ||--o{ CRITICAL_POSITION : liefert
    CRITICAL_POSITION ||--o{ MECHANISM_OPPORTUNITY : begruendet
    OPENING_MODULE_VERSION ||--o{ MECHANISM_OPPORTUNITY : liefert_regel
    CRITICAL_POSITION ||--o| USER_MISTAKE : stabilisiert
    USER_MISTAKE ||--o{ MISTAKE_EVIDENCE_REVISION : belegt
    ANALYSIS_RUN ||--o{ MISTAKE_EVIDENCE_REVISION : liefert
    USER_MISTAKE ||--o{ MISTAKE_DIAGNOSIS : vermutet
    MISTAKE_PATTERN ||--o{ PATTERN_MEMBER : gruppiert
    USER_MISTAKE ||--o{ PATTERN_MEMBER : gehoert_zu
    USER_MISTAKE ||--o{ PERSONAL_EXERCISE : veranlasst
    PERSONAL_EXERCISE ||--o{ EXERCISE_ATTEMPT : wird_bearbeitet
    PERSONAL_EXERCISE ||--o| REVIEW_SCHEDULE : wird_geplant
    TRAINING_SESSION ||--o{ TRAINING_ITEM : plant
    PERSONAL_EXERCISE ||--o{ TRAINING_ITEM : ist_aufgabe
    EXERCISE_ATTEMPT ||--o| TRANSFER_ASSESSMENT : belegt
    EXERCISE_ATTEMPT ||--o| PRACTICAL_ASSESSMENT : belegt
    USER ||--o{ PERSONAL_LEARNING_PATH : lernt
    USER ||--o{ USER_COMPETENCY : entwickelt
```

Der Review-Bezug kann in späteren Paketen auf eine private Aufgabenfamilie zeigen und mehrere Übungsrevisionen zusammenfassen. Modulquellen und Regel-/Lernziel-IDs sind als `version_id + local_id` auflösbar. Gleiche lokale IDs aus zwei Modulen gehören nur mit fachlich geprüfter Aliasbeziehung zusammen. Extern sichtbare Objekt-IDs werden gegen Nutzerbesitz geprüft. Snapshot-IDs werden versioniert, Zeitstempel sind UTC.

## Integrität und Leseindizes

- Bestehende Analyselauf- und Attempt-Eindeutigkeiten übernehmen. Schreibpfad dedupliziert Entscheidungsschlüssel, Belegrevision, Diagnoseversion, Aufgabenziel und Request-ID. Payloadkonflikte mit gleicher Request-ID sind 409. Transaktion verknüpft Versuch, Sitzungsitem und terminierten Review. Generierung und Engineprüfung laufen außerhalb längerer Schreibtransaktionen.
- Indizes für `(user_id, state, due_at, id)`, `(user_id, updated_at, id)`, `(game_id, source_hash, decision_ply)`, inhaltliche Referenz `(version_id, local_id)`, Suchkontext sowie `(user_id, mechanism_family, occurred_at)`. Eindeutigkeit am DB-Schlüssel, FKs/Ownerprüfung und getestete Kaskaden bei den abhängigen Objekten.
- Zustände für Fehler `active / pending_verification / superseded / source_unavailable`; Aufgabe `draft / verified / active / paused / retired`. Alte korrekte Versuche bleiben an ihrer Version. Kursrücknahme sperrt neue Veröffentlichung oder Aufgabenstart aus dieser Quelle. Private Anzeige früherer Ergebnisse folgt Rechte- und Löschkonzept.
- Eigene Daten exportieren als versionierte JSON/PGN-Ausgabe mit IDs und Ergebnissen. Lizenzpflichtigen Kursinhalt als Referenz. Profile-/Kontolöschung entfernt private Snapshots, Versuche/Bezüge, Reviewdaten, Idempotenzantworten und private Caches gemäß Besitz. Was beim Entfernen einzelner Partien fachlich erhalten bleiben soll, wird in AP02 entschieden und muss ohne PGN-/Personenbezug darstellbar sein. [Zielarchitektur](AOT_AP01_TargetArchitecture.md)
