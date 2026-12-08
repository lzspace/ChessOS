# Konzept: Individuelle Eröffnungslektionen und kontrollierte Kursweiterentwicklung

Stand: 8. Dezember 2026 · Konzeptversion: 0.1.0 · Status: Zielarchitektur. Der erste begrenzte Ausbau AL1 (persönlicher Kapitel-Lernfokus) ist umgesetzt; gemischte persönliche Lernrunden, KI-Redaktion und neue menschliche Abnahme sind weitere Slices. Diese Zielarchitektur ist kein fachlich freigegebener Kurs.

Verbindliche Liefergrenzen und Abnahmen: [Umsetzungsslices AL1–AL6](Adaptive_Lektionen_Slices.md).

Ergänzung zu [Eröffnungswissen und persönlichem Training](Eroeffnungswissen_Konzept.md), [Recherchevorlage](Eroeffnungen_Recherchevorlage.md) und [technischem Betriebsvertrag](../backend/data/knowledge/README.md). Grundlage ist der tatsächlich eingesehene Repositorystand; vorgeschlagene Tabellen, Endpunkte und Freigaberegeln sind ausdrücklich neue Arbeit.

## 1. Ziel und zentrale Entscheidung

Eine Eröffnungslektion soll die hochgeladenen Partien eines Spielers berücksichtigen: Welche Varianten erreicht er? An welchen Entscheidungen entstehen bestätigte Fehler? Welche passenden Aufgaben kann er schon selbstständig lösen? Daraus entsteht ein persönlicher Lernpfad mit passenden Erklärungen, eigenen Fehlerstellungen und späteren Wiederholungen.

Daneben soll der allgemeine Kurs besser werden. Die KI sammelt begründete Verbesserungsvorschläge, etwa eine fehlende gegnerische Antwort, einen unklaren Kommentar oder eine zu leicht erratbare Auswahlfrage. Eine berechtigte Person prüft diese Änderungen und nimmt sie ausdrücklich ab. Erst danach wird eine neue allgemeine Inhaltsversion veröffentlicht.

**Grundmodell:** Ein unveränderlicher veröffentlichter Kurs bildet den fachlichen Bestand. Ein privater, versionierter Lernplan stellt daraus die passende Lektion zusammen. Neue oder geänderte fachliche Inhalte durchlaufen eine separate redaktionelle Freigabe.

„Die Theorie passt sich an“ bedeutet: Auswahl, Reihenfolge, Schwerpunkte, Erklärungstiefe und Übungen richten sich nach dem Spieler. Die schachlichen Aussagen und Zugbewertungen werden nicht nach dessen Gewinnquote umgeschrieben.

### Drei getrennte Veränderungsebenen

| Ebene | Was verändert sich? | Automatisch möglich? | Freigabe |
| --- | --- | --- | --- |
| Persönlicher Lernpfad | Auswahl und Reihenfolge bereits freigegebener Bausteine, passende eigene Quellaufgaben, Wiederholungen | Ja, innerhalb einer veröffentlichten Auswahlpolicy | Keine Admin-Abnahme jedes einzelnen Lernplans; Regeln und Inhaltspool sind vorab freigegeben |
| Neuer fachlicher Inhalt | Neue Variante, neue Aussage, neue Erklärungstiefe, geänderter Antwortschlüssel oder neuer KI-Kommentar | KI darf einen Entwurf erzeugen | Technische Prüfung und dokumentierte menschliche Fach-/Didaktikabnahme vor Auslieferung als Lektionsinhalt |
| Allgemeine Steuerung | Priorisierung, Auswahlpolicy, Prompt, Modellkonfiguration oder Bewertungsschwelle | KI darf Änderungen vorschlagen | Eigene Evaluation und Admin-Freigabe; keine stille Änderung des produktiven Verhaltens |

Die bereits vorhandenen privaten Quellaufgaben dürfen weiterhin nach ihrer bestehenden technischen Freigabe angeboten werden. Ihre geprüfte Variante und die vorhandene Rückmeldungsvorlage sind dadurch aber keine pauschale Erlaubnis für beliebige neue KI-Erklärungen.

## 2. Anschluss an den vorhandenen Trainer

| Vorhandene Komponente | Bereits nutzbar | Erforderliche Erweiterung |
| --- | --- | --- |
| `knowledge_recommendations.py` | Eröffnungszuordnung, private Fehlermatches, belegte Gründe und Empfehlungssnapshots | Lernziele innerhalb eines Moduls priorisieren und daraus einen ausführbaren Plan bilden |
| `knowledge.py`, `knowledge_schema.py`, `knowledge_worker.py` | Unveränderliche Module, Quellen-/Aussagenreferenzen, Parser-/Engineprüfung und Statusübergänge | Änderungsentwürfe, Abhängigkeitsprüfung, strukturierte menschliche Abnahme und Bindung an den geprüften Hash |
| `knowledge_learning.py` | Modulversuche, Hinweise, Alternativprüfung und Expositionskennzeichnung | Gemischte Pläne mit Modulaufgaben und privaten Quellaufgaben; genauer Expositionsverlauf über Inhaltsversionen |
| `knowledge_progress.py`, `ContinueLearning.tsx` | Bearbeitungsfortschritt, Dashboardkarten und Wiederaufnahme | Persönlichen Plan und Kursfortschritt getrennt halten; Fortschrittsnenner pro Plan einfrieren |
| Private Partieanalyse und Quellaufgaben | Eigene bestätigte Fehlentscheidung mit Analysekontext | Als eigener Aufgabentyp im persönlichen Plan referenzieren, ohne Nutzerpartien in allgemeine Kurse zu kopieren |
| Tagestraining/S7 | Eigene Wiederholungs- und Sitzungslogik | Gemeinsamer Adapter für freigegebene Modulaufgaben; einheitliche Aufgabenfamilien und Expositionsregeln |
| Redaktion | Geschützter Import und explizite Statusaktionen | Vorschlagswarteschlange, Inhaltsvergleich, Vorschau, Prüfbefunde und konkrete Übernahmeentscheidung |

Wesentliche heutige Grenzen: Modulübungen werden derzeit nach lokaler Aufgabenkennung in einer Sitzung ausgespielt; es gibt noch keinen persönlichen Mischplan. Die derzeitige Expositionsprüfung arbeitet teilweise auf Ebene einer gesamten Modulversion. Der generische Reviewübergang verwendet eine Bestätigung plus Vermerk und unterscheidet den menschlichen Prüfer noch nicht ausreichend strukturiert von einem KI-Vermerk.

