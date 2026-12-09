# Vorlage: Recherche und Lernmodul einer Eröffnung

Vorlagenversion: `opening-research-v1` · Stand: 1. Dezember 2026.

Verwendung: Für jede abgegrenzte Eröffnung kopieren, Platzhalter ausfüllen und mit dem [Rechercheprompt](Eroeffnungen_Rechercheprompt.md) bearbeiten. Fachlicher Rahmen: [Eröffnungswissen-Konzept](Eroeffnungswissen_Konzept.md). Eckige Platzhalter sind Arbeitsfelder, keine fertigen Aussagen.

Für den Aufbau und die Abnahme des Lernpfads gilt die [Arbeitsanweisung für ChessOS-Eröffnungskurse](openings/Arbeitsanweisung_Eroeffnungskurse.md).

## A. Auftrag und Grenzen

| Feld | Auszufüllen |
|---|---|
| Arbeitstitel und Modulkennung | [Eröffnung] · [stabile ASCII-Kennung] |
| Inhaltsversion und Status | [SemVer] · `draft` |
| Perspektive | [white / black / both] |
| Sprache | [de-DE] |
| Zielgruppe | [Vorwissen und Spielstärke; Ratinganbieter ausdrücklich nennen] |
| Zeitformate | [Blitz/Rapid und gegebenenfalls weitere] |
| Familie, Variante, Aliasse | [Bezeichnungen mit Quellen] |
| Katalog und ECO | [Version/Mapping oder noch offen] |
| Ausgangsstellung/Identifikationspfad | [geprüfte PGN oder pending] |
| Gewünschte Tiefe | [Kernentscheidungen, Astgrenzen, Mittelspielstruktur] |
| Recherchebudget | [Zeit/Umfang/Anzahl vertieft bearbeiteter Äste] |
| Persönlicher Bedarf, optional | [anonymisierte Häufigkeiten und Fehlerstellungen] |
| Ausschlüsse | [nicht abgedeckte Untervarianten und Begründung] |
| Recherchezeitraum/Datum | [Datum und relevante Datenstände] |

**Leitfragen:** Was soll der Lernende nach dem Modul selbstständig entscheiden können? Warum ist der gewählte Umfang für diese Zielgruppe sinnvoll? Welche Voraussetzungen fehlen möglicherweise?

## B. Rechercheprotokoll und Quellen

| source_id | Autor/Anbieter, Titel | URL/DOI/ISBN und genaue Fundstelle | Zugriff/Stand | Rolle | Nutzung/Übernahme | Einschränkung |
|---|---|---|---|---|---|---|
| S01 | [...] | [...] | [Datum; Volltext/Abstract/Ausschnitt] | [Katalog/Statistik/Fachanalyse/Partie] | [geklärt/offen; eigene Zusammenfassung] | [...] |

Recherchefragen und Suchwege dokumentieren. Jede tatsächlich verwendete Quelle muss eingesehen sein. Literatur hinter einer Zugangsschranke als nicht zugänglich kennzeichnen. Herkunft mehrfach verbreiteter Analysen prüfen.

Angestrebte Quellenbasis: drei eingesehene Quellen aus mindestens zwei Rollen, darunter eine nachvollziehbare Quelle für Pläne/Ideen. Wenn das nicht gelingt, ist das Ergebnis ausdrücklich unvollständig. Kein Auffüllen mit erfundenen Quellen.

## C. Steckbrief und Lernziele

- Identifikationsmerkmale und charakteristische Stellung: [...]
- Grundidee der lernenden Seite: [...]
- Eigenständige Ziele des Gegners: [...]
- Wesentliche Bauernstrukturen, Figurenplätze und Bauernhebel: [...]
- Voraussetzungen: [...]
- Ziel O01: „Nach diesem Kapitel kann ich […] unter der Bedingung […].“
- Weitere Ziele mit stabilen Kennungen: [...]
- Missverständnisse und Grenzen allgemeiner Regeln: [...]

## D. Variantenkarte und Rechercheabdeckung

