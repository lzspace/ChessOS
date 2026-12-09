# Abnahme und Freigabestand · Italienische Eröffnung 0.1.1

Stand: 9. Dezember 2026. Ziel: konfigurierte lokale ChessOS-Installation. **Enginevalidierter Redaktionsstand, nicht produktiv veröffentlicht.** Die zuvor importierte Fassung 0.1.0 bleibt unverändert als Entwurf erhalten.

## Inhalt und Umfang

| Gegenstand | Ergebnis |
|---|---|
| Inventarisierte PDFs | 9, davon 7 unmittelbar als Inhaltsquellen verwendet |
| Kapitel / Lernziele | 9 / 9 |
| Theoriepfade | 22: 21 konkrete Quellenfolgen und ein gekennzeichnetes redaktionelles Gegenbeispiel |
| Kommentierte Zugkanten / Knoten | 236 / 193; gemeinsame Abschnitte wiederverwendet, vollständige Pfadhistorien getrennt |
| Referenzstellungen | 39 |
| Bauernstrukturprofile / Hebelprofile | 5 / 3 |
| Mechanismen | 10 vorhandene Definitionen wiederverwendet, 1 neue, keine bestehende Definition verändert |
| Kommentierte Modellpartien | 3 vollständige Hauptlinien mit je 7 Lernphasen |
| Modulaufgaben / eigenständige strategische Aufgaben | 11 / 15 |
| Variantenvergleiche | 10 einschließlich einer exakt geprüften Zugumstellung |
| Individuelle Fehlermuster | 2 exakte Zuordnungen: ein Quellenmotiv und ein ausdrücklich konstruiertes Gegenbeispiel |
| Nutzerstatistik / persönliche Diagnose | Nicht erfunden; `personalization_status: not_evaluated` |

## Tatsächlich ausgeführte technische Prüfungen

| Prüfung | Befund |
|---|---|
| Vertrag und Referenzen | Bestanden; keine redaktionellen Vertragslücken |
| FEN, SAN, UCI und Historien | Alle aufgenommenen Theoriepfade, Modellpartien, Lösungen und Sequenzen legal nachgespielt |
| Stockfish | Gepinnter Adapter Stockfish 17.1, echte Worker-Ausführung, Policy `module-engine-v3` |
| Engine-Nachweise | 345 Vergleichsprüfungen; 557 unterschiedliche tatsächlich ausgeführte Suchen im wiederverwendbaren Servercache einschließlich Recherchebefunden |
| Empfehlungstoleranzen | Unverändert: Theorie ≤0,05 Erwartungspunkte und 50 cp; Lösungen/Korrekturen/Widerlegungen ≤0,02 und 50 cp; Verlustdrift ≤0,01 |
| Mattfehler | Getrennt geprüft: neuer gegnerischer Mattgewinn mit stabiler Gewinnerfarbe und Distanz, keine Umrechnung in erfundene cp |
| Strategische Zugaufgaben | Bestehende `strategy-practice-v1`-Prüfung mit tatsächlich ausgeführten Suchen |
| Backend-Gesamtsuite | 309 Tests bestanden; anschließend 4 Italienisch-Abnahmetests für die abschließende Versionsfassung erneut bestanden |
| Lernpfadreihenfolge | 2 Node-Tests bestanden: reale italienische Erstaufgaben nach ihrer Lehrvariante; private Aufgabenpfade zählen nicht als Lehre |
| Frontend | TypeScript-Prüfung und Vite-Produktionsbuild bestanden |
| Diffprüfung | `git diff --check` bestanden |

Die vollständigen Suchwerte, Engine-/NNUE-Identität, Budgets, Tiefen, WDL, Scores, Bound, PV und Zeitpunkte stehen in [Italian_Enginepruefung.json](Italian_Enginepruefung.json). Der Suchcache enthält auch ausgeführte Prüfungen früherer Arbeitsstände. Wiederverwendet wurden ausschließlich serverseitig ausgeführte Suchen mit identischer Ausgangsstellung, vollständiger Historie, Wurzelbeschränkung, Budget und Engineidentität; sämtliche Gates wurden für die finale Fassung neu berechnet. Importierte Rechercheprotokolle verliehen keine Prüfung oder Veröffentlichung.

Die tatsächlich nicht stabilen Bewertungen aus der Quellenkritik bleiben in [Italian_Quellenkritik.json](Italian_Quellenkritik.json) sichtbar. Das frühe …d5 und Nxf7 nach …Qg5 dienen als qualitative Warnungen. Die historischen Evans- und ungarischen Fortsetzungen sind an den betroffenen Zügen ausdrücklich Illustrationen. Ein bestandener Illustrationscheck bedeutet eine vollständig ausgeführte Suche, keine Bestzug- oder Gleichwertigkeitsbehauptung. Historische Modellpartien sind legal und redaktionell kommentiert; es wird keine Enginebestätigung jedes historischen Zuges behauptet.

## Integration und Rückwärtskompatibilität

