# Eröffnungswissen: ausführbarer Vertrag und Betrieb

Damengambit **0.3.0** liegt als begrenzter Pilotkurs mit offengelegtem KI-gestütztem redaktionellem Review vor. Die Importfassung und die technische Abnahme sind dokumentiert. [Veröffentlichungsnachweis](../../../docs/openings/damengambit/AP13_Validierung_und_Veroeffentlichung.md)

Italienische Eröffnung **0.1.1** ergänzt neun Kapitel für beide Farben, 22 Theoriepfade, drei vollständige Modellpartien und zwei Übungsarten im bestehenden Vertrag. Quellen, Prüfungen und der gesonderte Freigabestand stehen im [Kursverzeichnis](../../../docs/openings/italian/README.md). Der Quellenentwurf veröffentlicht sich nicht selbst.

## Start und Redaktionsrechte

`make dev` führt Migrationen bis **0013** aus und startet neben Import- und Partieanalyseworker auch `app.knowledge_worker`. Docker Compose startet den Prüfworker nach der Datenbankmigration als eigenen Dienst. Nach einem Codeupdate laufende API- und Workerprozesse neu starten.

Der Zugriff auf veröffentlichte Module benötigt eine normale Anmeldung. Redaktionsrechte werden ausschließlich lokal über die CLI erteilt, nicht durch Registrierung oder eine frei zugängliche HTTP-Route:

```sh
PYTHONPATH=backend .venv/bin/python -m app.knowledge grant-editor BENUTZERNAME
```

Danach unter **Eröffnungen lernen → Redaktion** einen JSON-Entwurf laden. Die CLI vergibt nur die Rolle; sie bestätigt keine Recherche und veröffentlicht keinen Kurs.

## Vertragsformen und Originaldaten

- `opening-knowledge-draft-v1.schema.json` ist das mit Pydantic erzeugte, ausführbare Schema des normalisierten Vertrages. Neu erzeugen: `PYTHONPATH=backend .venv/bin/python -m app.knowledge schema`.
- Der Importadapter `research-template-v1` akzeptiert zusätzlich den im Workspace vorliegenden Recherchevorlagen-Dialekt mit `from_position_id`, `position_id`, `ply_before`, `known_accepted_uci` usw. Die Originaldaten einschließlich bestehender Prüfprotokolle bleiben vollständig in `source_package` erhalten. Der normalisierte Arbeitsstand wird separat gespeichert.
- Fehlende Felder werden nicht durch erfundene Erklärungen oder Erfolgswerte ergänzt. Zugaufgaben, Einfachauswahl (`single_choice`) und Mehrfachauswahl (`multiple_choice`) besitzen ausführbare Prüfer. Nicht eindeutig ausführbare Aufgabentypen landen als gesperrte Planaufgaben im Entwurf. Rechte bleiben bei nicht dokumentierter Nutzungsentscheidung offen.
- Eingehende Status-/Prüfbehauptungen vergeben keine Systemfreigabe. Ein normalisiertes Recherchepaket muss `validations: []` haben; externe Protokolle aus dem Adapter werden ausschließlich archiviert. Neue tatsächliche Prüfungen stehen getrennt unter `validation`.

Prüfung ohne Datenbankänderung:

```sh
PYTHONPATH=backend .venv/bin/python -m app.knowledge check backend/data/knowledge/damengambit-0.2.1.json
```

Die Importfassung Damengambit 0.2.1 enthält 94 Knoten, 95 kommentierte Zugkanten, 14 Pfade und acht Aufgaben: vier Zugaufgaben, drei Einfachauswahlfragen und eine Mehrfachauswahl. Kapiteltexte und alle Erklärungsfelder sind ausgefüllt; fünf bereitgestellte Transkripte sind mit Hash und Textanker dokumentiert. Die ursprüngliche Recherche 0.1.1 bleibt unverändert als historischer Entwurf erhalten. Eine Vertragsprüfung allein bestätigt kein fachliches Review.

Import über CLI mit bereits erteilter Redaktionsrolle:

```sh
PYTHONPATH=backend .venv/bin/python -m app.knowledge import backend/data/knowledge/damengambit-0.2.1.json --editor BENUTZERNAME
```

Import und Versionen sind idempotent: gleicher Modulschlüssel, gleiche Inhaltsversion und gleicher Originalhash liefern dieselbe Version. Anderer Inhalt unter derselben Version wird abgewiesen. Korrekturen erhalten eine neue SemVer. Die Redaktion kann eine normalisierte Arbeitskopie laden, vervollständigen und unter neuer Version importieren. Ein aktueller Rückzug führt nicht automatisch zu einer älteren Standardempfehlung.

