# AOT-AP02 – Implementierung des individuellen Wissensmodells

Ausgangspunkt ist `0a664381d7aa4ec521c9cf6e7ca0abb1cbb09ead` auf Branch `work`. Der Commit entspricht dem AP01-Referenzstand. Im Arbeitsverzeichnis lagen zusätzlich die AP01-Dokumente und der Querverweis aus den AL-Slices vor. Es gab keine abweichende Implementierung der Matchanalyse, Kursfreigabe, Versuche oder Tagesrunde. Die konzeptionellen Verträge stammen aus der AP01-Übergabe. [AP01-Bericht](AOT_AP01_Abschlussbericht.md) · [AP01-Übergabe](AOT_AP01_AP02_Handover.md) · [Zielarchitektur](AOT_AP01_TargetArchitecture.md)

## Architekturentscheidungen und Datenmodell

| Fachliche Entität | Entscheidung | Implementierung und Begründung |
| --- | --- | --- |
| GameOpeningAnalysis | REUSE | `GameOpening` bleibt die Katalogprojektion, `PersonalOpeningMatch` die bisherige Modulzuordnung. Die kritische Stellung speichert den gefundenen Katalogkontext. Eine mehrdeutige, versionierte Kandidatenanalyse der eigenen Partie folgt in AP03. |
| CriticalPosition | CREATE | Privater Replayanker, eindeutig über `game_id + source_hash + ply`. Speichert Start-FEN, bis zur Entscheidung notwendige UCI-Historie, FEN davor/danach, tatsächlichen UCI-Zug und Seite. Zugnummer wird aus der FEN abgeleitet. Vollständiges PGN bleibt in `Game`. Eine ausschließlich auf `Move.id` gestützte Referenz würde nach einer Providerkorrektur den Replay verlieren. |
| MechanismOpportunity | DEFER | `AotKnowledgeLink` trägt belegte Mechanismen-/Referenz-IDs bei geeigneter freigegebener Inhaltsfassung. Gelegenheit, Merkmale und Gegenbelege werden erst mit den inhaltlichen Regeln der AP03/04 modelliert. |
| UserMistake | CREATE | Ein Fehleranker je kritischer Stellung. `MistakeObservation` fügt je zugelassenem `AnalysisRun` einen Befund hinzu, mit Fremdschlüsseln zu `MoveClassification` und dem freien/erzwungenen Bewertungsvergleich. Bewertung, Engineparameter und PVs bleiben in den Analyseobjekten. |
| MistakeDiagnosis | CREATE | 0:n Hypothesen je Befund mit F01–F13, Regel-/Diagnostikversion, Begründung, Konfidenz, Relevanz, Prüfstatus und getrenntem Nutzerfeedback. Der objektive Beleg und ein optionaler Wissensbezug bleiben eindeutig adressierbar. |
| MistakePattern | CREATE | Nutzergebundene Identität aus Kategorien- und Kontextschlüssel. `MistakePatternMember` verknüpft mehrere Fehler. Beobachtungszahl und erster/letzter Zeitpunkt ergeben sich aus Mitgliedschaften. Gelegenheitsnenner optional. Automatische Gruppierung und quellübergreifende Vergleichspolitik folgen in AP05. |
| PersonalExercise | EXTEND | `PersonalExercise` bindet eine unveränderliche Zuordnung an genau eine vorhandene `TrainingTask`-Revision. Enginegeprüfte Fortsetzung, legaler Spielzug und dynamische Alternativprüfung bleiben bei S4. Der Begleitdatensatz ergänzt Lernziel, Quellen- und Mechanismenbezug, Erklärung, Brettmarkierungen und Freigabezustand. Die Aufgabe bleibt über die S4-ID öffnungsunabhängig adressierbar. |
| ExerciseAttempt | EXTEND | `TrainingAttempt` bleibt die schreibende Quelle. `AotAttemptLink` erfasst maximal eine optionale Aufgabenbindung je Versuch. Altversuche bleiben unbeeinflusst und bekommen keinen rückwirkenden Kontext. Ergebnis, Zeitpunkt, gespielter Zug, Hilfe und unabhängige Lösung stehen im ursprünglichen Versuch. |
| ReviewSchedule | EXTEND | `ReviewState` und `StudyItem` verwenden den bestehenden Scheduler. AOT-Aufgaben haben eine aus ihrer Aufgabenrevision abgeleitete Reviewfamilie. Vorhandene stellungsgebundene Familien bleiben für alte Aufgaben und offene Altitems auflösbar. Erfolge/Misserfolge werden aus abgeschlossenen Reviewversuchen abgeleitet. AP08 erhält den Ansatzpunkt für zielübergreifende Folgerevisionen und Priorität. |
| TrainingSession | REUSE | `StudySession`/ `StudyItem` liefern Budget, Termin, Reihenfolge, Versuch und Wiederaufnahme. Eine zweite Queue oder neue Brettoberfläche wird dafür nicht benötigt. |
| UserCompetency | DEFER | Lernziel, Wissenskontext und unabhängiger Versuch liefern Eingangsevidenz. Bestehende AP10-Kompetenzbelege bleiben eigenständig. Ohne Beobachtung erzeugt AP02 keinen Kompetenzwert. |
| PersonalLearningPath | REUSE | `PersonalLessonPlan` und `LearningEvidenceSnapshot` bleiben der Pfad für bestehende Pläne. AP09 kann persönliche IDs und Wissensziele aus AP02 aufnehmen. |
| TransferAssessment | DEFER | `StrategyPracticeAttempt` und die bekannten Expositionsdaten bleiben die Quelle. Neue Transferkriterien gehören in AP10/AP12. |
| PracticalAssessment | DEFER | Aktuelle Sparring- und Partiebelege bleiben referenzierbar. Eigene Praxisbewertungen folgen in AP11/AP12. |