| path_id | Einstieg/Elternpfad | Vollständiger PGN-Pfad oder Referenz | Auswahlgrund | Zielgruppe/Statistik | Zielstellung/Abbruchgrund | Bearbeitungsstatus |
|---|---|---|---|---|---|---|
| P01 | [Start] | [...] | [Kernlinie] | [...] | [...] | [...] |
| P02 | [Abzweigung an N...] | [...] | [praktisch häufig / theoretisch kritisch / eigener Bedarf] | [...] | [...] | [...] |

Getrennt aufführen: Kernlinie, häufige Antworten, kritische Antworten, ungewöhnliche aber spielbare Alternativen, typische schlechte Antworten, Zugumstellungen. Keine dieser Kategorien allein aus Popularität ableiten.

Für noch unbearbeitete Äste: Einstieg, erwartete Bedeutung, fehlende Quelle und nächster Prüfschritt. „Vollständig“ gilt nur relativ zum vereinbarten Umfang.

### Statistiksnapshot, je Population separat

| snapshot_id | Stellung/Pfad | Anbieter und URL/Abfrage | Zeitraum | Rating-/Zeitfilter | N erreicht | Zug und Anzahl | Anteil | Rest/Abdeckung | Abrufdatum |
|---|---|---|---|---|---:|---|---|---|---|
| ST01 | [...] | [...] | [...] | [...] | [...] | [...] | [...] | [...] | [...] |

Zähler und Nenner müssen zur selben Abfrage gehören. Fehlende Daten bleiben leer/null und heißen unbekannt. Resultatanteile sind keine objektive Zugbewertung. Ratinganbieter nicht gleichsetzen.

## E. Zug-für-Zug-Erklärung

Für **jeden Halbzug aller aufgenommenen Pfade** einen Datensatz anlegen. Gemeinsame Abschnitte können über Referenzen wiederverwendet werden; verschiedene Kontexte müssen erkennbar bleiben.

### Zugdatensatz [M01]

| Feld | Inhalt |
|---|---|
| Pfad, Knoten vorher/nachher | [P01, N01, N02] |
| Zugnummer und ziehende Farbe | [...] |
| SAN und UCI | [geprüft oder als ungeprüft kennzeichnen] |
| Voller Pfad ab definierter Wurzel | [...] |
| FEN vorher/nachher und position_key | [vom Parser berechnet; sonst null] |
| Legalitätsstatus | [pending / passed / failed] |
| Zweck des Zuges | [...] |
| Veränderung auf dem Brett | [Felder, Linien, Figuren, Struktur] |
| Worauf muss die lernende Seite achten? | [...] |
| Stärkste/relevante gegnerische Antwort | [mit überprüfbarer Linie] |
| Spielbare Alternativen | [mit Bedingungen, keine künstliche Einzugpflicht] |
| Warum jetzt? | [konkreter Zeitpunkt oder austauschbare Zugfolge] |
| Typische Fehlentscheidung | [belegt / nur beispielhaft / keine belegt] |
| Kurze Entscheidungsregel und Grenze | [...] |
| Lernziel | [O01] |
| Belege | [claim_ids, source_ids, validation_ids] |
| Offene Punkte | [...] |

Formulierungen wie „zwingend“, „gewinnt“, „widerlegt“ oder „einziger Zug“ benötigen konkrete ausreichende Evidenz. Nicht belegte Drohungen nicht ergänzen, nur um Felder zu füllen.

## F. Strukturen, Pläne und Übergänge

| structure_id | Geprüfte Beispielstellung | Plan der lernenden Seite | Gegnerischer Gegenplan | Voraussetzungen/Zeitsignale | Ungeeigneter Plan und warum | Quellen |
|---|---|---|---|---|---|---|
| BS01 | [...] | [...] | [...] | [...] | [...] | [...] |

Zusätzlich: günstige/ungünstige Abtäusche, typische Endspielübergänge soweit belegt, Bedingungen für Bauernhebel und relevante Warnzeichen. Ein Plan wird nicht als universell ausgegeben.

## G. Fehlerkatalog und konstruktive Korrektur

