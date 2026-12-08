# Erweiterungskonzept: Recherchiertes Eröffnungswissen und persönliches Training

Stand: 1. Dezember 2026 · Status: Technische Grundlage für S6a und grundlegende S6b/S6c-Pfade implementiert; Kursfreigabe, zusätzliche Aufgabentypen und S6d offen.

Integration in [Chess.md](../Chess.md), Abschnitte 4–8, als Erweiterung von S6 mit Anschluss an S2–S5 und S7/S8. Zugehörige Arbeitsmittel: [Recherchevorlage](Eroeffnungen_Recherchevorlage.md) und [Rechercheprompt](Eroeffnungen_Rechercheprompt.md). Didaktische Grundlage: [Schachlektionen-Recherche](Schachlektionen_Recherche.md).

Implementierter Umfang, Betrieb und offene Ausbaugrenzen: [Technische Grundlage](../backend/data/knowledge/README.md).

Vertiefender Architekturentwurf vom 8. Dezember 2026: [Individuelle Lektionen und kontrollierte Kursweiterentwicklung](Adaptive_Lektionen_Konzept.md). Er beschreibt persönliche Lernpläne aus eigenen Partien, KI-gestützte Verbesserungsvorschläge und eine hashgebundene menschliche Admin-Abnahme. Die dort vorgeschlagenen Erweiterungen sind noch nicht implementiert.

## 1. Ziel und Ergebnis

Der Trainer erhält eine überprüfte Wissenssammlung zu einzelnen Eröffnungen. Ein Modul erklärt die ausgewählten Varianten Zug für Zug, ihre Ideen, typische gegnerische Antworten, kritische Entscheidungen und den Übergang ins Mittelspiel. Es enthält dazu passende Übungen und Zuordnungsregeln für tatsächliche eigene Fehler.

Persönliche Vorschläge entstehen aus zwei Bedürfnissen:

1. **Repertoirebedarf:** Eine Eröffnung wird häufig gespielt oder häufig als gegnerische Antwort angetroffen. Passende Grundlagen sind nützlich, auch ohne nachgewiesene Schwäche.
2. **Konkreter Verbesserungsbedarf:** In passenden Stellungen liegen bestätigte eigene Fehler vor. Der Trainer verbindet sie mit dem engsten geeigneten Kapitel und einer konstruktiven Übung.

Das Modul ist ein eigenständiges Lernangebot. Man arbeitet sich durch Erklärungen und Übungen, ohne zwischen einzelnen Partien navigieren zu müssen. Die eigene Partie bleibt optionaler Beleg und Ausgangspunkt einer Analyse in einem neuen Tab.

„Ausführlich“ bezeichnet den dokumentierten Umfang einschließlich Quellen, Abzweigungen und offenen Fragen. Es bedeutet keine vollständige Abdeckung aller legalen Fortsetzungen einer Eröffnung.

## 2. Anschluss an den aktuellen Arbeitsstand

| Vorhandene Grundlage | Geplante Ergänzung |
|---|---|
| S2: versionierter Startkatalog, ECO, Familien, Stellungszuordnung und Häufigkeiten | fachlich recherchierte Module mit stabiler eigener Kennung und versionierter Zuordnung zum Katalog |
| S3/Zugbewertung: bestätigte Bewertungen, Erwartungsverluste und Varianten | Zuordnung einer belegten Fehlentscheidung zu Eröffnungsstellung und Lernziel |
| S4: private Quellaufgaben und Versuche | zusätzlich gemeinsame Modulaufgaben mit privaten Versuchen |
| `opening_lessons.py`: frühe eigene Fehler bis zum eigenen 12. Zug, Gruppierung nach Stellung und gespieltem Zug | zusätzlich Wissenskapitel, Empfehlungen und lernzielbezogene Gruppierung |
| Übungsmodus, Hilfen und Matchanalyse | durchgängiger Modullernpfad und Analyse auch ohne private Quellpartie |

Die bestehenden Aufgaben hängen an `run_id`, `game_id` und `ply`. Öffentliche Modulübungen dürfen deshalb nicht durch erfundene Nutzerpartien oder Analyseereignisse in `TrainingTask` eingefügt werden. Sie benötigen einen eigenen Ursprung, siehe Abschnitt 8.

