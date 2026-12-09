# Umsetzungsslices: Adaptive Eröffnungslektionen

Für den aktuellen Stand von ChessOS und die Weiterführung dieser Slices im adaptiven Eröffnungstraining siehe [AOT-AP01-Abschlussbericht](AdaptiveOpeningTraining/AOT_AP01_Abschlussbericht.md) und [AOT-Roadmap](AdaptiveOpeningTraining/AOT_ROADMAP.md).

Stand: 8. Dezember 2026. Grundlage: [Fach- und Architekturkonzept](Adaptive_Lektionen_Konzept.md). Die Slices erweitern den vorhandenen Trainer. Vorhandene veröffentlichte Inhalte bleiben unveränderlich; neue KI-Theorie wird nicht ungeprüft ausgeliefert.

**Umsetzungsstand:** AL1 ist mit Migration 0011, privaten APIs und Kursoberfläche umgesetzt. AL2–AL6 sind konzipiert und noch nicht umgesetzt. Die bisherige Kurs-/Übungsfreigabe wird dadurch nicht durch eine neue KI- oder menschliche Freigabe ersetzt.

**Prüfstand:** 229 Backendtests einschließlich 16 AL1-Abnahmefällen bestehen; TypeScript-/Produktionsbuild und Migrationsvergleich bestehen. Acht synthetische Auswahlfälle am echten Damengambit-Inhaltsgraphen bestehen. Manuell in der isolierten Browservorschau geprüft: Planerstellung, gespeicherten Plan erneut öffnen, Kapitelstart, Filterwechsel und mobile Breite 390 px ohne Seitenüberlauf. Die Playwrightfälle sind angelegt und lassen sich auflisten; eine erfolgreiche automatisierte Browserausführung wird nicht behauptet.

## Reihenfolge und Abhängigkeiten

| Slice | Nutzbares Ergebnis | Abhängigkeit | Abnahme |
| --- | --- | --- | --- |
| AL1 – Persönlicher Lernfokus | Im Kurs einen gespeicherten, begründeten Kapitelplan aus eigenen Partien und Modulversuchen erzeugen und wieder öffnen | Vorhandene Analyse-, Modul- und Lerninfrastruktur | Eigene aktuelle Evidenz, keine Ergebnisdiagnose, Voraussetzungen, unbekannte Analyse, private Zugriffe, Rücknahme und veraltete Belege korrekt behandelt |
| AL2 – Persönliche Lernrunde | Plan annehmen; Kapitel, Modulübungen und geprüfte eigene Quellaufgaben in einer stabilen Runde bearbeiten | AL1 | Eigener unveränderlicher Umfang/Abschluss, Fortsetzen im Dashboard, 100 % bleibt abgeschlossen, neue Vertiefung eigener Plan, Rückmeldung und Wiederholungen korrekt |
| AL3 – Lernzustand und Wiederholung | Aufgabenfamilien und tatsächliche Exposition über Versionen verfolgen, Aufgaben nach Nachweisen gewichten, Modulaufgaben an S7 anbinden | AL2 | Erstleistung/Hilfe/Erinnerung getrennt, kein Zurücksetzen durch neue IDs, zeitversetzte Vergleiche, korrekte Migration |
| AL4 – KI-Verbesserungsvorschläge | Klickfeedback und ungeklärte Befunde bündeln, KI erzeugt konkrete strukturierte Änderungsentwürfe | AL1; AL3 für Langzeitbefunde | Keine Veröffentlichungsrechte für KI, Herkunft/Unsicherheit sichtbar, keine ungefragte Übernahme privater Partien, Kostenlimit und deterministischer Fallback |
| AL5 – Menschliche Admin-Abnahme | Vorher/Nachher, Brettvorschau, Prüfungen, Teilübernahme, hashgebundene menschliche Abnahme und neue Kursversion | AL4 | Veraltete Basis/Prüfung und KI-Selbstfreigabe gesperrt; Teilübernahme neu geprüft; Rücknahme und Konflikte nachvollziehbar |
| AL6 – Kontrollierte Weiterentwicklung | Evaluation von Prompt-/Modell-/Policyrevisionen, spätere Partiegelegenheiten und redaktionelle Pflege | AL3/AL5 | Zurückgehaltener Prüfsatz, keine Gewinnquote als Kausalnachweis, explizite Policyfreigabe, unveränderliche Versuchs-/Kursversionen |