### Fehlermuster [E01]

- Quellstellung/Knoten/Pfad: [...]
- Lernziel: [O01]
- Fehlerzug oder exakt definierte Detektoregel: [...]
- Art: [general_skill / opening_specific / unresolved]
- Aussage zur Häufigkeit: [Datensatz ST... oder „beispielhafte Fehlentscheidung“]
- Warum der Zug plausibel wirkt, als Hypothese formuliert: [...]
- Konkrete gegnerische Antwort/Widerlegung: [...]
- Bessere Fortsetzung und akzeptierte Alternativen: [...]
- Bestätigter Erwartungsverlust/Enginekontext: [Wert mit V... oder pending]
- Kurze Korrekturerklärung: [...]
- Prüfroutine für die nächste Partie: [...]
- Eigene Quellaufgabe → passendes Kapitel → neue Übung: [...]
- Zuordnungsbedingungen und Ausschlüsse: [...]

Fehler und bloße Repertoireabweichung ausdrücklich unterscheiden. Keine Diagnose der tatsächlichen Gedanken eines Spielers aus dessen Zug ableiten.

## H. Übungen und Lernpfad

| exercise_id | Ziel | Typ | Geprüfte Quelle/Pfad | Lösungen und gleichwertige Alternativen | Feedback/Widerlegung | Hinweis 1/2/3 | Familie | Transferstatus |
|---|---|---|---|---|---|---|---|---|
| X01 | O01 | [Zugwahl/Gegnerantwort/Plan/Verteidigung] | [...] | [...] | [...] | [...] | AF01 | [original/near_transfer/counterexample] |

Je Aufgabe ergänzen: Voraussetzungen, Lernperspektive, Abschlusskriterium, Variantenprüfung und Auswahl der gegnerischen Antwort. Eine unbeschriebene gute Alternative darf nicht automatisch als falsch gelten.

Angestrebter Basissatz: sechs geprüfte Aufgaben, darunter mindestens eine neue Vergleichsstellung und ein Gegenbeispiel. Konstruierte Stellungen erfordern dieselbe fachliche Validierung und klare Kennzeichnung; sie ersetzen im aktuellen MVP keinen geprüften Quellenbestand.

Lernfolge: Orientierung → Beispiel/Versuch passend zum Vorwissen → kurze Begründung → Rückmeldung → geführte Anwendung → selbstständiger Test → spätere Wiederholung. Eine Testaufgabe verrät ihr Motiv nicht vorab.

## I. Persönlicher Abgleich und Empfehlungen

Die Recherche liefert **Regeln und Bezugspunkte**, keine erfundenen Nutzerstatistiken.

| learning_objective_id | Exakte passende Knoten | Fehlzüge/Detektoren | Geeignetes Kapitel | Voraussetzungen | Schwächere Strukturzuordnung | Fehlzuordnungen ausschließen |
|---|---|---|---|---|---|---|
| O01 | [...] | [...] | [...] | [...] | [...] | [...] |

Die spätere Anwendung berechnet Repertoirehäufigkeit, bestätigte Fehler, Wiederholung und Fälligkeit gemäß versionierter Policy im Konzept. Fehlende Nutzerdaten führen zu `personalization_status: not_evaluated`.

## J. Aussagenregister und Prüfprotokoll

| claim_id | Aussage | Geltungsbereich | source_ids + Fundstelle / validation_ids | Typ | Prüfstatus |
|---|---|---|---|---|---|
| C01 | [...] | [Stellung, Pfad, Population] | [...] | [source_fact/engine_supported/editorial_judgment] | [pending/supported/disputed] |

| validation_id | Pfad/Stellung und Historie | Engine/NNUE/Optionen | Budget/Tiefe/Nodes | Perspektive | Scoretyp/WDL/PV/Bound | Legalität/Stabilität | Ausgeführt am |
|---|---|---|---|---|---|---|---|
| V01 | [...] | [...] | [...] | [...] | [...] | [...] | [...] |

