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

Anfangs werden höchstens die jüngsten **200 gültigen Blitz-/Rapidpartien je Nutzer** analysiert. Ältere Importe bleiben verfügbar. Neue Läufe verwenden `move-review-v1`: **alle Halbzüge beider Farben** werden geprüft und gemäß [Zugbewertungen](docs/Zugbewertungen.md) klassifiziert. Der Nenner der Abdeckung zählt Halbzüge. Historische Läufe unter `decision-loss-v1` behalten ihren ursprünglichen Nenner eigener Entscheidungen. Die Auswahl persönlicher Trainingskandidaten bleibt auf die eigene Farbe begrenzt und von der Zugklasse getrennt.

Trainingspolicy `decision-loss-v1` (auch als getrennter Trainingsschritt im neuen Review verwendet):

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
- `GET /v1/analyses/{run_id}`: Status, Zähler mit expliziter Abdeckungseinheit, Engine-/Policy-Metadaten, geprüfte Entscheidungen, Bewertungen und bestätigte Ereignisse.
- `GET /v1/games/{id}`: Referenz auf den aktuell passenden Analyselauf.

## Zugbewertungen beim Nachspielen

Versionierte Klassifikation: `expected-points-v1`, native Stockfish-17.1-WDL; neue Analysepolicy: `move-review-v1`.

- Basisklassen: Bester Zug, Ausgezeichneter Zug, Guter Zug, Ungenauigkeit, Fehler und Grober Fehler. Erwartungsverlustgrenzen werden **vor Rundung ganzzahlig** geprüft: 0,02 / 0,05 / 0,10 / 0,20.
- Für Schwarz werden W und L vertauscht. Ein enginebasierter Erwartungswert von 0,70 bedeutet erwartete Punkte, keine individuelle Gewinnwahrscheinlichkeit von 70 Prozent. Fehlende oder ungültige WDL-Werte bleiben offen; es gibt keinen erfundenen cp-Fallback.
- Alle Zugklassen werden mit 100.000 und 1.000.000 Nodes je freier/eingeschränkter Suche geprüft. Klasse und Verlust müssen stabil bleiben (höchstens 0,01 Differenz). Bei Instabilität folgen 3.000.000 Nodes und der Vergleich der beiden höheren Budgetstufen. Bounds, Widersprüche, unvollständige Suchen und fehlende WDL erhalten keine bestätigte Klasse.
- Ein gleichwertiger Bestzug benötigt höchstens 10 cp **und** 0,005 Erwartungspunkte Abstand. WDL-Sättigung allein ergibt keinen Bestzug. Mattstatus und Mattdistanz werden getrennt geprüft; Matt wird nicht zu cp umgerechnet.
- Buchzüge benötigen einen konkreten Stellung-/Fortsetzungstreffer im versionierten Startkatalog. Einziger legaler Zug wird als erzwungen markiert. Buchtreffer verdecken keine negative Basisklasse.
- Großartig verlangt eine Suche über **alle legalen Wurzelzüge außer dem gespielten Zug**, zwei passende Budgets, mindestens 0,15 Abstand der besten Alternative und die weiteren Konzeptgrenzen. Verpasste Chance benötigt die bestätigte Analyse des unmittelbar vorherigen gegnerischen Fehlers.
- **Brillant ist zurückgestellt:** Ein fachlich validierter Opferdetektor und der im Konzept geforderte unabhängige Qualitätsnachweis fehlen. Die API weist dies mit `brilliant_status=detector_not_validated` aus und erfindet keine Auszeichnung.

Die Bewertung des **zuletzt gespielten Originalzugs** erscheint direkt unter dem Brett. Vor/zurück, Tastatur am fokussierten Brett, automatische Wiedergabe und Notationsauswahl verwenden denselben Halbzugindex. Die Notation zeigt kleine Klassensymbole; eine Erklärung nennt Farbe, Erwartungswerte, Verlust, Status und Merkmale. Bei einer Enginevariante bleibt die angezeigte Klasse ausdrücklich die des Originalzugs an der Variantenwurzel; synthetische Variantenfortsetzungen erhalten keine erfundene Klasse.

