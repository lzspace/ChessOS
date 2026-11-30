# Persönlicher Schachtrainer · Slices 1 bis 3

Slices S1 bis S3 aus [Chess.md](Chess.md): eigenes Trainerkonto erstellen, ein öffentliches Chess.com-Profil importieren, Partien nachspielen, das Eröffnungsrepertoire sehen und konkrete eigene Entscheidungen mit Stockfish prüfen. Die Oberfläche ist deutschsprachig und für Desktop und Mobilgeräte ausgelegt.

## Enthalten

- Lokale Nutzerkonten mit scrypt-Passworthashes, zufälligen serverseitigen Sitzungen, HttpOnly-/SameSite-Cookies, CSRF-Schutz und begrenzten Anmeldeversuchen.
- Öffentlicher Profilimport ohne Chess.com-Passwort. Die Profilprüfung läuft im Hintergrundauftrag; das Hinterlegen eines Namens bestätigt keine Kontoinhaberschaft.
- Die jüngsten 50 verfügbaren Standardpartien im gewählten UTC-Zeitraum (maximal 366 Tage), ausschließlich Blitz und Rapid, neueste Monatsarchive zuerst.
- Dauerhafte Jobs mit Lease, Wiederaufnahme nach einem Workerabbruch und höchstens drei Versuchen bei vorübergehenden API-Fehlern. Eine zusätzliche Datenbanklease serialisiert den API-Zugriff über Worker hinweg.
- Monatscache mit ETag, Last-Modified, Cache-Control, Age, 304-Antworten und Rohdatenhash. Fremde Archiv-URLs werden nicht aufgerufen.
- Idempotente Speicherung anhand Provider-ID, kanonischer Partie-URL oder gekennzeichnetem Fingerprint. Korrigierte Partiedaten ersetzen ihre Halbzüge atomar.
- Legales Nachspielen der PGN, FEN vor/nach jedem Halbzug, SAN, UCI und verfügbare Uhrzeiten. Ungültige PGNs bleiben mit sichtbarem Fehler und herunterladbarem Original erhalten; andere Partien werden weiter importiert.
- Partienliste mit Farbe, Ergebnis, Datum, Zeitformat, Filtern und Cursorpagination. Brett mit Zugauswahl, Tastatursteuerung, Drehen und automatischer Wiedergabe.
- Nutzergebundene Lese-/Schreibzugriffe, PGN-Export und Profillöschung einschließlich Partien, Halbzügen und Archivcache. Laufende Jobs werden invalidiert.
- Getrennte Status für ungeprüfte, laufende, teilweise analysierte und analysierte Partien. Fehlende Analyse ist kein Nachweis fehlerfreien Spiels.
- Separater Stockfish-Worker mit Scan, gezielter Bestätigung, versionierter Evidenz, Bewertung in Weißsicht und Fehlerbewertung aus eigener Sicht. Bestätigte kritische Entscheidungen und geprüfte Varianten sind am Brett nachspielbar.
- Eröffnungsrepertoire als disjunkte Familien- oder Variantentabelle, getrennt nach eigener Farbe. Jede Partie zählt genau einmal pro gewählter Ebene, einschließlich der Gruppe „Nicht zugeordnet“.
- Gemeinsame Filter für Profil, Datum (UTC), eigene Farbe und Zeitformat in Eröffnungsübersicht und Partienliste. Familien führen zu ihren Varianten; Varianten führen zu den passenden Partien und zum Brett.
- Versionierter CC0-Startkatalog mit **53** Stellungen. Die Klassifikation vergleicht Figurenstellung, Zugrecht, Rochaderechte und ausschließlich legale en-passant-Möglichkeiten; Zugumstellungen erreichen dieselbe Zuordnung.
- Siege/Remis/Niederlagen aus eigener Sicht; Score = `(Siege + 0,5 × Remis) / Partien`. Unter 20 Partien steht ein Stichprobenhinweis. Es werden keine Empfehlungen aus dem Score abgeleitet.

## Lokal starten