```mermaid
erDiagram
    GAME ||--o{ CRITICAL_POSITION : enthält
    CRITICAL_POSITION ||--o| USER_MISTAKE : verankert
    USER_MISTAKE ||--o{ MISTAKE_OBSERVATION : historisiert
    ANALYSIS_RUN ||--o{ MISTAKE_OBSERVATION : belegt
    MISTAKE_OBSERVATION ||--o{ MISTAKE_DIAGNOSIS : begründet
    MISTAKE_OBSERVATION ||--o{ AOT_KNOWLEDGE_LINK : zitiert
    OPENING_MODULE_VERSION o|--o{ AOT_KNOWLEDGE_LINK : veröffentlicht
    USER_MISTAKE ||--o{ MISTAKE_PATTERN_MEMBER : gruppiert
    MISTAKE_PATTERN ||--o{ MISTAKE_PATTERN_MEMBER : enthält
    AOT_KNOWLEDGE_LINK ||--o{ PERSONAL_EXERCISE : kontextualisiert
    TRAINING_TASK ||--o| PERSONAL_EXERCISE : stellt
    PERSONAL_EXERCISE ||--o{ AOT_ATTEMPT_LINK : bindet
    TRAINING_ATTEMPT ||--o| AOT_ATTEMPT_LINK : belegt
    TRAINING_ATTEMPT o|--o{ STUDY_ITEM : beantwortet
```

**Positionsidentität.** Der Replayanker ist jeweils eine eigene Entscheidung. Der vergleichbare `position_key` verwendet Aufstellung, Zugrecht, Rochaderechte und nur legale En-passant-Rechte. Zugumstellungen können denselben Indexwert ergeben. Historie und vollständige FEN bleiben für Wiederholung, Zähler und exakten Replay separat erhalten. Bei korrigierter PGN kann neuer Rohstand unter neuem Hash gespeichert werden. Ein historischer Stand ohne zuvor gesicherten Replay wird als nicht rekonstruierbar gemeldet. [ORM](../../backend/app/db.py) · [Replay und Befunde](../../backend/app/aot.py) · [Positionsindex](../../backend/app/openings.py)