Ohne Ausführung: `validation_status: pending`, Messwerte null. Ein Recherchemodell vergibt keine Prüfung „bestanden“. Matt wird separat gespeichert. Eine FEN allein ersetzt keine relevante Wiederholungshistorie.

## K. Strukturierter Entwurfsvertrag

Zusätzlich zum Bericht wird ein JSON-Entwurf mit diesen Top-Level-Feldern erzeugt. Der normalisierte ausführbare Vertrag und der Importadapter sind in [backend/data/knowledge](../backend/data/knowledge/README.md) dokumentiert. Rechercheausgaben bleiben Entwürfe; fehlende Felder und nicht unterstützte Aufgabentypen sperren die Freigabe.

| Feld | Inhalt |
|---|---|
| `schema_version` | `opening-knowledge-draft-v1` |
| `module` | `id`, `version`, `title`, `locale`, `perspective`, `status: draft`, `target_group`, `scope`, `exclusions` |
| `catalog_mappings` | Katalog-/Opening-Referenzen mit Mappingstatus; unbekannt bleibt null |
| `sources` | Quellen mit stabiler ID, URI, Titel, Zugang, Fundstelle und Nutzungsstatus |
| `claims` | Aussagen mit IDs, Kontext, Referenzen, Typ und Prüfstatus |
| `objectives` / `chapters` | Lernziele, Reihenfolge und Voraussetzungen über IDs |
| `roots` | definierte Startstellungen und Zugpfade; initial_fen optional nur bei Standardstart ableitbar |
| `positions` | stabile Knoten-IDs, Root/Pfad, FEN und position_key; ungeprüft null |
| `moves` | Kanten-ID, Knoten vorher/nachher, UCI/SAN, Kontextpfade und Felder aus E |
| `paths` | geordnete Kanten-IDs, Start-Root, Auswahlgrund, Endbedingung |
| `structures` | Pläne und Bedingungen aus F mit Evidenzreferenzen |
| `error_patterns` | Fehlermuster aus G mit exakten Zuordnungsbedingungen |
| `exercises` | Aufgaben aus H mit Lösungen in privatem Importbereich; nicht als Test-API-Antwort verwenden |
| `statistics` | Snapshots aus D mit Filtern, Zählern und Nennern |
| `validations` | tatsächlich ausgeführte Nachweise aus J, sonst leere Liste |
| `matching_rules` | Lernziel-/Stellungszuordnung aus I, keine persönlichen Kennungen |
| `personalization_status` | `not_evaluated` oder `input_summary_only`; nie erfundene Bedarfsauswertung |
| `coverage` | vereinbarter Umfang, bearbeitete Pfade, ausgelassene Äste und fehlende Belege |
| `open_questions` / `review_checklist` | ausdrücklich offene Nacharbeiten und Freigabekriterien |

IDs müssen innerhalb des Pakets eindeutig sein; alle Verweise müssen auflösbar sein. Global eindeutige Referenzen verwenden `module_id + version + local_id`. Maschinenfelder nutzen UCI und englisches SAN; die deutsche Brettnotation wird daraus abgeleitet. Unbekannte Werte sind null oder leere Listen, nicht geschätzte Nullmessungen. Nicht berechenbare Pflichtwerte führen beim späteren Import zu einem offenen Entwurf, nicht zu einem veröffentlichten Datensatz.

## L. Abschluss, Umfang und offene Fragen

- Zusammenfassung der tragfähigen Erkenntnisse: [...]
- Alle aufgenommenen Halbzüge kommentiert: [ja/nein; fehlende IDs]
- Quellen- und Aussageabdeckung: [...]
- Varianten legal geprüft: [ausgeführt/pending; Belege]
- Kritische Aussagen und Lösungen vertieft bestätigt: [...]
- Fachliches/didaktisches Review: [ausstehend oder echtes Protokoll]
- Nicht geklärte Nutzungs-/Übernahmefragen: [...]
- Fehlende Äste, Quellen und nächste konkrete Schritte: [...]
- Ergebnis: `draft`; Freigabefähigkeit wird erst im nachgelagerten Prüfprozess entschieden.
