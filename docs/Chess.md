# Technisches Konzept: Persönlicher Schachtrainer

Stand: 1. Dezember 2026 · Status: S1–S4, S6–S7 und Zugbewertung A/B implementiert; S5 als technische Vorschau mit Freigabesperre, unabhängiger Prüfsatz noch offen. S4: konservativ geprüfte Quellaufgaben, Brettinteraktion, Hinweise und Versuchsspeicherung. Browser- und PostgreSQL-Abnahme ausstehend; Opferdetektor/Brillant offen. Start und Prüfstand: [README.md](README.md).

## 1. Ziel und Umfang

Die Anwendung importiert abgeschlossene Chess.com-Partien, erkennt wiederkehrende Fehler und erzeugt daraus überprüfbare persönliche Lektionen. Der Nutzen wird an späteren Partien gemessen: Sinken vergleichbare Fehlerquoten nach dem Training?

Ein Slice ist eine vertikale, demonstrierbare Funktion von Oberfläche über Fachlogik bis Datenhaltung und Prüfung. Infrastruktur wird innerhalb der Slices aufgebaut; ein reiner Datenbank- oder Frontend-Slice liefert noch keinen Nutzerwert.

Annahmen: responsive Webanwendung, zunächst persönlicher Einsatz, von Beginn an getrennte Nutzerkonten; Standardschach; zunächst Blitz und Rapid; deutschsprachige Inhalte. Keine Analyse laufender Partien. Chess960, native Apps, allgemeiner Schachchat und automatisch generierte strategische Diagnosen liegen außerhalb des MVP.

## 2. Verifizierte Integrationsgrundlagen

Chess.com bietet eine öffentliche, lesende API. Für öffentliche Partien genügt ein Benutzername. Die Anwendung benötigt keinen Chess.com-Login und speichert kein Chess.com-Passwort. Das Hinterlegen eines Namens ist keine verifizierte Kontoinhaberschaft und wird in der Oberfläche als Profilimport bezeichnet.

Relevante Endpunkte:

- GET [https://api.chess.com/pub/player/{username}](https://api.chess.com/pub/player/{username})
- GET [https://api.chess.com/pub/player/{username}/games/archives](https://api.chess.com/pub/player/{username}/games/archives)
- GET [https://api.chess.com/pub/player/{username}/games/{YYYY}/{MM}](https://api.chess.com/pub/player/{username}/games/{YYYY}/{MM})

Der Import nutzt Monatsarchive mit PGN und Metadaten. Cache-Control, ETag und Last-Modified werden berücksichtigt. Die offizielle Hilfe nennt eine mögliche Aktualisierungsverzögerung von bis zu zwölf Stunden. Deshalb ist die Produktaussage „regelmäßige Synchronisation“, nicht „sofort nach jeder Partie“. Ein manueller Sync kann unveränderte Daten liefern. Anfragen werden seriell ausgeführt, 429/5xx mit begrenzten Wiederholungen und Backoff behandelt.

Die Anwendung erhält eigene Gestaltung und einen Unabhängigkeitshinweis. Stockfish ist eine UCI-Engine unter GPLv3; verwendete Engine, NNUE-Dateien und Abhängigkeiten werden mit Version und Lizenz dokumentiert. [Q1–Q3]

## 3. Architekturentscheidung

Empfehlung: modularer Monolith mit separaten CPU-Workern. Keine Microservice-Landschaft für das MVP.

|Komponente|Vorschlag|Aufgabe|
|---|---|---|
|Weboberfläche|React + TypeScript + Vite|Dashboard, Brett, Partien, Lektionen|
|API|Python + FastAPI|Authentifizierung, Zugriffsprüfung, Fachmodule|
|Schachlogik|python-chess, nach Lizenzprüfung|PGN, legale Züge, Stellungen, UCI-Anbindung|
|Analyse|Gepinnte Stockfish-Version im Container|Bewertung und Variantenprüfung|
|Datenbank|PostgreSQL|Partien, Analysen, Aufgaben und Lernverlauf|
|Jobverarbeitung|PostgreSQL-Jobtabelle mit Leases|Import, Analyse, Aufgabenbau, Wiederholung|
|Erklärungen|Optionaler LLM-Adapter|Strukturierte, belegte Formulierungen|
|Betrieb|Container auf CPU-fähiger Infrastruktur|Web/API, Worker, Datenbank|

Dies sind Architekturvorschläge, keine Festlegung auf jeweils neueste Paketversionen. Vor Implementierung werden kompatible Versionen und Lizenzen geprüft und fixiert. Wegen GPL-Komponenten wird die Open-Source-Auslieferung als bevorzugte Option angenommen; eine proprietäre Distribution benötigt vor Festlegung eine gesonderte Lizenzbewertung.

Frontend und API werden unter derselben Origin bereitgestellt. Sitzungen verwenden sichere HttpOnly-Cookies. Für eine private Erstinstallation kann vorhandene Authentifizierung des Hostsystems genutzt werden; für Mehrnutzerbetrieb wird ein etablierter OIDC-Anbieter angebunden.

````
```mermaid
flowchart TD
  UI["Weboberfläche"] --> API["API und Fachmodule"]
  API --> DB[("PostgreSQL: Daten und Jobs")]
  W["Hintergrundworker"] --> DB
  W --> C["Chess.com PubAPI"]
  W --> E["Stockfish-Prozesse"]
  W --> L["Optionaler Sprachmodelladapter"]
```
````

Fachmodule: Profiles, Import, Games, Openings, Analysis, Patterns, Lessons, Training und Progress. Module greifen über definierte Dienste aufeinander zu. Externe Systeme werden durch Adapter gekapselt.

## 4. Datenmodell und Invarianten

|Entität|Wesentliche Felder und Zweck|
|---|---|
|User|id, auth_subject, locale, timezone|
|ImportedProfile|id, user_id, provider, username, last_sync_at, sync_status|
|ImportRun / ArchiveSnapshot|Profil, Zeitraum, HTTP-Validatoren, Zähler, Fehler, Rohdatenhash|
|Game|id, user_id, provider_game_id, URL, PGN, Spieler, Farbe, Ergebnis, Ende, Zeitkontrolle, Rating, Variante, parse_status|
|GameMove|game_id, ply, UCI, SAN, FEN vorher/nachher, optionale Uhrzeit|
|Opening / GameOpening|Katalogversion, ECO, Name, Familie, letzte erkannte Buchstellung, Zuordnungssicherheit|
|AnalysisRun|game_id, Engine-/NNUE-/Policy-Version, Budget, Status, Coverage|
|PositionEvaluation|Suchkontextschlüssel, Perspektive, cp oder mate, WDL optional, Tiefe, Nodes, PV, Bound-Status|
|MistakeEvent|game_id, ply, Analyseversion, Bewertungsverlust, Kategorie, Evidenz|
|MotifOpportunity|Stellung, Spieler, Motiv, Chance/Drohung, erkannt/verpasst, Konfidenz, Detektorversion|
|Lesson / Exercise|Nutzer, Quellstellung, Evidenz, Thema, gültige Lösungen, Hinweise, Inhaltsversion|
|Attempt / ReviewState|Aufgabe, Antwort, Hinweise, Erfolg, Latenz, Wiederholungsstand, next_due_at|
|TrainingSession|Nutzer, ausgewählte Aufgaben, Status, Abschlusszeit|
|Job|Typ, Inputreferenz, Idempotenzschlüssel, Lease, Versuche, Fortschritt, Fehlercode|

Zentrale Regeln:

- Fremdschlüssel und Zugriffsprüfungen binden alle persönlichen Daten an user_id.
- Unique(user_id, provider, provider_game_id) verhindert doppelte Partien. Fehlende Provider-ID: kanonische Partie-URL, andernfalls gekennzeichneter stabiler Fingerprint.
- Unique(game_id, ply) verhindert doppelte Halbzüge; ein Halbzug ist ein Zug einer Seite.
- Roh-PGN bleibt erhalten. Parserfehler werden isoliert und sichtbar, nicht still verworfen.
- Analyseergebnisse und Aufgaben sind versioniert. Neue Engine-Versionen überschreiben keine historischen Lernergebnisse.
- Eine Aufgabe benötigt gültige Quelle und geprüfte Lösung. Alle Züge werden serverseitig validiert.
- Enginewerte werden für Anzeigen auf Weißsicht normalisiert und für Entscheidungen explizit auf Spielersicht umgerechnet. Mattwerte sind keine gewöhnlichen Centipawnwerte.
- Importierte Partien ohne Analyse zählen in Importstatistiken, aber nicht als fehlerfreie analysierte Partien.

## 5. Import- und Analysepipeline

1. Benutzername normalisieren und öffentliches Profil prüfen.
2. Archivliste laden, gewählten Zeitraum begrenzen und neueste Monate zuerst importieren.
3. Archiv bedingt abrufen, Partien idempotent speichern, abgeschlossene Standardpartien auswählen.
4. PGN legal nachspielen und Halbzüge, Zeitformat sowie verfügbare Uhrdaten extrahieren.
5. Eröffnung zuordnen und Statistik ohne Engineanalyse verfügbar machen.
6. Partien zunächst mit begrenztem Nodebudget analysieren; Status und Coverage laufend aktualisieren.
7. Auffällige Entscheidungen mit höherem Budget bestätigen, alternative Züge gezielt vergleichen.
8. Motive erkennen, nach Qualität filtern und daraus Aufgaben erstellen.
9. Nutzerstatistiken und Trainingsvorschläge aktualisieren.

Jobzustände: queued → running → succeeded; alternativ retry_wait, failed oder cancelled. Worker nutzen atomare Jobreservierung, Lease und Heartbeat. Nach Absturz darf derselbe Job wiederholt laufen; atomare Upserts und eindeutige fachliche Schlüssel verhindern doppelte Resultate. Folgejobs entstehen zusammen mit dem erfolgreichen Fachschritt in einer Transaktion. Fehlgeschlagene Partien blockieren nicht das ganze Archiv.

Analysebudget zunächst als konfigurierbare Policy: 100.000 Nodes je geprüfter Position im Durchlauf, 1.000.000 für Bestätigung, 3.000.000 für Aufgabenvalidierung; dies sind Startwerte für Benchmarks, keine Qualitätsgarantie. Wallclock-Timeout und CPU-/Speichergrenzen gelten zusätzlich. Pro Nutzer werden anfangs höchstens 200 aktuelle Partien tief analysiert, der übrige Import bleibt verfügbar.

Ein Cache allein auf FEN wäre für Enginebewertungen unzureichend: Wiederholungen und Suchhistorie können relevant sein. Analyseschlüssel enthalten Engine-/NNUE-Version, Policy, Optionen, Budget und Stellung einschließlich relevanter Historie. Positionserkennung für Eröffnungen verwendet dagegen einen separaten Stellungsschlüssel mit Zugrecht, Rochaderechten und legaler en-passant-Möglichkeit.

## 6. Fachlogik: Eröffnungen und Fehler

### Eröffnungen

Für recherchierte, wiederverwendbare Wissensmodule mit Zug-für-Zug-Erklärungen, bedarfsabhängigen Vorschlägen und Abgleich mit eigenen Fehlern liegt ein Erweiterungsentwurf vor: [Eröffnungswissen und persönliches Training](docs/Eroeffnungswissen_Konzept.md), [Recherchevorlage](docs/Eroeffnungen_Recherchevorlage.md) und [Rechercheprompt](docs/Eroeffnungen_Rechercheprompt.md). Die technische Grundlage von S6a und grundlegende Lern-/Bedarfsadapter einschließlich Zug- und Auswahlaufgaben sind implementiert. [Damengambit 0.2.1](docs/openings/damengambit/README.md) ist als begrenzter Pilotkurs mit dokumentiertem KI-gestütztem redaktionellem Review freigegeben; unabhängiges menschliches Fachreview, Wirksamkeitsmessung und vollständiger Ausbau bleiben offen. Die vorhandenen persönlichen Quelllektionen bleiben unabhängig nutzbar.

Ein versionierter, lizenzierter ECO-/Eröffnungskatalog wird als Stellungsindex aufgebaut. Die tiefste passende Katalogstellung bestimmt die Variante; bekannte Zugumstellungen werden derselben Stellung zugeordnet. S2 verwendet zunächst den eigenen CC0-Startkatalog `chess-starter-1.0.0` mit 53 ausgewählten Stellungen, siehe `backend/data/openings`; er ist kein vollständiger ECO-Bestand. Ohne passenden Treffer bleibt die Partie „nicht zugeordnet“. Ein Treffer auf eine Grundstellung behauptet keine Kenntnis aller späteren Varianten.

Übersicht: Eröffnungsfamilie, Variante, eigene Farbe, Partien, Siege/Remis/Niederlagen, Score = (Siege + 0,5 × Remis) / Partien. Varianten zählen genau einmal in ihrer gewählten Ebene; Familien und Untervarianten werden nicht zusammenaddiert. Filter für Datum, Farbe und Zeitformat gelten konsistent für alle Kennzahlen.

Eröffnungsqualität ist vom Endergebnis getrennt. Für das MVP gilt transparent ein konfigurierbares frühes Fenster bis zum eigenen 12. Zug; es ist keine allgemeingültige Definition der Eröffnung. Wiederkehrende Fehler werden nach Stellung und Entscheidung gruppiert. „Abweichung vom Buch“ bedeutet nicht automatisch Fehler. Unter 20 Partien zeigt die Übersicht eine kleine Stichprobe an; diese Grenze ist eine UI-Heuristik.

### Fehlerbewertung

Ein ergänzender Entwurf für die Bewertung jedes Zuges als „Bester Zug“, „Guter Zug“, „Brillant“, „Fehler“ usw. beschreibt Erwartungswertverluste, Sonderregeln, Analysequalität und die Einbindung in S3: [Konzept Zugbewertungen](docs/Zugbewertungen.md). Die Klassifikation der Stufen A/B ist implementiert; Brillant bleibt offen; Trainingsauswahl und Zugklasse bleiben getrennte Entscheidungen.

Verglichen werden die beste geprüfte Fortsetzung und der gespielte Zug aus derselben Ausgangsstellung, mit gleicher Perspektive und vergleichbarem Budget. Kandidaten werden vertieft bestätigt. Unter- und Obergrenzen der Engineausgabe werden nicht als exakte Bewertungen behandelt.

Startheuristik: bestätigter Verlust ab 100 cp = Trainingskandidat, ab 200 cp = hohe Priorität. Bereits klar verlorene Stellungen, triviale Rückzüge des Vorteils und unsichere Analysen werden niedriger gewichtet oder ausgeschlossen. Schwellen werden anhand eines kuratierten Datensatzes kalibriert. Eine Enginebewertung ist kein Beweis, warum ein Mensch einen Zug gespielt hat.

### Taktische Motive

MVP: Gabel, Fesselung und ungedeckte Figur/Materialgewinn. Geometrische Muster liefern Kandidaten; legale Fortsetzungen und Enginevarianten prüfen den tatsächlichen Nutzen. Eine Fesselung allein ist noch kein verpasster Gewinn.

Pro Motiv werden zwei Richtungen getrennt erfasst: eigene Chance verpasst und gegnerische Drohung zugelassen. „Nicht erkannt“ wird nur innerhalb des Detektorabdeckungsbereichs behauptet. Quote = verpasste / geprüfte erkannte Gelegenheiten, nicht / alle Züge. Anzeige nennt Zähler, Nenner, analysierte Partien und Detektorversion. Mehrere Motive dürfen eine Stellung markieren; Prozentwerte über Motive werden nicht summiert.

## 7. Aufgaben und persönliche Lektionen

Die erste Aufgabenform ist eine belegte Stellung aus einer eigenen Partie. Ein Generator prüft Spielbarkeit, ausreichenden Nutzen, stabile Lösung und verständlichen Abschluss. Gleichwertige Alternativen werden akzeptiert: vorab validiert oder bei Bedarf mit identischer Policy nachgeprüft. Ein legaler Zug kann vorläufig „wird geprüft“ erhalten, aber nicht allein deshalb falsch sein, weil er nicht die erste PV ist.

Eine Lektion enthält Quelle, Lernziel, Stellung, Originalzug erst nach dem Versuch, Hinweise, gültige Varianten und Erklärung. Hinweise werden von allgemein nach konkret gestaffelt. Motive und klare Fehler erhalten zunächst deterministische Textvorlagen. Das Sprachmodell ist eine optionale spätere Verbesserung und erhält nur belegte strukturierte Fakten ohne Benutzernamen oder Gegnerdaten.

LLM-Ausgaben müssen ein Schema erfüllen und auf vorhandene Evidenz verweisen. Varianten werden erneut legal nachgespielt; unbelegte Aussagen führen zum Vorlagen-Fallback. Schachliche Qualität lässt sich durch einen Legalitätscheck allein nicht garantieren; Stichprobenreviews bleiben Teil der Qualitätssicherung.

Wiederholungen starten mit einer transparenten, versionierten Heuristik: bei selbstständiger Lösung nach 1, 3, 7, 14 und 30 Tagen; Fehler zurück auf einen Tag; mit konkretem Hinweis kein Stufenaufstieg. Dies ist ein Startalgorithmus, keine validierte optimale Lernkurve. Varianten einer Stellung teilen einen Aufgabenfamilien-Schlüssel, damit ähnliche Aufgaben nicht als unabhängige Lernerfolge zählen.

Transferstellungen werden erst später aus einem geprüften, lizenzierten Bestand ergänzt. Automatisch erfundene Stellungen sind kein MVP-Bestandteil.

## 8. API und Oberfläche

|Schnittstelle|Funktion|
|---|---|
|POST /v1/profiles|Öffentliches Chess.com-Profil hinterlegen|
|POST /v1/profiles/{id}/sync|Import anstoßen; 202 mit job_id|
|GET /v1/jobs/{id}|Status, Teilfortschritt und Fehler|
|GET /v1/games|Gefilterte, cursorbasierte Partienliste|
|GET /v1/games/{id}|Partie, Züge, Analyseabdeckung|
|GET /v1/openings|Aggregierte Eröffnungsübersicht|
|GET /v1/openings/{id}/positions|Häufige kritische Stellungen|
|GET /v1/patterns|Motive mit Zähler, Nenner und Evidenz|
|GET /v1/lessons|Persönliche Lektionen|
|POST /v1/training-sessions|Tagestraining erzeugen|
|POST /v1/exercises/{id}/attempts|Antwort und Hinweisnutzung speichern|
|GET /v1/progress|Vergleichbare Fehlerquoten und Lernverlauf|
|DELETE /v1/profiles/{id}|Import stoppen und profilbezogene Daten löschen|

Mutierende Requests unterstützen Idempotency-Key; doppelte Lösungsübermittlung erhöht keinen Lernstand. Das Löschen einer Quelle invalidiert laufende Jobs. Einheitliche Fehler enthalten code, message und request_id. Die API dokumentiert sich per OpenAPI.

Ansichten: Einrichtung; Dashboard; Eröffnungen mit Detailansicht; Partien mit Brett; Schwächen; Lektion; Tagestraining; Fortschritt; Einstellungen. Jede Statistik unterscheidet „keine Daten“, „Analyse läuft“, „teilweise analysiert“ und „keine bestätigten Treffer“.

## 9. Umsetzungsslices

### S1 — Profil importieren und eine Partie nachspielen

Nutzerwert: Ich sehe meine eigenen abgeschlossenen Partien und kann sie auf dem Brett nachspielen.

Umfang: Basisauthentifizierung, Profilformular, API-Adapter, Monatsimport, PGN-Parser, Datenbank, erste Jobverarbeitung, Partienliste und Brett. Zunächst die jüngsten 50 verfügbaren Partien im gewählten Zeitraum. Analyse bleibt als separater Status erkennbar.

Abhängigkeiten: keine fachlichen Vorgänger.

Abnahme: Ein Referenzprofil lässt sich importieren; wiederholter Import erzeugt keine Duplikate; Weiß/Schwarz, Resultat und Zugfolge stimmen; 404 und 429 sind verständlich sichtbar; eine fehlerhafte PGN blockiert andere Partien nicht; Nutzer A kann keine Daten von Nutzer B lesen. Tests mit gespeicherten API-Fixtures und einem durchgehenden UI-Ablauf.

### S2 — Mein Eröffnungsrepertoire sehen

Nutzerwert: Ich erkenne, welche Eröffnungen ich wie häufig und erfolgreich spiele.

Umfang: versionierter Katalog, Stellungserkennung, Zugumstellungen, Aggregation und Filter, Tabellenansicht mit Partiedrilldown.

Abhängigkeiten: S1; festgelegte Kataloglizenz.

Abnahme: Summe disjunkter Eröffnungsgruppen einschließlich unbekannter Partien entspricht der gefilterten Partienzahl; bekannte Zugumstellung wird gleich zugeordnet; Resultate und Score stimmen bei Remis; Farbe und Zeitformat verändern alle angezeigten Werte konsistent. Keine Empfehlung allein aufgrund weniger Partien.

Implementierung: versionierter CC0-Startkatalog, transpositionsfähiger Stellungsschlüssel, persistierte GameOpening-Zuordnung je Katalogversion, Migration und Nachzuordnung vorhandener Partien, `GET /v1/openings`, gemeinsame Datums-/Farb-/Zeitformatfilter sowie Familien-/Variantenansicht mit Partiedrilldown. Python-Tests bestehen; Browser- und PostgreSQL-Abnahme stehen aus, siehe [README.md](README.md).

### S3 — Konkrete Fehler in eigenen Partien prüfen

Nutzerwert: Ich sehe kritische Entscheidungen und kann bessere Fortsetzungen nachspielen.

Umfang: Stockfish-Worker, zweistufige Analyse, Perspektivnormalisierung, Fehlerereignisse, Bewertungsanzeige und Varianten im Brett. Engine-/Policy-Version und Abdeckung sichtbar.

Abhängigkeiten: S1; kann fachlich unabhängig von S2 entstehen.

Abnahme: Referenzstellungen für Weiß, Schwarz, Matt, Patt, Rochade, Umwandlung und Wiederholung werden korrekt behandelt; kein Vorzeichenfehler; Worker-Absturz lässt sich ohne doppelte Ergebnisse fortsetzen; nicht analysierte Züge gelten nicht als fehlerfrei; instabile Kandidaten werden nicht als gesichert ausgewiesen. CPU-Zeit auf mindestens 100 repräsentativen Partien messen.

Implementierung: separater Stockfish-17.1-Worker mit gepinntem Quellstand und NNUE-Manifest, eigene Entscheidungsanalyse mit Scan/Bestätigung, versionierte Läufe und Evidenz, Checkpoints, Leases, Zugriffsprüfung, Bestätigungsheuristik und nachspielbare Varianten. Die Abdeckung zählt eigene Entscheidungen ausdrücklich. Der ergänzende Entwurf zu Zugklassen bleibt eine getrennte spätere Erweiterung. Ein Benchmarkkommando verlangt mindestens 100 importierte Partien und misst die echte Worker-Pipeline isoliert; seine Ausführung sowie die echte Stockfish-Integration stehen wegen der lokalen Umgebungsbeschränkungen noch aus. Details: [README.md](README.md).

### S4 — Einen eigenen Fehler als Aufgabe trainieren

Nutzerwert: Ich löse eine konkrete Stellung aus meiner Partie und verstehe die Verbesserung.

Umfang: einfache qualitätsgeprüfte Aufgabenauswahl, Brettinteraktion, gestufte Hinweise, Vorlagenerklärung, akzeptierte Alternativen, Versuchsspeicherung. Noch keine Behauptung über wiederkehrende Motive erforderlich.

Abhängigkeiten: S3.

Abnahme: Lösung und Verteidigungsvarianten sind legal und geprüft; gleichwertige Alternativen werden akzeptiert oder nachgeprüft; Antwort-API verrät vor dem Versuch keine Lösung; doppelte Requests erzeugen keinen doppelten Versuch; Lösungsdarstellung verweist auf die konkrete Partie. End-to-End: Import → Analyse → Aufgabe → Rückmeldung.

### S5 — Wiederkehrende taktische Schwächen erkennen

Nutzerwert: Ich sehe belegte Muster statt einer Sammlung einzelner Fehler.

Umfang: drei MVP-Motive, Chance/Drohung getrennt, Gelegenheitszählung, Confidence, Schwächenübersicht mit Beispielpartien und passenden Aufgaben.

Abhängigkeiten: S3 und S4 für verknüpfbares Training.

Abnahme: Positiv- und Negativfälle je Motiv bestehen; kuratierter, zurückgehaltener Prüfsatz mit mindestens 30 positiven und 30 negativen Fällen pro Motiv. Vorläufiges Freigabeziel: mindestens 90 % Präzision pro veröffentlichtem Motiv, Recall und Unsicherheit werden dokumentiert. Bei zu geringer Qualität bleibt das Motiv deaktiviert. Zahlen erlauben Rückverfolgung bis zu den einzelnen Gelegenheiten.

### S6 — Persönliche Eröffnungslektionen

Geplante Erweiterung S6a–S6d: recherchierte Wissensmodule, erklärter Lernpfad, persönlicher Stellungs-/Lernzielabgleich sowie Transfer- und Pflegeprozess; Spezifikation und wiederverwendbare Recherchemittel siehe [Eröffnungswissen-Konzept](docs/Eroeffnungswissen_Konzept.md).

Nutzerwert: Ich trainiere die konkreten frühen Stellungen, in denen ich wiederholt Fehler mache.

Umfang: Verbindung von Repertoire, Fehlerereignissen und Aufgaben; Stellungsgruppen, Variantenansicht und priorisierte Lektionen.

Abhängigkeiten: S2, S3, S4.

Abnahme: Derselbe Stellungsfehler aus mehreren Partien erzeugt eine Lektion mit mehreren Belegen; mindestens drei Vorkommnisse für die Bezeichnung „wiederkehrend“ als transparente Startheuristik; einzelne Fehler bleiben trainierbar; späte Fehler verschlechtern keine Eröffnungsqualitätskennzahl; Buchabweichungen ohne bestätigten Nachteil gelten nicht als Fehler.

### S7 — Tägliches Training mit Wiederholungen

Nutzerwert: Ich erhalte eine kurze, passende Einheit und wiederhole schwierige Aufgaben rechtzeitig.

Umfang: ReviewState, fällige Aufgaben, Tageszeitbudget, Priorisierung, Wiederholungsplan und Sitzungsfortsetzung. Fällige Wiederholungen zuerst; neue Themen nach Häufigkeit, Schwere und Evidenz.

Abhängigkeiten: S4; S5 und S6 erweitern die Auswahl.

Abnahme: Zeitgesteuerte Tests prüfen Fälligkeit, Fehler, Hinweise und Zeitzonen; konkurrierende Tabs verändern den Lernstand nicht doppelt; eine unterbrochene Sitzung ist fortsetzbar; dieselbe Aufgabenfamilie dominiert nicht die Sitzung.

### S8 — Neue Partien synchronisieren und Fortschritt messen

Nutzerwert: Die Anwendung bleibt aktuell und zeigt, ob trainierte Fehler in neuen Partien seltener werden.

Umfang: periodischer Scheduler, bedingte Archivabrufe, Nachimport zuletzt veränderlicher Monate, Fortschrittsansicht und Kohortenvergleich.

Abhängigkeiten: S1, S3, S5, S7.

Abnahme: neue Partie erscheint genau einmal; aktueller und vorheriger Monat werden bei Monatswechsel berücksichtigt; Trainingsversuche werden nicht als Partienfortschritt gezählt; Vergleich verwendet dieselbe Analyse-/Detektorpolicy oder neu berechnete Daten, gleiches Zeitformat und ausgewiesene Stichproben. Dashboard nennt letzten erfolgreichen Sync und analysierten Anteil.

Fortschritt: verpasste Gelegenheiten / erkannte geprüfte Gelegenheiten vor und nach Training, nach Motiv und Zeitformat. Rating und Gegnerstärke als Kontext zeigen. Vorher-nachher-Unterschied ist eine Beobachtung und kein kausaler Wirksamkeitsnachweis. Bei kleinen Stichproben keine belastbare Verbesserungsbehauptung.

### S9 — Verständlichere und breitere Lektionen

Nutzerwert: Ich erhalte individuellere Erklärungen und übe die Idee in anderen Stellungen.

Umfang: optionales Sprachmodell, Evidenzprüfung, geprüfter Transferaufgabenbestand, zusätzliche Motive und ausgewählte Endspiele.

Abhängigkeiten: S5–S8; separater späterer Ausbau, nicht Voraussetzung für MVP.

Abnahme: ungültige Varianten und unbelegte Referenzen werden abgewiesen; LLM-Ausfall liefert Vorlagen; Fakten bleiben ohne Sprachmodell reproduzierbar; Transferaufgaben haben dokumentierte Herkunft und geprüfte Lösungen; redaktionelle Stichprobe bewertet Erklärungen mit festem Raster.

## 10. Lieferreihenfolge

|Lieferstand|Slices|Demonstrierbarer Nutzen|
|---|---|---|
|Repertoirebasis|S1–S2|Eigene Partien und Eröffnungsübersicht|
|Trainingskern|S3–S4|Einen tatsächlichen Fehler erkennen und üben|
|Persönliches MVP|S5–S8|Muster, Eröffnungslektionen, Tagestraining, Fortschritt|
|Ausbau|S9|Reichhaltigere Erklärungen und Transfertraining|

Empfohlene Reihenfolge: S1 → S2 → S3 → S4 → S5 → S6 → S7 → S8. S4 ist der erste vollständige Lernkreislauf und der wichtigste frühe Produkttest. Sicherheits-, Lösch- und Betriebsfunktionen werden mit den betroffenen Slices geliefert, nicht erst am Ende.

## 11. Betrieb, Qualität und Kosten

- Worker sind getrennt von Webrequests skalierbar. Ein Engineprozess erhält anfangs einen Thread und einen festen Hash-Speicher; die Workeranzahl richtet sich nach CPU und RAM.
- Kosten werden gemessen: Engine-CPU-Sekunden pro Partie, Anteil tiefer Analysen, Cachetreffer, Warteschlangenalter, Fehlerquote und optional LLM-Tokens pro freigegebener Lektion.
- Kostenmodell: analysierte Partien × gemessene CPU-Sekunden / 3.600 × Preis je CPU-Stunde, zuzüglich Datenbank, API und optional Sprachmodell. Ohne Benchmark keine belastbare Monatskostenzahl.
- Interaktive API-Ziele: p95 unter 500 ms für bereits berechnete Daten auf einer festgelegten Referenzlast. Analyse läuft immer asynchron; für die Laufzeit wird nach S3 ein hardwarebezogenes Ziel festgelegt.
- Strukturierte Logs verwenden request_id, job_id und interne IDs, keine Roh-PGN oder Prompts als Standard. Metriken und Alarmierung für hängende Jobs, Importfehler und Workerabstürze.
- Backups und ein Wiederherstellungstest gehören zum ersten produktiven Betrieb. Datenbankmigrationen laufen kontrolliert vor neuen Worker-Versionen.
- Löschung entfernt persönliche Partien, Lektionen und Lernverlauf, stoppt Folgejobs und verhindert spätes Wiedereinfügen. Backup-Aufbewahrung wird transparent dokumentiert.
- CSV/PGN- und Lernverlaufs-Export für die eigenen Daten; Ressourcenlimits pro Nutzer, CSRF-Schutz, serverseitige Autorisierung und sichere Secret-Verwaltung.

## 12. Offene Entscheidungen vor Implementierung

1. Eigenständiges Produkt oder Modul im vorhandenen agent-OS? Dieses Konzept setzt eine eigenständige Fachdomäne voraus; bestehende Authentifizierung und Infrastruktur können wiederverwendet werden.
2. Private Einzelinstallation oder Mehrnutzerprodukt? Das Datenmodell unterstützt beides; öffentlicher Betrieb erweitert die Betriebsanforderungen.
3. Offen lizenzierte Auslieferung oder proprietäres Produkt? Die konkrete Abhängigkeitsauswahl muss dazu passen.
4. Zielhardware und Importvolumen für Benchmarks festlegen.
5. Den CC0-Startkatalog später um einen umfassenderen, versionierten Bestand ergänzen und einen kuratierten Taktikprüfsatz auswählen.

Diese Entscheidungen blockieren die fachliche Planung nicht, müssen aber vor den jeweils betroffenen Implementierungsschritten feststehen. S1 und S2 wurden als eigenständige Anwendung für die private Erstinstallation mit lokalen Nutzerkonten und GPL-3.0-or-later umgesetzt. Die Daten des Eröffnungs-Startkatalogs stehen separat unter CC0-1.0. PostgreSQL ist für den Containerbetrieb vorgesehen, SQLite für die lokale Entwicklung. Eine echte Kontoverbindung, ein produktiver Betrieb und laufende Synchronisationsaufträge wurden nicht eingerichtet. Der aktuelle Prüfstand und die noch ausstehende vollständige Abnahme sind in [README.md](README.md) dokumentiert.

## Quellen

Q1: Chess.com: What is the PubAPI and how do I use it? [https://support.chess.com/en/articles/9650547-what-is-the-pubapi-and-how-do-i-use-it](https://support.chess.com/en/articles/9650547-what-is-the-pubapi-and-how-do-i-use-it) — öffentliche API, Caching, Zugriff und Abgrenzung.

Q2: Chess.com: Published-Data API. [https://www.chess.com/news/view/published-data-api](https://www.chess.com/news/view/published-data-api) — Archivendpunkte und Datenformate.

Q3: Stockfish, offizielles Repository. [https://github.com/official-stockfish/Stockfish](https://github.com/official-stockfish/Stockfish) — UCI-Engine und GPLv3.

Architektur, Schwellenwerte, Slices und Qualitätsziele sind Vorschläge dieses Konzepts und keine Aussagen der Quellen.