**Lebenszyklus.** `CriticalPosition` kann bereits vor einem Fehlerbeleg vorliegen. Neue Fehleranker benötigen eine bestätigte Klasse `mistake` oder `blunder` und passende exakte, legale Vergleichslinien eines abgeschlossenen Laufs. Eine spätere bestätigte Nichtfehlerbewertung kann den aktuellen Befund überholen. Bei einer neuen Quellrevision bleibt der bisherige Beleg historisch mit Status `source_changed`. Hypothesen haben einen eigenen Prüfstatus, eine Selbstauskunft ändert die objektive Klassifikation nicht. Aktive AOT-Aufgaben benötigen eine verifizierte Aufgabenbindung, eine veröffentlichte Wissensfassung und den jüngsten gespeicherten Befund. Tagesstatus und Fälligkeit bleiben im S7-Scheduler. [Befundservice](../../backend/app/aot.py) · [S7](../../backend/app/study.py)

## Wissens- und Quellenrevision

Die Zuordnung speichert die UUID der Inhaltsversion, Modul-ID, Inhaltsversion und Inhaltshash sowie kapitel- und versionslokale IDs. Der Pfad muss zum Kapitel gehören, das Lernziel muss dort vorkommen und der referenzierte Ply muss zum gespeicherten Brettschlüssel passen. Der Claim muss zur umliegenden Theoriepassage oder zum exakten Fehlerbeispiel gehören und auf freigegebene Quellen verweisen. Wenn strukturierte Strategiedaten freigegeben sind, lassen sich Variante, Mechanismus, Bauernstruktur, Referenzstellung und Quellenpassagen ebenfalls festhalten. Das bestehende Release-Gate bleibt maßgeblich. Eine belegte Aussage aus der freigegebenen Basisfassung kann als Theoriebezug dienen. Eine fachlich nicht freigegebene Strategieversion kann dadurch nicht veröffentlicht werden.

Eine neue Lektion, überarbeitete Quelle oder Regel erhält den eigenen Kursstand. Historie verweist weiterhin auf die beim Speichern gültige Fassung. Rücknahme beendet den AOT-Aufgabenstart und die erneute Auswahl. Bei physischer Löschung des Releases dokumentiert die historische Referenz den früheren Hash und die lokalen IDs mit Status `unavailable`. Damit kann die Historie das frühere Ergebnis zeigen, ohne gelöschten Kursvolltext erneut zu veröffentlichen. [Wissensreferenzen](../../backend/app/aot_knowledge.py) · [Kursfreigabe](../../backend/app/knowledge.py)

## Migration, Integrität und Nutzertrennung

Migration `0014` erstellt neun private AOT-Tabellen. Die Einführungsrelationen verweisen auf Partie, Analyse, freigegebene Kursfassung, S4-Aufgabe und S4-Versuch. Bestehende Tabellen und Zeilen werden beim Upgrade nicht umgeschrieben. Ein separater, optionaler 1:1-Versuchsbezug vermeidet den SQLite-Neuaufbau der von `StudyItem` referenzierten Versuchstabelle. Fremdschlüssel mit Kaskade und Eindeutigkeiten verhindern verwaiste Lernanker und Duplikate. Zusätzliche Indizes bedienen Positionsschlüssel, Laufbezug, Fassung, Muster-Mitgliedschaft, Aufgaben- und Versuchsnachweis. Downgrade auf `0013` entfernt die neuen AOT-Tabellen und damit deren Inhalte. Die Kompatibilitätstests verwenden eigene leere und gefüllte Testdatenbanken. [Migration](../../backend/migrations/versions/0014_aot_learning.py) · [Migrationstests](../../backend/tests/test_aot_migration.py)

Alle privaten AOT-IDs werden über Nutzer und Partie, Aufgabe oder Muster aufgelöst. Die Analyse muss dem gleichen Nutzer und der Entscheidung derselben Partierevision entsprechen. Zitations-, Diagnose- und Aufgabenoperationen prüfen ihre gemeinsame Belegkette. Die Projektion übernimmt keine externen Nutzer-IDs. Authentifizierung, Schreibschutz und `Cache-Control: no-store` stammen vom bestehenden API-Stack. Profillöschung kaskadiert von der Partie bis zu Belegen, Aufgaben und Versuchen. Leere Muster werden entfernt und betroffene übergreifende Nenner entwertet. Kursfassungen bleiben über den getrennten Redaktionseigentümer bestehen. Der private Export ist die paginierte Lernhistorie pro Partie plus der vorhandene PGN-Endpunkt. Ein Sammel-Export und eine neue Kontolöschoberfläche sind nicht erforderlich für diesen Durchstich. [HTTP-Schnittstellen](../../backend/app/main.py) · [Lösch- und Historienbeziehungen](../../backend/app/aot.py)