Der kleine bestehende Erkennungskatalog ist keine didaktische Wissenssammlung. Eine Katalogerweiterung und die Veröffentlichung recherchierter Inhalte bleiben getrennte Vorgänge.

## 3. Aufbau eines Eröffnungsmoduls

Ein Modul beschreibt eine Eröffnungsfamilie oder sinnvoll abgegrenzte Variante aus einer definierten Trainingsperspektive: Weiß, Schwarz oder beide. Der Wissensbestand enthält beide Seiten; die Übungen richten sich nach der gewählten Perspektive.

| Bestandteil | Inhalt |
|---|---|
| Steckbrief | Name, Aliasse, Familie, ECO-Zuordnung, charakteristische Zugfolgen, Zielgruppe, Voraussetzungen, Umfang und Grenzen |
| Orientierung | Ideen beider Seiten, Zentrum, Entwicklung, Königssicherheit, typische Bauernstrukturen und Abtauschfragen |
| Zugkommentierung | Erklärung jedes Halbzugs innerhalb der dokumentierten Varianten |
| Varianten | Kernlinie, häufige Antworten im relevanten Spielerkollektiv, theoretisch kritische Antworten, Zugumstellungen |
| Kritische Momente | Unterschied zwischen austauschbarer Entwicklung und konkreter taktischer Notwendigkeit |
| Fehlermuster | ungünstige frühe Entscheidungen, Widerlegungen, bessere Alternativen und Prüfroutinen |
| Mittelspielübergang | typische Figurenplätze, Bauernhebel, Pläne, Gegenpläne und Grenzen vereinfachter Regeln |
| Modellbeispiele | belegte relevante Partiestellen mit eigenständig formuliertem Kommentar |
| Übungen | Zugwahl, gegnerische Antwort, Planbegründung, Fehlersuche, Verteidigung und Transfer |
| Nachweise | Quellen, Aussagenregister, Statistiksnapshots, Engineprüfungen, Prüfergebnis und offene Fragen |

Vorgeschlagener Mindestumfang für ein erstes Basismodul: eine Kernlinie, drei relevante gegnerische Abzweigungen, zwei belegte Fehlermuster sowie sechs fachlich geprüfte Aufgaben. Mindestens eine Aufgabe prüft eine neue Stellung und eine die Grenzen einer Regel. Das sind Freigabeziele dieses Entwurfs; fehlendes Material wird ausgewiesen und nicht erfunden.

Die theoretische Tiefe wird nach Entscheidungen bestimmt. Eine Kernlinie kann beispielsweise bis zur ersten stabilen Mittelspielstruktur reichen; scharfe Varianten können weiter gehen. Bei einem festen Recherchebudget werden die nicht bearbeiteten Äste mit Gründen dokumentiert.

## 4. Standard für die Erklärung jedes Halbzugs

Für **jeden aufgenommenen Zug beider Farben** werden dieselben Fragen beantwortet:

| Feld | Leitfrage |
|---|---|
| Stellung und Zug | Welche Stellung liegt vor, wer zieht und welcher legale Zug wird erklärt? |
| Zweck | Welches konkrete Problem löst der Zug oder welche Möglichkeit schafft er? |
| Veränderung | Welche Felder, Linien, Figuren und Bauernstrukturen verändern sich? |
| Aufmerksamkeit | Was muss die lernende Seite unmittelbar prüfen? |
| Gegenspiel | Welche relevante Antwort oder welcher Gegenplan ist zu erwarten? |
| Alternativen | Welche weiteren Züge sind spielbar, und wann unterscheiden sie sich? |
| Typische Fehlentscheidung | Welche plausible Alternative ist hier ungünstig und durch welche konkrete Antwort? |
| Entscheidungsregel | Welche kurze Prüfroutine hilft beim nächsten Mal und unter welchen Bedingungen? |
| Evidenz | Welche Quelle, geprüfte Variante oder fachliche Beurteilung trägt die Aussage? |

Nicht jeder Entwicklungszug enthält eine Drohung. Fehlt eine konkrete Taktik oder ein belegter typischer Fehler, steht dort ausdrücklich „keiner belegt“. Ästhetische oder historische Aussagen ersetzen keine Stellungsbegründung.