Die frühere KI-geprüfte Damengambit-Pilotfreigabe wird dadurch nicht rückwirkend zu einem menschlichen Review. Für neue, durch diesen Verbesserungsprozess erzeugte fachliche Inhalte verlangt dieses Konzept eine nachweisbare menschliche Abnahme.

## 3. Welche Daten die persönliche Lektion steuern

### 3.1 Ergebnisdaten und Entscheidungsdaten getrennt behandeln

| Eingabe | Verwendung | Grenze |
| --- | --- | --- |
| Sieg, Remis, Niederlage | Überblick und Anlass, eine Eröffnung genauer zu untersuchen | Eine Niederlage beweist keinen Eröffnungsfehler; ein Sieg widerlegt einen solchen Fehler nicht |
| Erreichte Stellungen und eigene Farbe | Tatsächlich gespielte Äste und gegnerische Antworten gewichten | Der Eröffnungsname allein reicht nicht für eine konkrete Fehlerzuordnung |
| Aktuelle bestätigte Zuganalyse | Belegte Fehlerstellung, gespielter Zug, Verbesserung und Schwere bestimmen | Nicht analysierte oder instabile Züge bleiben unbekannt |
| Zeitformat und Datenfenster | Vergleichbare Gelegenheiten unterscheiden | Blitz und Rapid nicht ohne Kennzeichnung zusammenfassen |
| Uhreninformationen, sofern vorhanden | Zeitdruck als Kontext anzeigen | Zeitdruck oder einen Fehlzug nicht als Beweis einer Denkweise interpretieren |
| Lernversuche und Hilfen | Erstversuch, unterstützte Lösung und Wiederholung unterscheiden | Hinweise, Lösungspfeile und bereits gesehene Antworten sind keine selbstständige Erstleistung |
| Spätere passende Partien | Prüfen, ob vergleichbare Entscheidungen erneut auftreten | Nur ausreichend geprüfte Gelegenheiten zählen; Erfolg ist zunächst eine Beobachtung |
| Optionales Klickfeedback | „Unklar“, „zu einfach“, „falsche Erklärung“, „mehr Beispiele“ | Ein Klick begründet eine Prüfung, nicht automatisch eine fachliche Änderung |

Es wird kein Freitextfeld für die Bearbeitung einer Übung benötigt. Antworten erfolgen am Brett oder per Auswahl. Optionales Feedback besteht aus kurzen Kategorien; ein freiwilliger Zusatzkommentar kann später separat angeboten werden.

### 3.2 Reproduzierbarer Evidenzstand

Vor jeder Planberechnung wird ein privater Snapshot gespeichert:

- Filter, Zeitraum, eigene Farbe und Zeitformat; berücksichtigte Partien, Limits und abgeschnittener Rest.
- Parsing-, Zuordnungs- und Analyseabdeckung mit Zählern und Nennern.
- Aktuelle Partiefassung, Analyseversion, Bewertungs-/Katalogpolicy und freigegebene Modulversion.
- Exakte Stellung, vollständiger legaler Pfad, gespielter Zug und maßgebliche Suchnachweise für jeden konkreten Fehler.
- Lernzielzuordnung mit Typ `exact_error`, `validated_detector`, `topic_only` oder `unresolved`.
- Frühere Exposition, Hinweise und tatsächliche Versuche der zugehörigen Aufgabenfamilien.

Eine identische Stellung wird nicht mehrfach gezählt, nur weil sie über mehrere Importe oder Zugumstellungen vorkommt. Wiederkehrende Fehler benötigen unterschiedliche Partien; eine einzelne Partie mit mehreren ähnlichen Ereignissen zählt nicht als mehrere unabhängige Belege.

Die bestehenden Empfehlungen arbeiten mit 90 Tagen, getrennten Farben und einem Limit von 1.000 Partien. Diese Regeln können als erste versionierte Grundlage übernommen werden. Ihre vorhandenen Häufigkeits-/Fehlerschwellen sind Produktentscheidungen und keine empirisch bewiesenen optimalen Grenzwerte. Fehlende Daten werden nicht durch KI-Schätzwerte ergänzt.

## 4. Wie die persönliche Lektion entsteht

### 4.1 Bedarf je Lernziel bestimmen

Der Trainer führt pro Lernziel mindestens drei getrennte Angaben:

1. **Repertoirebezug:** Wie oft wurde die passende Entscheidung im gefilterten Bestand tatsächlich erreicht?
2. **Belegter Übungsbedarf:** Welche bestätigten Fehler oder noch offenen Lernaufgaben liegen dazu vor?
3. **Leistungsnachweis:** Welche selbstständigen Lösungen und späteren vergleichbaren Gelegenheiten wurden beobachtet?

Im ersten Ausbau reichen verständliche Zustände: `unknown`, `not_practiced`, `needs_review`, `supported_solution`, `independent_success` und `transfer_observed`. Dazu gehören stets Anzahl und Datum der Belege. Ein sofortiger fehlerfreier Wiederholungsversuch ist kein Zustandswechsel zu „beherrscht“. Es wird zunächst keine scheinpräzise KI-Prozentzahl für die Beherrschung eingeführt.

### 4.2 Auswahlregeln

Priorität haben fällige passende Wiederholungen, danach wiederkehrende oder schwere bestätigte Fehler, anschließend persönlich relevante Eröffnungsäste und fehlende Grundlagen. Voraussetzungen bleiben erhalten. Ein bereits bekannter leichter Baustein kann kürzer ausfallen; ein notwendiger Grundlagenbaustein wird dadurch nicht übersprungen.

Die KI darf eine Auswahl vorschlagen. Der Server prüft anschließend deterministisch:

- Sind alle Referenzen zugänglich, aktuell freigegeben und zur Farbe/Stellung passend?
- Sind die Voraussetzungen erfüllt beziehungsweise vorangestellt?
- Passen Aufgabentyp und Prüfer zusammen?
- Liegt das Paket innerhalb des gewählten Zeitbudgets?
- Enthält es neben dem eigenen Fehler auch Verteidigung, gegnerische Pläne und die Grenzen der gezeigten Regel?
- Wird derselbe Fehler nicht durch mehrere ähnliche Lernziele künstlich vervielfacht?
- Sind wiederholte Originalstellungen und neue Vergleichsstellungen eindeutig getrennt?