`GET /v1/games/{id}` liefert `classification` je Halbzug, `GET /v1/analyses/{id}` zusätzlich die getrennten Zähler für bestätigt, vorläufig, unsicher und offen. Die neue Tabelle `move_classifications` ist pro Lauf, Halbzug und Klassifikationspolicy eindeutig. Eigene Trainingsbewertungen und die Zugklassen sind getrennte Daten.

Bestehende Läufe werden nicht umetikettiert. Nach `make dev` werden Migration 0004 und neue Reviewaufträge automatisch vorbereitet. Alternativ: Migration ausführen, `python -m app.analysis --enqueue-existing` mit `PYTHONPATH=backend` starten und die API/Worker neu starten. Ein älterer Lauf kann in der Oberfläche über „Zugbewertungen berechnen“ ergänzt werden. Änderungen an Klassifikationspolicy oder Katalog erzeugen eine neue Konfiguration; ein alter Lauf wird nicht mit neuen Regeln fortgesetzt.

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

Lokaler Prüfstand vom 30. November 2026: Python-Tests einschließlich Klassifikationsgrenzen, Legacy-Kompatibilität, Wiederaufnahme, echter Stockfish-Mattprüfung und echtem WDL-Review beider Farben erfolgreich. TypeScript-Prüfung, Vite-Produktionsbuild und Ruff bestehen. Der echte Stockfish-Build ist inzwischen lokal vorhanden. Playwright-Server und Browserdownload funktionieren; der Start von Chromium wird jedoch durch die macOS-Prozess-Sandbox blockiert (MachPortRendezvousServer / Permission denied). Die Browserabläufe sind deshalb nicht als bestanden gewertet. Der repräsentative 100-Partien-Benchmark und die PostgreSQL-Abnahme stehen weiterhin aus.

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

### S4: Eigene Fehler trainieren

Nach Import und vollständiger Analyse unter **Training → Geprüfte Aufgaben laden** eine Quellstellung auswählen. Figur mit Maus oder Touch auf das Zielfeld ziehen (Umwandlungsfigur bei Bedarf wählen; alternativ Felder per Tastatur auswählen), optional die vermutete gegnerische Antwort notieren und den Zug prüfen. Lösung und Antwortvariante lassen sich anschließend am Brett nachspielen; der Quellverweis öffnet die konkrete Partie vor dem betreffenden Zug. Gespeicherte Versuche können erneut aufgerufen werden.

Die Umsetzung berücksichtigt `Schachlektionen_Recherche.md`: ein beobachtbares Lernziel, aktive Entscheidung, drei gespeicherte Hinweisstufen (Aufmerksamkeit → Ausgangsfigur → konkreter Kandidat), aufgabenbezogene Vorlagenerklärung und eine optionale, sprachlich nicht bewertete Begründung. Eine Lösung nach Hinweisen oder nach einem bereits gezeigten Lösungsversuch gilt nicht als selbstständig. Die Einheit trainiert ausschließlich die Quellstellung. Wiederkehrende Motive, Transfer, langfristige Beherrschung und eine optimale Schwierigkeit werden nicht behauptet; S5–S8 bleiben offen.

Freigabe `source-exercise-v1`: eigener bestätigter Trainingsfehler, bestätigte WDL-Klasse mit mindestens 0,10 Erwartungspunkten Verlust, mindestens zwei legale Züge, keine bereits beanspruchbare Remisstellung, gleicher Spitzenzug in zwei Suchbudgets (bei Verfeinerung die höheren beiden), native exakte und vollständige Suchnachweise. Lösungs- und Originalzugvarianten müssen jeweils mindestens einen legalen Gegenzug enthalten; Erwartungswert des Bestzugs mindestens 0,30. Dies ist ein konservativer technischer Filter, kein Nachweis didaktischer Wirksamkeit oder menschliches Fachreview. Es kann deshalb noch keine geeignete Aufgabe verfügbar sein.

Andere legale Kandidaten werden mit derselben Engineidentität und den beiden gespeicherten Knotenbudgets neu geprüft. Bestätigte Alternativen mit höchstens 0,02 Erwartungspunkten und höchstens 50 cp Verlust (bei Matt separate Klassifikationsregeln) werden akzeptiert. Instabile Suchen erhalten „nicht verlässlich bewertbar“. Die Erklärung benennt nur belegbare Zugmerkmale und Varianten, keine vermuteten Gedanken des Spielers.

