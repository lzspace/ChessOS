# AOT-AP02 – Prüfbericht und technischer Damengambit-Fall

## Ausgangsstand und Stabilisierung

Auf Branch `work` und dem unveränderten Code von `0a66438` wurden der PostgreSQL-Fehler im Modulhinweis und die fünf Playwright-Ausfälle aus AP01 wiederholt. PostgreSQL wies einen Wert für `idempotency.scope` mit SQLSTATE 22001 ab. Der vorbereitete Browserlauf ergab 10/15. Die 303/303 SQLite- und 302/303 PostgreSQL-Fälle aus AP01 beziehen sich auf denselben Commit. [AP01-Prüfstand](AOT_AP01_TestStrategy.md)

| Ausgangsfall | Einordnung und Änderung |
| --- | --- |
| Modulhinweis mit längerem URL-Scope als 100 Zeichen | Anwendungsfehler auf PostgreSQL. Fester Digest für lange Methoden-/Pfadscopes, Replay vorhandener SQLite-Scopes. Neue Regression mit maximalem Request-Key und zwei Ressourcen, zusätzlich bestehender Hinweistest. |
| Reimport nach Neuladen | Die UI setzte den zuvor ausgewählten Zeitraum auf den Standard zurück. Damit traf der Browser auf ein zusätzliches Archiv ohne passende Fixture. Beim erneuten Öffnen eines bestehenden Profils zeigt die UI jetzt den Zeitraum seines letzten Importauftrags an. Der Test prüft die tatsächlichen Datumseingaben und weiterhin den Dublettenfall. |
| Dashboardnavigation, Repertoire und Training | Mehrdeutige Rollenselektoren fanden beide Ziele, zum Beispiel „Training“ und „Tagestraining“. Exakte zugängliche Namen prüfen dieselben Navigationsziele. Dekorative Pfeile gehören nicht mehr zum zugänglichen Namen. |
| Mobile Repertoire-Ansicht | Nach Freilegung der Navigation wurde ein tatsächlicher Seitenüberlauf sichtbar. Das absolut platzierte, visuell ausgeblendete Tabellenlabel lag außerhalb des Scrollcontainers. Ein positionierter Container begrenzt die Tabelle und ihre Beschriftungen. Der vorhandene 390-px-Überlauftest bleibt bestehen. |
| Feedback und separates Analysebrett | Nach der Navigation erwartete der Test eine Überschrift für die Statusmeldung und fand beim Analysebrett auch den Drehknopf. Er prüft die vorhandene Statusmeldung sowie das exakt bezeichnete Brett und weiterhin die gespeicherte Lösung, den Analyse-Tab und die Folgerunde. |
| Tagesrunde nach Reload | Die verschachtelte native Beschriftung der Budgetauswahl war für die exakte Labelabfrage instabil. Das Combobox-Label ist jetzt ausdrücklich verknüpft. Der Test prüft die persistierte Runde und den Hinweis nach dem Neuladen. |
| Historischer Migrator-Test 0007 → 0008 → Head | Der aktuelle Tagesrunden-Service setzt das aktuelle Schema voraus. Der Test legt den Altversuch jetzt auf dem 0007-Schema an und prüft Daten und Fälligkeit separat nach 0008 und nach 0014. Die produktive Leseroute wird nach dem Upgrade geprüft. |
| UCI-Hängetest unter paralleler Last | Ein Zwischenlauf scheiterte gelegentlich am 100-ms-Startfenster des Python-Testprozesses vor der zu prüfenden Suche. Der UCI-Handshake verwendet das normale Fixture-Startfenster. Suchtimeout und bestehende Beendigungsassertion bleiben identisch. |
| Teststart | CI verwendet `python -m pytest` und erzeugt die vorgesehene Vite-Vorschau-Fixture vor Playwright. Der Browser-Fixture-Server verwendet pro Start eine temporäre SQLite-Datenbank. API-Port und lokaler Chromium-Pfad sind für die Cloud überschreibbar. |

[Backendregressionen](../../backend/tests/test_aot.py) · [Browserkonfiguration](../../web/playwright.config.ts) · [CI](../../.github/workflows/check.yml)

## Technischer Pilotfall

Der Integrationsfall verwendet die Theoriequelle E01/C05 in `CH05/P05` des historisch freigegebenen Damengambit-Kurses 0.2.2. Aus der eigenen Partie nach `1.d4 d5 2.c4 dxc4 3.e3 b5 4.a4 c6 5.axb5 cxb5` wird Weiß am Zug bei Entscheidungs-Ply 11 referenziert. Der gespielte Zug ist `Nf3`. Der bestehende Kursfall erläutert die geöffnete Diagonale für `Qf3`. Der gesonderte anwendungstechnische Test bindet diese Passage, die Lernziel-ID und die Quell-IDs an den privaten Fehler. Der Mechanismus steckt in der belegten Theorieaussage C05. Die strukturierte AP11-Regelversion wird in diesem Fall nicht als öffentlich freigegeben vorausgesetzt.