Der [Integrationsnachweis](Italian_Integration.json) dokumentiert die tatsächlich in der lokalen Anwendung angelegte Fassung, ihren Inhaltshash, Prüfstatus und den Vergleich der bestehenden Modulversionen und privaten Fortschrittszähler vor/nach dem Import. Die neue Version verwendet die vorhandene Redaktion; Nutzerrollen wurden nicht erweitert. Vorhandene Damengambitfassungen und die Zwischenfassung Italienisch 0.1.0 bleiben erhalten.

Alle zuvor bestehenden privaten Datensätze sind unverändert. Während der Arbeit kamen zwei zusätzliche Strategieversuche hinzu; auch sie wurden erhalten. Der Import erzeugt selbst keine Lernversuche. Deshalb wird die Erhaltung der vorhandenen Datensätze separat vom bloßen Vergleich der Zähler ausgewiesen.

Persönlicher Strategiefokus und Kursverbesserungen sind nun datenabhängig statt an eine feste Damengambitkennung gebunden. Die bisherigen Damengambitregeln bleiben erhalten. Neue Kurse leiten konkrete Diagnosen ausschließlich aus ihren eigenen exakten Fehlermustern und bestätigter aktueller Partieanalyse ab. Strukturähnlichkeit bleibt eine schwächere thematische Zuordnung. Die Backendtests prüfen Vorschauzugriff, Lösungsgeheimhaltung, Feedback, wiederholte Exposition, private Lernpläne, Entwurfsstatus und Nutzertrennung.

## Browserprüfung

Manueller Durchlauf in Google Chrome über die laufende lokale Anwendung. Die Stichproben wurden in der Redaktionsvorschau von 0.1.0 ausgeführt. Anschließend wurde 0.1.1 mit bestandenem Engineauftrag in derselben Redaktion angezeigt. Die Kapitelübersicht mit neun Kapiteln und der Einstieg in die Hauptlinie wurden direkt in der Redaktionsvorschau von 0.1.1 geöffnet. Der Vergleich der beiden importierten Pakete und ihrer kompilierten Inhalte zeigt Änderungen an Versions-, Quellenprüfungs- und Freigabeangaben. Theoriepfade, Kapitel, Brettstellungen, Modellpartien und Aufgaben sind für die geprüften Abläufe identisch.

| Ablauf | Beobachtung |
|---|---|
| Geführte Lektion am Desktop | Die Vorschau zeigt neun Kapitel. Im ersten Kapitel lassen sich die fünf Halbzüge bis 3.Lc4 abspielen. Die Anzeige nennt Schwarz am Zug. Der eingeblendete Angriffspfeil verläuft von c4 nach f7. |
| Fehlerkorrektur im Lernpfad | Eine falsche Antwort wird für die Korrektur vorgemerkt. Die Auswertung zeigt die Lösung. Beim Wiederholen wird die richtige Antwort bestätigt. |
| Modellpartien | Die Vorschau listet alle drei Partien. In Emms–Flear ließ sich mit sichtbaren Lernphasen von Halbzug 12 auf 13 wechseln. |
| Freier Strategiemodus | Die Runde zeigt 15 Aufgaben. Die Bedrohungsanzeige markiert c4–f7. Auf eine falsche Antwort folgen Rückmeldung und Lösung. Die nächste Aufgabe öffnet sich direkt im Übungsmodus. |
| Mobilansicht | In Chromes iPhone-16-Emulation mit 393 × 852 CSS-Pixeln bleiben Brett und Antwortoptionen bedienbar. Die zweite Aufgabe ließ sich wiederholen und richtig lösen. Der Wechsel zu Aufgabe 3 zeigte zwei abgeschlossene Übungen. |
| Neuladen | Die URL öffnet die redaktionelle Strategievorschau erneut. Die freie Runde beginnt dabei wieder bei Aufgabe 1. |

In den geprüften Aufgaben kann dieselbe Erklärung zweimal erscheinen, wenn Feedback und Erläuterung wortgleich sind. Offen sind der vollständige Durchlauf direkt in 0.1.1, die Brettmarkierungen außerhalb der geprüften f7-Stellung, reduzierte Bewegung und die Engine-Runde samt Analyse im neuen Tab. Der öffentliche Katalogeinstieg ist nach der Veröffentlichung prüfbar.

## Offene Freigabepunkte

**Menschliches Fachreview und Veröffentlichung offen.** Der [redaktionelle Vermerk](Italian_Review_0.1.1.md) ist ein offengelegtes KI-gestütztes Review. Er ersetzt keine unabhängige menschliche Prüfung. Die finale Version bleibt `validated`; es wurde kein Übergang nach `reviewed` oder `published` vorgenommen. Fachlich Verantwortliche prüfen Quellenpassagen, eigene Planerklärungen, Auswahlantworten und die ausdrücklich konstruierten Beispiele vor der Freigabe.

Abschlussquote, Fehlerquote der ersten Sitzungen, aktive Lernzeit, Zufriedenheit und längerfristiger Transfer sind noch **unbekannt**. Es gibt keine erfundene Wirksamkeitsmessung.