Neue Migration **0005** wird durch `make dev` angewendet. Aufgaben und Versuche werden beim Löschen der Quellpartie mitgelöscht. Aufgabenmaterial, Hinweise und Versuche sind benutzergebunden. Aufgabe ohne Lösung: `POST /v1/training/tasks`; Hinweise: `POST /v1/training/tasks/{id}/hint` (Idempotency-Key); Versuch: `POST /v1/training/tasks/{id}/attempts` mit dauerhaftem `request_id`, UCI-Zug und optionaler Reflexion; gespeicherte Versuche: `GET` auf denselben Pfad. Gleicher Versuchsschlüssel und gleiche Eingaben liefern die gespeicherte Antwort, abweichende Eingaben einen Konflikt. Die Aufgabenantwort enthält vor dem Versuch weder Lösungszug noch Varianten oder Originalfehler.

Validierung: API-Tests für Auswahlfilter, Legalität, Hinweise, Privatsphäre, Quellkorrekturen, Speicherung, Idempotenz und nachgeprüfte Alternativen; realer Stockfish-Test der Verteidigungsvariante. Browser-Abnahmetest für Import → Analyse → Aufgabe → Rückmeldung ergänzt; Ausführung im bisherigen macOS-Sandboxumfeld blockiert. PostgreSQL-Parallelabnahme bleibt offen.

### S5: Taktische Muster – technische Vorschau

Unter **Taktische Muster → Analysierte Partien prüfen** werden aktuelle, vollständig analysierte Quellen auf Gabel, absolute Fesselung und ungedeckte Figur untersucht. Eigene Chancen und zugelassene gegnerische Antworten bleiben getrennt. Jeder Befund verweist auf Partie, Halbzug, zwei Suchnachweise und gegebenenfalls eine vorhandene S4-Aufgabe. Die Confidence ist „stabile Evidenz“ und keine kalibrierte Wahrscheinlichkeit. Mehrfachmarkierungen sind möglich und werden nicht über Motive summiert. Quellkorrekturen schließen alte Befunde aus; Löschungen entfernen sie über die Analyse-Fremdschlüssel.

**Noch keine S5-Freigabe:** Der im Konzept geforderte unabhängige zurückgehaltene Prüfsatz fehlt. Deshalb sind alle Motive standardmäßig deaktiviert und Befunde nur als technische Vorschau sichtbar; es werden keine bestätigten Schwächen, wiederkehrenden Muster oder freigegebenen Quoten behauptet. Für abgewendete Drohungen fehlt außerdem noch ein belastbarer Nenner. Die Entwicklungstests ersetzen diese Abnahme ausdrücklich nicht. Prüfprotokoll und Datensatzformat: `backend/data/motifs/README.md`.

Migration **0006** wird beim nächsten `make dev` angewendet. `POST /v1/patterns/refresh` erzeugt idempotente Detektor-Snapshots aus vorhandener Analyse; `GET /v1/patterns` liefert benutzergebundene Befunde, Abdeckung, Freigabestatus und Evidenz. Es werden nur die neuesten 200 erfolgreichen Analyseläufe betrachtet, pro aktueller Partie einer. Diagramm, Import und bisherige S4-Aufgaben bleiben unabhängig davon nutzbar.

### Fortlaufender Übungsmodus und separater Analyse-Tab

Training lädt die geprüften Aufgaben automatisch. Ein legal auf ein anderes Feld gezogener Zug wird sofort geprüft; eine Umwandlung wird erst nach Auswahl der Figur abgeschickt. Ein bloßer Mausklick speichert keinen Versuch. Nach der Rückmeldung folgt **Nächste Übung**. Das Zielfeld des Versuchs erhält eine grüne bzw. rote Markierung; **Richtigen Zug zeigen** setzt die geprüfte Lösung auf das Brett. Unsichere Suchergebnisse werden separat gekennzeichnet. Die zugrunde liegenden Quellen bleiben intern erhalten, bilden aber keine Partienliste im Übungsmodus.

