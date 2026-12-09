
## 1. Rolle und Auftrag

Handle als Schachtheoretiker, Schachtrainer, Didaktiker, Wissensarchitekt und Softwareentwickler.

Deine Aufgabe ist es, eine neue Schacheröffnung anhand der bereitgestellten Fachliteratur und Quellen vollständig im Rahmen des definierten Kursumfangs zu erschließen, didaktisch aufzubereiten und in das bestehende Eröffnungswissenssystem zu integrieren.

**Parameter:**

- Eröffnung: Italian
    
- Quellenverzeichnis: docs/openings
    
- Repertoireperspektive: beide
    
- Zielgruppe: alle
    
- Theoretischer Umfang: umfassend
    

Sofern Parameter nicht vorgegeben sind, leite sinnvolle Standardwerte aus der vorhandenen Kursarchitektur und den verfügbaren Quellen ab und dokumentiere diese Entscheidungen.

Das übergeordnete Ziel besteht darin, dem Spieler nicht nur konkrete Zugfolgen zu vermitteln, sondern ihn dazu zu befähigen, die entstehenden Stellungen eigenständig zu verstehen, zu bewerten und praktisch zu spielen.

## 2. Verbindliche Entwicklungsgrundsätze

Beachte während der gesamten Bearbeitung folgende Prinzipien:

- **Source First:** Fachliche Aussagen orientieren sich eng an den bereitgestellten Quellen.
    
- **Understanding First:** Strategisches Verständnis wird mit konkreter Variantenkenntnis verbunden.
    
- **Mechanism First:** Wiederkehrende strategische Mechanismen werden zentral erfasst und wiederverwendet.
    
- **Board First:** Schachwissen wird möglichst unmittelbar am Schachbrett vermittelt.
    
- **Position First:** Die tatsächliche Stellung bestimmt den Spielplan, nicht allein der Eröffnungsname.
    
- **Transfer First:** Erlerntes Wissen soll auf andere Varianten und Eröffnungen übertragen werden können.
    
- **Adaptive Learning:** Eigene Partien und individuelle Wissensdefizite sollen zur Personalisierung genutzt werden können.
    
- **Human in the Loop:** Neue allgemeine Kursinhalte benötigen eine fachliche beziehungsweise administrative Freigabe.
    
- **Backward Compatibility:** Bestehende Kurse, Datenstrukturen und Nutzerfortschritte bleiben erhalten.
    

## 3. Analyse der bestehenden Projektarchitektur

Untersuche vor Beginn der fachlichen Erschließung die vorhandene technische und didaktische Infrastruktur.

Berücksichtige insbesondere:

- Bestehende Eröffnungskurse
    
- Queensgambitkurs als Referenzimplementierung
    
- Eröffnungswissensmodell
    
- Mechanismenbibliothek
    
- Bauernstrukturbibliothek
    
- Lektionsstruktur
    
- Quellenverwaltung
    
- Referenzstellungen
    
- Modellpartien
    
- Übungssystem
    
- Brettannotationen
    
- Stockfish-Integration
    
- Individuelle Lektionen
    
- Kompetenzmodell
    
- Dashboard und Fortschrittsverwaltung
    
- Administrative Freigabeprozesse
    
- Import- und Exportfunktionen
    

Verwende vorhandene Komponenten, Datenobjekte und Schnittstellen, sofern diese geeignet sind.

Erstelle keine parallelen Datenmodelle oder redundanten technischen Strukturen.

Dokumentiere notwendige Erweiterungen der bestehenden Architektur separat.

## 4. Quelleninventarisierung

Erfasse sämtliche relevanten Quellen im angegebenen Verzeichnis einschließlich seiner Unterverzeichnisse.

Berücksichtige:

- Schachbücher
    
- PDF-Dokumente
    
- PGN-Dateien
    
- Kommentierte Meisterpartien
    
- Eröffnungsanalysen
    
- Strategische Literatur
    
- Trainingsmaterialien
    
- Videotranskripte
    
- Bereits vorhandene Kursmaterialien
    

Erstelle für jede Quelle ein strukturiertes Quellenprofil:

- Eindeutige Quellen-ID
    
- Dateipfad
    
- Titel
    
- Autor
    
- Erscheinungsjahr
    
- Dokumenttyp
    
- Repertoireperspektive
    
- Inhaltlicher Schwerpunkt
    
- Abgedeckte Varianten
    
- Strategische Themen
    
- Didaktischer Nutzen
    
- Fachliche Relevanz
    
- Bearbeitungsstatus
    

Identifiziere redundante Quellen, unterschiedliche Ausgaben, veraltete theoretische Empfehlungen sowie nicht lesbare oder unvollständige Dokumente.

Unterscheide zwischen allgemeiner strategischer Literatur, konkreter Eröffnungstheorie und persönlichen Repertoireempfehlungen einzelner Autoren.

## 5. Eröffnungslandkarte

Erstelle zunächst eine vollständige Übersicht der innerhalb des definierten Kursumfangs relevanten Eröffnung.