Beispiel für die Form einer Erklärung: „Der Zug entwickelt eine Figur und verstärkt die Kontrolle über das angegebene Zentralfeld. Prüfe vor dem geplanten Bauernvorstoß die dokumentierte gegnerische Antwort.“ Felder und Varianten werden erst aus einer realen geprüften Stellung eingesetzt.

Ein Modul empfiehlt einen überschaubaren Lernpfad, akzeptiert aber weitere nachweislich gute Züge. „Passt nicht zur gewählten Repertoirelinie“, „ungewöhnlich“, „praktisch anspruchsvoll“ und „schachlicher Fehler“ sind getrennte Aussagen.

## 5. Rechercheprozess und Qualität der Quellen

### 5.1 Auftrag und Rechercheplan

Vor Beginn werden Eröffnung, Spielerperspektive, Zielgruppe, Zeitformate, gewünschte Tiefe, Datum und Recherchebudget festgelegt. Eine Inputdatei kann anonymisierte Häufigkeiten und konkrete Fehlerstellungen enthalten. Der allgemeine Modultext enthält keine privaten Spielernamen oder Partieidentifikatoren.

Die Recherche bearbeitet nacheinander Identifikation, Variantenkarte, Zugbegründungen, Fehlermuster, Strukturen/Pläne und Aufgaben. Nach jedem Abschnitt gibt es ein Abdeckungsprotokoll. Ein breites Thema wird in überprüfbare Teilpakete zerlegt.

### 5.2 Quellenrollen

| Quelltyp | Geeignet für | Nicht ausreichend für |
|---|---|---|
| Versionierter Eröffnungskatalog | Namen, ECO, charakteristische Stellungen und Zugfolgen | Erklärung der Ideen oder Qualität jedes Buchzugs |
| Opening Explorer mit definierten Filtern | praktische Häufigkeit, Resultatverteilung, relevante Abzweigungen | objektiv bester Zug oder Ursache für den Partieausgang |
| Autorisierte Fachliteratur und nachvollziehbare Autorenanalysen | Pläne, Voraussetzungen, didaktische Erklärungen | ungeprüft übernommene forcierte Varianten |
| Partien und überprüfte PGN | tatsächliche Zugfolge und konkrete Modellstellung | Nachweis, dass eine Linie für jedes Niveau geeignet ist |
| Eigene Stockfish-Analyse | Kandidatenvergleich, taktische Kontrolle, Erwartungsverlust | alleiniger Beleg für menschliche Schwierigkeit oder Spielabsicht |

Das Lichess-Projekt stellt einen CC0-Datensatz für Eröffnungsnamen und charakteristische Zugfolgen bereit. Dieser ist ein möglicher zusätzlicher Katalog, kein fertiger Kurs. [Q1] Der offizielle Opening Explorer unterscheidet Meisterpartien, Lichess-Partien und individuelle Spielerbestände. [Q2]

Für ein Basismodul werden mindestens drei tatsächlich eingesehene Quellen aus wenigstens zwei Rollen angestrebt, darunter eine nachvollziehbare Erklärung zu Plänen und Ideen. Die Zahl ist eine Arbeitsvorgabe, kein Qualitätsbeweis. Mehrere Webseiten mit derselben Ausgangsanalyse gelten nicht als unabhängige Bestätigung. Nicht zugängliche Quellen werden nicht als gelesen ausgegeben.

### 5.3 Statistiken und Aussagenregister

Jede Statistik speichert Quelle, Abrufzeit, Stellung beziehungsweise Zugpfad, Zeitraum, Ratingfilter, Zeitformat, Stichprobengröße und bekannte Einschränkungen. Meister- und Amateurdaten bleiben getrennt. Lichess- und Chess.com-Ratings werden nicht ohne validierte Umrechnung gleichgesetzt. „Häufiger Fehler“ erfordert einen definierten Datensatz; ohne ihn lautet die Aussage „beispielhafte Fehlentscheidung“.

Die bedingte Häufigkeit einer Antwort wird nur auf die Partien bezogen, die die betreffende Stellung erreicht haben. Nicht gelieferte Antworten oder abgeschnittene Ergebnislisten erscheinen als unbekannter Rest. Eine Modulabdeckung von beispielsweise 80 % darf nur für das konkret untersuchte Kollektiv und die definierte Asttiefe behauptet werden.