**Bedrohungspfeile anzeigen** zeigt unmittelbar mögliche legale gegnerische Schläge und aktuelle Schachgebote; nach dem Versuch auch die geprüfte nächste Antwort in der Variante. Das ist keine vollständige strategische Drohungsanalyse. Die Anzeige zählt als Hilfe und wird gespeichert. Lösungszüge werden vor einem Versuch weiterhin nur über die expliziten Hinweise offengelegt.

**Mit Stockfish analysieren** öffnet einen neuen Tab mit `/#analyse?game=…&ply=…&moves=…`. Dieser startet direkt an der betreffenden Partiestellung beziehungsweise nach dem eigenen Versuch. Die ursprüngliche Zughistorie bleibt für Wiederholungs- und Remisregeln erhalten. Stockfish prüft bis zu drei separat gesuchte Kandidaten mit jeweils 100.000 Knoten und fünf Sekunden Suchlimit; Tiefe, Grenzen und vorläufige Ergebnisse werden angezeigt. Eigene Züge per Drag-and-drop, Kandidaten und Partiezüge lösen neue Stellungsanalysen aus. Es ist eine begrenzte Analyse pro Stellung, keine unbeschränkte dauerhafte Tiefensuche. Die laufende Übungsrunde bleibt im ursprünglichen Tab erhalten.

Neue benutzergebundene Schnittstellen: `POST /v1/training/tasks/{id}/threats` und `POST /v1/games/{id}/position-analysis` mit `ply` und optionaler legaler `moves`-Liste. Es ist keine neue Datenbankmigration nötig. API-Legalität, erhaltene Historie, Zugriffsrechte, Hilfe und reale Stockfish-Stellungsanalyse sind getestet; der Browser-Ablauf mit neuem Tab ist als Abnahmetest ergänzt, bleibt wegen der bestehenden macOS-Sandbox-Sperre unausgeführt.

### S6: Persönliche Eröffnungslektionen

Unter **Eröffnungslektionen** oder im Repertoire über **Persönliche Eröffnungslektionen** lassen sich frühe bestätigte Stellungsfehler gruppieren. **Lektionen vorbereiten** verknüpft bestehende S3-Nachweise mit qualitätsgeprüften S4-Aufgaben. **Lektion trainieren** öffnet eine auf diese Gruppe begrenzte Übungsrunde; direkte Navigation zu Training öffnet wieder die allgemeine Runde. Bedrohungspfeile, automatische Rückmeldung und der separate Stockfish-Tab bleiben verfügbar.

Gruppenschlüssel `opening-lessons-v1`: normalisierte Stellung mit Zugrecht, Rochaderechten und legalem En-passant-Feld, plus gespielter Fehlerzug. Zugzähler werden für die Gruppierung ignoriert; unterschiedliche Zugfolgen zur selben Stellung können zusammenfallen. Die originalen Historien und Varianten bleiben in den einzelnen Suchnachweisen und Aufgaben erhalten. Lösungszüge werden in der Lektionenliste nicht vorweggenommen.

Das frühe Fenster endet bei voller FEN-Zugnummer 12 (für Standardpartien die ersten zwölf eigenen Züge). Nur bestätigte eigene Klassen mit mindestens 0,10 Erwartungspunkten Verlust **und** vorhandenem bestätigtem Trainingsfehler zählen. Die Kennzahl ist `bestätigte frühe Fehler / bestätigte frühe eigene Entscheidungen`, keine allgemeine Accuracy. Späte Fehler, ungeprüfte Entscheidungen und Buchabweichungen ohne bestätigten Nachteil zählen nicht als Eröffnungsfehler. Abdeckung und Stichprobengröße werden angezeigt.

Ab drei unterschiedlichen Partien mit derselben Stellung und demselben Fehlerzug heißt eine Gruppe **wiederkehrend**; mehrere Vorkommnisse in nur einer Partie genügen nicht. Das ist eine transparente Startheuristik, keine Diagnose einer generellen Wissenslücke. Einzelne Belege bleiben trainierbar. Priorität: Zahl unterschiedlicher Partien, anschließend größter bestätigter Erwartungsverlust. Jede Lektion zeigt Zugwege, Eröffnungszuordnung nur bis zur Fehlerstellung, Quellen und Suchnachweise. Eine bestätigte Gruppe kann ohne trainierbare Aufgabe bleiben, wenn die strengere S4-Freigabe nicht erfüllt ist.