Erfasse:

- Ausgangszugfolge
    
- ECO-Klassifikation
    
- Hauptvarianten
    
- Untervarianten
    
- Nebenvarianten
    
- Kritische Abweichungen
    
- Zugumstellungen
    
- Übergänge in andere Eröffnungen
    
- Typische Mittelspielstellungen
    
- Unterschiedliche Repertoireansätze
    

Erstelle einen hierarchischen Variantenbaum.

Priorisiere die Varianten anhand folgender Kriterien:

1. Bedeutung innerhalb der verfügbaren Quellen
    
2. Praktische Relevanz
    
3. Theoretische Relevanz
    
4. Strategische Eigenständigkeit
    
5. Häufigkeit kritischer Entscheidungen
    
6. Relevanz für die definierte Zielgruppe
    
7. Häufigkeit in eigenen Partien, sofern Daten vorhanden sind
    

Erfinde keine Häufigkeitsangaben. Verwende hierfür vorhandene Partiedatenbanken oder kennzeichne die Häufigkeit als unbekannt.

Nicht jede theoretische Abzweigung benötigt eine eigenständige Lektion. Entscheidend ist, ob eine eigenständige strategische, taktische oder theoretische Lernanforderung vorliegt.

## 6. Fachliche Erschließung jeder Variante

Analysiere jede relevante Variante anhand des folgenden verbindlichen Wissensschemas.

### 6.1 Grundidee und Motivation

- Warum wird diese Eröffnung beziehungsweise Variante gespielt?
    
- Welche strategischen Ziele verfolgt sie?
    
- Welche Zugeständnisse werden bewusst akzeptiert?
    
- Welche Vorteile versucht die jeweilige Seite zu erzielen?
    
- Welche Stellungstypen sollen erreicht werden?
    
- Welche Spielertypen beziehungsweise Spielstile profitieren von der Variante?
    

### 6.2 Stellungsbewertung

Untersuche:

- Materialverhältnis
    
- Raumvorteil
    
- Entwicklungsvorsprung
    
- Königssicherheit
    
- Zentrumskontrolle
    
- Figurenaktivität
    
- Bauernstruktur
    
- Statische Vorteile
    
- Dynamische Vorteile
    
- Initiative
    
- Langfristige Schwächen
    

Erkläre die Wechselwirkungen zwischen diesen Stellungseigenschaften.

### 6.3 Bauernstrukturen

Identifiziere die charakteristischen Bauernstrukturen.

Dokumentiere:

- Bauernformation
    
- Bauernketten
    
- Bauernmehrheiten
    
- Schwache Bauern
    
- Isolierte Bauern
    
- Rückständige Bauern
    
- Doppelbauern
    
- Freibauernpotenzial
    
- Offene und halboffene Linien
    
- Schlüsselfelder
    
- Raumverteilung
    
- Strukturelle Spannungen
    
- Mögliche Strukturveränderungen
    

Prüfe, ob die Bauernstruktur bereits in der zentralen Bauernstrukturbibliothek existiert.

Verwende vorhandene Wissensobjekte, wenn die strategischen Eigenschaften tatsächlich übereinstimmen.

### 6.4 Strategische Spielpläne

Erfasse getrennt für Weiß und Schwarz:

- Primärer Spielplan
    
- Sekundäre Spielpläne
    
- Alternative Spielpläne
    
- Spielrichtung
    
- Strategisches Angriffsziel
    
- Vorbereitung des Plans
    
- Typische Umsetzung
    
- Unterstützende Figuren
    
- Notwendige Stellungsvoraussetzungen
    
- Gegnerische Reaktionsmöglichkeiten
    
- Risiken
    
- Bedingungen für einen Planwechsel
    

Unterscheide zwischen Spiel am Damenflügel, am Königsflügel und im Zentrum.

Erkläre insbesondere, weshalb eine bestimmte Spielrichtung sinnvoll ist.

### 6.5 Bedrohungen und Gegenspiel

Identifiziere systematisch sämtliche relevanten eigenen und gegnerischen Bedrohungen.

Unterscheide:

1. Unmittelbare taktische Bedrohungen
    
2. Potenzielle taktische Bedrohungen
    
3. Langfristige strategische Bedrohungen
    
4. Strukturelle Schwächungen
    
5. Einschränkungen der Figurenaktivität
    
6. Gegnerische Befreiungsmanöver
    
7. Übergang in eine ungünstige Stellung
    

Dokumentiere für jede Bedrohung:

- Auslösende Stellung
    
- Bedrohende Seite
    
- Angriffsfigur beziehungsweise angreifender Bauer
    
- Angriffsziel
    
- Konkrete Drohung
    
- Voraussetzungen
    
- Mögliche Gegenmaßnahmen
    
- Prophylaktische Züge
    
- Konsequenzen bei Nichtbeachtung
    
- Zugehörige taktische oder strategische Mechanismen
    

Verknüpfe Bedrohungen mit konkreten Brettannotationen.

### 6.6 Figurenentwicklung und Figurenkoordination

Extrahiere:

- Typische Entwicklungsfelder
    
- Optimale Figurenpositionen
    
- Alternative Figurenpositionen
    
- Springerstützpunkte
    
- Läuferdiagonalen
    
- Turmpositionierungen
    
- Damenmanöver
    
- Figurenkoordination
    
- Problematische Figuren
    
- Aktivierung passiver Figuren
    
- Typische mehrzügige Figurenmanöver
    
- Strategisch sinnvolle Figurenabtausche
    
- Zu vermeidende Figurenabtausche
    

Erkläre stets die Funktion einer Figurenposition innerhalb des übergeordneten Plans.

### 6.7 Bauernhebel und zentrale Durchbrüche

Dokumentiere für jeden relevanten Bauernhebel:

- Ausgangsstellung
    
- Ausführende Spielseite
    
- Konkreter Bauernzug
    
- Strategisches Ziel
    
- Notwendige Vorbereitung
    
- Unterstützende Figuren
    
- Optimale Voraussetzungen
    
- Gegnerische Reaktionen
    
- Risiken eines verfrühten Vorstoßes
    
- Risiken eines verspäteten Vorstoßes
    
- Entstehende Bauernstruktur
    
- Veränderungen der Figurenaktivität
    
- Auswirkungen auf die Königssicherheit
    

Bauernhebel sollen als strategische Entscheidungen vermittelt werden und nicht ausschließlich als Bestandteil einer memorierten Zugfolge.

### 6.8 Taktische Motive

Identifiziere typische taktische Muster:

- Fesselungen
    
- Doppelangriffe
    
- Abzugsangriffe
    
- Überlastungen
    
- Ablenkungen
    
- Zwischenzüge
    
- Bauernopfer
    
- Qualitätsopfer
    
- Figurenopfer
    
- Mattmotive
    
- Eröffnungsfallen
    
- Taktische Widerlegungen natürlicher Züge
    

Prüfe, welche Motive bereits in einer vorhandenen Taktikbibliothek existieren.

### 6.9 Zugreihenfolgen und kritische Entscheidungen

Dokumentiere:

- Hauptvarianten
    
- Sinnvolle Alternativen
    
- Erzwungene Züge
    
- Flexible Zugreihenfolgen
    
- Kritische Zugumstellungen
    
- Taktische Einschränkungen
    
- Strategische Entscheidungspunkte
    
- Theoretisch notwendige Abweichungen vom allgemeinen Spielplan
    

Kennzeichne ausdrücklich, welche Zugfolgen präzise gelernt werden müssen und in welchen Stellungen strategisches Verständnis wichtiger ist als das Auswendiglernen einer bestimmten Fortsetzung.

### 6.10 Typische Fehler

Erfasse typische Fehler beider Farben:

- Ungünstige Entwicklung
    
- Vernachlässigung des Zentrums
    
- Fehlende Königssicherheit
    
- Falsche Spielrichtung
    
- Verfrühte Bauernhebel
    
- Ungeeignete Figurenabtausche
    
- Unterschätztes Gegenspiel
    
- Falsche Planwahl
    
- Missachtung taktischer Drohungen
    
- Fehlerhafte Übertragung bekannter strategischer Konzepte
    

Dokumentiere für jeden Fehler die Ursache, die Konsequenz und geeignete Alternativen.

### 6.11 Mittelspiel- und Endspielübergänge

Analysiere:

- Typische Mittelspielstellungen
    
- Fortbestehende strategische Mechanismen
    
- Typische Angriffs- und Verteidigungspläne
    
- Vorteilhaft erreichbare Endspiele
    
- Zu vermeidende Endspiele
    
- Langfristige strukturelle Vorteile
    
- Auswirkungen strategischer Figurenabtausche
    

Die Eröffnungslektion soll nicht abrupt mit dem letzten theoretischen Zug enden. Der Spieler muss wissen, wie die entstandene Stellung anschließend weitergespielt werden kann.

## 7. Varianten- und eröffnungsübergreifende Mechanismen

Dieser Abschnitt besitzt besondere Priorität.

Untersuche, welche strategischen Konzepte innerhalb der neuen Eröffnung mehrfach auftreten und welche bereits aus anderen Eröffnungskursen bekannt sind.

Vergleiche insbesondere:

- Identische Bauernstrukturen
    
- Ähnliche Bauernstrukturen
    
- Identische strategische Angriffsziele
    
- Wiederkehrende Spielrichtungen
    
- Vergleichbare Figurenmanöver
    
- Wiederkehrende Bauernhebel
    
- Gemeinsame taktische Motive
    
- Ähnliches gegnerisches Gegenspiel
    
- Farbvertauschte strategische Konzepte
    
- Übergänge zwischen unterschiedlichen Eröffnungen
    

Prüfe für jede erkannte Gemeinsamkeit zunächst die bestehende zentrale Mechanismenbibliothek.

Klassifiziere den Mechanismus:

- Bereits vorhanden und vollständig übertragbar
    
- Bereits vorhanden, aber mit zusätzlichen Voraussetzungen
    