Ungeprüfte neue Referenzen werden abgewiesen. Wenn kein passendes freigegebenes Material existiert, wird vorhandene geprüfte Hilfe angeboten oder Recherchebedarf angezeigt. Die Lücke erzeugt einen redaktionellen Vorschlag, keinen spontan veröffentlichten Kommentar.

### 4.3 Bausteine eines persönlichen Lernpakets

| Schritt | Inhalt | Herkunft |
| --- | --- | --- |
| Anlass | Kurze Erklärung mit tatsächlicher Evidenz: passende Varianten oder konkrete Fehler | Serverseitige Vorlage mit echten Zählern und Verweisen |
| Eigene Entscheidung | Optional die relevante eigene Stellung vor dem Fehlzug | Private Partiefassung und geprüfter Analysekontext |
| Passende Theorie | Relevante Halbzüge, Ideen beider Seiten, Voraussetzungen und Grenzen | Veröffentlichte Modulbausteine |
| Eigene Korrektur | Gespielten Zug, konkrete Antwort und akzeptierte Verbesserungen vergleichen | Freigegebene private Quellaufgabe oder exaktes freigegebenes Fehlermuster |
| Anwendung | Passende Zug- oder Auswahlaufgabe | Veröffentlichter Aufgabenbestand mit geeignetem Prüfer |
| Gegenbeispiel | Prüfen, wann die gelernte Regel nicht gilt | Freigegebene kompatible Vergleichsstellung |
| Spätere Überprüfung | Zeitversetzte Aufgabe und gegebenenfalls spätere Partiegelegenheiten | Aufgabenfamilie mit dokumentierter Exposition und tatsächliche Analyse |

Ein Paket kann kürzer sein, wenn passende Bausteine fehlen. Der angezeigte Umfang und seine Grenzen müssen dann stimmen. Neue Schwierigkeit entsteht durch konkrete Anforderungen, etwa gegnerische Antworten, weniger Hilfen oder eine andere freigegebene Stellung, nicht allein durch einen umformulierten Fragetext.

### 4.4 Beispiel Damengambit

**Illustrativer Ablauf, keine Analyse der tatsächlichen Nutzerdaten:** Ein Spieler erreicht mehrfach das angenommene Damengambit und übersieht an exakt passenden, geprüften Stellen eine geöffnete Diagonale.

Sein persönlicher Plan beginnt mit dem entsprechenden eigenen Fehler, erklärt die Linienöffnung und führt zur passenden Qf3-Aufgabe. Das bereits enthaltene Gegenbeispiel mit einem Bauern auf e4 prüft, warum die Diagonale dort blockiert ist. Die allgemeinen Kapitel über Zentrum und Entwicklung bleiben verfügbar. Die Abtauschstruktur erhält zunächst weniger Gewicht, wenn sie im tatsächlichen Repertoire seltener vorkommt.

Falls die Partien stattdessen zeigen, dass der kritische Fehler erst im späteren Endspiel entsteht, darf die App daraus keine Eröffnungsschwäche machen. Sie kann ein Grundlagenkapitel anbieten, muss den erkannten Fehler aber dem passenden späteren Thema zuordnen.

## 5. Was sich im Verlauf verbessert

### 5.1 Persönlicher Anpassungskreislauf

Neue Partien, neue bestätigte Analysen und neue Lernversuche aktualisieren den Evidenzstand. Daraus wird ein neuer Planentwurf berechnet. Innerhalb einer laufenden Runde bleibt der angenommene Plan stabil; neue Erkenntnisse werden für die nächste Runde oder als sichtbarer Änderungsvorschlag bereitgestellt.

Die persönliche Anpassung verändert vor allem:

- Gewichtung tatsächlich gespielter Eröffnungsäste.
- Auswahl passender Erklärungsbausteine und Wiederholungen.
- Schwierigkeit über freigegebene Aufgaben und deren Voraussetzungen.
- Umfang der Hilfen und der nächsten Anwendung, ohne Hilfen rückwirkend zu löschen.
- Schwerpunktwechsel, wenn neuere Belege einen anderen Bedarf zeigen.

Anpassungen müssen begründbar bleiben: „Dieses Kapitel ist jetzt vorn, weil …“. Manuelle Themenwahl und ein vollständiger Standardkurs bleiben zugänglich. Der Spieler kann eine Empfehlung pausieren oder eine frühere Planfassung fortsetzen, sofern deren Inhalte nicht zurückgezogen wurden.

### 5.2 Allgemeiner Verbesserungskreislauf

```mermaid
flowchart TD
  A["Partien und Lernversuche"] --> B["Geprüfter privater Evidenzstand"]
  B --> C["Persönlicher Lernplan"]
  C --> D["Bearbeitung und spätere Gelegenheiten"]
  D --> B
  B --> E["Begründeter Änderungsbedarf"]
  D --> E
  E --> F["KI-Entwurf mit Inhaltsvergleich"]
  F --> G["Technische und fachliche Prüfung"]
  G --> H["Menschliche Admin-Abnahme"]
  H --> I["Neue allgemeine Modulversion"]
  I --> C
  G --> J["Nacharbeit oder Verwerfen"]
  H --> J
  J --> F
```

Typische Vorschläge:

| Beobachtung | Möglicher Verbesserungsvorschlag | Erforderliche Gegenprüfung |
| --- | --- | --- |
| Passende eigene Fehlstellung ist keinem Kapitel zuordenbar | Fehlermuster oder Abschnitt ergänzen | Ist der Fehler eröffnungsspezifisch und die Stellung wirklich kompatibel? |
| Ein tatsächlich erreichter Antwortast fehlt | Zugfolge und Erklärung recherchieren | Persönliche Relevanz oder allgemeine Relevanz? Quellen, Legalität und beide Seiten prüfen |
| Viele unterstützte Lösungen oder wiederholte Verständnisprobleme | Kommentar, Hinweisstaffel oder Reihenfolge überarbeiten | Liegt es am Inhalt, an der Aufgabe, an der UI oder an fehlenden Voraussetzungen? |
| Eine Auswahlfrage lässt sich über unrealistische Antworten erraten | Plausible Distraktoren und Feedback ergänzen | Antwortschlüssel, Eindeutigkeit und Schwierigkeit redaktionell prüfen |
| Neue Engineevidenz widerspricht einer konkreten Aussage | Betroffene Stelle zur Nachprüfung markieren | Gleiche Stellung, Historie, Perspektive, Optionen und ausreichende Stabilität? |
| Spieler wünschen dieselbe Ergänzung | Bedarfsvorschlag priorisieren | Nachfrage ist ein Prioritätssignal, kein Beweis der schachlichen Richtigkeit |