1. Technische Partie und Kursfassung befinden sich ausschließlich in der Fixture-Datenbank. Der normale Analyseworker speichert freie sowie erzwungene Suchbelege aus einem deterministischen Testadapter und bestätigt die Klasse.
2. AP02 speichert die kritische Stellung und den einmaligen Fehleranker. Separate Hypothesen und Nutzerfeedback demonstrieren die Trennung von Befund und möglicher Ursache.
3. Der vorhandene S4-Erzeugungspfad stellt die Originalaufgabe bereit. Der neue AOT-Bezug verknüpft sie mit der freigegebenen Theoriepassage. Die Tagesrunde ignoriert den Entwurf. Nach testinterner Verifikation nimmt dieselbe Queue die Aufgabe auf.
4. Über den vorhandenen Versuchspfad wird `Qf3` verarbeitet. Ergebnis, Versuch, AOT-Referenz und Fälligkeit bleiben zusammen gespeichert. Ein Retry liefert den gleichen Versuch. Vor der Fälligkeit wird die Aufgabe nicht angeboten und bei Fälligkeit erscheint sie erneut.
5. Die Rücknahme der Testfassung sperrt das Angebot und erhält historische Wissens- und Versuchsbelege. Negative Zugriffstests und Profillöschung belegen Nutzerscope und Kaskaden.

Dieser Test belegt Datenverträge und Abläufe. Der Engine-Adapter simuliert für den Fachablauf relevante Bewertungen auf legalen Linien. Die reale AP01-Stichprobe für R023 bleibt ein separater technischer Schachbeleg. Das Testen der Relation aus privater Partie, Fehler, Quellen, Aufgabe und Termin erteilt keine fachliche Pilotfreigabe. [Pilotfixture und Tests](../../backend/tests/test_aot.py) · [Basisquelle 0.2.2](../../backend/data/knowledge/damengambit-0.2.2.json) · [AP01-Engine-Stichprobe](AOT_AP01_TestStrategy.md)

## Prüfbefehle und Abdeckung

| Prüfung | Ausführung | Ergebnis |
| --- | --- | --- |
| SQLite-Backend | `REQUIRE_STOCKFISH_TESTS=1 make test` | 311/311 im vollständigen Wiederholungslauf bestanden. |
| PostgreSQL-Backend | `TEST_DATABASE_URL=<isolierte PostgreSQL-DB> AOT_MIGRATION_TEST_DATABASE_URL=<separate leere DB> REQUIRE_STOCKFISH_TESTS=1 make test` mit PostgreSQL 17.5 | Vollständiger Lauf 312/313. Ein Altfixture-Fall scheiterte vor seiner Testkorrektur. Gezielter Nachlauf mit der korrigierten Fixture 13/13 bestanden, einschließlich dieses Falls. |
| Migrationen und Abwärtskompatibilität | `backend/tests/test_aot_migration.py` in beiden Suiten. Alembic-Upgrade auf leeren und befüllten Datenbanken, Schemaabgleich, Downgrade auf 0013 und Upgrade erneut. | Vier Fälle (SQLite / PostgreSQL, leer / befüllt) bestanden. Alembic meldet keine zusätzlichen Upgrade-Operationen. |
| Produktionsbuild | `make build` | TypeScript und Vite bestanden. |
| Playwright | `PYTHONPATH=backend .venv/bin/python scripts/prepare_ui_preview.py`, dann `CHESS_E2E_API_PORT=18129 CHESS_E2E_BROWSER_PATH=/usr/bin/chromium npm --prefix web run test:e2e`. Headless und temporäre DB. | 15/15 bestanden. |
| Neues Annotationsformat | `PYTHONPATH=backend .venv/bin/python -m pytest -q backend/tests/test_aot.py::test_board_annotation_contract` | 1/1 separater Unit-Test bestanden. |

Der PostgreSQL-Gesamtbedarf ist durch den Voll- und Nachlauf zusammen abgedeckt. Der PostgreSQL-Hinweisfehler aus AP01 tritt in beiden Läufen nicht mehr auf. Die Läufe verwendeten denselben Anwendungscode. Im SQLite-Wiederholungslauf sind beide korrigierten Testvoraussetzungen enthalten.

Die Backend-Integration prüft außerdem Zugumstellungen mit getrennten Entscheidungspunkten, Reimport über den Offline-Provider, Reanalyse mit verändertem Suchprofil, alte Partierevision, parallele Verarbeitung, zwei getrennte Nutzer, unveröffentlichte bzw. unpassende Quellen und das Replay eines langen SQLite-Altscopes. Migrationstests prüfen vorhandenen S4-Versuch, Kursfortschritt, S7-Fälligkeit, Sitzungsitem und gespeicherte Idempotenzantwort. Vorhandene Tests decken zusätzliche frühere Eröffnungskurse, Übungsformate und reale Stockfish-Pfade ab. [Testfälle](../../backend/tests/test_aot.py) · [Migrationstests](../../backend/tests/test_aot_migration.py)

Außerhalb der technischen Abnahme bleiben Live-Provider- und Zielbetrieb, eine unabhängige fachliche Freigabe und ein kompletter automatisch erzeugter Pilot. Die Prüfung in Cloud ist keine Meldung über einen GitHub-CI-Lauf. [Risiken](AOT_AP01_RiskRegister.md) · [AP03-Übergabe](AOT_AP02_AP03_Handover.md)