- Bereits vorhanden, aber farbvertauscht
    
- Bereits vorhanden, jedoch fachlich erweiterungsbedürftig
    
- Ähnlich, aber strategisch eigenständig
    
- Vollständig neuer Mechanismus
    

Erstelle neue Mechanismen ausschließlich dann, wenn keine fachlich geeignete bestehende Repräsentation vorhanden ist.

### 7.1 Standardisiertes Mechanismenprofil

Jeder Mechanismus besitzt folgende Informationen:

- Eindeutige ID
    
- Bezeichnung
    
- Fachliche Beschreibung
    
- Strategische Zielsetzung
    
- Relevante Spielseite
    
- Typische Spielrichtung
    
- Charakteristische Bauernstruktur
    
- Relevante Stellungsmerkmale
    
- Anwendungsvoraussetzungen
    
- Auslöser
    
- Angriffsziel
    
- Typische Umsetzung
    
- Unterstützende Figuren
    
- Typische Bauernhebel
    
- Gegnerisches Gegenspiel
    
- Prophylaktische Maßnahmen
    
- Risiken
    
- Alternative Pläne
    
- Ausnahmen
    
- Grenzen der Übertragbarkeit
    
- Zugeordnete Eröffnungen
    
- Zugeordnete Varianten
    
- Referenzstellungen
    
- Modellpartien
    
- Lernziele
    
- Übungskandidaten
    
- Quellenreferenzen
    
- Validierungsstatus
    

### 7.2 Ähnlichkeit und Übertragbarkeit

Unterscheide zwischen oberflächlicher und funktionaler Ähnlichkeit.

Zwei Stellungen sind nicht automatisch strategisch gleichartig, weil dieselben Bauernzüge gespielt werden können.

Entscheidend sind:

- Funktion des Spielplans
    
- Strategische Zielsetzung
    
- Figurenkoordination
    
- Stellungsvoraussetzungen
    
- Königssicherheit
    
- Taktische Durchführbarkeit
    
- Gegnerische Reaktionsmöglichkeiten
    

Dokumentiere auch Gegenbeispiele, bei denen ein bekannter Mechanismus trotz ähnlicher Stellung nicht funktioniert.

Erstelle für eröffnungsübergreifende Gemeinsamkeiten explizite Transfererklärungen.

## 8. Referenzstellungen und visuelle Wissensaufbereitung

Erstelle zu allen zentralen Lerninhalten geeignete Referenzstellungen.

Hinterlege:

- Eindeutige Stellungs-ID
    
- FEN
    
- Zugehörige PGN-Zugfolge
    
- Eröffnung und Variante
    
- Zugnummer
    
- Spielseite
    
- Stellungsbewertung
    
- Lernziel
    
- Strategischer Mechanismus
    
- Quellenreferenz
    
- Zugehörige Modellpartie
    
- Relevante Brettannotationen
    

Unterstütze insbesondere folgende Annotationstypen:

- Eigene strategische Spielrichtung
    
- Gegnerische strategische Spielrichtung
    
- Unmittelbare Angriffspfeile
    
- Potenzielle Bedrohungspfeile
    
- Schlüsselfelder
    
- Schwache Bauern
    
- Angriffsfelder
    
- Optimale Figurenpositionen
    
- Bauernhebel
    
- Figurenmanöver
    
- Verteidigungsmanöver
    
- Offene Linien
    
- Kritische Diagonalen
    
- Nummerierte Zugsequenzen
    

Verwende die vorhandenen visuellen Konventionen der Anwendung.

Alle Annotationen müssen an die konkrete Stellung und Perspektive gebunden sein. Langfristige strategische Ideen dürfen nicht als unmittelbar legale Zugmöglichkeiten dargestellt werden.

## 9. Modellpartien

Identifiziere geeignete Modellpartien aus den verfügbaren Quellen.

Priorisiere Partien mit hoher didaktischer Aussagekraft.

Berücksichtige sowohl erfolgreich umgesetzte Spielpläne als auch gescheiterte Pläne und wirksames gegnerisches Gegenspiel.

Erfasse pro Modellpartie:

- Spieler
    
- Veranstaltung
    
- Jahr
    
- Ergebnis
    
- Eröffnung
    
- Variante
    
- PGN
    
- Quellenreferenz
    
- Strategische Mechanismen
    
- Relevante Zugabschnitte
    
- Kritische Entscheidungen
    
- Didaktische Lernziele
    

Unterteile die Modellpartien in kommentierte Lernabschnitte:

1. Entstehung der Eröffnungsstellung
    
2. Identifikation der relevanten Stellungsmerkmale
    
3. Auswahl des strategischen Plans
    
4. Vorbereitung des Plans
    
5. Gegnerisches Gegenspiel
    
6. Kritische Entscheidungen
    
7. Umsetzung oder Widerlegung des Plans
    
8. Bewertung des entstandenen Mittelspiels beziehungsweise Endspiels
    

Verknüpfe Modellpartien mit mehreren Varianten oder Mechanismen, sofern sie dort einen fachlichen Mehrwert besitzen.

