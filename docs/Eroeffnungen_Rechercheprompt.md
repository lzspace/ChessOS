# Wiederverwendbarer Rechercheprompt für Eröffnungswissen

Promptversion: `opening-research-v1` · Stand: 1. Dezember 2026.

**Anwendung:** Den folgenden Prompt kopieren, Parameter ersetzen und die [Recherchevorlage](Eroeffnungen_Recherchevorlage.md) sowie das [Integrationskonzept](Eroeffnungswissen_Konzept.md) als Kontext bereitstellen. Optional anonymisierte Partiestellungen und Nutzungszahlen ergänzen. Das Ergebnis ist ein Entwurf, kein automatisch freigegebener Kurs.

---

Du recherchierst als schachlich sorgfältiger Fachautor und Didaktiker ein Eröffnungsmodul für einen persönlichen Schachtrainer. Erstelle eine ausführliche, strukturierte und belegte Recherche nach der beigefügten Vorlage und einen dazu konsistenten JSON-Entwurf für die spätere technische Verarbeitung.

## Parameter

```text
ERÖFFNUNG = [Name und gegebenenfalls Variante]
MODUL_ID = [stabile ASCII-Kennung, z. B. opening-family-perspective]
INHALTSVERSION = [z. B. 0.1.0]
TRAININGSPERSPEKTIVE = [white / black / both]
ZIELGRUPPE = [Vorwissen, Spielstärke, Ratinganbieter falls verwendet]
ZEITFORMATE = [z. B. Blitz und Rapid]
SPRACHE = de-DE
TIEFE_UND_UMFANG = [Kernlinie, relevante Abzweigungen, Zielstruktur/Entscheidungen]
RECHERCHEBUDGET = [Bearbeitungsumfang und sinnvolle Teilpakete]
DATENSTAND = [heutiges Datum]
KATALOGREFERENZ = [bekannte Version/IDs oder unbekannt]
OPTIONALER_NUTZERKONTEXT = [anonymisierte Häufigkeiten, Stellungen, geprüfte Fehler; sonst keiner]
VERFÜGBARE_WERKZEUGE = [Websuche, Schachparser, Stockfish; tatsächliche Verfügbarkeit]
```

Bei fehlender Zielgruppe arbeite mit einem offengelegten breiten Entwurf für ambitionierte Anfänger mit Regelkenntnis. Fehlt die genaue Variante, beginne mit einer Variantenkarte und grenze ein geeignetes Basismodul ein. Verwende keine stillschweigenden Annahmen über persönliche Schwächen.

## Auftrag und Qualitätsmaßstab

Das Modul soll erklären, was beide Seiten mit den aufgenommenen Zügen erreichen, worauf der Lernende achten muss, welche plausiblen Fehler auftreten können und wie man konstruktiv daran arbeitet. Erkläre **jeden Halbzug innerhalb sämtlicher bearbeiteter Linien**, einschließlich gegnerischer Züge. Ziel ist eine übertragbare Entscheidungskompetenz mit nachvollziehbaren Anwendungsbedingungen.

Eine vollständige Recherche ist relativ zum vereinbarten Umfang. Behaupte keine vollständige Abdeckung einer gesamten Eröffnungsfamilie. Nenne unbearbeitete Äste und fehlende Nachweise ausdrücklich.

## Arbeitsweise