## Schach- und Referenzprüfung

IDs sind im Paket eindeutig. Quellen-, Aussagen-, Lernziel-, Kapitel-, Knoten- und Pfadverweise müssen auflösbar sein. Voraussetzungen dürfen keine Zyklen bilden. Alle aufgenommenen Kanten müssen in begrenzten Pfaden liegen; fehlende oder unverbundene Knoten werden abgewiesen. Startstellungen und Züge werden legal nachgespielt. Gelieferte SAN/FEN/Positionsschlüssel werden mit dem berechneten Zustand verglichen. Eine neue Position darf nicht aus einem vom Zugpfad abweichenden FEN behauptet werden.

Stellungserkennung verwendet Figuren, Zugrecht, Rochaderechte und legales En-passant. Wiederholungshistorie und Zähler bleiben dagegen im konkreten Analysekontext erhalten. Verschiedene Wege zu einem Knoten werden mit eigenen vollständigen Historien gespeichert. Eine Fehlentscheidung wird aus dem bis dahin erreichten Präfix beurteilt. Ein gemeinsamer erster Zug ist kein spezifischer Variantenbeleg; Katalog-Erkennungsknoten müssen die tatsächlich referenzierte Katalogstellung treffen.

Vor Veröffentlichung verlangt `opening-publication-v2` vollständige Erklärungsfelder und Belege je Halbzug, mindestens drei zugängliche Quellen aus zwei Rollen einschließlich einer Plan-/Ideenanalyse, dokumentierten Nutzungsstatus, eine Kernlinie, drei Abzweigungen, zwei belegte Fehlermuster und sechs Aufgaben einschließlich Vergleichsstellung und Gegenbeispiel. Ein schon erklärter Knoten ist kein unbekannter Transferknoten. Offene Fragen sperren die vollständige Version; eine bereinigte Teilfassung braucht eine neue Version und muss die aktuell geltenden Mindestbedingungen erfüllen. Illustrative Fortsetzungen werden ausdrücklich von Repertoireempfehlungen und geprüften Fehlzügen getrennt.

## Freigabekette

1. Import: `draft`, ohne Vertrauensübernahme aus dem Paket.
2. Recherchebestätigung: `researched`; nur Redaktion mit ausdrücklicher Bestätigung und Vermerk, offene Kriterien müssen geschlossen sein.
3. Engineauftrag: `validate`; dauerhaft gespeichert, mit Lease, Eigentümertoken, Wiederaufnahme und Checkpoints je Suche. Vorläufige/unvollständige Checkpoints werden erneut gesucht. Rücknahme oder verlorene Lease verhindern die Fortsetzung durch einen alten Worker.
4. Tatsächlicher Prüferfolg: `validated`. Stockfishidentität, NNUE, Budgets, Bound, WDL, PV und Zeitpunkt werden vom ausgeführten Adapter übernommen. Kein Recherchemodell kann diesen Status setzen.
5. Fachliches/didaktisches Redaktionsreview: `reviewed`; tatsächliche Prüfart, Bestätigung und Vermerk erforderlich. Der Damengambit-Pilot weist `ai_assisted_editorial_pilot` aus. Das ist kein unabhängiges menschliches Fachreview; diese Grenze steht im Katalog, im Modul und im Audit.
6. Veröffentlichung: `published`; erst jetzt erscheinen Module im Lernkatalog und in persönlichen Vorschlägen.
7. Kritischer Befund: `withdrawn`; keine neuen Aufgaben/Sessions/Empfehlungen aus dieser Version. Historische private Versuche behalten ihre Inhaltsversion und Ergebnisse.