Bei nur einem Spieler heißt die Beobachtung „individueller Anlass“. Der Vorschlag darf trotzdem einen allgemeinen Kurs verbessern, wenn der Inhalt eigenständig begründet und geprüft ist. Eine Mehrheitsbehauptung entsteht daraus nicht.

### 5.3 Bedeutung von „KI lernt dazu“

Für die erste Version bedeutet dies **beobachten, Vorschläge erzeugen, prüfen und freigeben**. Es ist kein automatisches Nachtrainieren der Modellgewichte.

- Freigegebene neue Erklärungen erweitern den abfragbaren Wissensbestand.
- Bestätigte Ablehnungs-/Freigabegründe werden kuratiert für spätere Entwürfe nutzbar.
- Geprüfte Evaluationsfälle verbessern die Prüfung neuer Vorschläge.
- Eine neue Priorisierungspolicy, ein neuer Prompt oder ein Modellwechsel erhalten eigene Versionen und eine Abnahme.

Ein späteres Fine-Tuning wäre ein eigenes Vorhaben mit geeignetem Datensatz, Nutzungsentscheidung und Evaluation. Es wird nicht vorausgesetzt, um die Lektionen schrittweise zu verbessern. KI-Ausgaben gelten nicht aufgrund ihrer Wiederholung als neue fachliche Evidenz.

## 6. Aufgaben der KI und technische Grenzen

Die KI erhält ausschließlich den erforderlichen Ausschnitt: freigegebene Bausteine, strukturierte private Befunde beziehungsweise zur Redaktion freigegebene abstrahierte Belege. Sie erhält keine pauschale Schreibberechtigung auf produktive Module und keinen Zugriff auf fremde private Spielerdaten.

| Aufgabe | KI-Rolle | Verbindliche Instanz |
| --- | --- | --- |
| Relevante Bausteine finden | Kandidaten auswählen und begründen | Zugriffs-/Voraussetzungsprüfung und Auswahlpolicy |
| Persönlichen Plan formulieren | Referenzbasierten Planentwurf erzeugen | Schema, Referenzprüfung und freigegebener Inhaltspool |
| Neue Theorie erklären | Entwurf mit Quellen-/Aussagenverweisen | Parser, Engine soweit passend und menschliches Fachreview |
| Richtige Übungsantwort bewerten | Keine eigenständige Bewertungshoheit | Vorhandener Auswahlprüfer oder tatsächliche Engineprüfung |
| Allgemeine Verbesserung erkennen | Hypothese und konkreten Änderungsumfang vorschlagen | Admin entscheidet nach Nachweisen |
| Wirksamkeit beurteilen | Daten zusammenfassen und Unsicherheit benennen | Vorab definierte Kennzahlen und Evaluationsverfahren |

Anforderungen an jeden Generierungslauf:

1. Strukturiertes Ausgabeformat; erlaubte Referenzen und Feldlängen serverseitig begrenzen.
2. `generation_run_id`, Modellkennung, Promptversion, Wissensstand und relevanten Inputhash protokollieren.
3. Importierte Kommentare, Transkripte und PGN-Texte als Daten behandeln. Daraus stammende Handlungsanweisungen dürfen keine Freigaberegel überschreiben.
4. FEN und Zugnotation nur durch tatsächlichen Parserlauf erzeugen; keine vom Sprachmodell geschätzten Stellungsschlüssel übernehmen.
5. Schachliche Erklärung, Quellenbeleg und ausgeführte Engineevidenz getrennt referenzieren. Ein Legalitätscheck bestätigt keine Erklärung.
6. Lösungen, Hilfen und reservierte Teststellungen aus dem Planungs-/Erklärkontext ausschließen, wenn deren vorzeitige Auslieferung den Test ungültig machen würde.
7. Budget und Wiederholungen begrenzen; bei Ausfall eine deterministische Auswahl aus veröffentlichten Inhalten verwenden. Der normale Kurs bleibt verfügbar.

## 7. Admin-Ebene und Abnahmefunktion

### 7.1 Vorschlagsliste

Die Redaktion erhält eine Warteschlange mit Modul, Änderungstyp, Schwere, betroffenen Lernzielen, Grundlage, Status und offenen Blockern. Mehrere Meldungen zum gleichen Problem werden in einem Vorschlag zusammengefasst. Ein behobener Befund darf nicht bei jedem Import erneut denselben Vorschlag erzeugen.

Jeder Vorschlag nennt getrennt:

- **Beobachtung:** Was ist tatsächlich dokumentiert? Wie viele unterschiedliche Partien, Aufgabenfamilien und gegebenenfalls unterschiedliche Spieler tragen den Befund?
- **Interpretation:** Welche Ursache vermutet die KI? Welche anderen Erklärungen sind noch möglich?
- **Änderung:** Welche konkreten Felder und Referenzen sollen sich ändern?
- **Erwartung:** Welches Verhalten soll sich dadurch verbessern, und wie wird das später gemessen?

### 7.2 Detailansicht

Eine prüfbare Vorlage enthält:

| Bereich | Inhalt |
| --- | --- |
| Vorher/Nachher | Text- und Strukturvergleich auf Kommentar-, Aufgaben-, Pfad- und Kapitelebene |
| Brettkontext | Exakte Ausgangsstellung, Zugreihenfolge, Kandidaten und relevante gegnerische Antworten |
| Evidenz | Quellen mit Fundstellen, tatsächliche Prüfläufe und geeignet abstrahierte Problembefunde |
| Betroffenheit | Lernziele, Aufgabenfamilien, laufende Pläne, Exposition und Fortschrittsmigration |
| Risiken/offene Punkte | Ungeklärte Aussagen, fehlende Gegenbeispiele, abweichende Analysen und Nutzungsstatus |
| Vorschau | Die tatsächliche Lern- und Übungsansicht einschließlich Hinweise und akzeptierter Alternativen |
| Abnahme | Prüferidentität, Entscheidung, Begründung, Inhalts- und Prüfhash sowie Datum |