Partie-, Profil-, Farb-, Zeitformat- und Datumsfilter verwenden dieselben Bedingungen wie das Repertoire. Berücksichtigt werden bis zu 400 aktuelle erfolgreiche Analyseläufe mit Zugklassifikation, je Partie einer. Quellkorrekturen und Löschungen entfernen veraltete Belege aus der nächsten Antwort. `GET /v1/opening-lessons` liest die Übersicht; `POST` auf denselben Pfad bereitet passende Aufgaben vor. Gruppen sind deterministisch aus versionierten Nachweisen abgeleitet und benötigen keine eigene Migration. Die offene S5-Freigabe bleibt davon unabhängig.

### S7: Tagestraining mit Wiederholungen

**Tagestraining** lädt eine unterbrochene Runde automatisch. Beim erstmaligen Start Zeitbudget (2–30 Minuten in der Oberfläche, API bis 60) und IANA-Zeitzone wählen. Eine aktive Runde wird unabhängig vom Tab wieder aufgenommen, statt eine zweite zu erzeugen. Das Dashboard verlinkt auf die Tagesrunde; das bisherige Training bleibt als freier Übungsmodus erhalten.

Plan `spaced-review-v1`: fällige Aufgabenfamilien zuerst, danach neue Familien nach Häufigkeit in unterschiedlichen Partien, bestätigtem Erwartungsverlust und Suchbudget. Pro Runde kommt jede normalisierte Brettstellung höchstens einmal vor – auch wenn sie in mehreren Partien oder über Zugumstellungen vorkommt. Figurenzugrecht, Rochaderechte und legales En-passant gehören zum Schlüssel; Zugzähler nicht. Für lediglich ähnliche Stellungen wird ohne geprüfte Zuordnung keine gemeinsame Familie behauptet. S4-Qualitätsprüfung bleibt Voraussetzung; S5-Motive ohne Freigabe fließen nicht als bestätigte Schwächen ein. S6-Quellaufgaben können regulär ausgewählt werden.

| Ergebnis einer Tagesaufgabe | Lernstand | Nächste Fälligkeit |
|---|---|---|
| Richtig ohne Hilfe | eine Stufe höher, maximal Stufe 5 | 1, 3, 7, 14, dann 30 Tage |
| Richtig mit Hinweis, Bedrohungspfeilen oder vorher geöffneter Analyse | kein Stufenaufstieg | nach einem Tag |
| Falsch | Stufe 0 | nach einem Tag |
| Unsicherer Enginevergleich | unverändert | keine neue Terminierung |

Die Intervalle sind eine Startheuristik aus dem Konzept und der Lektionen-Recherche, keine validierte optimale Lernkurve. Lokale Uhrzeit bleibt bei der Addition von Kalendertagen erhalten; UTC-Zeitpunkte werden gespeichert. Sommerzeitwechsel können dadurch 23/25 Stunden ergeben. Das Datum der Runde und die gewählte Zeitzone bleiben gespeichert, auch wenn sie am Folgetag fortgesetzt wird. Hilfe bleibt innerhalb einer Runde erhalten; eine spätere fällige Wiederholung beginnt erneut ohne Hilfe. Schon zuvor gezeigte Hilfen einer noch nie terminlich bearbeiteten Aufgabe werden konservativ in ihre erste Tagesübung übernommen. Hilfe aus einem parallelen freien Übungstab wird auf die aktive Familie übertragen. Freie Versuche allein verändern den Wiederholungsplan nicht.