## Idempotenz und konkurrierende Verarbeitung

In PostgreSQL passt der vollständige Pfad mit zwei UUIDs nicht in `idempotency.scope VARCHAR(100)`. Längere Scopes erhalten `sha256:` plus 64 Hexzeichen des vollständigen Methoden-/Pfadwerts. Besitzer und Maximalgröße des Request-Keys von 80 Zeichen bleiben Teil der bisherigen Eindeutigkeit. Die Suche prüft zusätzlich den vollen Pfad, damit bereits gespeicherte lange SQLite-Einträge weiter greifen. Kurze Scopes behalten die bisherige Form und Profil-Löschzuordnungen. Eine generelle Vergrößerung oder unbeschränkt indizierte Pfadwerte würden verschobene Längengrenzen erzeugen. Das Umschreiben vorhandener Idempotenzzeilen ist entbehrlich.

AOT-Schreibvorgänge verwenden `learning_write(db,user_id)`. PostgreSQL sperrt das Nutzerobjekt, SQLite startet `BEGIN IMMEDIATE`. Die Matchanalyse behält ihre vorhandene Laufidentität, Retry-Generationen und Engineparameter. Ein stabiler Fehleranker kann mehrere Laufbelege enthalten. Dieselbe verifizierte Nutzereingabe wird vor erneutem Einfügen aufgelöst, und Constraints sichern die Identitäten zusätzlich ab. Versuch, AOT-Bezug und Reviewtermin werden im bestehenden Schreibpfad gemeinsam gespeichert. [Scope und API](../../backend/app/main.py) · [Transaktionen](../../backend/app/aot.py) · [Review](../../backend/app/study.py)

## Schnittstellen

| Operation | Eingabe, Rückgabe und Grenzen |
| --- | --- |
| `aot.save_position` | Eigentümer, Spiel-ID, Quellhash und 1-basierter Entscheidungs-Ply. Liefert oder erzeugt die eigene rekonstruierbare kritische Stellung. |
| `aot.observe_decision` | Eigentümer, Lauf-ID und Ply. Liefert unveränderlichen Laufbeleg am privaten Fehleranker. Fehlende, nicht bestätigte oder widersprüchliche Analyse ist ein Konflikt. |
| `aot_knowledge.link_theory` | Eigentümer, Beleg-ID, freigegebene Fassung, typisierte Theorie-/Quellenreferenz. Liefert stabile Wissensverknüpfung. |
| `aot.diagnose`, `aot.save_pattern` | Private Beleg- bzw. Fehler-IDs und fachliche Parameter. Fehldiagnose und Muster werden strukturiert abgelegt. Das automatische Auswählen und Generieren bleibt Aufgabe der Folgepakete. |
| `aot.bind_exercise` | Eigene S4-Task-ID mit bestätigtem Fehler, passendem Wissensbezug, Erklärung und optionalen Markierungen. `verified=True` ist ein interner Aufruf nach externer fachlicher Validierung. Eine konkurrierende Zuordnung derselben Aufgabenrevision liefert 409. |
| `GET /v1/games/{game_id}/learning-history` | Authentifiziert, optional `after` und `limit` bis 50. Positionen und historische Analyse-/Quellenbezüge, Hypothesen, Muster, verknüpfte Versuche und Reviewstand. Fremde Partie liefert 404. Eigene Versuchsantworten und Erklärung/Markierungen sind nach einem Versuch abrufbar. |
| `PUT /v1/learning-diagnoses/{id}/feedback` | Authentifiziert und CSRF-geschützt. `response` ist `recognized`, `new_to_me`, `different_reason` oder `unsure`. Gleicher Wert ist wiederholbar, fremde ID liefert 404. |
| Bestehende Trainings- und Tagesrouten | `/v1/training/tasks/{id}/attempts`, `/v1/study/sessions` und Item-Aktionen verarbeiten Aufgaben wie bisher. Die bestehende Bewertung und Queue speichern den neuen Link optional beim Versuch. |

[Gegenproben und Testergebnisse](AOT_AP02_TestReport.md) · [AP03-Übergabe](AOT_AP02_AP03_Handover.md)