Aktionen: **zurückstellen**, **überarbeiten lassen**, **verwerfen**, **fachlich freigeben**, anschließend **neue Version veröffentlichen**. Eine fachliche Freigabe und eine Veröffentlichung sind getrennte Aktionen. Für ein kleines Projekt kann dieselbe berechtigte Person beides durchführen; ein zweiter unabhängiger Prüfer bleibt eine optionale spätere Rollenregel.

### 7.3 Teilübernahme und veraltete Vorschläge

Ein Admin darf einzelne sinnvolle Änderungen auswählen. Daraus wird jedoch ein neuer konsistenter Kandidat gebaut: Referenzen, Voraussetzungen und abhängige Aufgaben werden erneut geprüft. Die Abnahme gilt für genau diesen resultierenden Inhalt, nicht pauschal für den ursprünglichen Gesamtvorschlag.

Basiert ein Vorschlag auf einer inzwischen ersetzten Modulversion, muss er mit der aktuellen Basis verglichen werden. Konflikte werden angezeigt. Neue oder manuell geänderte Inhalte nach einer Prüfung machen die zugehörige Abnahme ungültig. Eine Prüfung eines älteren Hashes kann keine neuere Fassung freigeben.

### 7.4 Verbindliche Freigabeschritte

| Schritt | Verantwortung | Voraussetzung für den nächsten Schritt |
| --- | --- | --- |
| `proposed` / `draft` | KI oder Redaktion | Konkreter Änderungsumfang, erlaubte Referenzen und benannte offene Punkte |
| `researched` | Redaktion | Quellen tatsächlich geprüft, Aussagen und Nutzungsstatus dokumentiert |
| `validated` | Tatsächliche technische Prüfläufe | Schema/Referenzen/Legalität; erforderliche Lösungen, Alternativen und Widerlegungen geprüft; keine relevanten offenen Blocker |
| `reviewed` | Authentifizierter menschlicher Prüfer | Fachliche und didaktische Entscheidung über den exakten Inhalt und dessen Prüfbefund |
| `published` | Berechtigte Veröffentlichung | Passender gültiger Reviewdatensatz, aktuelle Basis und atomar vollständiges Paket |
| `needs_revision`, `rejected`, `withdrawn` | Redaktion beziehungsweise technische Sperre | Keine neue Auslieferung betroffener ungeprüfter/zurückgezogener Inhalte |

Ein KI-Dienstkonto kann weder einen menschlichen Reviewdatensatz erzeugen noch ihn durch eine selbst gesetzte `review_kind` ersetzen. Die vorhandene boolesche Bestätigung genügt für diese neue Anforderung nicht: Die Backendprüfung muss einen strukturierten, authentifizierten Reviewdatensatz verlangen.

Bei einem nachgewiesenen kritischen Fehler kann eine technische Sperre neue Auslieferungen sofort stoppen. Eine Ersatzfassung benötigt anschließend die normale Freigabe. Bereits veröffentlichte Versionen werden nicht überschrieben; Historie und Rücknahmegrund bleiben nachvollziehbar. Ein Rollback veröffentlicht beziehungsweise aktiviert nur eine ausdrücklich geprüfte geeignete Fassung, nicht automatisch irgendeine ältere Version.

## 8. Datenmodell und Schnittstellen

### 8.1 Neue beziehungsweise erweiterte Entitäten

| Entität | Wesentliche Felder und Aufgabe |
| --- | --- |
| `LearningEvidenceSnapshot` | Nutzer, Filter/Zeitfenster, Partie-/Analyse-/Policyversionen, Coverage, verifizierte Lernzielbefunde, Hash |
| `PersonalLessonPlan` | Nutzer, Basis-Modulversion(en), Planversion, Snapshot, Auswahlpolicy, Generierungslauf, Status, eingefrorener Umfang |
| `PersonalLessonPlanItem` | Reihenfolge, typisierte Inhalts-/Aufgabenreferenz, Lernziel, Voraussetzungen, Grund, Abschlussregel, erwartete Dauer |
| `ObjectiveLearningState` | Nutzer, semantisch stabiles Lernziel, Belegzahlen, Expositions-/Leistungszustände, Aktualität und Unsicherheit |
| `LearningExposureEvent` | Nutzer, Aufgabenfamilie/Inhaltsfingerprint, Theorieansicht, Hinweis/Lösung/Analyse, Zeitpunkt und Sitzung |
| `LessonFeedbackEvent` | Nutzer-/Plan-/Inhaltsreferenz, Kategorie, Zeitpunkt; keine Pflicht zu Freitext |
| `LessonImprovementProposal` | Basisversion/-hash, Änderungstyp, Problemhypothese, strukturierter Änderungsentwurf, Abhängigkeiten, Status, Risiko |
| `ProposalEvidence` | Zugelassene Belegreferenz, Sichtbarkeit/Nutzungsfreigabe, Rohbefund versus Interpretation, Zähler/Nenner |
| `GenerationRun` | Modell-/Prompt-/Policy-/Wissensversion, Input-/Outputhash, Laufstatus und Kosten-/Zeitbudget |
| `HumanReviewDecision` | Kandidatenhash, Prüfbefundhash, Prüferkennung/-rolle, Entscheidung, Fach-/Didaktikvermerk und Zeitpunkt |
| `ModuleVersionMigration` | Alte/neue Bausteine, semantische Gleichheit, geänderte Lösungen/Ziele und zulässige Fortschrittsübernahme |

`PersonalOpeningMatch`, `LearningRecommendationRecord`, `ModuleLearningAttempt` und vorhandene Quellversuche werden referenziert, nicht durch parallele erfundene Fehlerereignisse ersetzt. Persönliche Planpositionen verwenden die bereits eingeführten Ursprünge `game_task` und `module_exercise` mit expliziter Version.

### 8.2 Beispiel eines persönlichen Planitems

Schematisches JSON, kein bereits unterstützter Importvertrag und keine tatsächliche Nutzerempfehlung:

```json
{
  "schema_version": "personal-lesson-plan-v1",
  "status": "proposed",
  "base_module": {
    "module_id": "damengambit-basis-both",
    "content_version": "0.2.2"
  },
  "evidence_snapshot_id": "example-evidence-snapshot",
  "selection_policy": "personal-opening-plan-v1",
  "items": [
    {
      "item_id": "example-item-01",
      "kind": "published_chapter",
      "reference": {
        "chapter_id": "CH05"
      },
      "reason": {
        "code": "verified_objective_need",
        "evidence_ids": ["example-verified-event"]
      },
      "new_factual_content": false
    }
  ],
  "approval": {
    "composition_policy_required": true,
    "new_content_allowed": false
  }
}
```

Der Server löst diese Kennungen gegen den berechtigten Nutzer und die exakte Modulversion auf. Ein Textfeld mit einer angeblichen Belegkennung erzeugt keinen Vertrauensstatus.

### 8.3 Vorgeschlagene API-Ergänzungen

Diese Endpunkte existieren durch dieses Konzept noch nicht:

| Schnittstelle | Aufgabe |
| --- | --- |
| `POST /v1/personal-lesson-plans` | Snapshot erstellen beziehungsweise referenzieren und Planentwurf berechnen |
| `GET /v1/personal-lesson-plans/{id}` | Eigener Plan mit Gründen, Versionen und gespeichertem Stand |
| `POST /v1/personal-lesson-plans/{id}/accept` | Angezeigten Umfang für eine Runde festlegen |
| `POST /v1/personal-lesson-plans/{id}/refresh` | Neuen Entwurf erzeugen, ohne den laufenden Plan zu überschreiben |
| `POST /v1/lesson-feedback` | Kurzes kategorisiertes Feedback zu einem zugänglichen Baustein |
| `GET /v1/admin/lesson-improvements` | Redaktionelle Vorschläge nach Status, Modul und Risiko |
| `GET /v1/admin/lesson-improvements/{id}` | Vergleich, Belege, Vorschau und Blocker |
| `POST /v1/admin/lesson-improvements/{id}/build-candidate` | Gewählte Änderungen zu neuem konsistenten Kandidaten zusammenführen |
| `POST /v1/admin/lesson-improvements/{id}/review` | Menschliche Entscheidung an Kandidaten-/Prüfhash binden |

Import, technische Validierung und Veröffentlichung sollen anschließend die bestehenden Modulrouten und Worker erweitern. Ein zweiter paralleler Publikationsweg würde widersprüchliche Freigaberegeln schaffen und wird deshalb nicht vorgesehen.

Generierungs-/Prüfjobs brauchen idempotente Schlüssel, Leases, begrenzte Budgets und Wiederaufnahme. Der Schlüssel berücksichtigt Basisversion, Daten-/Evidenzhash, Prompt und Policy. Ein alter Job darf nach Löschung, Rücknahme oder geänderter Basis keinen inzwischen ungültigen Plan veröffentlichen.

## 9. Fortschritt und Oberfläche

### 9.1 Zwei sichtbare Größen

**Bearbeitung:** Welcher Anteil des angenommenen Plans ist erledigt? Dieser Wert hat einen festen Nenner und steuert die Dashboardkarte.

**Lernnachweise:** Welche Aufgaben wurden mit Hilfe beziehungsweise selbstständig gelöst, und liegen zeitversetzte oder spätere Partiegelegenheiten vor? Diese Information ersetzt keine allgemeine „Spielstärke-Prozentzahl“.

Die vorhandene Kursregel – ein Lernpfad je Kapitel und alle Übungen bearbeitet – bleibt der Standardkursregel zugeordnet. Ein kürzerer persönlicher Plan kann zu 100 Prozent bearbeitet sein, ohne dass dadurch der gesamte Standardkurs als abgeschlossen gilt. Beide Anzeigen müssen entsprechend beschriftet sein.

### 9.2 Dashboard und Kapitelmodus

- „Hier geht’s weiter“ zeigt angenommene, unvollständige persönliche Pläne mit tatsächlichem Stand und nächstem Schritt.
- Ein Plan mit 100 Prozent verschwindet aus dieser aktiven Liste; sein Verlauf bleibt erhalten.
- Neue Partien setzen den alten Abschluss nicht zurück. Ein neuer Bedarf erscheint als **neue Vertiefung** mit eigener Kennung und eigenem Umfang. Vor Annahme wird daraus keine erneute unvollständige Karte.
- Der Kurs zeigt einen Reiter beziehungsweise Schalter „Dein Lernpfad“ / „Alle Kapitel“ sowie den tatsächlichen Anlass der Anpassung.
- Die bestehende kompakte Kapitelnavigation bleibt erhalten; persönliche Pflicht-/Vertiefungsbausteine sind erkennbar.
- Am Brett gelten weiterhin klare Aufgaben, keine notwendige Texteingabe, gestufte Hinweise, markierte Rückmeldung, erneuter Versuch und Analyse im neuen Tab.
- „Warum dieser Schritt?“ zeigt die belegte Auswahlbegründung; Rohdaten und technische Hashes bleiben in einer optionalen Evidenzansicht.

### 9.3 Versionen und Exposition

Ein laufender Plan bleibt an die angenommenen Inhaltsversionen gebunden. Ein Update wird angeboten, nicht still untergeschoben. Unveränderte Bausteine können nach geprüfter semantischer Zuordnung ihren Bearbeitungsstand behalten. Geänderte Ziele, Aufgaben oder Antwortschlüssel werden neu behandelt. Historische Versuche bleiben an ihrer Originalversion.

Exposition darf beim Versionswechsel nicht verloren gehen: Eine bekannte Stellung bleibt bekannt, auch wenn ihre Aufgabe eine neue ID erhält. Umgekehrt bedeutet das Lesen eines einzelnen Kapitels nicht automatisch, dass jede reservierte Vergleichsstellung gesehen wurde. Deshalb braucht die feinere Anpassung ein Expositionsregister nach tatsächlich ausgeliefertem Inhalt und Aufgabenfamilie.

## 10. Gemeinsame Verbesserung und Datennutzung

Die private Anpassung funktioniert ohne Freigabe der eigenen Partien für eine allgemeine Redaktion. Ob private Befunde für allgemeine Verbesserungen genutzt werden dürfen, ist eine getrennte Nutzereinstellung. Bei mehreren Nutzern verleiht eine Adminrolle keinen pauschalen Zugriff auf deren Rohpartien.