AL4 kann Entwürfe sammeln, bevor AL5 fertig ist. Neue fachliche KI-Inhalte gelangen jedoch erst mit AL5 in die Auslieferung. In keinem Slice ist ein automatisches Nachtrainieren von Modellgewichten vorgesehen.

## AL1: verbindlicher Umfang

### Nutzerablauf

1. Einen veröffentlichten Kurs öffnen.
2. Unter „Dein persönlicher Lernfokus“ Farbe/Zeitformat wählen und „Lernplan erstellen“ auslösen.
3. Die Anwendung untersucht bis zu 1.000 passende Partien der vergangenen 90 Tage, aktuelle erfolgreiche Analysen und vorhandene Modulversuche.
4. Sie speichert einen unveränderlichen Evidenzsnapshot und einen darauf basierenden Kapitelplan. Gleiches Material mit gleichen Filtern am selben UTC-Tag erzeugt denselben Plan.
5. Pro Kapitel sind Auswahlgrund, Belegzahlen und Voraussetzungen sichtbar. „Kapitel öffnen“ führt direkt in die vorhandene freigegebene Brettansicht.
6. Beim erneuten Öffnen wird der gespeicherte Plan geladen. „Neu berechnen“ erzeugt bei geändertem Stand eine neue Fassung, ohne die alte zu überschreiben.

### Auswahlpolicy `personal-opening-focus-v1`

- Nur veröffentlichte, zur Perspektive passende Inhaltsversionen; keine neuen Theoriebehauptungen.
- Exakter Fehler aus aktuellem erfolgreichem Analyselauf, bestätigter Klassifikation und Fehlerereignis. Gleiche Stellung und gleicher Zug dürfen ein vorhandenes freigegebenes Fehlermuster verbinden; allgemeine Vorläufer werden als solche benannt.
- Mindestens drei unterschiedliche Belegpartien bedeuten wiederkehrend. Sonst schwerer Einzelfall (ab 0,20 Verlust), sonst bestätigter Einzelfall (ab 0,10). Das sind versionierte Produktregeln.
- Danach: Kapitel mit fehlgeschlagenen/unterstützten Modulversuchen, persönlich erreichte Kapiteläste, abschließend Grundlagen.
- Ein Kapitelast zählt nur über öffentliche Stellungen ab mindestens drei Halbzügen Historie, die innerhalb dieses Moduls eindeutig diesem Kapitel zugeordnet sind. Reine Modul-Erkennungsstellungen werden dafür ausgeschlossen. Gemeinsame Startstellungen oder ein einzelner erster Zug belegen keinen Variantenbedarf. Wenn eine solche Zuordnung fehlt, wird keine Häufigkeit für den Ast erfunden.
- Die Auswahl nimmt bis zu drei Schwerpunkte auf. Erforderliche Kapitel- und Lernzielvoraussetzungen werden davor eingefügt und dürfen die Zahl erhöhen. Ein fehlender öffentlich erklärbarer Voraussetzungsknoten sperrt die Auswahl statt eine Abhängigkeit zu überspringen.
- Ohne belastbare persönliche Daten: veröffentlichter Grundlagen-Einstieg mit ausdrücklich ausgewiesenem Fallback. Kein „Schwäche“-Label und keine Diagnose aus Sieg/Niederlage.
- Ratingwerte werden nicht zwischen Anbietern umgerechnet. Nicht analysiert bleibt unbekannt. Private Partietexte werden weder an ein Sprachmodell gesendet noch in gemeinsame Kurse kopiert.

### Daten und Auslieferung

Neue Tabellen: `learning_evidence_snapshots` und `personal_lesson_plans`, beide nutzergebunden und versioniert. Die Datensätze speichern Filter, begrenzten Eingabebestand, Analyse-/Quellhashes, Coverage, zugeordnete Belege, Lernversuchsnachweise, Auswahlpolicy, Planhash und Referenzen auf veröffentlichte Kapitel.

Neue Schnittstellen:

- `POST /v1/personal-lesson-plans`: Plan aus einer veröffentlichten `version_id`, optional `color` und `time_class` erzeugen.
- `GET /v1/personal-lesson-plans?version_id=...`: eigene gespeicherte Fassungen (begrenzt).
- `GET /v1/personal-lesson-plans/{id}`: eigener Plan mit unveränderlichem Snapshot, aktuellem Inhaltsstatus und Prüfung, ob Quellbelege noch gültig sind.

