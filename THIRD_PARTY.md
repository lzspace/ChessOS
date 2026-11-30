# Abhängigkeiten und Integrationsquellen

Die ausgewählten direkten Paketversionen sind in `backend/requirements.txt` und `web/package.json` fixiert; npm löst den vollständigen Abhängigkeitsbaum in `web/package-lock.json` auf. Python-Abhängigkeiten werden beim Installieren zusätzlich anhand der Paketmetadaten aufgelöst. Die vollständige Python-Transitivauflösung muss vor einer reproduzierbaren Produktionsfreigabe in der Zielumgebung gelockt werden. Der Quellcode wird mitgeliefert; Lizenz- und Copyrightdateien installierter Pakete sind Bestandteil ihrer Distributionen und müssen bei Weitergabe erhalten bleiben.

| Abhängigkeit | Version | Lizenz | Quelle |
|---|---|---|---|
| FastAPI | 0.115.12 | MIT | https://github.com/fastapi/fastapi |
| Uvicorn | 0.34.3 | BSD-3-Clause | https://github.com/encode/uvicorn |
| SQLAlchemy | 2.0.41 | MIT | https://github.com/sqlalchemy/sqlalchemy |
| Psycopg / Binary | 3.2.9 | LGPL-3.0 mit zusätzlichen Bedingungen; gebündelte libpq-Bestandteile mit eigenen Hinweisen | https://www.psycopg.org/psycopg3/docs/basic/install.html |
| HTTPX | 0.28.1 | BSD-3-Clause | https://github.com/encode/httpx |
| python-chess (`chess`) | 1.11.2 | GPL-3.0-or-later | https://github.com/niklasf/python-chess |
| Pydantic | 2.11.5 | MIT | https://github.com/pydantic/pydantic |
| pytest | 8.3.5 | MIT | https://github.com/pytest-dev/pytest |
| Alembic | 1.16.1 | MIT | https://github.com/sqlalchemy/alembic |
| React / React DOM | 19.1.0 | MIT | https://github.com/facebook/react |
| Vite | 6.4.6 | MIT | https://github.com/vitejs/vite |
| Vite React Plugin | 4.4.1 | MIT | https://github.com/vitejs/vite-plugin-react |
| TypeScript | 5.8.3 | Apache-2.0 | https://github.com/microsoft/TypeScript |
| React-/DOM-Typen | 19.1.2 | MIT | https://github.com/DefinitelyTyped/DefinitelyTyped |
| Playwright | 1.61.1 | Apache-2.0 | https://github.com/microsoft/playwright |
| PostgreSQL-Container | 17.5-alpine | PostgreSQL License und Bestandteile des Basisimages | https://www.postgresql.org/about/licence/ |

S3 ergänzt **Stockfish 17.1**, Commit [`03e27488f3d21d8ff4dbf3065603afa21dbd0ef3`](https://github.com/official-stockfish/Stockfish/tree/03e27488f3d21d8ff4dbf3065603afa21dbd0ef3), GPL-3.0-or-later. Das Installationsskript bezieht den exakten offiziellen Quellstand und die zugehörigen NNUE-Dateien `nn-1c0000000000.nnue` und `nn-37f18f62d772.nnue` von `tests.stockfishchess.org/api/nn/`. Es prüft die im Dateinamen kodierten Hashpräfixe und protokolliert vollständige SHA-256-Werte. Der Adapter prüft vor jeder Prozessinitialisierung das Bundle gegen dieses Manifest und verwendet explizite Netzpfade.

Bei der Engineauslieferung werden das exakte Quellarchiv, die Originaldateien `Copying.txt` und `AUTHORS`, die Netze und das Buildmanifest zusammen mit dem Binary mitgeliefert. Das Dockerimage enthält dieses Bundle unter `/opt/stockfish-17.1`. Die Stockfish-Projektdokumentation nennt Leela Chess Zero und dessen Trainingsdaten unter ODbL als Datenherkunft; weitere Hinweise stehen im mitgelieferten Originalquellstand. Ein unvollständiges Bundle gilt nicht als freigegebene Installation. Der Build und sein Netzdownload wurden in dieser Umgebung wegen fehlendem Netzwerkzugriff noch nicht ausgeführt.

Primärquellen: [offizielle Veröffentlichung 17.1](https://stockfishchess.org/blog/2025/stockfish-17-1/), [Release](https://github.com/official-stockfish/Stockfish/releases/tag/sf_17.1), [UCI-Protokoll](https://official-stockfish.github.io/docs/stockfish-wiki/UCI-Protocol-and-Stockfish-Commands.html) und [python-chess 1.11.2 Engine-API](https://python-chess.readthedocs.io/en/stable/engine.html).

Die Schachfiguren sind Unicode-Zeichen der auf dem Endgerät verfügbaren Schrift; es wird kein fremdes Figurenset eingebunden. Die gespeicherten Testpartien und UCI-Antworten wurden eigens für die Abnahme erstellt. Synthetische Enginefixtures ersetzen keine echte Stockfish-Qualitätsprüfung.

## Eröffnungskatalog (S2)

`backend/data/openings/starter-1.0.0.json` ist ein eigenständig zusammengestellter Faktenkatalog mit 53 ausgewählten Stellungen und deutschsprachigen Kurzbezeichnungen. Version: `chess-starter-1.0.0`; Datenlizenz: **CC0-1.0**, siehe den separaten Lizenzhinweis im Datenordner. Er ist kein vollständiger ECO-Katalog und keine vollständige Kopie des Lichess-Datensatzes. Die Anwendungssourcen einschließlich Zuordnungslogik bleiben GPL-3.0-or-later.

Offene fachliche Referenzen sind der [Lichess-Eröffnungsbrowser](https://lichess.org/opening) und [lichess-org/chess-openings](https://github.com/lichess-org/chess-openings). Das Lichess-Projekt stellt seine Faktensammlung ebenfalls unter CC0 bereit. Der S2-Startkatalog benötigt zum Laden oder Zuordnen keine externe Verbindung und kann später durch einen umfangreicheren, explizit versionierten Bestand ergänzt werden.

Maßgebliche Integrationsdokumentation:

- [Chess.com PubAPI-Hilfe](https://support.chess.com/en/articles/9650547-what-is-the-pubapi-and-how-do-i-use-it): öffentliche Profile, serieller Zugriff, 429, User-Agent und Cacheverzögerungen.
- [Chess.com Published-Data API](https://www.chess.com/news/view/published-data-api): Archivendpunkte, Partie-Metadaten und Ergebniskennungen.
- [python-chess](https://python-chess.readthedocs.io/en/stable/): PGN, legale Züge, FEN und Lizenz.
- [FastAPI-Containerbetrieb](https://fastapi.tiangolo.com/deployment/docker/): eigenes Image statt des veralteten FastAPI-Basisimages.
