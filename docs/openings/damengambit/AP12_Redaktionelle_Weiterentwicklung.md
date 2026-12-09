# AP12 – KI-gestützte Kursredaktion

Unter **Eröffnungen lernen → Redaktion → Kursverbesserungen** lassen sich für einen importierten Damengambitentwurf ein Kapitel, ein Abschnitt und ein Mechanismus auswählen. Ein Vorschlag kann den Abschnitt präzisieren und bis zu zwei strategische Übungen aus belegten Referenzstellungen ergänzen. Die Redaktion kann Vorschläge auch manuell anlegen.

## Datengrundlage

Die Redaktion und der Modelldienst erhalten den bestehenden Abschnitt, die zugehörigen Quellen, Referenzstellungen, Lernziele, verknüpfte Modellpartien und den bisherigen Übungsumfang. Ein zusätzlicher Quellenhinweis enthält Werk, Autor, Ausgabe, Fundstelle und eine redaktionelle Zusammenfassung. Der Vorschlag erläutert, wie dieser Hinweis zur bisherigen Darstellung passt, und ordnet die verwendeten Fundstellen dem neuen Abschnitt zu.

- **AP10** fasst abgeschlossene Versuche der letzten 90 Tage zusammen. Fehler, beanspruchte Hilfen und bei den Aufgaben zum Mechanismus erreichte Stufen liefern Hinweise für die Auswahl.
- **AP11** zählt Lernende mit bestätigten Fehlerbefunden aus dem letzten strategischen Lernplan. Die zusammengefassten Belege werden gegen die aktuelle Partie und ihren Analyselauf geprüft.
- Jede ausgegebene Gruppenkennzahl umfasst mindestens drei unterschiedliche Lernende. Redaktionsversuche bleiben außerhalb dieser Auswertung. Der Modelldienst bekommt ausschließlich aggregierte Lernsignale und den redaktionellen Quellenkontext.

## Prüfung und Freigabe

Der Vorher-nachher-Vergleich zeigt den Abschnittstext, die Begründung, die Fundstellen mit redaktioneller Zusammenfassung und das Brett zu jeder neuen Übung. Die Anwendung prüft Referenzen, Quellenkennungen, Antwortschlüssel und Zuglegalität gegen das vorhandene Kursmodell. Neue Zuglösungen brauchen zusätzlich zwei vollständige Stockfish-Vergleiche mit 100.000 und 500.000 Knoten. Die Belege enthalten die geprüften Züge, Suchbudgets und Bewertungsdifferenzen. Ein verpasstes eigenes oder zugelassenes gegnerisches Zwangsmatt sperrt die Freigabe auch bei sehr kleiner Differenz in den Erwartungspunkten. Die Redaktion prüft die Bedeutung strategischer Aussagen und der Antwortoptionen fachlich.

Jede Bearbeitung erzeugt eine Vorschlagsrevision. Die Versionshistorie zeigt zu jeder auswählbaren Revision ihren eigenen Prüfstand. Der Entscheidungsvermerk, die Fachbestätigung und die geprüfte Revision sind Voraussetzung für **Als Entwurf freigeben**. Offene Vorschläge mit älteren Zugprüfbelegen brauchen eine erneute Stockfish-Prüfung. Die Freigabe speichert die Bestätigung und den Prüfstand der angenommenen Revision. **Vorschlag ablehnen** hält die Entscheidung und ihre Begründung ebenfalls fest.

Eine Freigabe erzeugt eine neue, unveränderliche Inhaltsfassung im Status **Entwurf**. Die Versionshistorie hält Ausgangsfassung, Änderungsvermerke, revidierte Texte, Prüfbelege und Ergebnis fest. Über **Vorgängerinhalt wiederherstellen** lässt sich der Inhalt der vorherigen Fassung als weiterer Entwurf übernehmen. Die bisherigen Versionen und ihre Lernstände bleiben nachvollziehbar. Die Veröffentlichung erfolgt über die eigenständige Kursfreigabekette.

## Betrieb

Migration `0013` ergänzt die Vorschlagshistorie. Bereits importierte AP09-Entwürfe können als Ausgangspunkt dienen.

Für echte KI-Vorschläge liest der API-Prozess `OPENAI_API_KEY` und optional `CHESSOS_EDITORIAL_MODEL` aus seiner Umgebung. Standardmodell ist `gpt-4.1-mini`. Die Verbindung nutzt `api.openai.com` und deaktiviert die Speicherung des Requests beim Responses-Endpunkt mit `store: false`. In Umgebungen mit eingeschränktem Netzwerk muss der Host für den API-Prozess erreichbar sein. Die manuelle Redaktion, Stockfish-Prüfung, Freigabe und Wiederherstellung stehen auch ohne Modellkonfiguration bereit.