Gelöschte oder geänderte Quellbelege sowie geänderte Analyse-/Versuchsevidenz markieren einen Plan als veraltet. Er wird nicht weiter als aktuell belegte Empfehlung dargestellt; Neuberechnung ist möglich. Zurückgezogene Kurse können über Planlinks nicht erneut geöffnet werden. Historische Pläne bleiben nachvollziehbar, private gelöschte Belegdetails werden nicht weiter ausgegeben. Ein Admin erhält über diese Routen keinen Zugriff auf fremde Pläne.

### Bewusste Grenze

AL1 ist ein **Kapitelplan zum Lernen**, noch keine neue gemischte Aufgabenrunde. Vorhandene Modulübungen, Tagestraining und Kursfortschritt funktionieren weiter mit ihrem bestehenden Umfang. Es wird kein persönlicher 100-Prozent-Abschluss behauptet. Planannahme, eigener Fortschritt und auf den Plan begrenzte Übungsrunden sind AL2.

AL1 enthält noch keine generative KI. Die deterministische Auswahl bildet die prüfbare Grundlage und später den Ausfallpfad der KI. AL4 ergänzt KI-Entwürfe; AL5 die neue verbindliche menschliche Freigabe.

### Prüfungen

- Häufig erreichte Eröffnung ohne Analyse: Repertoirebezug sichtbar, Analyse unbekannt, keine Fehlerschwäche.
- Bestätigter Fehler in drei Partien: passendes Kapitel mit exaktem Beleg und vorangestellten Voraussetzungen.
- Fehler vor der charakteristischen Eröffnungsstellung: nur begrenzte Vorläuferzuordnung.
- Niederlage ohne bestätigten passenden Fehler: keine künstliche Priorisierung.
- Gleiches Material: identischer gespeicherter Plan; neue Evidenz: neue Fassung.
- Andere Farbe/anderes Zeitformat: getrennte Datenbasis.
- Fremder Nutzer: 404 beziehungsweise leere Liste.
- Geänderte/gelöschte Quellpartie, neue Analyse, zurückgezogene Version: keine stille Weiternutzung alter Auswahlgründe.
- Migration erhält vorhandene Module, Lernversuche und Fortschritte.

## AL2–AL6: vorbereitete technische Entscheidungen

**AL2:** `PersonalLessonPlanItem` mit Herkunft `module_exercise` / `game_task` / Kapitel; Annahme mit eingefrorenem Umfang; eigene Sitzungsreferenz und Fortschrittsregeln. Bestehende Quellaufgaben dürfen nur mit gültigem Freigabestatus referenziert werden. Planänderung erzeugt eine neue Fassung. Der Dashboardadapter zeigt angenommene unvollständige Pläne, abgeschlossene Pläne bleiben abgeschlossen.

**AL3:** Expositionsereignisse anhand tatsächlicher Inhaltsauslieferung und semantischer Aufgabenfamilie, Lernzielzustände mit Zählern und Unsicherheit, Adapter an vorhandene Wiederholungslogik. Eine neue Inhalts-ID löscht keine frühere Hilfe. Reservierte Vergleichsstellungen dürfen nicht in den Erklärungskontext gelangen.

**AL4:** `LessonFeedbackEvent`, `LessonImprovementProposal`, zugelassene `ProposalEvidence`, `GenerationRun`; Kategorien „unklar“, „zu einfach“, „fehlt“, „möglicher fachlicher Fehler“. Entwürfe trennen Beobachtung, Ursachenhypothese und Änderung. Roh-PGN oder andere private Daten sind keine allgemeine redaktionelle Eingabe ohne passende Freigabe. Modellanbieter/Verarbeitungsort müssen vor Aktivierung festgelegt sein.

**AL5:** `HumanReviewDecision` an Kandidaten- und Prüfbefundhash binden, UI-Vergleich/Teilübernahme und atomarer Build. Die bestehenden Import-/Validierungs-/Publikationsrouten werden erweitert. Die frühere Pilotkennzeichnung ist keine neue menschliche Abnahme. Eine Inhaltsänderung nach Review macht die Freigabe ungültig.

**AL6:** Vorab definierte Evaluationsfälle und Kennzahlen für geänderte Aufgaben, Auswahl und Sprache. Evaluation auf nicht bereits als Entwicklungsmaterial genutzten Fällen. Verluste und Fehlerquoten brauchen geprüfte Gelegenheiten als Nenner. Neue Policies und Modelle erhalten eigene Versionen und explizite Freigaben.