Planungsannahme: ungefähr zwei Minuten je Aufgabe, mindestens eine Aufgabe bei positivem Restbudget. Tatsächliche Bearbeitungszeit wird vom Öffnen/Resume der Aufgabe bis zum Abschicken erfasst, pro Aufgabe maximal 15 Minuten. Reload/Resume setzt den Zeitanker neu und bewahrt Hinweise und Lernstand; dadurch zählen Offlinepausen nicht als durchgehende Bearbeitungszeit. Nach einem Versuch endet die Runde, wenn ihr Restbudget verbraucht ist; eine laufende Aufgabe wird nicht mitten im Denken abgebrochen. Bereits gespeicherte Bearbeitungszeit des lokalen Tages wird bei weiteren Runden vom gewählten Tagesbudget abgezogen. Das ist eine pragmatische Zeitschätzung, keine präzise Lernzeiterfassung.

Migration **0007** ergänzt `ReviewState`, `StudySession` und `StudyItem`. Engineberechnung läuft außerhalb von Schreibsperren. Erst beim Speichern werden Runde, Aufgabe, Quellstand und Lernstandversion erneut geprüft. Ein eindeutiger aktiver Sitzungsindex, PostgreSQL-Benutzersperre und kurze SQLite-Schreibtransaktionen verhindern doppelte Planung/Fortschreibung durch parallele Tabs. Wiederholte Requests liefern die gespeicherte Antwort; konkurrierende unterschiedliche Antworten erhalten einen Konflikt. Neue Quellen oder gelöschte Partien werden beim Fortsetzen bereinigt, Profil-Löschung entfernt verwaiste Lernstände. Die Familienplanung ist kein Transfernachweis.

API: `GET /v1/study/current`, `POST /v1/study/sessions` mit `minutes`/`timezone`, `GET /v1/study/sessions/{id}`, `POST /v1/study/items/{id}/begin`, `/hint`, `/threats`, `/exposure`. Die bestehende Antwort-API nimmt optional `session_item_id` entgegen und liefert danach Stufe und nächste Fälligkeit. Diese Werte werden nicht aus Client-Angaben zum Erfolg übernommen.

Validierung: zeitgesteuerte Tests für Fälligkeit, lokale Tagesgrenze, Sommer-/Winterzeit, Stufenfolge, Fehler/Hilfen/Unsicherheit, Tagesbudget und Sitzungsfortsetzung; echte parallele SQLite-Tests für Sitzungsstart und konkurrierende Antworten sowie Migration/Schemaabgleich. PostgreSQL-Parallelabnahme und Browserausführung bleiben gesondert offen.

### Eröffnungswissen und Damengambit-Pilotkurs (S6a, Lern-/Bedarfsadapter)

Die Redaktion kann die Damengambit-Strategiedaten nach Mechanismus und Variante durchsuchen und die überarbeiteten Lektionen ansehen. [AP03-Strategieentwurf](docs/openings/damengambit/AP03_Eroeffnungswissensmodell.md) · [AP04-Mechanismenbibliothek](docs/openings/damengambit/AP04_Mechanismenbibliothek.md) · [AP05-Lektionsüberarbeitung](docs/openings/damengambit/AP05_Lektionsueberarbeitung.md) · [AP06-Variantenvergleich](docs/openings/damengambit/AP06_Variantenvergleich.md) · [AP07-Brettannotation](docs/openings/damengambit/AP07_Brettannotation.md) · [AP08-Modellpartien](docs/openings/damengambit/AP08_Modellpartien.md) · [AP09-Strategische Übungen](docs/openings/damengambit/AP09_Strategische_Uebungen.md) · [AP10-Kompetenzmodell](docs/openings/damengambit/AP10_Kompetenzmodell.md) · [AP11-Individueller Lernfokus](docs/openings/damengambit/AP11_Individueller_Lernfokus.md) · [AP12-Kursredaktion](docs/openings/damengambit/AP12_Redaktionelle_Weiterentwicklung.md)

Die Oberfläche verwendet ein gemeinsames dunkles Farbsystem mit Türkisakzenten. Der Kursbereich bietet Suche, Farbfilter, Kurskarten, nummerierte Kapitel und eine fokussierte Brettansicht mit aufklappbaren Erklärungen. Kennzahlen und Übungsfortschritt stammen aus tatsächlichen API-Daten. [Gestaltung, isolierte Vorschau und Browserprüfstand](docs/UI_Design.md).

