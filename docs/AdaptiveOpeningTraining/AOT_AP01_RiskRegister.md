# AOT-AP01 – Risiken und offene Nachweise

| ID | Risiko und Auswirkung | Priorität | Beobachtung und Maßnahme | Zuständig |
| --- | --- | --- | --- | --- |
| R01 | Unfreigegebene oder unzureichend belegte Kursstrategie gelangt in private Lernempfehlung oder öffentlichen Kurs. | P1 | Strategie-Gate und Quellenlücken aktuell belegt. Exakte Regeln mit quellen- und statusgebundenem Fallback redaktionell und fachlich freigeben. | AOT-AP06/15/16, G24–G27 |
| R02 | Bauernform, Katalogname oder pfadfremder Zug suggeriert nicht vorhandene strategische Anwendbarkeit. | P1 | Gegenbedingungen, Enginebeleg, Editionskontext und explizite Enthaltung. Negative Fälle als Veröffentlichungstest. | AOT-AP03/04/06, G21–G30 |
| R03 | Diagnose benennt einen Denkprozess ohne Evidenz oder wertet akzeptable Alternativen als Fehler. | P1 | Objektive Konsequenz, Hypothese und Nutzer-/Testbeleg getrennt. Stabile alternative Linien und Ablehnung von Nichtanwendungsfehlern. | AOT-AP04/05/07, G12–G14, G33–G35 |
| R04 | Reanalyse verknüpft falsche Position oder verdoppelt Aufgaben. | P1 | Quellenrevision und Replay-Snapshot, eindeutige private Befunde, Aufgabe an Revision, Cache an Suchkontext. Quellkorrektur als eigener Regressionstest. | AOT-AP02/03/05/07, G06–G09, G23, G36 |
| R05 | PostgreSQL lehnt lange Idempotenzscopes ab. | P1 | Reproduktion bei Modul-Hinweis bestätigt. Additiven Scope-Vertrag und Datenerhalt in AP02 definieren, PostgreSQL-Schreibtests für alte und neue Pfade. | AOT-AP02/16, G65 |
| R06 | Baseline-E2E kann zentrale Reimport-, Navigations- und Trainingsteile nicht abnehmen. | P1 | 5 offene Browserfälle nach Fixture-Generierung. Fixture-Archivgrenzen, robuste Selektoren und CI-Vorbereitung prüfen. | AOT-AP03/13/16, G08, G57, G68 |
| R07 | Private Partiedaten gelangen über Cache, Empfehlungen, Logs oder KI-Brief in falschen Scope. | P1 | Owner-FKs/Prüfung, private Referenzen, Löschregeln, redaktionelles Aggregat und Promptregressionen. Keine persönliche PGN im redaktionellen Input. | AOT-AP02/05/15/16, G17, G62–G63 |
| R08 | Neue Module oder Planner verändern historischen Lernstand. | P1 | Versionsgebundene Belege und kompatible Antworten, bestehende Sessions/Cursor beibehalten, Rücknahme/Entwertung bewusst prüfen. | AOT-AP02/08/09/12/16, G46–G48, G64 |
| R09 | Engine-Queue, CPU oder interaktive Suche verdrängen planbare Nutzerarbeit. | P2 | Knoten-/Timeoutprofil, Budget pro Nutzer, exakter Cache, beobachtete Latenz und gut abgegrenzter Benchmark. | AOT-AP03/04/11/16, G15–G18, G66 |
| R10 | Zurückgehaltene Fälle wurden bereits betrachtet oder gespielt und wirken als scheinbarer Transferbeleg. | P2 | Expositionsprüfung über Inhalte, Assists und eigene Partien, unabhängiger Prüfsatz. | AOT-AP10/12/14, G27, G44, G49 |
| R11 | Fortschrittsanzeige verwechselt Wiedererkennen, Praxis und Wirkung. | P2 | Unbeobachtetstatus, Ziel- und Ergebniskohorten, vergleichbare Folgegelegenheiten. AOT-AP14 prüft Änderungen außerhalb des Trainings. | AOT-AP08/12/14, G48–G54, G59 |
| R12 | Fachfreigabe gerät in Compose mangels Wissensworker ins Stocken. | P1 | Startpfade getrennt dokumentiert. Zielinstallation und Freigabe-Job vor Pilotabnahme nachweisen. | AOT-AP06/15/16, G67 |
| R13 | Externes KI-Modell ist unerreichbar, teuer oder produziert ungeeignete Revisionen. | P3 | Optionaler Aufruf nur für belegte Aggregate, manuell/deterministisch weiterarbeiten, Editorabnahme pro Revision. Live-Adapter offen. | AOT-AP15/16, G60–G61 |
| R14 | Gemeinsames SQL-Schema migriert korrekt, erzeugt aber falsche Ergebnisse mit Altdaten. | P1 | Migration und Datenverhalten getrennt prüfen. SQLite/PG, vor-0013-Lernstände, Rollout-/Reanalyse und Rücknahmeszenarien im Testkatalog. | AOT-AP02/16, G64–G68 |

[Prüfergebnisse](AOT_AP01_TestStrategy.md) · [Gap-IDs](AOT_AP01_GapAnalysis.md)