Standard für allgemeine Vorschläge: Problemkategorie, freigegebene Kursreferenz, abstrahierter Befund und erforderliche aggregierte Zähler. Benutzernamen, Partie-URLs und vollständige PGN werden nicht automatisch übernommen. Auch eine charakteristische Zugfolge kann identifizierbar sein; das Entfernen des Namens allein ist keine garantierte Anonymisierung.

Benötigt eine allgemeine Erweiterung eine konkrete private Stellung, wird sie nur mit passender Nutzungsfreigabe und dokumentierter Herkunft übernommen. Alternativ wird ein allgemeines eigenes Beispiel recherchiert und vollständig geprüft. Abgeleitete Inhalte erhalten eigenständige Kommentare und einen dokumentierten Nutzungsstatus.

Bei nur einem Nutzer genügen dessen eigene Beobachtungen als Rechercheanlass. Bei Aussagen über mehrere Spieler werden unterschiedliche Nutzer und unterschiedliche Partien getrennt gezählt. Kleine Gruppen werden nicht als belastbare Häufigkeitsstatistik ausgespielt. Konkrete Aggregations-/Veröffentlichungsgrenzen sind vor einem Mehrnutzerbetrieb festzulegen, nicht durch das Modell zu erfinden.

Profil-/Partielöschung entfernt beziehungsweise invalidiert die betroffenen privaten Belege und daraus erzeugte noch aktive Empfehlungen. Fehlende Belege dürfen nicht als weiterhin aktuelle Begründung stehen bleiben. Der allgemeine veröffentlichte Kurs bleibt nur insoweit unabhängig bestehen, wie seine fachliche Grundlage und sein Nutzungsstatus eigenständig dokumentiert sind.

## 11. Qualität und Messung der Verbesserung

### 11.1 Was vor einer Veröffentlichung geprüft wird

- Gültiger Datenvertrag, eindeutige IDs, auflösbare Verweise und vollständige Voraussetzungen.
- Tatsächlich legal nachgespielte Varianten ab definierter Wurzel; vollständiger Kontext bei Kandidatenvergleichen.
- Neue oder geänderte taktische Aussagen, Lösungen, akzeptierte Alternativen und Widerlegungen mit geeigneter stabiler Engineevidenz.
- Alle Halbzüge aufgenommenen neuen Pfade erklärt, einschließlich gegnerischer Züge; keine erfundenen Drohungen für ruhige Entwicklungszüge.
- Quellen mit Fundstellen, Aussagenbezug und dokumentiertem Nutzungsstatus.
- Plausible Antwortoptionen, eindeutiger Prüfer und konstruktive Rückmeldung.
- Abhängige unveränderte Aufgaben gegen neue Kommentare prüfen: Ein neuer Theorietext kann unbeabsichtigt eine reservierte Lösung verraten.
- Menschliche Fach-/Didaktikentscheidung am exakten Inhalt und tatsächlichen Prüfbefund.

Technische Stabilität ist kein Nachweis verständlicher Didaktik. Eine bessere Formulierung ist kein Nachweis höherer objektiver Zugqualität.

### 11.2 Woran die Entwicklung beobachtet wird

| Frage | Kennzahl | Grenze |
| --- | --- | --- |
| Erreicht der Kurs das tatsächliche Repertoire? | Abgedeckte eigene Entscheidungen / passende erreichte Entscheidungen | Filter und abgeschnittener Rest offenlegen |
| Ist die Aufgabe lösbar, ohne nur die Antwort wiederzuerkennen? | Selbstständige Erstlösungen mit Aufgaben-/Expositionsbezug | Bekannte Varianten und Hilfen getrennt ausweisen |
| Bleibt etwas über die Sitzung hinaus erhalten? | Verzögerte Ergebnisse an passenden, vorab reservierten Aufgaben | Wartezeit und vorherige Exposition dokumentieren |
| Verändert sich das spätere Spiel? | Bestätigte Fehler / ausreichend geprüfte vergleichbare Partiegelegenheiten | Keine Gelegenheit ist kein Erfolg; verändertes Repertoire verschiebt den Nenner |
| Wird der Kurs verständlicher? | Hinweise, Abbrüche und kategorisiertes Feedback je Baustein | Schwierigkeiten können auch durch Zielgruppe oder UI entstehen |
| Arbeitet die KI-Redaktion brauchbar? | Angenommene, überarbeitete und verworfene Vorschläge; Art der Fehler | Eine hohe Annahmequote allein beweist keine Lernwirkung |

Vorher/Nachher-Vergleiche innerhalb eines Spielers bleiben zunächst beschreibend: Gegner, Zeitformat, Übungseffekt und andere Trainingsmaßnahmen können sich verändern. Ein späterer belastbarer Wirkungsvergleich benötigt eine vorab definierte Auswertung, geeignete Vergleichsbedingungen und eine zur Fragestellung passende Datenmenge. Dieses Konzept behauptet keinen bereits belegten Effekt.

Für Prompt-/Modell-/Policyänderungen wird ein zurückgehaltener Prüfsatz mit Eröffnungen, Zugumstellungen, gleichwertigen Alternativen, unklaren Fehlern und schwierigen Distraktoren verwendet. Entwicklungsfälle und Abnahmefälle bleiben getrennt. Für laufende Nutzertests reservierte Lösungen dürfen nicht in den persönlichen Erklärkontext gelangen. Prüffälle aus zurückgezogenen Inhalten dienen als Negativtests, nicht als neue Trainingswahrheit.

## 12. Umsetzung in überprüfbaren Paketen

| Paket | Ergebnis | Abnahme |
| --- | --- | --- |
| A – Evidenz und persönlicher Plan | Unveränderlicher Snapshot, Planreferenzen, deterministischer Fallback, echte Begründungen | Häufig ohne Fehler, selten mit schwerem Fehler, schlechte Gewinnquote ohne frühen Fehler, unbekannte Analyse und Zugumstellung korrekt behandelt |
| B – Individuelle Bearbeitung | Gemischte Modul-/Privataufgaben, stabiler Planumfang, Dashboardfortsetzung und Expositionsregister | Kein fremder Datenzugriff; Rückmeldung/Wiederholung korrekt; 100-Prozent-Abschluss wird durch neue Partien nicht rückwirkend verändert |
| C – KI-Vorschläge und Redaktion | Strukturierte Verbesserungsvorschläge, Zusammenfassung gleicher Befunde, Vergleich und Vorschau | KI erzeugt nur Entwürfe; fehlende Evidenz blockiert; private Daten erscheinen nicht ohne Freigabe im allgemeinen Vorschlag |
| D – Menschliche Abnahme und Veröffentlichung | Reviewdatensatz, Hashbindung, Teilübernahme mit erneuter Prüfung und neue Modulversion | Alter Reviewhash, veraltete Basis, unberechtigter Prüfer und Selbstfreigabe durch KI werden abgewiesen |
| E – Langfristige Anpassung | Modulwiederholungen, spätere Partiegelegenheiten, kuratierte Evaluation und Policyrevisionen | Erstleistung/Unterstützung/Transfer getrennt; Rücknahmen und Löschungen invalidieren abhängige Auswahl |

