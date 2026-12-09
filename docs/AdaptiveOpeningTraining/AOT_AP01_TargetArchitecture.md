# AOT-01 – Technische Zielarchitektur

Die Analyse und Lernsteuerung bleiben in FastAPI/SQLAlchemy und verwenden das vorhandene workerbasierte UCI-Modell. Wissensinhalte werden als immutable Modulversionen freigegeben. Die vorhandenen TS-Komponenten konsumieren private Sichten und referenzieren freigegebene Inhalte. Ein Schülerweg kann in der Basis lokal oder auf PostgreSQL laufen. [Architekturbestand](AOT_AP01_Bestandsaufnahme.md) · [Logisches Modell](AOT_AP01_DataModelConcept.md)

```mermaid
flowchart LR
  P["Eigene Partien und Replay"] --> A["Analyse und Zuordnung"]
  W["Versioniertes, freigegebenes Wissen"] --> A
  A --> E["Private Fehler und Evidenz"]
  E --> L["Lernpfad und Tagesrunde"]
  W --> L
  L --> V["Versuche, Kompetenz und Transfer"]
  V --> L
  P --> F["Spätere Partiegelegenheiten"]
  V --> F
  F --> L
  F --> G["Freigabefähige aggregierte Signale"]
  G --> R["Kursredaktion und Adminprüfung"]
  R --> W
```

| Ebene | Bestehender Vertrag und Wiederverwendung | Erweiterung, Schnittstelle und Persistenz | Fehlerbehandlung und Validierung |
| --- | --- | --- | --- |
| Wissen | `OpeningModuleVersion`, Pfade, Referenzen, Quellen, Modellpartien, Modulkompilation, Redaktions-/Workerworkflow. | Lesbarer, versionierter Index mit formalen Regel- und Lernzielbezügen, Freigabe mit Abdeckung je Regel/Übung. In öffentlichen Lernpfaden ausschließlich veröffentlichte und freigegebene Versionen. | Compiler prüft UUID-/Local-ID-Beziehungen, legale Replays, Quellrechte und Versionskonflikte. Gesperrte bzw. zurückgezogene Version bleibt außerhalb neuer Vorschläge. |
| Analyse | Partien/PGN, `AnalysisRun`, Zugklassifikation, Katalog, PositionEvaluation und erneute Nutzung im Lauf. | Öffnungsabschnitt und strukturierte Gelegenheiten nach stabiler Analyserevision im selben Workerverbund oder Folgejob. `GET`-Projektion an der privaten Partie, mit Status und Belegen. Persistiert Regel-/Quellversion und Referenzen. | Leasing, Idempotenz, begrenzte Retryzustände, abgestufte Deckung, stale-Status nach Quellwechsel. Nutzer sieht Teilergebnisse mit eigenen Belegen. |
| Individuelle Daten | `MistakeEvent`, Lernsnapshots, Versuche, Modulfortschritt und Positions-/Spielbezüge. | Private Fehleranker, Revisionen, Hypothesen und Muster, referenzierbare Aufgaben. Private Lese- und Feedback-API mit Filter, Cursor sowie belegter Provenienz. | Deduping pro Nutzer/Quellrevision/Ply, revisionsgebundene Belege, Kaskaden und Freigabe-Grenzen prüfen. Stale und unsicher ausgeben. |
| Lernen | S4/S7-Antwort und Terminierung, AL1-Pläne, AP06/AP09-Brettformate, Modulfortschritt. | Private Aufgabenpolicy und Terminierung in vorhandener Runde, Plan als versionierter Snapshot, typisierte Attempt-Ereignisse. Transfer- und Sparringprofile erst später. `/v1/study/...` und `/v1/personal-lesson-plans` bleiben bestehende Einstiege. | Serverseitige Legalitäts-/Schlüsselprüfung, Schutz vor Lösungsexposition, keine Stufenänderung bei unsicherer Antwort, transaktionaler Replay idempotenter Ergebnisse. |
| Feedback | AP10-Assessment, AP11-Nachmessung, AP12-Redaktion mit Version und Freigabespur. | Messung vergleichbarer Folgegelegenheiten, adaptive Prioritätsprojektion und aggregierte Signale an bestehenden Adminpfad. Separate Freigabe für allgemein genutzte Inhalte. | Datensparsame Aggregation mit stabilen Nennern, Prüfsätzen und Audit. Bei Modellfehler deterministischer Text/Redaktionsmodus, keinerlei automatische Publikation. |

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant UI as Brett und Kurs
    participant API as FastAPI
    participant W as Analyseworker
    participant DB as Versioniertes Wissen und private Daten
    participant R as Redaktion
    N->>UI: Eigene Partie wählen oder importieren
    UI->>API: Partie und Analyse anfordern
    API->>DB: Quelle und Lauf idempotent speichern
    W->>DB: Lauf leasen, PGN rekonstruieren, freie und erzwungene Suche
    W->>DB: Bewertung, Eröffnung, Regelbefund und privater Fehler
    UI->>API: Lernbedarf abfragen
    API->>DB: Passenden freigegebenen Abschnitt und geprüfte Aufgabe lesen
    API-->>UI: Eigene Stellung, Quellen und Aufgabe ohne Lösung
    N->>UI: Zug am Brett ausführen
    UI->>API: Antwort und Idempotenzschlüssel
    API->>DB: Versuch, Kompetenzbeleg und Reviewtermin speichern
    API-->>UI: Feedback und Termin
    N->>UI: Fällige Runde und später Transfer bzw. Sparring
    N->>UI: Weitere eigene Partie synchronisieren
    W->>DB: Vergleichbare Anwendung aus neuer Partie prüfen
    API->>DB: Priorität aus tatsächlichen Folgegelegenheiten ableiten
    opt Freigabefähige Aggregate und redaktioneller Auftrag
        R->>API: Vorschlag, Prüfung und menschliche Entscheidung
        API->>DB: Neue Inhaltsversion nach bestehender Freigabekette
    end