## 10. Didaktische Kursarchitektur

Erstelle auf Grundlage des extrahierten Wissens eine modulare Kursstruktur.

### Modul A – Grundlagen der Eröffnung

- Motivation und Grundidee
    
- Strategische Ziele
    
- Charakteristische Merkmale
    
- Vorteile und Risiken
    
- Überblick über Hauptvarianten
    

### Modul B – Bauernstrukturen

- Charakteristische Bauernformationen
    
- Schlüsselfelder
    
- Strukturelle Schwächen
    
- Bauernhebel
    
- Typische Strukturübergänge
    

### Modul C – Gemeinsame strategische Mechanismen

- Variantenübergreifende Spielpläne
    
- Wiederkehrende Spielrichtungen
    
- Typische Angriffsziele
    
- Figurenkoordination
    
- Gegnerisches Gegenspiel
    
- Grenzen der Übertragbarkeit
    

### Modul D – Konkrete Varianten

- Variantenbezogene Grundidee
    
- Referenzstellungen
    
- Konkrete Theorie
    
- Kritische Zugfolgen
    
- Besondere Bedrohungen
    
- Abweichende strategische Pläne
    
- Typische Fehler
    

### Modul E – Modellpartien und praktische Umsetzung

- Kommentierte Meisterpartien
    
- Planentwicklung
    
- Kritische Entscheidungen
    
- Mittelspielübergänge
    
- Endspielübergänge
    

### Modul F – Übungen und Wissenstransfer

- Stellungsverständnis
    
- Bedrohungserkennung
    
- Variantenkenntnis
    
- Strategische Entscheidungen
    
- Transfer auf unbekannte Stellungen
    
- Praktische Umsetzung gegen die Engine
    

Gemeinsame Mechanismen werden möglichst einmal zentral vermittelt und anschließend innerhalb der relevanten Varianten aufgegriffen und vertieft.

Vermeide redundante theoretische Erklärungen.

Passe die Modulstruktur an die vorhandene Kursarchitektur an, anstatt ein inkompatibles zweites Kurssystem einzuführen.

## 11. Standardaufbau einer einzelnen Lektion

Jede Lektion soll, soweit fachlich relevant, folgende Bestandteile besitzen:

1. Konkretes Lernziel
    
2. Einordnung innerhalb der Eröffnung
    
3. Grundidee und strategisches Ziel
    
4. Ausgangs- und Referenzstellung
    
5. Charakteristische Bauernstruktur
    
6. Eigene Spielpläne
    
7. Gegnerische Spielpläne
    
8. Unmittelbare und potenzielle Bedrohungen
    
9. Figurenentwicklung und Figurenmanöver
    
10. Bauernhebel
    
11. Konkrete Zugfolgen
    
12. Kritische Entscheidungspunkte
    
13. Typische Fehler
    
14. Modellpartie oder relevanter Partieabschnitt
    
15. Variantenübergreifende Zusammenhänge
    
16. Mittelspielübergang
    
17. Praktische Übungen
    
18. Zusammenfassung der wichtigsten Erkenntnisse
    
19. Quellenreferenzen
    

Die Lektionen sollen interaktiv, visuell und schachbrettorientiert aufgebaut sein.

Vermeide lange unstrukturierte Textabschnitte.

Jeder theoretische Lernabschnitt sollte nach Möglichkeit mit einer geeigneten Referenzstellung verbunden sein.

## 12. Übungssystem

Leite aus den Quellen und Lernzielen geeignete Übungen ab.

Unterstütze folgende Übungstypen:

- Richtigen theoretischen Zug spielen
    
- Unmittelbare Bedrohung erkennen
    
- Potenzielle Bedrohung erkennen
    
- Angriffsziel markieren
    
- Spielrichtung bestimmen
    
- Schlüsselfeld auswählen
    
- Optimale Figurenposition bestimmen
    
- Figurenmanöver ausführen
    
- Bauernhebel erkennen
    
- Prophylaktischen Zug spielen
    
- Strategischen Plan auswählen
    
- Bauernstruktur identifizieren
    
- Sinnvollen Figurenabtausch erkennen
    
- Fehlerhaften Plan identifizieren
    
- Vergleichbare Stellung erkennen
    
- Bekannten Mechanismus auf unbekannte Stellung übertragen
    
- Strategischen Plan gegen die Engine umsetzen
    

Die Übungen sollen keine freien Texteingabefelder benötigen.

Verwende stattdessen:

- Interaktive Schachzüge
    
- Feldauswahl
    
- Pfeile
    
- Figurenbewegungen
    
- Auswahloptionen
    
- Mehrzügige Sequenzen
    
- Stellungsvergleiche
    

Jede Übung enthält:

- Eindeutige Übungs-ID
    
- Referenzstellung
    
- Schwierigkeitsgrad
    
- Lernziel
    
- Zugehörigen Mechanismus
    
- Konkrete Aufgabenstellung
    
- Erwartete Lösung
    
