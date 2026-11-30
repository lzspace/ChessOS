# Persönlicher Schachtrainer · Slices 1 und 2

Slices S1 und S2 aus [Chess.md](Chess.md): eigenes Trainerkonto erstellen, ein öffentliches Chess.com-Profil importieren, abgeschlossene Partien am Brett nachspielen und das Eröffnungsrepertoire mit Häufigkeiten und Ergebnissen sehen. Die Oberfläche ist deutschsprachig und für Desktop und Mobilgeräte ausgelegt.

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
- Expliziter Status „Nicht analysiert“. Stockfish und die weiteren Slices sind noch nicht angebunden.
- Eröffnungsrepertoire als disjunkte Familien- oder Variantentabelle, getrennt nach eigener Farbe. Jede Partie zählt genau einmal pro gewählter Ebene, einschließlich der Gruppe „Nicht zugeordnet“.
- Gemeinsame Filter für Profil, Datum (UTC), eigene Farbe und Zeitformat in Eröffnungsübersicht und Partienliste. Familien führen zu ihren Varianten; Varianten führen zu den passenden Partien und zum Brett.
- Versionierter CC0-Startkatalog mit **53** Stellungen. Die Klassifikation vergleicht Figurenstellung, Zugrecht, Rochaderechte und ausschließlich legale en-passant-Möglichkeiten; Zugumstellungen erreichen dieselbe Zuordnung.
- Siege/Remis/Niederlagen aus eigener Sicht; Score = `(Siege + 0,5 × Remis) / Partien`. Unter 20 Partien steht ein Stichprobenhinweis. Es werden keine Empfehlungen aus dem Score abgeleitet.

## Lokal starten

Voraussetzungen: Python **3.13**, Node.js **22** und npm. Die Paketinstallation benötigt Internetzugriff. SQLite dient der lokalen Entwicklung; der Containerbetrieb verwendet PostgreSQL.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
npm --prefix web ci
make dev
```

Öffnen: <http://127.0.0.1:5173>. Ein eigenes Trainerkonto registrieren, dann den öffentlichen Chess.com-Namen und den Importzeitraum eingeben. Ein erreichbares öffentliches Referenzprofil kann frei gewählt werden; es wird kein echtes Konto mitgeliefert oder automatisch importiert.

`make dev` führt die Migration aus, installiert den Eröffnungskatalog, ordnet bestehende Partien zu und startet API, separaten Importworker und Vite. SQLite liegt in `chess.db` im Projektordner. Die Entwicklungsserver sind ausschließlich an Loopback gebunden. `Ctrl+C` beendet alle drei Prozesse. API-Dokumentation: <http://127.0.0.1:8000/docs>.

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

## Prüfungen

Lokaler Prüfstand vom 30. November 2026, einschließlich S2: **35 Python-Tests erfolgreich**, einschließlich API-/Worker-Fixtures, Eröffnungszuordnung und SQLite-Migration mit ORM-Abgleich. TypeScript-Prüfung, Vite-Produktionsbuild, Python-Syntaxprüfung, Ruff und Shellsyntax ebenfalls erfolgreich. Die Browsertests wurden gestartet, scheitern aber am durch die Umgebung gesperrten lokalen Serverport (`EPERM` beim Binden an 127.0.0.1:8000). PostgreSQL wurde nicht ausgeführt, da der Docker-Daemon nicht erreichbar ist. Browser- und PostgreSQL-Abnahme stehen noch aus.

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

## Struktur und Betrieb

| Pfad | Aufgabe |
|---|---|
| `backend/app/main.py` | Authentifizierung, Zugriffsprüfung, REST-API, statische Auslieferung |
| `backend/app/provider.py` | Lesender Chess.com-Adapter, HTTP-/Providerfehler |
| `backend/app/worker.py` | Reservierung, Import, Cache, Wiederholungen, Fortschritt |
| `backend/app/pgn.py` | Strikte Notationsprüfung und legales Nachspielen |
| `backend/app/openings.py` | Kataloginstallation, Stellungsschlüssel, Zuordnung, Nachzuordnung und Aggregation |
| `backend/data/openings` | Versionierter CC0-Startkatalog und Lizenzhinweis |
| `backend/app/db.py` | Gemeinsames Datenmodell für PostgreSQL und lokales SQLite |
| `backend/migrations` | Versionierte initiale Alembic-Migration |
| `web/src` | React-Oberfläche und responsives Layout |
| `backend/tests`, `web/tests` | Fachliche Abnahme und Browserablauf |

Manueller Start einzelner Komponenten vom Projektordner aus:

```sh
.venv/bin/alembic -c backend/alembic.ini upgrade head
PYTHONPATH=backend .venv/bin/python -m app.openings
.venv/bin/uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
PYTHONPATH=backend .venv/bin/python -m app.worker
```

Mutierende Fachendpunkte akzeptieren `Idempotency-Key`; bei Wiederholung derselben Operation denselben Schlüssel verwenden. Eine abweichende Nutzlast unter demselben Schlüssel liefert 409. Zugriffe auf fremde IDs liefern 404. Mutierende Browseranfragen benötigen den anwendungsspezifischen Header `X-Requested-With: ChessTrainer` und eine passende Origin; CORS ist deaktiviert. Ohne passende Sitzung liefert die API 401. Fehler tragen `code`, `message` und `request_id`.

Sicherung vor produktivem Betrieb: PostgreSQL mit `pg_dump` sichern und in eine separate Datenbank mit `pg_restore` zurückspielen; anschließend Anmeldung, Partien und Jobzustände prüfen. Eine Profillöschung betrifft die aktuelle Datenbank. Vorhandene Sicherungen können ältere Daten bis zu ihrer separat festgelegten Aufbewahrungsfrist enthalten.

Die vorhandenen Eröffnungs-PGNs in `d5/` und `e5/` werden in S1 nicht importiert; sie bleiben Projektmaterial für die weitere Planung.

## Lizenz und Quellen

Der neu erstellte Anwendungscode steht unter **GPL-3.0-or-later**, siehe [LICENSE](LICENSE). Abhängigkeiten, Versionen, Lizenzhinweise und maßgebliche Dokumentation stehen in [THIRD_PARTY.md](THIRD_PARTY.md). Die Anwendung nutzt die öffentliche Chess.com-API; sie ist unabhängig von Chess.com. Aktualisierungen können durch den API-Cache verzögert sein.