```

## Datenschutz, Betrieb und Ressourcen

- Besitz serverseitig bis zur Quelle prüfen. Kurswissen und personenbezogenes Lernen getrennt lesen und schreiben, private PGN, Spielpartner, Namen, IDs und Eventpfade aus öffentlichen Endpunkten, Prompts und Logs ausschließen. Redaktionssignale aggregiert mit geprüften Mindestkohorten und Zeitfenstern. Export/Löschung, Aufbewahrung und Zugriff auf entwertete Befunde in AP02 spezifizieren. Rücknahme propagiert an Vorschläge und fällige Aufgaben.
- Quelldaten, Engine-/NNUE-Identität, Suchoptionen, Bewertungs-/Katalog-/Regelversion und verwendete Freigabe auf Analysebefunden speichern. Nachanalyse darf aktuelle Zuordnung, Befundgültigkeit und Fälligkeit für künftige Aufgaben korrigieren. Historische Antworten, Hilfe, Kursfortschritt und bei Versuch gültiger Antwortschlüssel bleiben erhalten. Bei Nutzerdatenlöschung gelten die Löschbeziehungen.
- Bestehende Suche pro Position und Lauf begrenzen. Vor zusätzlicher Suche bestätigte Paare und Belegabdeckung lesen. Weiterer Suchcache erst mit versionsstriktem Schlüssel für Historie, Engine, Budget, Rootauswahl und Remisregeln sowie Besitz-/Lebenszyklusprüfung. Unvollständige Suchen und unterschiedliche Budgets sind explizite Ergebnisse. Keine verdeckte Schätzung aus FEN-Ähnlichkeit.
- Kapazität über Knoten, CPU-/Wall-Zeit, Cachetreffer, Warteschlangenalter und Enthaltungsanteil pro Policy messen. Anbieter-Import und Enginearbeit getrennt begrenzen, Nutzerjobs fair priorisieren, Nachanalyse für Vorlagen batchen. Modellaufrufe nur bei Nutzen nach deterministischer Auswertung und über datensparsame versionierte Briefs. Fehlende Modellverfügbarkeit blockiert weder private Übungen noch bestehende Kurse.
- Separate Prüfpfade für SQLite/PG, realen Stockfish, Zeit-/Remisgrenzen, Wiederaufnahme und Redaktionsworkflow. Compose benötigt für fachliche Veröffentlichung einen gestarteten Wissensprüfworker oder einen gleichwertig betriebenen Jobpfad. [Betriebsstand](AOT_AP01_Bestandsaufnahme.md) · [Risiken](AOT_AP01_RiskRegister.md)