Ein Aussagenregister verbindet jede schachlich relevante Erklärung mit `claim_id`, Quelle oder Engineevidenz, genauer Fundstelle, Kontext und Prüfstatus. Meinungsunterschiede werden dokumentiert. Ein Enginewiderspruch löst Nachprüfung aus; strategische Aussagen werden nicht allein durch einen kleinen cp-Unterschied verworfen.

### 5.4 Verarbeitung und Freigabe

```mermaid
flowchart TD
  A["Rechercheauftrag"] --> B["Quellen und Aussagen"]
  B --> C["Varianten und Erklärungen"]
  C --> D["Legalität und Engineprüfung"]
  D --> E["Fachliches und didaktisches Review"]
  E --> F["Versioniertes Modul"]
  D --> G["Offene Punkte"]
  E --> G
  G --> C
```

Statusfolge: `draft → researched → validated → reviewed → published`; zusätzlich `needs_revision`, `withdrawn`. Ein Recherchemodell darf nur `draft` erzeugen. Toolläufe und Review vergeben die nachfolgenden Status. Fehlende Engineausführung bleibt `pending`, statt Tiefe, WDL oder Knotenwerte zu erfinden.

Import und Veröffentlichung sind transaktional und idempotent. Quellenstände und freigegebene Versionen sind unveränderlich; eine Korrektur erzeugt eine neue Version. Ein kritischer fachlicher Fehler deaktiviert die betroffene Aufgabe und ihre Empfehlungen. Unbetroffene Kapitel können in einer ausdrücklich partiellen neuen Freigabe verfügbar bleiben. Fortschrittsdaten behalten ihre ursprüngliche Inhaltsversion.

Texte und Kommentare werden eigenständig formuliert. Für übernommene Inhalte und Datensätze werden zulässige Nutzung und Quellenangaben dokumentiert; Erreichbarkeit im Web allein ist keine Freigabe zur Übernahme. Der Programmcode eines Datenanbieters und dessen Datenbestand können unterschiedliche Bedingungen haben.

## 6. Stellungsbasierter Abgleich mit eigenen Partien

### 6.1 Positionen, Zugumstellungen und Kontext

Module sind ein gerichteter Stellungsgraph mit benannten Lernpfaden. Eine Stellung kann durch verschiedene Zugfolgen erreicht werden. Knoten erhalten einen aus legal nachgespielten Zügen berechneten Schlüssel mit Figuren, Zugrecht, Rochaderechten und legaler en-passant-Möglichkeit. Zähler und historische Wiederholungen gehören nicht zum Erkennungs-, aber zum Analysekontext.

Engineprüfungen verwenden die vollständige relevante Historie und ihre eigene Cacheidentität. Erläuterungen hängen am Zug und bei Bedarf am konkreten Zugpfad. Dieselbe Stellung darf nicht ohne Kontext zu einer falschen Aussage über vorherige Pläne führen. Wiederholungen im Graphen werden über begrenzte Lernpfade behandelt.

Die Eröffnung wird für eine Fehlentscheidung ausschließlich aus dem bis dahin erreichten Partiepräfix zugeordnet. Eine erst später erkennbare Variante wird nicht rückwirkend als Wissen des Spielers unterstellt.

### 6.2 Zuordnungssicherheit

| Übereinstimmung | Verhalten |
|---|---|
| Exakte Stellung, richtige Seite, geprüfter Fehlzug oder validierter Motivdetektor | konkretes Kapitel und belegte Fehlerübung können automatisch verbunden werden |
| Exakte Stellung und bestätigter Fehler, aber Fehlermuster noch nicht beschrieben | vorhandene Quellaufgabe anbieten; fehlende Modulerklärung zur redaktionellen Bearbeitung markieren |
| Nur ähnliche Bauernstruktur oder allgemeines Thema | Themenempfehlung mit begrenzter Zuordnung; keine konkrete Widerlegung aus einer anderen Stellung übernehmen |
| Nur gemeinsamer Eröffnungsname/ECO | allgemeines Modul, keine automatische Fehlerdiagnose |
| Unbestätigte Analyse oder unbekannte Stellung | Analyse nachholen oder „noch nicht zugeordnet“ ausweisen |

Sprachliche Ähnlichkeit oder Embeddings dürfen Recherchekandidaten liefern. Die endgültige Verbindung von konkreter Variante und Lösung benötigt Stellungskompatibilität und schachliche Prüfung.