`module-engine-v3` beginnt mit 100.000 und 1.000.000 Knoten und erweitert bei Bedarf auf 3 bzw. 8 Millionen. Theoriezüge müssen in beiden berücksichtigten Suchen innerhalb von 0,05 Erwartungspunkten und 50 cp Verlust liegen; dies bestätigt eine Qualitätsklasse, keinen eindeutigen Bestzug. Aufgabenlösungen, Korrekturen und Widerlegungen haben die strengere Grenze 0,02/50 cp und maximal 0,01 numerischen Verlustdrift. Fehlermuster benötigen mindestens 0,10 Verlust **oder ein in beiden Suchen neu zugelassenes Zwangsmatt**. Sie werden mindestens zwischen 1 und 3 Millionen Knoten, bei Bedarf zwischen 3 und 8 Millionen, mit derselben Driftgrenze geprüft. Beim Matt müssen zusätzlich Gewinner und Distanz unverändert sein; ein bereits bestehendes gegnerisches Zwangsmatt erfüllt die Ausnahme nicht. Historische `module-engine-v2`-Protokolle bleiben unverändert. Illustrative Beispielantworten werden berechnet, erhalten aber keine Optimalitätsbehauptung. Diese Grenzen sind Policyentscheidungen, keine universelle Definition einer guten Eröffnung.

Ist der Kandidat genau der beobachtete Spitzenzug, verweist der Vergleich auf dieselbe Wurzelauswertung (`evaluation_aliases`), statt durch eine zweite Suche desselben Zuges zusätzliche Suchschwankung einzuführen. Ein kurzer vollständiger Wurzel-PV wird bei Bedarf durch eine tatsächlich ausgeführte, separat protokollierte Kindstellungssuche ergänzt (`exercise_lines.continuation_search`). Bereits ausgeführte lokale Worker-Suchen können nur mit passender Engineidentität, Wurzelstellung, vollständiger Historie, Einschränkung und Nodebudget wiederverwendet werden. Kriterien und Referenzen werden neu geprüft; eingehende Paketprotokolle sind keine vertrauenswürdige Cachequelle.

Eine reine Legalitätsprüfung ist ausdrücklich kein fachliches Review. Vorlagen-/Plantexte, historische Aussagen, Nutzungsentscheidungen und Auswahlantworten brauchen ein dokumentiertes redaktionelles Review; die Engine prüft keine Textbedeutung. Im JSON verbleibende zusätzliche Recherchebereiche wie Strukturen oder Statistiken sind archiviert; sie werden noch nicht als automatisch geprüftes Explorerwissen ausgespielt.

Für Damengambit 0.2.1 dokumentieren [Prüfprotokoll](../../../docs/openings/damengambit/Freigabepruefung_0.2.1.json), [Redaktionsvermerk](../../../docs/openings/damengambit/Review_0.2.1.md) und [Freigabenachweis](../../../docs/openings/damengambit/Freigabe_0.2.1.json) die tatsächlichen Schritte. 208 Vergleichsprüfungen beruhen auf 325 unterschiedlichen ausgeführten Suchen. E01 besteht mit 3/8 Millionen Knoten und Drift 0,0025; die Toleranz bleibt 0,01.

Reproduzierbarer lokaler Ablauf für eine weitere Installation mit bereits migrierter Datenbank und erteilter Redaktionsrolle:

```sh
.venv/bin/python scripts/validate_knowledge_file.py backend/data/knowledge/damengambit-0.2.1.json --state artifacts/damengambit-validation.db --report docs/openings/damengambit/Freigabepruefung_0.2.1.json
.venv/bin/python scripts/release_knowledge_file.py backend/data/knowledge/damengambit-0.2.1.json --editor BENUTZERNAME --review docs/openings/damengambit/Review_0.2.1.md --review-kind ai_assisted_editorial_pilot --cache-state artifacts/damengambit-validation.db --report docs/openings/damengambit/Freigabe_0.2.1.json
.venv/bin/python scripts/smoke_knowledge_course.py --report docs/openings/damengambit/Integrationstest_0.2.1.json
```

Der erste Schritt arbeitet in einer isolierten Inhaltsdatenbank und führt bei leerem Cache echte Suchen aus. Der zweite Schritt importiert/veröffentlicht in der konfigurierten Anwendungsdatenbank; ein passender Prüferfolg und ein tatsächlicher Reviewvermerk sind erforderlich. Der dritte Schritt prüft alle acht Antworten über die API auf einer temporären Kopie der lokalen SQLite-Datenbank. Er legt keine Testversuche im ursprünglichen Lernstand an und ersetzt keinen Browsertest.

## Datenhaltung und Privatsphäre

Unveränderliche Dokumentversionen enthalten den vollständigen Entwurf, normalisierten Arbeitsstand, berechneten Graphen und Prüf-/Reviewhistorie. Knoten sind separat nach Positionsschlüssel indexiert; Übungen besitzen separate IDs und ihren eigenen Ursprung `module_exercise`. Kapitel, Quellen und Aussagen bleiben innerhalb des versionierten Dokuments streng referenzgeprüft, statt in jeder Tabellenmigration eine neue Textform einzuführen.