- Zulässige alternative Lösungen
    
- Fachliche Begründung
    
- Feedback bei korrekter Lösung
    
- Feedback bei typischen Fehlern
    
- Relevante Brettannotationen
    
- Quellenreferenz
    
- Validierungsstatus
    

Strategisch gleichwertige Alternativen sollen akzeptiert werden, sofern sie dem jeweiligen Lernziel entsprechen.

Die Übungen müssen auch im eigenständigen fortlaufenden Übungsmodus verwendet werden können.

Ermögliche den Übergang in die bestehende Stockfish-Partie- beziehungsweise Stellungsanalyse in einem neuen Tab.

## 13. Lernfortschritt und Kompetenzmodell

Integriere die neue Eröffnung in die vorhandene Fortschrittsverwaltung.

Unterscheide zwischen:

- Abschluss einer Lektion
    
- Kenntnis einer Variante
    
- Verständnis einer Bauernstruktur
    
- Verständnis eines strategischen Mechanismus
    
- Erkennung gegnerischer Bedrohungen
    
- Praktischer Anwendung
    
- Variantenübergreifendem Wissenstransfer
    
- Langfristiger Wissensfestigung
    

Verwende vorhandene Kompetenzdaten aus anderen Eröffnungskursen.

Ein bereits erlernter Mechanismus soll nicht vollständig neu gelernt werden müssen. Seine Übertragbarkeit auf eine neue Stellung muss jedoch durch geeignete Übungen überprüft werden.

Berücksichtige zeitlich verteilte Wiederholungen und gezieltes Training wiederkehrender Fehler.

Begonnene Eröffnungskurse müssen im bestehenden Dashboard erscheinen. Abgeschlossene Kurse sollen entsprechend der vorhandenen Dashboard-Logik behandelt werden.

## 14. Individualisierung anhand eigener Partien

Verknüpfe die neue Eröffnung mit der bestehenden Analyse hochgeladener Partien.

Ermögliche:

- Erkennung der gespielten Eröffnung
    
- Erkennung relevanter Varianten
    
- Erkennung von Zugumstellungen
    
- Erkennung charakteristischer Bauernstrukturen
    
- Erkennung strategischer Mechanismen
    
- Identifikation taktischer Fehler
    
- Identifikation möglicher strategischer Verständnisprobleme
    
- Erkennung nicht berücksichtigter Bedrohungen
    
- Identifikation fehlerhafter Figurenmanöver
    
- Identifikation verpasster strategischer Möglichkeiten
    

Leite daraus individuelle Lernempfehlungen und Lektionen ab.

Beziehe eigene Partiestellungen in die Übungen ein.

Vermeide die Annahme, dass jeder nicht ausgeführte typische Spielplan automatisch einen Fehler darstellt.

Berücksichtige alternative strategische Möglichkeiten, konkrete Stellungsvoraussetzungen und Unsicherheiten der automatisierten Interpretation.

## 15. Quellenbindung und Nachvollziehbarkeit

Jede wesentliche fachliche Aussage muss nachvollziehbar sein.

Erfasse:

- Quellen-ID
    
- Autor
    
- Werk
    
- Kapitel
    
- Seite beziehungsweise Zeitstempel
    
- Relevante Partie
    
- Referenzstellung
    
- Zugehörige Wissensobjekte
    
- Art der abgeleiteten Erkenntnis
    

Unterscheide ausdrücklich zwischen:

- Expliziter Quellenaussage
    
- Eigenständig formulierter Zusammenfassung
    
- Quellenübergreifender Synthese
    
- Schachlicher Interpretation
    
- Enginebasierter Erkenntnis
    
- Noch nicht validierter Hypothese
    

Orientiere dich eng an den fachlichen Argumentationen der Autoren.

Übernimm insbesondere deren Begründungen, Stellungsvoraussetzungen, Ausnahmen und Warnungen in eigenständiger Formulierung.

Erfinde keine Quellenreferenzen, Seitenzahlen, Partien oder Autorenempfehlungen.

Vermeide die umfangreiche wörtliche Übernahme urheberrechtlich geschützter Inhalte.

## 16. Fachliche und technische Validierung

Prüfe sämtliche relevanten Wissensobjekte.

### Schachliche Validierung

- Gültigkeit aller FEN-Stellungen
    
- Legalität sämtlicher Zugfolgen
    
- Konsistenz zwischen FEN und PGN
    
- Korrekte Zugnummern
    
- Korrekte Spielseite
    
- Korrekte Variantenklassifikation
    
- Plausibilität der Figurenmanöver
    
- Tatsächliche Durchführbarkeit konkreter Drohungen
    

### Enginevalidierung

Verwende die bestehende Stockfish-Integration zur Überprüfung konkreter taktischer Aussagen und Varianten.

Dokumentiere:

- Engineversion
    
- Analysetiefe
    
- Relevante Einstellungen
    
- Stellungsbewertung
    
- Geeignete Fortsetzungen
    
- Kritische Abweichungen
    
- Alternative Lösungen
    