Voraussetzungen: Python **3.13**, Node.js **22**, npm und für den lokalen Enginebuild `make` sowie ein C++-Compiler (Clang auf macOS, GCC auf Linux). Paket- und Engineinstallation benötigen Internetzugriff. SQLite dient der lokalen Entwicklung; der Containerbetrieb verwendet PostgreSQL.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
npm --prefix web ci
python3.13 scripts/install_stockfish.py
make dev
```

Öffnen: <http://127.0.0.1:5173>. Ein eigenes Trainerkonto registrieren, dann den öffentlichen Chess.com-Namen und den Importzeitraum eingeben. Ein erreichbares öffentliches Referenzprofil kann frei gewählt werden; es wird kein echtes Konto mitgeliefert oder automatisch importiert.

`make dev` führt Migration und Eröffnungszuordnung aus, stellt bestehende Partien für die Analyse bereit und startet API, Importworker, Analyseworker und Vite. SQLite liegt in `chess.db` im Projektordner. Die Entwicklungsserver sind ausschließlich an Loopback gebunden. `Ctrl+C` beendet die Prozesse. API-Dokumentation: <http://127.0.0.1:8000/docs>.

Umgebungsvariablen stehen in [.env.example](.env.example). Die Anwendung lädt diese Datei nicht automatisch; Variablen bei Bedarf in der Shell setzen. Für einen aussagekräftigen User-Agent sollte eine eigene Kontaktadresse angegeben werden:

```sh
export CHESSCOM_USER_AGENT='PersonalChessTrainer/0.1 (contact: deine-adresse@example.org)'
```

## PostgreSQL mit Docker Compose

```sh
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
docker compose up --build
```

Öffnen: <http://127.0.0.1:8000>. Der Build liefert die React-Anwendung über dieselbe Origin wie die API aus. Migration und Eröffnungszuordnung beenden sich vor dem Start von API und Worker. PostgreSQL-Daten liegen in einem benannten Volume; es gibt keinen öffentlich gebundenen Datenbankport. Das Passwort für spätere Starts sicher aufbewahren. Bei Sonderzeichen in selbst gewählten Passwörtern muss die Datenbank-URL passend kodiert werden.

S1 ist für eine private Erstinstallation mit einem API-Prozess vorgesehen. Vor öffentlichem Betrieb: HTTPS, `COOKIE_SECURE=true`, passende `PUBLIC_ORIGIN`, gepflegte Containerimages, Backup-/Restoreprüfung und ein etablierter OIDC-Anbieter. Ein Reverse Proxy muss den korrekten Host weitergeben. Der Anmeldelimiter ist pro API-Prozess; beim Skalieren wird ein gemeinsamer Limiter benötigt. Es gibt noch keine Selbstbedienung für Passwortwiederherstellung.

## Eröffnungszuordnung und bestehende Daten

Die Initialisierung ist bei `make dev` und Docker Compose eingebaut. Für manuell gestartete Installationen nach der Migration zusätzlich ausführen:

```sh
PYTHONPATH=backend .venv/bin/python -m app.openings
```

Der Befehl installiert den Katalog und ordnet bereits importierte Partien erneut zu. Er ist wiederholbar; der Schlüssel `(game_id, catalog_version)` verhindert doppelte Zuordnungen. Neue und korrigierte Partien werden beim Import in derselben Transaktion zugeordnet. Katalogeinträge bleiben über Versionen getrennt; eine veränderte Katalogdatei unter bereits installierter Versionsnummer wird abgewiesen. Für einen neuen Katalog müssen Versionsnummer und Dateipfad bewusst aktualisiert und die Zuordnung erneut ausgeführt werden.

Der Startkatalog wurde als eigener Faktenkatalog zusammengestellt und steht unter [CC0-1.0](backend/data/openings/LICENSE-CC0.txt). Er deckt ausgewählte häufige Eröffnungen ab und ist **kein vollständiger ECO-Katalog**. Quelle, Referenzen, Version und Umfang stehen in [starter-1.0.0.json](backend/data/openings/starter-1.0.0.json); beim Laden wird ein SHA-256-Hash gebildet und die Legalität aller Katalogzugfolgen geprüft. Der Katalog wird ohne Netzwerkzugriff geladen.

Die tiefste passende Katalogstellung bestimmt die Variante, gemessen an der Halbzugtiefe ihrer Kataloglinie. Bei gleicher Tiefe zählt der spätere Treffer in der Partie. Bei mehreren gleich tiefen Bezeichnungen derselben Stellung entscheiden ECO und stabiler Eintragsschlüssel deterministisch; eine solche Zuordnung wird als mehrdeutig gekennzeichnet und weiterhin genau einmal gezählt. Ein späterer Rückweg in eine bekannte, aber flachere Stellung löscht die zuvor erkannte tiefere Variante nicht.

Unbekannte Partien und PGN-Fehler bleiben in den Partienzahlen und Ergebnisstatistiken enthalten. Noch nicht zugeordnete Altbestände werden zusätzlich als ausstehend ausgewiesen. Eine erkannte Grundstellung sagt nichts über die danach gespielte, möglicherweise unbekannte Variante aus. Die Kennzahlen beschreiben das Endergebnis der Partie; sie messen keine Eröffnungsqualität.

API:

- `GET /v1/openings?level=family|variation` liefert Gruppen, Gesamtsummen, Katalogmetadaten und den wirksamen Filter.
- Gemeinsame Parameter mit `GET /v1/games`: `profile_id`, `color`, `time_class`, `start_date`, `end_date`, `opening_id`.
- `opening_id=family:french`, `opening_id=variation:french-advance` oder `opening_id=unknown` wählen eine disjunkte Gruppe. Die Gruppierungszeile nennt zusätzlich die eigene Farbe; der Drilldown übernimmt diese Farbe.
- `GET /v1/games/{id}` liefert Katalogversion, ECO, Familie, Variante und Halbzug der erkannten Stellung. Die Oberfläche springt von dort zur entsprechenden Brettstellung.

## Stockfish-Analyse (S3)

Das Installationsskript baut **Stockfish 17.1**, Commit `03e27488f3d21d8ff4dbf3065603afa21dbd0ef3`, aus den offiziellen Quellen. Die NNUE-Dateien `nn-1c0000000000.nnue` und `nn-37f18f62d772.nnue` werden geprüft. Die vollständigen SHA-256-Werte von Engine und Netzen sowie Architektur, Buildkommando und Quellarchiv stehen anschließend in `.engine/stockfish-17.1/manifest.json`. Das Bundle enthält das exakte Quellarchiv, Lizenz, Autoren und Netze. Es wird nicht ins Anwendungsrepository eingecheckt. Ein abweichendes Bundle kann über `STOCKFISH_HOME` angegeben werden; der Adapter akzeptiert ausschließlich die freigegebene Version mit passenden Prüfsummen.

Docker baut dasselbe Bundle in einer eigenen Buildstufe. Der Analyseworker läuft als eigener Dienst mit einem CPU-Kern, 512 MiB Containerlimit und 64 MiB Engine-Hash. Die Engine verwendet einen Thread und volle Spielstärke. Für die lokale Installation gelten die Engineeinstellungen ebenfalls; das Container-Speicherlimit gilt nur für Docker. Eine fehlende oder beschädigte Engineinstallation wird als sichtbarer Analysefehler gemeldet und verhindert den Partieimport nicht.

Neue und korrigierte Partien werden beim Import atomar für die Analyse bereitgestellt. Vorhandene Partien lassen sich nach einer Migration explizit einreihen:

```sh
PYTHONPATH=backend .venv/bin/python -m app.analysis --enqueue-existing
PYTHONPATH=backend .venv/bin/python -m app.analysis_worker
```

Anfangs werden höchstens die jüngsten **200 gültigen Blitz-/Rapidpartien je Nutzer** analysiert. Ältere Importe bleiben verfügbar. Der Worker prüft **eigene Entscheidungen**, keine vollständige Zugklassifikation beider Spieler. Der Nenner der Abdeckung ist deshalb die Zahl eigener Züge. Geprüfte, unsichere und ungeprüfte Entscheidungen bleiben unterscheidbar. Zusätzliche Zugklassen sind im ergänzenden Entwurf [Zugbewertungen](docs/Zugbewertungen.md) geplant; die hier implementierte Policy wählt Trainingskandidaten aus.

Policy `decision-loss-v1`:

- Je eigener Ausgangsstellung eine freie Suche und eine Suche mit erzwungenem gespieltem Wurzelzug, jeweils **100.000 Nodes**. Die vollständige Partiehistorie wird übergeben.
- Kandidaten ab **100 cp** Verlust werden mit zwei vergleichbaren Suchen zu je **1.000.000 Nodes** bestätigt. Ab 200 cp gilt hohe Trainingspriorität. Eine geänderte Kandidatenkategorie oder mehr als 100 cp Schwankung gegenüber dem Scan gilt als instabil.
- Matt zulassen oder ein eigenes erzwungenes Matt aufgeben wird separat erfasst. Mattwerte werden niemals in fiktive Centipawnwerte umgerechnet. Bei Matt in null Halbzügen wird die Gewinnerfarbe ausdrücklich gespeichert.
- Vorher bereits mindestens 500 cp verlorene Stellungen beziehungsweise schon verlorenes Zwangsmatt und weiterhin mindestens 800 cp gewonnene Stellungen werden in dieser Startheuristik nicht als Trainingskandidaten veröffentlicht. Diese Heuristik ist keine kalibrierte Qualitätsklasse.
- Nur vollständige Suchen ohne Bound liefern bestätigte Kandidaten. Ein Zeitabbruch, fehlende Bewertung oder eine Bewertungsgrenze bleibt unsicher. Liegt die eingeschränkte Suche mehr als 50 cp über der freien Suche, wird dies als Widerspruch markiert; kleinere negative Verlustdifferenzen werden für die Trainingsauswahl auf null begrenzt. Ein unverändert großer Vorteil ist keine Garantie für einen guten menschlichen Zug.
- Zehn Sekunden Suchzeit je Engineaufruf plus drei Sekunden Protokoll-Watchdog; ein hängender Engineprozess wird beendet. Pro Ausführungsversuch gilt zusätzlich ein 1.800-Sekunden-Budget je Partie. Vorübergehende Enginefehler werden mit Backoff höchstens dreimal versucht.

Alle angezeigten Werte liegen in Weißsicht vor; Entscheidungen werden explizit auf die eigene Farbe umgerechnet. Unter-/Obergrenzen werden für Schwarz entsprechend invertiert. Die Anzeige nennt Version, Nodebudget, Tiefe, Abdeckung und gemessene Engine-CPU-Zeit. In der Variantenansicht wird die Bewertung als Wert der Ausgangsstellung gekennzeichnet; spätere Variantenstellungen erhalten keine erfundene Einzelbewertung.

Suchkontexte enthalten Ausgangsstellung, vollständige Zughistorie, Wurzelzugbeschränkung, Budget, Engine-/NNUE-Identität, Optionen und Policy. Es gibt keinen globalen FEN-only-Cache. Jede abgeschlossene Suche wird dauerhaft gespeichert; Wiederaufnahme nutzt dieselbe Evidenz. Entscheidungen und Fehler sind je Lauf und Halbzug eindeutig. Worker prüfen ihre Lease und den Quellhash vor jedem Schreiben. Löschung oder Quellkorrektur verhindert verspätete Ergebnisse. Frühere Läufe und fehlgeschlagene Versuche bleiben getrennt; ein manueller neuer Versuch erzeugt einen neuen Lauf statt Historie zu überschreiben.

API:

- `POST /v1/games/{id}/analysis`: Analyse anfordern, 202 mit `run_id`; unterstützt `Idempotency-Key`.
- `GET /v1/analyses/{run_id}`: Status, eigene Zähler, Engine-/Policy-Metadaten, geprüfte Entscheidungen, Bewertungen und bestätigte Ereignisse.
- `GET /v1/games/{id}`: Referenz auf den aktuell passenden Analyselauf.

## Benchmark auf 100 repräsentativen Partien

Nach Installation und Import von mindestens 100 geeigneten Partien kann die echte Worker-Pipeline in einer isolierten Datenbank gemessen werden. Die Quelldatenbank wird dabei nicht verändert:

```sh
PYTHONPATH=backend .venv/bin/python -m app.benchmark_analysis \
  --user-id DEINE_INTERNE_NUTZER_ID --games 100 \
  --corpus-description 'Zeitraum, Spielstärken, Partiephasen und begründete Auswahl von Blitz/Rapid' \
  --output artifacts/analysis-benchmark.json
