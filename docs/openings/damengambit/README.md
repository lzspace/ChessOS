# Damengambit 0.3.0 – veröffentlichter Pilotkurs

Die lokale Anwendung führt 0.3.0 als veröffentlichte Fassung mit sechs Kapiteln und 24 strategischen Übungen. Dieselbe Version unterstützt das private Kompetenzprofil, den persönlichen Lernfokus und die redaktionelle Weiterentwicklung.

[Importpaket](../../../backend/data/knowledge/damengambit-0.3.0.json) · [Abnahme und Veröffentlichung](AP13_Validierung_und_Veroeffentlichung.md) · [Kompetenzmodell](AP10_Kompetenzmodell.md) · [Persönlicher Lernfokus](AP11_Individueller_Lernfokus.md) · [Kursredaktion](AP12_Redaktionelle_Weiterentwicklung.md)

# AP02 – Quellenbasierte Wissensgrundlage vom 8. Dezember 2026

[Quellenanalyse und Ergebnisse](AP02_Quellenanalyse.md) · [Lektionserweiterungen](AP02_Lektionserweiterungen.md) · [Validierung und offene Fragen](AP02_Validierungsbericht.md) · [Übergabe an AP03](AP02_AP03_Handover.md).

Die fachlichen Austauschdateien verknüpfen Quellen, Mechanismen, Varianten, Referenzstellungen, Modellpartien und Übungskandidaten. Sie enthalten noch keine produktive Kurserweiterung. Quellenillustrationen, eigene Rekonstruktionen und tatsächliche Engineprüfungen sind getrennt gekennzeichnet; die offenen Freigabefragen bleiben sichtbar.

# AP01 – Bestandsaufnahme vom 8. Dezember 2026

[Bestandsaufnahme und Gap-Analyse](AP01_Bestandsaufnahme.md) · [Maschinenlesbares Inventar](AP01_Inventar.json).

Geprüft sind alle sechs bestehenden Lektionen, 15 Pfade, acht Übungen und sieben neue PDFs. Die Analyse enthält 30 konkrete Erweiterungsaufträge für die bestehenden Lektionen, eine Gap-Matrix je Pfad sowie gemeinsame technische Abhängigkeiten. Die Bestandsaufnahme verändert die veröffentlichte Kursfassung nicht.

# Aktuelle Korrekturfassung 0.2.2

1. Dezember 2026. Kapitel 1 ist über den neuen kurzen Einstiegspfad P15 verfügbar. Die Ablenkantworten der Auswahlfragen X01/X05/X07/X08 wurden auf plausible Verwechslungen überarbeitet. Umfang: 15 Pfade (14 im Erklärmodus), 95 Zugkanten, acht Aufgaben. Tatsächliche erneute Prüfung: 211 Vergleiche mit 325 ausgeführten, lokal wiederverwendeten Suchnachweisen.

[Importfassung](../../../backend/data/knowledge/damengambit-0.2.2.json) · [Review](Review_0.2.2.md) · [Prüfung](Freigabepruefung_0.2.2.json) · [Veröffentlichung](Freigabe_0.2.2.json).

Die vorherigen Fassungen und Prüfbelege bleiben nachfolgend als Versionshistorie erhalten.

# Damengambit: Pilotkurs 0.2.1

Stand: 1. Dezember 2026. **In der lokalen Anwendung veröffentlicht**, Modul `damengambit-basis-both`, Inhaltsversion `0.2.1`. Öffnen unter **Eröffnungen lernen**; nach einem Codeupdate laufende API-/Workerprozesse mit `make dev` neu starten.

Die Fassung enthält sechs Kapitel, 94 Stellungen, 95 kommentierte Zugkanten, 14 legal nachgespielte Pfade und acht Aufgaben. Ein Pfad bleibt als Vergleichsaufgabe zunächst verborgen; 13 Pfade sind im Erklärmodus sichtbar. Jeder enthaltene Halbzug hat Zweck, Brettveränderung, Prüffragen, Gegenspiel, Alternativen, Zugreihenfolge und Prüfroutine. Eigene Kommentare berücksichtigen alle fünf bereitgestellten Transkripte; deren Originaltexte werden nicht in ein neues Kurspaket übernommen.

