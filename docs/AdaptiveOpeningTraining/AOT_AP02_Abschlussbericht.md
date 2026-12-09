# AOT-AP02 – Abschlussbericht

Die persistente Grundlage für das adaptive Eröffnungstraining ist auf Branch `work` umgesetzt. Ausgangscommit ist `0a664381d7aa4ec521c9cf6e7ca0abb1cbb09ead`, der dokumentierte AP01-Referenzstand. Stand des Berichts ist die Arbeitskopie mit Migration `0014`. [Implementierung und Architekturentscheidungen](AOT_AP02_Implementation.md)

## Lieferumfang

- **Neue Datenobjekte.** Eigene kritische Stellung mit Quellenreplay, Fehleranker mit versionierten Laufbelegen, Ursachenhypothesen, Muster und Mitgliedschaften sowie versionsgebundene Wissens-, Aufgaben- und Versuchsnachweise. Die neun AOT-Tabellen werden additiv angelegt.
- **Wiederverwendete und erweiterte Funktionen.** Partie-, Katalog-, Kurs-, Analyse-, Versuch-, Review- und Planobjekte bleiben führend. Ergänzt wurden interne Persistenzoperationen, private Lernhistorie pro Partie und Diagnosefeedback. S4 bewertet bestehende Brettaufgaben. S7 bewahrt Termine, Hilfe und Versuche in der vorhandenen Tagesrunde.
- **Stabilisierung.** Langem PostgreSQL-Idempotenzscope wird ein fester Schlüssel zugeordnet, vorhandene SQLite-Einträge bleiben abrufbar. Die Browserkorrekturen decken Importzeitraum beim Reload, zugängliche Navigation, Budgetwahl und den mobilen Repertoire-Überlauf ab. Selbe Nutzeraufgaben und Ergebnisassertionen werden weiterhin geprüft.
- **Bewusst zurückgestellt.** Mehrdeutiges Kursmatching, automatische strategische Fehler- und Musterauswahl, generierte Aufgaben, neue Intervall- und Prioritätspolitik, vollständiges Kompetenzmodell sowie Transfer-/Praxisbewertungen folgen mit den jeweiligen Arbeitspaketen.

[Schema und Migration](AOT_AP02_Implementation.md#migration-integrität-und-nutzertrennung) · [Testbericht](AOT_AP02_TestReport.md)

## Geänderte Dateien

| Oberfläche | Dateien |
| --- | --- |
| Persistenz und Service | `backend/app/db.py`, `backend/app/aot.py`, `backend/app/aot_knowledge.py`, `backend/migrations/versions/0014_aot_learning.py` |
| API und Tagesrunde | `backend/app/main.py`, `backend/app/study.py` |
| Produkt-UI-Stabilisierung | `web/src/main.tsx`, `web/src/DailyTraining.tsx`, `web/src/openings.css` |
| Prüfung und Setup | `backend/tests/test_aot.py`, `backend/tests/test_aot_migration.py`, `backend/tests/test_knowledge.py`, `backend/tests/test_slice3.py`, `backend/tests/e2e_server.py`, `web/tests/slice1.spec.ts`, `web/tests/slice2.spec.ts`, `web/tests/training.spec.ts`, `web/playwright.config.ts`, `web/vite.config.ts`, `.github/workflows/check.yml` |
| Projektdokumentation | Implementierungs- und Testbericht, diese Abnahme, AP03-Übergabe, Gap-Status und Roadmap. Die AP01-Dokumente bilden die Ausgangsbasis. |

## Nachweis und Abnahme

| Kriterium | Ergebnis |
| --- | --- |
| AP01 berücksichtigt und aktueller Git-Stand abgeglichen | Derselbe Referenzcommit, zusätzlicher AP01-Dokumentationsstand im Arbeitsbaum. |
| PostgreSQL-Idempotenz und Browserbasis stabilisiert | PostgreSQL-Hinweis und Scope-Regression bestanden. Playwright 15/15. |
| Private Positions-/Fehlerhistorie, Diagnose und freigegebene Quellenrevision | Persistiert und über bestehende Eigentümer- und Versionsgrenzen auflösbar. Reimport und erneute Analyse behalten frühere Belege. |
| Übung, Versuche, Tagesrunde und Fortschritt | S4/S7 werden wiederverwendet. Historische Versuche, Kursfortschritt und aktive bzw. fällige Zustände sind getrennt. |
| Isolation, Idempotenz und Migrationen | Private Pfade, konkurrierende Upserts, Fremdzugriff und Profillöschung im Test. Alembic auf leeren und befüllten SQLite- und PostgreSQL-Datenbanken geprüft. |
| Technischer Pilot und Abgrenzung | E01/C05 der Basisversion 0.2.2, technische eigene Partie, gespeicherter S4-Versuch und fälliger S7-Termin. Die Fachfreigabe des vollständigen AOT-Pilotfalls steht aus. |
| Automatisierte Gesamtausführung und Build | SQLite 311/311 im Volllauf. PostgreSQL 312/313 im Volllauf und 13/13 im Nachlauf einschließlich des korrigierten Altfixture-Falls. Playwright 15/15, zusätzlicher Unit-Test und Produktionsbuild bestanden. |
| Risiken und Übergabe | AP03 erhält Schnittstellen, Quellen- und Revisionsanforderungen, Tests und offene Situationen. |

Die technische Freigabe bezieht sich auf den implementierten Persistenz- und Integrationsumfang. Öffentliche strategische Empfehlung und Kursfreigabe des durchgängigen Pilotfalls bleiben fachliche Arbeit. Relevante Risiken sind fehlende Quellen-/Mechanismenevidenz im Einzelfall, unterschiedliche Suchkontexte und der noch ausstehende Regelvertrag für mehrdeutige Zuordnungen. Die lokale Laufzeitprüfung sagt nichts über eine Live-Chess.com-Anbindung oder einen GitHub-CI-Lauf aus. [Prüfbefehle und Pilot](AOT_AP02_TestReport.md) · [AP03-Übergabe](AOT_AP02_AP03_Handover.md) · [Roadmap](AOT_ROADMAP.md)