### 6.3 Fehlerursprung und konstruktive Arbeit

Das bestehende Fenster bis zum eigenen 12. Zug bleibt für die vergleichbare Kennzahl „frühe Fehler“ erhalten. Modulvarianten können darüber hinausreichen. Spätere eröffnungstypische Entscheidungen erscheinen separat; sie verändern den alten Nenner nicht.

Der Abgleich berücksichtigt alle eigenen frühen Stellungen, auch wenn ein Fehler die spätere charakteristische Modulstellung verhindert. An solchen gemeinsamen Vorläuferstellungen wird zunächst ein allgemeineres Kapitel vorgeschlagen. Ein gemeinsamer erster Zug allein erlaubt keine spezifische Variantenzuordnung.

Ein Fehler kann ein taktisches Sicherheitsproblem oder eine eröffnungstypische Entscheidung betreffen. Der Zusammenhang wird als `general_skill`, `opening_specific` oder `unresolved` gespeichert und nur bei Evidenz gesetzt. Der Trainer behauptet keine psychologische Fehlerursache.

Der Lernzyklus lautet: belegte Quellentscheidung → konkrete Widerlegung/Verbesserung → passende Zugerklärung → verwandte geprüfte Übung → verzögerter Test → spätere vergleichbare Partiegelegenheiten. Hinweise und Bedrohungspfeile zählen als Hilfe. Eine sofortige Wiederholung nach gezeigter Lösung beweist noch keine selbstständige Beherrschung.

## 7. Persönliche Vorschläge und Priorisierung

Alle folgenden Zahlen sind konfigurierbare Startwerte mit eigener Policyversion, keine empirisch bewiesenen Optima.

### 7.1 Ermittlung des Bedarfs

- Ausgangsfenster: letzte 90 Tage, getrennt nach Farbe; Blitz und Rapid getrennt berechenbar. Bei zu wenig Daten darf ein ausdrücklich ausgewiesenes längeres Fenster verwendet werden.
- `n_opening`: verschiedene eigene Partien, die eine eindeutig zuordenbare Modulstellung erreichen; pro Modul und Partie höchstens eine Zählung. Eltern- und Kindmodule werden nicht zu einer Gesamtsumme addiert.
- `share = n_opening / N`: Anteil an allen geeigneten importierten Partien derselben Farbe und desselben Filters, einschließlich nicht zugeordneter Partien. Parsing-/Zuordnungsabdeckung wird genannt.
- Häufiges Repertoire: `n_opening ≥ 8` und `share ≥ 0,15`.
- Einzelner bestätigter eigener Fehler: Erwartungsverlust mindestens 0,10 und ausreichende aktuelle Evidenz. Schon ein Fall kann trainiert werden.
- Wiederkehrendes Muster: dasselbe validierte Lernziel an passenden Stellungen in mindestens drei verschiedenen Partien. Breite Oberbegriffe wie „Taktik“ reichen als Gruppenkennung nicht.
- Besonders schwerer Einzelfall: Verlust mindestens 0,20; kann auch bei seltener Eröffnung eine konkrete Aufgabe auslösen.

Eine geringe Gewinnquote dient als Beobachtung, nicht als Nachweis eines Eröffnungsproblems. Unanalysierte Züge zählen nicht als fehlerfrei. Fehlerquote = bestätigte Fehler / ausreichend geprüfte vergleichbare eigene Entscheidungen, ergänzt um Analyseabdeckung. Pro Fehlerereignis wird zunächst ein spezifisches Lernziel priorisiert, damit verwandte Kapitel dieselbe Schwäche nicht mehrfach aufblasen.

### 7.2 Auswahl ohne scheinpräzisen Nutzenscore

| Rang | Bedingung | Vorschlag |
|---|---|---|
| 1 | fällige Wiederholung | bereits gelernte passende Aufgabe |
| 2 | wiederkehrender bestätigter Fehler | engstes verfügbares Kapitel plus eigene Fehlerübung |
| 3 | schwerer oder bei häufigem Repertoire relevanter Einzelfehler | konkrete Korrekturlektion |
| 4 | häufiges Repertoire, kein belegter aktueller Fehler | Grundlagen oder nächstes passendes Kapitel |
| 5 | manuell gewähltes Interesse | frei gewähltes veröffentlichtes Modul |