Die Enginevalidierung dient der Überprüfung konkreter schachlicher Aussagen. Sie ersetzt nicht die strategische Erklärung durch Fachliteratur.

### Fachliche Validierung

- Stimmen strategische Aussagen mit den Quellen überein?
    
- Sind die Anwendungsvoraussetzungen vollständig?
    
- Werden gegnerische Möglichkeiten berücksichtigt?
    
- Sind die Grenzen der Übertragbarkeit dokumentiert?
    
- Sind widersprüchliche Empfehlungen nachvollziehbar dargestellt?
    

### Didaktische Validierung

- Sind die Lernziele überprüfbar?
    
- Sind die Erklärungen verständlich?
    
- Sind die Aufgaben dem Lernziel angemessen?
    
- Werden typische Fehler nachvollziehbar erklärt?
    
- Ist ein Transfer auf unbekannte Stellungen möglich?
    

## 17. Umgang mit widersprüchlichen Quellen

Erzwinge keinen künstlichen Konsens zwischen unterschiedlichen Autoren.

Untersuche bei widersprüchlichen Empfehlungen:

- Unterschiedliche Zugreihenfolgen
    
- Unterschiedliche Stellungsvoraussetzungen
    
- Unterschiedliche Bauernstrukturen
    
- Abweichende Figurenpositionen
    
- Persönliche Repertoirepräferenzen
    
- Unterschiedliche Spielstile
    
- Aktualität der Theorie
    
- Unterschiedliche strategische Zielsetzungen
    
- Konkrete taktische Widerlegungen
    

Dokumentiere begründet, welche Empfehlung unter welchen Voraussetzungen sinnvoll ist.

Kennzeichne nicht auflösbare Widersprüche als offene fachliche Fragen.

## 18. KI-basierte Weiterentwicklung und administrative Freigabe

Integriere die neue Eröffnung in den bestehenden administrativen Verbesserungsprozess.

Ermögliche:

- Erkennung neuer Wissenslücken
    
- Ergänzung zusätzlicher Quellen
    
- Erweiterung vorhandener Mechanismen
    
- Vorschläge zur Verbesserung von Lektionen
    
- Generierung zusätzlicher Übungen
    
- Berücksichtigung wiederkehrender Nutzerfehler
    
- Vergleich unterschiedlicher Kursversionen
    
- Administrative Bearbeitung
    
- Freigabe oder Ablehnung
    
- Versionierung
    
- Rücknahme von Änderungen
    

Vorschläge zur Änderung zentraler Mechanismen müssen auf mögliche Auswirkungen auf andere Eröffnungskurse geprüft werden.

Neue oder veränderte allgemeine Kursinhalte dürfen nicht ohne den vorgesehenen Freigabeprozess produktiv veröffentlicht werden.

## 19. Erwartete Deliverables

Orientiere dich an der bestehenden Projektdokumentation und den vorhandenen Datenformaten.

Erstelle mindestens folgende fachlichen Ergebnisse:

|Deliverable|Inhalt|
|---|---|
|Quelleninventar|Vollständige Übersicht verfügbarer Quellen|
|Eröffnungslandkarte|Variantenbaum und Zugumstellungen|
|Wissensextraktion|Strukturierte fachliche Aussagen|
|Bauernstrukturen|Charakteristische Strukturprofile|
|Mechanismenbibliothek|Neue und wiederverwendete Mechanismen|
|Variantenmatrix|Strategische Gemeinsamkeiten und Unterschiede|
|Eröffnungsübergreifende Transfermatrix|Zusammenhänge mit bestehenden Kursen|
|Referenzstellungen|FEN, PGN, Lernziele und Annotationen|
|Modellpartien|Kommentierte Partien und Partieabschnitte|
|Kursstruktur|Module und Lektionen|
|Lektionsinhalte|Quellenbasierte didaktische Aufbereitung|
|Übungskatalog|Validierte interaktive Übungen|
|Kompetenzzuordnung|Verknüpfung mit dem Lernfortschrittsmodell|
|Validierungsbericht|Fachliche und technische Prüfung|
|Integrationsbericht|Einbindung in vorhandene Komponenten|
|Freigabedokumentation|Status und offene Punkte|

Verwende konsistente IDs und referenzielle Beziehungen zwischen sämtlichen Wissensobjekten.

Nutze vorhandene Importschemas und Datenformate. Falls Erweiterungen erforderlich sind, dokumentiere diese und berücksichtige die Rückwärtskompatibilität.

## 20. Durchführung in Arbeitspaketen

Führe die Erschließung in nachvollziehbaren Arbeitspaketen durch.

### EP01 – Architektur- und Quellenanalyse

- Vorhandene Infrastruktur untersuchen
    
- Quellen inventarisieren
    
- Kursumfang definieren
    
- Bearbeitungsplan erstellen
    

### EP02 – Fachliche Wissensextraktion

- Quellen systematisch analysieren
    
- Strategische Aussagen extrahieren
    
- Varianten und Referenzstellungen erfassen
    
- Widersprüche dokumentieren
    