```

Die interne Nutzer-ID liefert `GET /v1/auth/session`. Der Bericht enthält Engine- und Policyidentität, Hardwareangaben, Farben-/Zeitformatverteilung, Abdeckung, Engine-CPU- und Laufzeit je Partie, Mittelwert und p95. Die Repräsentativität der Auswahl muss fachlich geprüft werden. Weniger als 100 Partien werden abgewiesen; synthetische Fixtures werden nicht zu einem vermeintlichen Leistungsnachweis hochgerechnet. **Dieser 100-Partien-Benchmark ist hier noch nicht ausgeführt.**

## Prüfungen

Lokaler Prüfstand vom 30. November 2026, einschließlich S3: **64 Python-Tests erfolgreich, ein echter Stockfish-Test übersprungen**, einschließlich API-/Worker-Fixtures, UCI-Subprozess, hartem Timeout, Eröffnungszuordnung und SQLite-Migration mit ORM-Abgleich. TypeScript-Prüfung, Vite-Produktionsbuild, Python-Syntaxprüfung, Ruff und Shellsyntax ebenfalls erfolgreich. Die echte Engine ist hier nicht vorhanden und ihr Download scheitert am gesperrten Netzwerkzugriff. Die Browsertests wurden gestartet; die Umgebung blockiert den benötigten lokalen Serverport mit `EPERM`. PostgreSQL ist ohne erreichbaren Docker-Daemon ungeprüft. Echte Stockfish-Integration, der repräsentative 100-Partien-Benchmark sowie Browser-/PostgreSQL-Abnahme stehen noch aus.

```sh
make test                 # Offline-Fixtures, echte API, SQLite
make build                # TypeScript-Prüfung und Produktionsbuild
cd web
npx playwright install chromium
npm run test:e2e          # Echter UI-/API-/Worker-Ablauf mit Fixture-Provider
```

Die Tests benötigen nach der Paket-/Browserinstallation keine Chess.com-Verbindung. `backend/tests/fixtures` enthält synthetische Antworten einschließlich gültiger weißer/schwarzer Partien, Remis und einer fehlerhaften PGN. Ein eigener Testserver verwendet ausschließlich diesen Provider; der normale Server hat keinen Fixture-Modus.

Abgedeckt werden Importwiederholung, Halbzüge/Resultate, PGN-Fehlerisolation, 404/429/5xx, begrenzte Wiederholungen, HTTP-Validatoren, Cachelaufzeit, 50-Partien-Limit, Datums-/Farb-/Zeitformatfilter, Pagination, Idempotenzkonflikte, Sitzungswiderruf, Nutzertrennung, Löschung und Lease-Wiederaufnahme. Sonderzüge werden separat geprüft. Der Browserablauf prüft Registrierung → Import → Brett → erneuter Import → Filter → Abmelden sowie einen mobilen 404-Fehler.

Für S2 sind Tests für legale Kataloglinien, französische/halbslawische Zugumstellungen, tiefste Treffer, Rochaderechte, legale und durch Fesselung illegale en-passant-Möglichkeiten, unbekannte Partien, Remis, Weiß-/Schwarzperspektive und die 20-Partien-Grenze enthalten. Parametrisierte Filtertests vergleichen Familien-, Varianten- und Partienzahlen einschließlich aller Gruppendrilldowns. Weitere Tests prüfen bestehende S1-Daten bei der Migration, wiederholbare Nachzuordnung, Nutzertrennung und kaskadierende Löschung. Ein zusätzlicher Browserablauf prüft Repertoire → Varianten → passende Partie → Eröffnungsstellung sowie Filter und mobile Navigation.

Für dieselben API-Tests gegen PostgreSQL eine **ausschließlich für Tests bestimmte** Datenbank angeben. Der Testaufbau löscht deren Anwendungstabellen:

```sh
TEST_DATABASE_URL='postgresql+psycopg://user:password@localhost/chess_test' make test
```

[GitHub Actions](.github/workflows/check.yml) enthält SQLite-/PostgreSQL-Prüfungen, Migrationsabgleich, Frontendbuild und Browsertests. Die Workflowdatei löst hier keinen externen Lauf aus.

S3 prüft zusätzlich Weiß-/Schwarzvorzeichen, Matt ohne cp-Ersatzwerte, Patt, Rochade, Umwandlung, Wiederholungshistorie, Bound-Normalisierung, gleiche Wurzelstellungen, Bestätigungsstabilität, Phasen-Checkpoints, Absturz-/Lease-Wiederaufnahme, begrenzte Wiederholungen, Quellkorrektur und Löschung während einer Suche. Der UCI-Transporttest startet einen ausdrücklich synthetischen Testprozess. Er prüft keine Stockfish-Spielstärke. Ein separater echter Engine-Test wird nach Installation automatisch aktiv; `REQUIRE_STOCKFISH_TESTS=1` macht eine fehlende Installation zum Fehler. Die CI installiert den gepinnten Build und setzt diese Variable.

## Struktur und Betrieb

| Pfad | Aufgabe |
|---|---|
| `backend/app/main.py` | Authentifizierung, Zugriffsprüfung, REST-API, statische Auslieferung |
| `backend/app/provider.py` | Lesender Chess.com-Adapter, HTTP-/Providerfehler |
| `backend/app/worker.py` | Reservierung, Import, Cache, Wiederholungen, Fortschritt |
| `backend/app/pgn.py` | Strikte Notationsprüfung und legales Nachspielen |
| `backend/app/openings.py` | Kataloginstallation, Stellungsschlüssel, Zuordnung, Nachzuordnung und Aggregation |
| `backend/app/analysis.py`, `analysis_worker.py` | Analysepolicy, Warteschlange, Leases, Bestätigung und Evidenz |
| `backend/app/engine.py` | Gepinnter UCI-Adapter, Perspektiven, Variantenprüfung und Watchdog |
| `scripts/install_stockfish.py` | Versionierter Enginebuild, NNUE-Prüfung und Auslieferungsmanifest |
| `backend/app/benchmark_analysis.py` | Isolierter Kosten-/Abdeckungsbenchmark auf mindestens 100 importierten Partien |
| `backend/data/openings` | Versionierter CC0-Startkatalog und Lizenzhinweis |
| `backend/app/db.py` | Gemeinsames Datenmodell für PostgreSQL und lokales SQLite |
| `backend/migrations` | Versionierte initiale Alembic-Migration |
| `web/src` | React-Oberfläche und responsives Layout |
| `backend/tests`, `web/tests` | Fachliche Abnahme und Browserablauf |

Manueller Start einzelner Komponenten vom Projektordner aus:

```sh
.venv/bin/alembic -c backend/alembic.ini upgrade head
PYTHONPATH=backend .venv/bin/python -m app.openings
PYTHONPATH=backend .venv/bin/python -m app.analysis --enqueue-existing
.venv/bin/uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
PYTHONPATH=backend .venv/bin/python -m app.worker
PYTHONPATH=backend .venv/bin/python -m app.analysis_worker
```

Mutierende Fachendpunkte akzeptieren `Idempotency-Key`; bei Wiederholung derselben Operation denselben Schlüssel verwenden. Eine abweichende Nutzlast unter demselben Schlüssel liefert 409. Zugriffe auf fremde IDs liefern 404. Mutierende Browseranfragen benötigen den anwendungsspezifischen Header `X-Requested-With: ChessTrainer` und eine passende Origin; CORS ist deaktiviert. Ohne passende Sitzung liefert die API 401. Fehler tragen `code`, `message` und `request_id`.

Sicherung vor produktivem Betrieb: PostgreSQL mit `pg_dump` sichern und in eine separate Datenbank mit `pg_restore` zurückspielen; anschließend Anmeldung, Partien und Jobzustände prüfen. Eine Profillöschung betrifft die aktuelle Datenbank. Vorhandene Sicherungen können ältere Daten bis zu ihrer separat festgelegten Aufbewahrungsfrist enthalten.

Die vorhandenen Eröffnungs-PGNs in `d5/` und `e5/` werden in S1 nicht importiert; sie bleiben Projektmaterial für die weitere Planung.

## Lizenz und Quellen

Der neu erstellte Anwendungscode steht unter **GPL-3.0-or-later**, siehe [LICENSE](LICENSE). Abhängigkeiten, Versionen, Lizenzhinweise und maßgebliche Dokumentation stehen in [THIRD_PARTY.md](THIRD_PARTY.md). Die Anwendung nutzt die öffentliche Chess.com-API; sie ist unabhängig von Chess.com. Aktualisierungen können durch den API-Cache verzögert sein.