Lernsitzungen, Hinweise, Versuche, persönliche Positions-/Fehlermatches, Empfehlungssnapshots und Aufschübe sind nutzergebunden. Ein gemeinsames Modul enthält keine aus privaten Nutzerdaten abgeleitete allgemeine Schwächenbehauptung. Profil-Löschung entfernt private Partie-/Analysematches und Empfehlungssnapshots; allgemeine Module und deren private modulbezogene Lernversuche bleiben unabhängig von einer einzelnen Quellpartie erhalten. Benutzer-Löschung entfernt die privaten Lernverbindungen.

Testantworten enthalten vor einem Versuch weder Lösungen noch Lösungspfeile oder Auswahlantwortschlüssel. Erklärmodus und Aufgabenmodus verwenden unterschiedliche Payloads. Auswahlantworten verwenden `{ "selected_options": ["A", "B"] }`, Zugantworten `{ "move": "e2e4" }`; genau eine Antwortart ist erlaubt. Mehrfachauswahl vergleicht die vollständige Menge ohne Reihenfolgebedeutung. Ungültige IDs, Duplikate und mehrere Antworten bei Einfachauswahl werden abgewiesen. Migration 0009 erhält alte Zugversuche und ergänzt `selected_options`.

Bereits gelesene Theorie und frühere Versuche derselben Aufgabenfamilie werden als Exposition berücksichtigt; das ist keine unbekannte Transferprüfung. Nicht gespeicherte legale Alternativen werden mit derselben Engineidentität und den für die Aufgabe bestätigten zwei Budgets nachgeprüft; Instabilität bedeutet `uncertain`, nicht automatisch falsch. Doppelte Requests erzeugen keinen zweiten Versuch. Eine Aufgabe kann in einer Sitzung einmal gewertet werden, eine weitere Bearbeitung erhält eine eigene Sitzung.

## Persönlicher Bedarf

`opening-need-v1` betrachtet 90 Tage, getrennt nach eigener Farbe und optional Blitz/Rapid, mit offengelegtem Limit von 1.000 Partien. Nenner sind alle passenden importierten Partien einschließlich nicht zugeordneter oder nicht lesbarer Quellen; Parsing- und Analyseabdeckung werden gesondert angezeigt. Eine Partie zählt pro Modul höchstens einmal. Häufigkeit: mindestens acht Partien und 15 Prozent Anteil. Ein bestätigter eigener Fehler ab 0,10 kann einen Einzelhinweis auslösen, ab 0,20 einen schweren Einzelfall. Für „wiederkehrend“ benötigt dasselbe validierte Lernziel drei verschiedene Belegpartien.

Nur exakte Stellung plus Fehlzug erlaubt eine automatische konkrete Lernzielzuordnung. Ein bestätigter Fehler an einem allgemeinen Vorläufer wird als `precursor` ausgewiesen; noch nicht beschriebenes Fehlermuster bleibt `unmapped_error/unresolved`. Es werden weder ähnliche Struktur noch gemeinsamer Eröffnungsname zu einer konkreten Widerlegung umgedeutet. Pro Fehler wird höchstens ein spezifisches Lernziel priorisiert. Eine schlechte Gewinnquote allein ist kein Fehlersignal; fehlende Analyse bleibt unbekannt.

Höchstens drei Vorschläge werden gleichzeitig gezeigt. Vierzehn Tage Aufschub können durch einen neu belegten schweren Fall aufgehoben werden. Gründe enthalten echte Zähler, Nenner, Zeitfenster und Suchnachweise. Empfehlungssnapshots mit identischer Evidenz werden innerhalb eines UTC-Datums wiederverwendet und behalten ihre ursprüngliche exakte Berechnungszeit. Für häufige Eröffnungen ohne freigegebenes Modul wird lediglich Recherchebedarf ausgewiesen. Wiederholungen aus S7 bleiben weiterhin vorrangig im vorhandenen Tagestraining; Modulübungen sind noch nicht in dessen Scheduler übernommen.

## API und Ausbaugrenzen

Lernkatalog: `/v1/opening-modules`, `/{version_id}/chapters`, `/{version_id}/positions/{node_id}`. Explizite Version-IDs halten Inhalte stabil. Modulstellung im neuen Analyse-Tab: `/{version_id}/position-analysis` mit Pfad, relativem Halbzug und legalen Folgezuegen; private Übungspfade benötigen eine eigene Lernsitzung und zählen als Hilfe. Die Engine arbeitet außerhalb der kurzen Schreibtransaktion.