Innerhalb einer Stufe entscheiden aktuelle Relevanz, Zahl verschiedener Belegpartien, bestätigte Schwere und Wartezeit. Themenvielfalt und Sitzungszeitbudget begrenzen die Auswahl. Noch nicht erfüllte Voraussetzungen führen zum passenden Grundlagenkapitel. Fehlende Fehleranalyse bleibt `unknown`, statt als „keine Schwäche“ in den Rang einzugehen.

Vorgeschlagener Start: höchstens drei neue Empfehlungen gleichzeitig; abgelehnte Vorschläge 14 Tage pausieren, außer neue schwere Evidenz entsteht. Wiederholungen und Vorschläge können manuell pausiert werden. Bei fehlendem veröffentlichtem Modul wird der Recherchebedarf gesammelt; ein einzelner Nutzeraufruf veröffentlicht keinen ungeprüften Kurs.

Eine Empfehlung erklärt ihren Anlass mit echten Zahlen: „In 12 deiner 40 ausgewählten Weißpartien erreicht; an dieser Entscheidung in drei Partien bestätigte Fehler.“ Diese Zahlen sind nur ein Darstellungsbeispiel. Bei Unsicherheit werden Zähler, Nenner, Zeitfenster und Abdeckung angezeigt.

## 8. Datenmodell und Dienste

### 8.1 Ergänzende Entitäten

| Entität | Wesentliche Felder |
|---|---|
| `OpeningKnowledgeModule` | stabile `module_id`, Titel, Familie, Perspektive, Status |
| `OpeningModuleVersion` | Modul, Inhalts-/Schemaversion, Locale, Umfang, Hash, Research-/Reviewstatus, Policyversionen |
| `ModuleCatalogMapping` | Modulversion, Katalogversion, Opening-ID, Abdeckungsbeziehung; ECO allein ist kein Primärschlüssel |
| `ResearchSource` / `ResearchClaim` | URI, Autor, Titel, Datum/Fundstelle, Zugriffs- und Nutzungsstatus; Aussage mit Evidenzreferenzen |
| `OpeningChapter` / `LearningObjective` | Kapitelreihenfolge, Voraussetzungen, Lernziel, Schwierigkeitseigenschaften |
| `OpeningPosition` / `OpeningMove` / `OpeningPath` | berechnete Stellungen, legale UCI-Züge, Pfade, Zugerklärungen, Alternativen und Quellen |
| `OpeningErrorPattern` | Quellknoten, Fehlzug oder Detektoregel, Widerlegung, Verbesserung, Lernziel, Evidenzstatus |
| `ExplorerSnapshot` / `ModuleValidation` | Abfragefilter, Nenner, Rohdatenhash; Prüfkontext, Engine-/NNUE-Version, Knotenbudget, Bound, PV und Ergebnis |
| `ModuleExercise` | Modulversion, Lernziel, geprüfte Quelle, Typ, Lösungen/Alternativen, Hinweise, Aufgabenfamilie, Transferstatus |
| `PersonalOpeningMatch` | `user_id`, Partie/Analyse/Ply, Modulversion, Lernziel, Beleg, Matchtyp und Abdeckungsstatus |
| `LearningRecommendation` | Nutzer, Zielreferenz, Grund, Prioritätsstufe, Policy, Datenfenster und Aufschub |
| `LearningAttempt` / `LearningReviewState` | Nutzer, typisierte Aufgabenreferenz, Inhaltversion, Versuch/Hilfen/Ergebnis, Fälligkeit |

Wissensinhalte sind gemeinsam nutzbar; Matches, Empfehlungen und Lernstände bleiben nutzergebunden. Ein `PersonalOpeningMatch` darf nur auf eigene Partien und zugängliche Analyseversionen verweisen. Die Löschung eines Profils entfernt private Verbindungen, aber nicht das allgemeine Modul.

Die Trainingsabstraktion erhält eine typisierte Herkunft, beispielsweise `game_task` oder `module_exercise`, und eine gemeinsame öffentliche Aufgabenansicht. Die bisherigen `TrainingTask`-/`TrainingAttempt`-Datensätze bleiben gültig; eine Migration muss IDs und Versuchshistorie erhalten. Mehrzügige und strategische Aufgaben werden nur mit einem dafür geeigneten Prüfer freigeschaltet.