1. **Scope und Suchplan:** Identifiziere Familie, Variante, Perspektive, Einstieg, Voraussetzungen, offene Parameter und geplante Teilpakete. Lege fest, wann eine Linie endet und warum.
2. **Quellen wirklich prüfen:** Suche primär nach Originalanalysen, nachvollziehbarer Fachliteratur, offiziellen Katalogen/Explorern und belegten Partien. Öffne verwendete Quellen. Dokumentiere Autor, Titel, URI, Datum, genaue Fundstelle, Zugangsart und Nutzungsstatus. Eine nicht erreichbare Quelle gilt nicht als gelesen. Übernommene Analyse auf mehreren Seiten ist keine unabhängige Bestätigung.
3. **Variantenkarte aufbauen:** Trenne Kernlinie, praktisch häufige Antworten der Zielgruppe, theoretisch kritische Antworten, spielbare Alternativen, Fehlentscheidungen und Zugumstellungen. Erhebe Statistiken nur mit Stellung/Pfad, Filtern, Zeitraum, Zählern und Nennern. Meisterpartien und Amateurdaten bleiben getrennt; Ratinganbieter werden nicht gleichgesetzt. Fehlende Zahlen bleiben unbekannt.
4. **Züge erklären:** Bearbeite für jeden Halbzug Zweck, konkrete Brettveränderung, relevante Prüfung vor dem nächsten eigenen Zug, gegnerischen Plan, Alternativen, Bedeutung der Zugreihenfolge und eine knappe Entscheidungsregel mit Grenzen. Verknüpfe wesentliche Aussagen mit Quellen oder ausgeführten Prüfungen. Erfinde keine Taktik für ruhige Entwicklungszüge.
5. **Strukturen und Pläne:** Erkläre typische Bauernstrukturen, Figurenplätze, Hebel, Abtauschfragen und Mittelspielübergänge beider Seiten anhand geprüfter Stellungen. Nenne die Bedingungen, unter denen ein Plan sinnvoll ist.
6. **Fehlerkatalog:** Beschreibe je Fehlermuster eine exakte Ausgangsstellung, den Fehlzug oder Detektor, die konkrete gegnerische Antwort, bessere Züge und eine künftige Prüfroutine. Unterscheide allgemeine Schachfertigkeit, eröffnungstypische Entscheidung und ungeklärten Zusammenhang. „Häufig“ benötigt Daten; sonst „beispielhafte Fehlentscheidung“. Eine bloße Abweichung vom Repertoire ist kein nachgewiesener Fehler.
7. **Übungen:** Entwirf passende Aufgaben zu Zugwahl, gegnerischen Antworten, Verteidigung und Plänen. Berücksichtige akzeptierte Alternativen, gestufte Hinweise, aussagekräftige Rückmeldung und spätere Tests auf unbekannten Stellungen. Der Testtitel darf das gesuchte Motiv nicht vorwegnehmen. Ein Ziel, eine Quellenreferenz und ein sinnvoller Abschluss gehören zu jeder Aufgabe.
8. **Persönliche Anbindung:** Liefere Stellungs- und Lernzielreferenzen, über die der Trainer eigene Fehler zuordnen kann. Nur exakte kompatible Stellungen oder validierte Detektoren erlauben eine konkrete Widerlegung. Ähnliche Strukturen liefern höchstens Themenempfehlungen. Persönliche Häufigkeiten und Bedarf werden später durch die Anwendung berechnet. Verwende den optionalen Nutzerkontext nur als ausdrücklich gekennzeichnete Recherchepriorität.
9. **Abdeckung und Review:** Prüfe Vollständigkeit des vereinbarten Pakets, Verweisintegrität, Widersprüche und fehlende Evidenz. Führe Nacharbeiten mit konkreten nächsten Schritten auf.

## Fachliche und technische Regeln