`/v1/learning-sessions` erstellt versionierte Sitzungen; `/{id}` setzt fort; `/{id}/attempts` speichert idempotent. Quellen-/Modulaufgaben haben eine gemeinsame lesbare Herkunftsansicht unter `/v1/learning-tasks/{origin}/{id}`; bestehende S4-APIs bleiben kompatibel. `/v1/learning-recommendations` liefert begründete Vorschläge; Snapshots sind über ihre private ID abrufbar, Aufschub über `/{module_id}/snooze`.

Redaktion: `/v1/admin/opening-module-imports` für Import und Liste, `/{id}` für Original/Arbeitsstand/Prüfauftrag, `/{id}/actions` für den kontrollierten Statusübergang. `/v1/opening-module-schema` liefert das ausführbare Schema. Redaktionsrechte werden nicht über diese Routen vergeben.

Noch offen: unabhängiges menschliches Fachreview des Pilotkurses, freie Planantworten und mehrzügige Prüfer, automatische Explorer-Recherche, vollständiger externer ECO-Abgleich, dauerhafte redaktionelle Pflegejobs, übergreifende Modul-Wiederholungen im S7-Scheduler und validierte Transfer-/Wirksamkeitsmessung (S6d). Die Grundlage stellt keine vollständige Umsetzung dieser späteren Ausbaustufen dar.

## Modulfortschritt (Migration 0010)

Privater Lesecursor und erreichte Kapitelpfade werden versioniert gespeichert. Dashboardkarten bieten Wiederaufnahme und verschwinden nach vollständiger Bearbeitung (ein Lernpfad je Kapitel plus alle Übungen). Antworten werden pro Aufgabe über die Version dedupliziert; 100 Prozent sind kein Beherrschungsnachweis. Details und Schnittstellen: [UI-Dokumentation](../../../docs/UI_Design.md).

## Persönlicher Lernfokus (AL1, Migration 0011)

Im veröffentlichten Kurs unter **Dein persönlicher Lernfokus → Lernplan erstellen** können Nutzer einen privaten Kapitelplan aus eigenen Partien und gespeicherten Modulversuchen erzeugen. Grundlage sind bis zu 1.000 Blitz-/Rapidpartien der vergangenen 90 Tage, auf Wunsch getrennt nach Farbe und Zeitformat. Bestätigte passende Fehler, wiederkehrende Lernziele, Übungsversuche und eindeutig erreichte Kapiteläste bestimmen die Auswahl; deklarierte Voraussetzungen werden vorangestellt. Ohne belastbare Daten wird ein gekennzeichneter Grundlagen-Einstieg angeboten.

Die Berechnung verwendet die deterministische Policy `personal-opening-focus-v1` und keine externe KI. Quellen- und Lernversuchsreferenzen, Coverage und Auswahlgründe werden mit der exakten Modulversion gespeichert. Identische Eingaben am selben UTC-Tag liefern denselben Plan; Neuberechnung überschreibt keine ältere Fassung. Neue Daten werden von ungültig gewordenen alten Belegen unterschieden. Ein Tageswechsel allein wird nicht als neue persönliche Evidenz bezeichnet.

`POST /v1/personal-lesson-plans` akzeptiert ausschließlich `version_id`, optional `color` und `time_class`, und liefert eine Plan-ID. `GET /v1/personal-lesson-plans?version_id=...` listet bis zu 20 eigene Fassungen; `GET /v1/personal-lesson-plans/{id}` liefert den privaten Plan und prüft erneut die Aktualität der Quellbelege. Fremde IDs liefern 404. Gelöschte/geänderte Belege werden in der Antwort nicht als gültige Auswahlgründe ausgegeben. Profillöschung entfernt betroffene Snapshots und Pläne. Rücknahme einer Modulversion sperrt den Kapitelstart aus einem Plan.

AL1 verändert weder den Umfang bestehender Modulübungen noch deren Abschlussnenner. Gemischte persönliche Übungsrunden, eigener Planfortschritt, feinere Exposition, KI-Vorschläge und eine neue hashgebundene menschliche Abnahme folgen gemäß [Slices AL2–AL6](../../../docs/Adaptive_Lektionen_Slices.md). Der erste Ausbau stellt keine vollständige adaptive KI-Lektion dar.