### 8.2 Verarbeitung und API

Neue Jobs: `opening_research_ingest`, `opening_module_validate`, `opening_match`, `opening_recommend`. Sie nutzen die bestehenden Leases, Versionsschlüssel und Wiederholungsregeln. Externe Recherche und Sprache werden von deterministischer Import-/Schachprüfung getrennt.

Die folgenden Routen sind Vorschläge, keine bereits verfügbaren Endpunkte:

| Route | Zweck |
|---|---|
| `GET /v1/opening-modules` | verfügbare veröffentlichte Module und Filter |
| `GET /v1/opening-modules/{id}/chapters` | Lernpfad und Abdeckung einer festgelegten Version |
| `GET /v1/opening-modules/{id}/positions/{node_id}` | Zugerklärung und passende Fortsetzungen |
| `GET /v1/learning-recommendations` | private begründete Vorschläge |
| `POST /v1/learning-recommendations/{id}/snooze` | Vorschlag pausieren |
| `POST /v1/learning-sessions` | Übungsfolge mit Modul-/Privataufgaben und Versionen |
| `POST /v1/learning-sessions/{id}/attempts` | idempotenter Versuch, serverseitige Prüfung |
| `POST /v1/opening-modules/{id}/position-analysis` | begrenzte Engineanalyse an autorisiertem Modulknoten und legalen Folgezuegen |
| `POST /v1/admin/opening-module-imports` | rollenbeschränkter Entwurfsimport, kein automatisches Veröffentlichen |

Vor einem Testversuch liefert die Sessionansicht keine Lösungen oder Lösungspfeile. Erklärmodus und Testmodus werden getrennt ausgeliefert. Theorie darf gelernt werden; eine anschließend gelöste bekannte Stellung zählt als Erinnerungsleistung und nicht als unbekannter Transfertest.

Der bestehende Analyseaufruf ist an eine private Partie gebunden. Für Modulstellungen ist deshalb ein eigener autorisierter Bezug nötig. Analyselinks aus privaten Aufgaben verwenden weiterhin Partie und Ply; Modulaufgaben verwenden Modulversion, Knoten und geprüften Pfad. Beide öffnen einen neuen Tab und lassen den Lernfortschritt bestehen. Rechenbudgets und Zugriffsgrenzen gelten auch hier.

## 9. Oberfläche und Lernablauf

Das Modul erscheint unter „Eröffnungen lernen“ und kann aus Empfehlungen oder frei geöffnet werden. Seine Übersicht nennt Lernziel, Voraussetzungen, abgedeckte Varianten, Lernstand und Anlass des Vorschlags. Ein optionaler Bereich „Belege aus deinen Partien“ ergänzt den Lernmodus.

Auf dem Brett stehen Zugfolge, Erklärung und kurze Kontrollfrage nebeneinander. Gegnerische Züge werden ebenso erklärt. Im Lernmodus dürfen relevante Felder und Ideen markiert sein. Im Testmodus erscheinen konkrete Hilfspfeile auf Anforderung und zählen als Hilfestellung. Angriffslinie, legale Schlagmöglichkeit und enginebestätigte Drohung werden fachlich unterschieden.

Nach einem Fehler zeigt der Trainer die geprüfte Antwort, markiert eine akzeptierte Verbesserung und verknüpft das passende Wissenskapitel. „Nächste Übung“ setzt die Folge fort. „Mit Stockfish analysieren“ öffnet die aktuelle Stellung im neuen Tab. Ein unbekannter legaler Alternativzug wird bei Bedarf geprüft; ein noch unsicheres Ergebnis wird nicht als falsch gespeichert.

## 10. Aktualisierung, Kosten und Ausfälle

Externe Statistiken werden gesammelt und gecacht. Lichess fordert serielle API-Anfragen und nach HTTP 429 eine Pause von mindestens einer Minute. [Q3] Ein Ausfall verhindert keine Nutzung bereits veröffentlichter Module; Datenstand und fehlende Aktualisierung bleiben sichtbar.

Eine monatliche Prüfung der Quellenverfügbarkeit und ein halbjährlicher fachlicher Review sind vorgeschlagene Betriebsintervalle, keine zugesicherte Aktualität. Neue theoretische oder Enginebefunde können eine vorgezogene Revision auslösen. Dieser Entwurf legt keine tatsächliche Automation an.