| Bestandteil | Datei / Ergebnis |
| --- | --- |
| Kanonische Importfassung | [damengambit-0.2.1.json](../../../backend/data/knowledge/damengambit-0.2.1.json) – unveränderliche Inhaltsfassung mit Status `draft`; Systemstatus getrennt gespeichert |
| Quellen-/Transkriptabgleich | [Transkript_Abgleich_0.2.1.json](Transkript_Abgleich_0.2.1.json) – Dateihashes, Textanker und Übernahmeentscheidungen |
| Tatsächliche Engineprüfung | [Freigabepruefung_0.2.1.json](Freigabepruefung_0.2.1.json) – 208 Vergleichsprüfungen, 325 unterschiedliche ausgeführte Suchkontexte |
| Redaktionelles Review | [Review_0.2.1.md](Review_0.2.1.md) – KI-gestützte fachliche/didaktische Gegenprüfung, ausdrücklich kein unabhängiges menschliches Fachreview |
| Veröffentlichung | [Freigabe_0.2.1.json](Freigabe_0.2.1.json) – tatsächlicher Status `published`, Engineevidenz und Audit der Freigabekette |
| Durchlauf über die API | [Integrationstest_0.2.1.json](Integrationstest_0.2.1.json) – acht Aufgaben, Speicherung, Wiederaufnahme und Idempotenz auf separater Datenbankkopie |

**E01 ist nachgeprüft:** Verlust 0,455 Erwartungspunkte, Drift 0,0025 beim Vergleich von 3 und 8 Millionen Knoten; Driftgrenze unverändert 0,01. E02 besteht mit 1/3 Millionen Knoten und Drift 0,008. Engine: Stockfish 17.1 mit protokollierter Binär-/NNUE-Identität. Dies bestätigt die konkreten geprüften Aussagen und keine vollständige Eröffnungstheorie.

X01/X05/X07 sind Einfachauswahlfragen, X08 eine Mehrfachauswahl mit exaktem Mengenvergleich. X02/X03/X04/X06 bleiben Zugaufgaben. Hinweise, vorher gelesene Theorie und frühere Aufgabenversuche verhindern eine falsche Kennzeichnung als selbstständiger Erstversuch. Transferwirkung ist nicht gemessen.

Die Freigabe benennt `ai_assisted_editorial_pilot`. Unabhängiges menschliches Fachreview, Explorerstatistiken, vollständiger externer ECO-Abgleich und Modulwiederholungen im S7-Scheduler bleiben offen. Der Pilot enthält keine erfundenen Nutzungszahlen, persönlichen Schwächen oder Vollständigkeitsbehauptungen. Der Playwrighttest für die Auswahloberfläche liegt vor; die Ausführung scheitert in dieser Umgebung am gesperrten Server-/Browserstart. API-Durchlauf, 210 Backendtests und TypeScript-/Produktionsbuild bestehen.

## Historisches Recherchepaket 0.1.0

Stand: 1. Dezember 2026 · Status: **draft** · Perspektive: beide Farben.

- [Ausführlicher Recherchebericht nach Vorlage A–L](Damengambit_Recherche.md)
- [Strukturierter JSON-Entwurf](Damengambit.draft.json)
- [Kommentierte Lehrvarianten als PGN](Damengambit_Varianten.pgn)
- [Ausgeführte Prüfungen und Engineevidenz](Damengambit_Pruefprotokoll.json)

Umfang: 13 Pfade, 90 verschiedene kommentierte Zugkanten, 186 Halbzugvorkommen, acht Aufgabenentwürfe. Eine Kernlinie im abgelehnten Damengambit, angenommenes Damengambit, Slawisch und Albin sowie ergänzende Vergleichs- und Fehlerpfade.

Alle Pfade wurden mit python-chess legal nachgespielt. 246 tatsächliche Stockfish-17.1-Suchen dokumentieren ausgewählte kritische Vergleiche. Quellenzugang, fehlende Statistik, numerische Stabilitätsgrenzen und offene Freigabeprüfungen stehen im Bericht. Kein automatischer Produktimport; unabhängiges Fachreview ausstehend.

## Manifest

| Datei | Bytes | SHA-256 |
|---|---|---|
| Damengambit_Recherche.md | 79480 | b18e6fd51333351f8c6461cfab83e07c89f27f5104443d19580d67f966e42101 |
| Damengambit.draft.json | 1078383 | cfbe0a1096227dcc825be3d38d4fe5986004d0ea681205e197573c7ee6c05c67 |
| Damengambit_Varianten.pgn | 41655 | 938058dc10b716b0118093ff488413df5bd0b9015e1711eea1b4cbba7286848a |
| Damengambit_Pruefprotokoll.json | 704563 | 2a95f23cc567048426cab2e15360c5746beb4b63515dad55ce1243cf2d89b012 |