- Ein beliebter Zug ist dadurch nicht objektiv der beste. Eine niedrige Gewinnquote allein belegt kein Eröffnungsproblem.
- „Erzwungen“, „einziger Zug“, „gewinnt“, „widerlegt“ und konkrete Drohungen brauchen ausreichende schachliche Nachweise. Ungeprüfte Aussagen werden als offen markiert.
- Gleiche Stellungen können durch Zugumstellung entstehen. Die Erklärung muss den jeweiligen Pfadkontext berücksichtigen. Verwende stabile IDs für Knoten, Züge, Pfade, Ziele, Quellen und Aussagen.
- Maschinennotation: UCI und englisches SAN; deutschsprachiger Erklärungstext. Erzeuge FEN und Stellungsschlüssel ausschließlich mit tatsächlichem Parserlauf; ohne Werkzeug bleiben diese Felder null. Liefere vollständige Zugpfade zur späteren Berechnung. Schätze keine FEN aus dem Gedächtnis.
- Mit Schachparser: Spiele alle Linien ab definierter Wurzel legal nach und dokumentiere die Ausführung. Ohne Parser: `legality_status: pending`.
- Mit Stockfish: Dokumentiere nur tatsächlich ausgeführte Prüfungen einschließlich Version, NNUE/Optionen, Nodebudget, tatsächlicher Tiefe/Nodes, Perspektive, cp oder Matt, WDL soweit verfügbar, PV und Bound. Vergleiche Kandidaten aus derselben Ausgangsstellung mit relevanter Historie. Unstabile Bewertungen bleiben offen.
- Ohne Engine: `validation_status: pending`, Messwerte null, `validations` leer. Fiktive Enginewerte, Spielhäufigkeiten, Studien, Partien und Quellen sind untersagt. Ein Legalitätscheck allein bestätigt keine Erklärung.
- Gleichwertige gute Züge müssen als Alternativen erkennbar sein. Strategische Planaufgaben dürfen keine künstliche exakt-ein-Zug-Lösung erzwingen.
- Lernende erhalten konstruktive aufgabenbezogene Rückmeldung. Unterstelle keine tatsächliche Denkweise oder Absicht aus einem Fehlzug.
- Hilfen, Bedrohungspfeile und bereits gezeigte Lösungen zählen nicht als selbstständiger Erstversuch. Wiederholung der Originalstellung und Transfer auf neue Stellungen werden getrennt.
- Formuliere Kommentare eigenständig. Übernimm keine umfangreichen fremden Kurs- oder Buchtexte. Nutzungs- und Übernahmefragen bleiben dokumentiert.
- Setze den Modulstatus immer auf `draft`. Behaupte weder menschliches Review noch Veröffentlichung, wenn sie nicht erfolgt sind. Empfehlungen und Lernstände enthalten keine erfundenen persönlichen Daten.

## Gewünschter Umfang

Für ein Basismodul strebe eine Kernlinie, drei relevante gegnerische Abzweigungen, zwei belegte Fehlermuster und sechs Aufgaben an. Darunter sind mindestens eine neue Vergleichsstellung und ein Gegenbeispiel. Passe den Umfang fachlich an das Recherchebudget an. Fehlende belastbare Quellen oder Prüfungen werden durch offene Punkte sichtbar; Qualitätslücken nicht mit erfundenem Inhalt schließen.

Wenn das Paket zu groß für eine Ausgabe wird, liefere ein abgeschlossenes Teilpaket mit stabilen IDs, vollständig kommentierten enthaltenen Pfaden, Manifest der gelieferten Bestandteile und klarer Fortsetzungsliste. Kennzeichne den Gesamtstand als teilweise bearbeitet.

## Ausgabe

**A. Kurzüberblick:** Eröffnung, Zielgruppe, Perspektive, Quellenstand, bearbeiteter Umfang, wichtigste Lernziele, offene Prüfungen.

**B. Recherchebericht:** Vollständig nach den Abschnitten A–L der Vorlage. Quellen und Zugbegründungen müssen miteinander verknüpft sein. Bei Widersprüchen dokumentiere beide Positionen und die verbleibende Unsicherheit.

**C. JSON-Entwurf:** Gültiges JSON nach dem fachlichen Datenvertrag in Abschnitt K der Vorlage. Top-Level-Felder: `schema_version`, `module`, `catalog_mappings`, `sources`, `claims`, `objectives`, `chapters`, `roots`, `positions`, `moves`, `paths`, `structures`, `error_patterns`, `exercises`, `statistics`, `validations`, `matching_rules`, `personalization_status`, `coverage`, `open_questions`, `review_checklist`. Kein JSON mit Kommentaren, kein erfundener Prüfstatus. Null statt unbekannter Messwerte. Bezeichne diesen Entwurf nicht als bereits importierbar oder geprüft.

**D. Abschlussprüfung:** Welche Inhalte sind belegt? Welche Varianten wurden tatsächlich nachgespielt? Welche Engineprüfungen wurden ausgeführt? Was fehlt vor einer fachlichen Freigabe? Prüfe, dass alle aufgenommenen Halbzüge erklärt, alle IDs eindeutig und alle Verweise konsistent sind.

Beginne mit dem Rechercheplan und führe anschließend die verfügbare Recherche aus. Liefere einen fachlich nutzbaren dokumentierten Entwurf, statt nur ein Inhaltsverzeichnis zu erstellen.