**Empfohlener erster Ausbau:** Damengambit als ein Modul, persönliche Auswahl aus bestehenden freigegebenen Kapiteln und geprüften eigenen Fehleraufgaben; anschließend die Vorschlagswarteschlange mit menschlicher Abnahme. Neue freie KI-Theorie und automatisches Modelltraining sind nicht erforderlich, um diesen ersten Nutzen zu erreichen.

### Konkrete Abnahmeszenarien

1. Eine verlorene Partie ohne belegten frühen Fehler erzeugt keine angeblich bewiesene Eröffnungsschwäche.
2. Ein belegter Fehler vor der charakteristischen Modulstellung führt zu einem passenden Vorläufer-/Grundlagenziel, nicht zur erzwungenen falschen Variantenbehauptung.
3. Eine gute legale Alternative wird nicht allein wegen Repertoireabweichung als falsch behandelt.
4. Ein unbekannter Variantenast erzeugt einen Recherchevorschlag; keine ungeprüfte Widerlegung wird ausgeliefert.
5. Eine Wiederholung nach „Richtigen Zug zeigen“ ist trotz neuer Plan- oder Aufgaben-ID keine selbstständige Erstlösung.
6. Ein zu 100 Prozent bearbeiteter persönlicher Plan bleibt abgeschlossen; eine neue Vertiefung besitzt einen eigenen Umfang.
7. Ein Admin übernimmt nur eine Änderung; alle davon abhängigen Referenzen und Prüfnachweise werden für den resultierenden Kandidaten erneuert.
8. Eine nachträgliche Text-/Antwortänderung macht die vorhandene Abnahme ungültig.
9. Ein zurückgezogenes Modul wird nicht für einen neuen Plan verwendet; historische Versuche bleiben zugeordnet.
10. Ein Modell-/Suchausfall lässt den freigegebenen Kurs weiter nutzbar; eine Scheinfassung mit erfundenen Nachweisen wird nicht erzeugt.

## 13. Arbeitsaufträge für die KI

### A. Persönlichen Plan zusammenstellen

> Stelle einen persönlichen Lernplan ausschließlich aus den mitgelieferten veröffentlichten Inhaltsreferenzen und freigegebenen privaten Quellaufgaben zusammen. Verwende nur Befunde des angegebenen Evidenzsnapshots. Trenne Repertoirehäufigkeit, bestätigte Fehler und unbekannte Analyse. Beachte Farbe, Voraussetzungen, Aufgabenfamilien, frühere Exposition und Zeitbudget. Erfinde keine neuen fachlichen Erklärungen, Bewertungen, Stellungen oder persönlichen Schwächen. Begründe jedes Planitem mit zugelassenen Referenzen. Benenne fehlende Inhalte als Recherchebedarf. Liefere strukturierte Planitems, Auslassungsgründe und offene Punkte; fordere keine Veröffentlichung an.

### B. Allgemeinen Verbesserungsvorschlag erstellen

> Erstelle einen konkreten Änderungsentwurf für die bezeichnete Basis-Modulversion. Verwende nur dafür freigegebene Belege. Trenne dokumentierte Beobachtung, Ursachenhypothese und vorgeschlagene Änderung. Liefere Vorher/Nachher-Felder, betroffene Lernziele/Aufgaben/Pfade, Quellen- und Aussagenreferenzen, erforderliche Parser-/Engineprüfungen, mögliche Widersprüche, Datenschutz-/Nutzungsstatus und verbleibende Unsicherheit. Neue Zugfolgen müssen jeden Halbzug beider Seiten erklären. Bei Auswahlaufgaben müssen Distraktoren plausible Fehlentscheidungen darstellen. Kennzeichne den Entwurf als ungeprüft, erfinde keine ausgeführten Prüfwerte und erteile keine menschliche Abnahme. Eine Übernahmeentscheidung trifft die Redaktion am geprüften resultierenden Kandidaten.

Die endgültigen JSON-Verträge und Promptversionen werden mit Paket A/C technisch spezifiziert und gegen das Schema geprüft. Diese Arbeitsaufträge verleihen dem Modell keine zusätzlichen Rechte.

## 14. Quellenstand und offene Produktentscheidungen

Dieses Dokument ist ein projektspezifischer Architekturentwurf, keine neue Literaturrecherche und kein Wirksamkeitsnachweis. Der beschriebene Iststand wurde am 8. Dezember 2026 anhand folgender lokaler Quellen geprüft:

- [Bedarf und persönliche Matches](../backend/app/knowledge_recommendations.py).
- [Modulvertrag](../backend/app/knowledge_schema.py), [Import/Freigabe](../backend/app/knowledge.py), [tatsächlicher Engineworker](../backend/app/knowledge_worker.py).
- [Übungsversuche und Exposition](../backend/app/knowledge_learning.py).
- [Gespeicherter Fortschritt](../backend/app/knowledge_progress.py) und [Dashboardfortsetzung](../web/src/ContinueLearning.tsx).
- [Bestehendes Eröffnungswissen-Konzept](Eroeffnungswissen_Konzept.md) und [Betriebsdokumentation](../backend/data/knowledge/README.md).

Vor der Umsetzung festzulegen: unterstützte Planbudgets; genaue Umfangs-/Abschlussregeln der persönlichen Pakete; optionale Datennutzung für allgemeine Vorschläge; Rollenbesetzung für fachliche Abnahmen; Aufbewahrungs-/Löschfristen; Modellanbieter und zulässiger Verarbeitungsort; Anforderungen an den zurückgehaltenen Prüfsatz. Bis dahin gelten konservative Vorgaben: eigener Datenbestand, veröffentlichte Bausteine, nachvollziehbare Auswahl und menschliche Abnahme neuer fachlicher Inhalte.