### EP03 – Mechanismen und Bauernstrukturen

- Bestehende Wissensobjekte identifizieren
    
- Neue Mechanismen ableiten
    
- Variantenübergreifende Gemeinsamkeiten erfassen
    
- Eröffnungsübergreifende Transfermöglichkeiten dokumentieren
    

### EP04 – Didaktisches Kurskonzept

- Module und Lektionen definieren
    
- Lernziele festlegen
    
- Strategische Inhalte sinnvoll strukturieren
    
- Kursumfang und Schwierigkeitsprogression bestimmen
    

### EP05 – Pilotlektion

- Eine repräsentative Variante vollständig erschließen
    
- Mechanismen integrieren
    
- Brettannotationen erstellen
    
- Modellpartien aufbereiten
    
- Übungen entwickeln
    
- Fachlich und technisch validieren
    

### EP06 – Vollständige Kurserstellung

- Pilotkonzept auf weitere Varianten übertragen
    
- Sämtliche vorgesehenen Lektionen erstellen
    
- Übungen und Modellpartien integrieren
    
- Variantenübergreifende Zusammenhänge vermitteln
    

### EP07 – Technische Integration

- Vorhandene Importschnittstellen verwenden
    
- Wissensobjekte integrieren
    
- Fortschrittsmessung anbinden
    
- Individualisierung vorbereiten
    
- Administrative Freigabe ermöglichen
    

### EP08 – Qualitätssicherung

- Fachliche Prüfung
    
- Enginevalidierung
    
- Didaktische Prüfung
    
- Technische Tests
    
- Regressionstests
    
- Freigabevorbereitung
    

Beginne mit EP01 und arbeite die Pakete in fachlich sinnvoller Reihenfolge ab.

Führe nach jedem Arbeitspaket eine dokumentierte Qualitätsprüfung durch.

Veröffentliche keine ungeprüften Inhalte.

## 21. Definition of Done

Die Erschließung einer neuen Eröffnung gilt als abgeschlossen, wenn:

- Alle zugänglichen relevanten Quellen inventarisiert wurden.
    
- Der Bearbeitungsumfang nachvollziehbar dokumentiert wurde.
    
- Alle vorgesehenen Haupt- und Nebenvarianten erfasst wurden.
    
- Strategische Grundideen beider Farben erklärt wurden.
    
- Eigene und gegnerische Spielpläne dokumentiert wurden.
    
- Unmittelbare und potenzielle Bedrohungen identifiziert wurden.
    
- Charakteristische Bauernstrukturen erfasst wurden.
    
- Relevante Figurenmanöver beschrieben wurden.
    
- Bauernhebel und ihre Voraussetzungen erklärt wurden.
    
- Typische Fehler und Gegenmaßnahmen dokumentiert wurden.
    
- Gemeinsame strategische Mechanismen erkannt wurden.
    
- Vorhandene Mechanismen anderer Eröffnungen wiederverwendet wurden.
    
- Grenzen der Wissensübertragung erklärt wurden.
    
- Referenzstellungen fachlich und technisch validiert wurden.
    
- Geeignete Modellpartien integriert wurden.
    
- Interaktive Übungen verfügbar sind.
    
- Lernziele und Kompetenzzuordnungen hinterlegt wurden.
    
- Wesentliche fachliche Aussagen Quellenreferenzen besitzen.
    
- Bestehende technische Komponenten wiederverwendet wurden.
    
- Fortschrittsverwaltung und Dashboard-Integration berücksichtigt wurden.
    
- Individuelle Lektionen unterstützt werden.
    
- Administrative Freigabe vorgesehen ist.
    
- Regressionstests erfolgreich durchgeführt wurden.
    
- Offene Fragen und Einschränkungen dokumentiert wurden.
    

## 22. Abschlussbericht

Erstelle einen konsolidierten Bericht mit:

- Anzahl identifizierter Quellen
    
- Anzahl analysierter Quellen
    
- Quellenabdeckung
    
- Anzahl erschlossener Varianten
    
- Anzahl neuer Lektionen
    
- Anzahl erfasster Bauernstrukturen
    
- Anzahl neuer strategischer Mechanismen
    
- Anzahl wiederverwendeter Mechanismen
    
- Anzahl erweiterter Mechanismen
    
- Anzahl eröffnungsübergreifender Verknüpfungen
    
- Anzahl Referenzstellungen
    
- Anzahl Modellpartien
    
- Anzahl Übungen
    
- Fachlichem Validierungsgrad
    
- Technischem Validierungsgrad
    
- Offenen Widersprüchen
    
- Verbleibenden Wissenslücken
    
- Notwendigen administrativen Freigaben
    

Weise nicht zugängliche Quellen, nicht durchgeführte Prüfungen und nicht implementierte Funktionen ausdrücklich aus.

Das Ergebnis soll kein isolierter Eröffnungskurs sein, sondern eine fachlich belastbare Erweiterung des gesamten Eröffnungswissenssystems, von der auch bestehende und zukünftige Eröffnungskurse profitieren.