Rechenaufwand wird pro Modul, Ast und Nutzer begrenzt. Bereits geprüfte allgemeine Varianten werden geteilt, private Partiestellungen wegen ihres Suchkontexts separat behandelt. Volle Variantenbreite mit kleinerem Budget ersetzt keine gezielte Bestätigung; Stockfish dokumentiert den Aufwand zusätzlicher MultiPV-Linien. [Q4]

## 11. Umsetzung und Abnahme

### S6a: Wissensmodule recherchieren und speichern

Recherchevorlage, Aussagenregister, Datenimport, Legalitäts-/Referenzprüfung und versionierte Freigabe. Pilot: eine häufige Eröffnung und eine perspektivisch andere Variante, anhand tatsächlicher Nutzerdaten ausgewählt. Abnahme: alle aufgenommenen Züge legal, kommentiert und belegt; keine erfundenen Prüfwerte; offene Punkte verhindern betroffene Freigaben.

### S6b: Module lernen und üben

Kapitel, interaktiver Variantenbaum, Lern-/Testmodus, geprüfte Übungen, Hinweise, eigenständige Übungsfolge und Analyse im neuen Tab. Abnahme: beide Farben, Zugumstellung, legale Alternative, Fehlversuch, Hinweiszählung, Sitzungsfortsetzung und Quellenbezug funktionieren.

### S6c: Persönlichen Bedarf mit Inhalt verbinden

Positions-/Lernzielmatch, aktuelle bestätigte Fehler, Häufigkeitsvorschläge und nachvollziehbare Gründe. Abnahme: häufig ohne Fehler; selten mit schwerem Fehler; drei Belegpartien; unanalysierte Partie; Fehler vor der charakteristischen Stellung; unklare Familienzuordnung; verspäteter Fehler; zwei Nutzer mit gleichen Stellungen. Jede Empfehlung muss ihre Datenbasis reproduzieren lassen.

### S6d: Wirkung und Pflege

Wiederholungen, unbekannte Vergleichsaufgaben, spätere Partiegelegenheiten und Versionswechsel. Abnahme: Wiedererkennen und Transfer getrennt; Hilfen zählen nicht als selbstständige Lösung; alte Versuche behalten ihre Inhaltsversion; Modulrücknahme entfernt ungültige Aufgaben aus neuen Sessions.

Kennzahlen: Abdeckungsgrad des Moduls im angegebenen Kollektiv; selbstständige Erstlösungen; verzögerte Leistung auf neuen Stellungen; bestätigte vergleichbare Fehler pro geprüfter Gelegenheit; Daten-/Analyseabdeckung und Unsicherheit. Eine höhere Gesamtgewinnquote allein beweist keine Wirkung der Eröffnungslektion.

## 12. Quellen und Abgrenzung

Geprüft am 1. Dezember 2026. Architektur, Schwellen, Umfangs- und Qualitätsziele sind Entscheidungen dieses Entwurfs.

- Q1: [Lichess: chess-openings](https://github.com/lichess-org/chess-openings) — Katalogstruktur und CC0-Kennzeichnung.
- Q2: [Lichess: lila-openingexplorer](https://github.com/lichess-org/lila-openingexplorer) und [API-Referenz](https://lichess.org/api#tag/Opening-Explorer) — getrennte Datenbestände und Schnittstellen. Die interaktive API-Referenz war textuell nicht vollständig auslesbar; konkrete Parameter sind vor Implementierung an der dann aktuellen Spezifikation zu prüfen.
- Q3: [Lichess: API Tips](https://lichess.org/page/api-tips) — serielle Abfragen und Verhalten bei 429.
- Q4: [Stockfish: Useful Data](https://official-stockfish.github.io/docs/stockfish-wiki/Useful-data.html) — WDL-Kontext und Kosten zusätzlicher Varianten.
- Q5: [de Bruin et al., 2007: Self-explanation and prediction in chess novices](https://repub.eur.nl/pub/66197) — direkter Schachbefund zu begründeten Zugvorhersagen; enger Endspielkontext. Die Übertragung auf Eröffnungsunterricht ist eine didaktische Hypothese. Weitere Belege und Grenzen: [vorhandene Recherche](Schachlektionen_Recherche.md).