Neu: **Eröffnungen lernen** im Menü und im Repertoire. Versionierte Module bleiben bis zur kontrollierten Recherche-, Engine- und Fachfreigabe unsichtbar. Veröffentlichte Lernpfade erklären beide Farben Zug für Zug; eigene Modulübungen laufen als Übungsfolge mit gespeicherten privaten Versuchen, Alternativprüfung und Analyse im neuen Tab. Sie erhalten einen eigenen Ursprung, ohne bisherige Partieaufgaben oder Tageslernstände umzuschreiben.

Migrationen bis **0009** und der zusätzliche `knowledge_worker` starten mit `make dev`. Laufende API-/Workerprozesse nach dem Update neu starten. JSON Schema, Importvertrag und Redaktions-CLI: [Betriebsdokumentation](backend/data/knowledge/README.md). Eine Redaktionsrolle wird ausschließlich lokal vergeben; externe Engineprotokolle aus Recherchepaketen werden archiviert und nicht als automatische Freigabe verwendet.

**Damengambit 0.2.1** ist als begrenzter Pilotkurs freigegeben: sechs Kapitel, 14 legal nachgespielte Pfade, 95 kommentierte Zugkanten und acht Aufgaben. Drei Einfachauswahlfragen und eine Mehrfachauswahl ergänzen vier Zugaufgaben. Kommentare berücksichtigen die fünf bereitgestellten Transkripte mit dokumentierten Fundstellen. 208 Vergleichsprüfungen beruhen auf 325 tatsächlich ausgeführten Stockfish-Suchen; E01 besteht mit Drift 0,0025 unter der unveränderten Grenze 0,01. [Inhalt, Review und Freigabenachweise](docs/openings/damengambit/README.md). Prüfart: KI-gestütztes redaktionelles Review; ein unabhängiges menschliches Fachreview und eine gemessene Trainingswirkung werden nicht behauptet und bleiben im Kurs sichtbar als offen ausgewiesen.

Die Bedarfsauswertung verwendet echte Repertoirehäufigkeiten und aktuelle bestätigte Stellungsfehler, getrennt nach Farbe und Abdeckung. Vorschläge, Aufschübe, persönliche Matches und reproduzierbare Evidenzsnapshots sind privat. Explorerstatistiken, vollständiger externer ECO-Abgleich, freie Planantworten und die Modul-Wiederholungsintegration in S7 bleiben nächste Schritte; die vollständige Forschungserweiterung S6a–S6d wird dadurch noch nicht als fertig abgenommen behauptet.

Prüfstand: 210 Python-Tests einschließlich Migrationserhalt, Auswahlprüfern, Freigabekette, Forschungsadapter, Zugriffsschutz, Repertoire-/Fehlermatching und nativer Stockfish-Modulanalyse bestehen; TypeScript-/Produktionsbuild besteht. Ein zusätzlicher Playwrighttest deckt die Auswahloberfläche ab, kann in dieser macOS-Sandbox aber wegen gesperrtem Server-/Browserstart nicht ausgeführt werden. Browser-Abnahme und PostgreSQL-Parallelabnahme bleiben offen.

### Individuelle Lektionen: erster Ausbau AL1

In einem veröffentlichten Eröffnungskurs gibt es jetzt **Dein persönlicher Lernfokus**. „Lernplan erstellen“ speichert einen privaten Kapitelplan mit Filter, Datenstand und nachvollziehbaren Gründen aus eigenen Partien und Modulversuchen. Bestätigte Fehler und passende Varianten werden priorisiert; Grundlagen und Voraussetzungen bleiben erhalten. Fehlende Analyse wird als unbekannt ausgewiesen. Gespeicherte Fassungen können erneut geöffnet oder neu berechnet werden.

Migration **0011** ist lokal angewendet; laufende API-/Workerprozesse nach dem Update neu starten. Dieser erste Ausbau ist deterministisch und beschränkt sich auf freigegebene Kapitel. Gemischte persönliche Übungsrunden, KI-Inhaltsvorschläge und die neue menschliche Admin-Abnahme sind die nächsten Slices. [Aufteilung, Liefergrenzen und Abnahme](docs/Adaptive_Lektionen_Slices.md).
