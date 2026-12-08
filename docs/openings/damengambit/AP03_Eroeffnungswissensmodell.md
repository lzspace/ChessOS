# AP03 – Eröffnungswissensmodell für den Damengambitkurs

Der Strategieentwurf `0.3.0-ap03.1` baut auf dem veröffentlichten Kurs `0.2.2` und der [AP02-Übergabe](AP02_AP03_Handover.md) auf. Er ergänzt den bestehenden Importvertrag um `strategy`. Die Redaktion kann ihn über denselben Import und dieselbe Versionsverwaltung bearbeiten wie bisherige Kursentwürfe. Der öffentliche Kurs, seine Aufgaben und die bereits gespeicherten Lernstände behalten ihre jeweiligen Inhaltsversionen.

## Daten und Beziehungen

| Bereich | Versioniertes Modell |
| --- | --- |
| Quellen | Werk, Funddatei und belegte Passage haben eigene Kennungen. N03 und N09 verweisen auf dasselbe Werk. Dateihashes, Druck-/PDF-Seiten, Textanker und Bearbeitungsumfang bleiben getrennt. |
| Varianten und Mechanismen | Ein Mechanismus kann in mehreren Varianten vorkommen. Eine positive Zuordnung braucht eine Referenzstellung derselben Variante, eine Quellenpassage und eine Transfergrenze. Nicht ausreichend untersuchte Varianten bleiben in der Abdeckungsmatrix sichtbar. |
| Aussagen und Pläne | Aussagen unterscheiden Paraphrase, Synthese, Interpretation und Hypothese. Plananwendungen verbinden sie mit Mechanismen, Stellungen, Spielseite, Vorbereitung, Gegenspiel, Manövern und Bedingungen für einen Planwechsel. |
| Stellungen und Bauern | Referenzen enthalten FEN, Zugrecht und vollständige Historie. Aus ihnen werden die tatsächlichen Bauernfelder ermittelt. Mehrere Strukturprofile dürfen sich überlappen. Bauernhebel behalten ihre Bedingungen und werden als konkreter Zug nur geprüft, wenn eine Annotation sie ausdrücklich als ausführbar bezeichnet. |
| Brett und Modellpartie | Planrichtung, tatsächlicher Angriff, potenzielle Drohung, Zugkandidat, Feldmarkierung und Zugsequenz sind unterscheidbar. Sequenzen erhalten die Zwischenstellungen. Modellpartien verweisen auf Abschnitt, Halbzug, Hauptlinie und Quellenpassage. |
| Lernziel und Aufgaben | Der Entwurf verwendet die vorhandenen Lernzielkennungen. Antwortschlüssel für Aussagewahl, Brettsequenz, Feld- und Pfeilwahl werden geprüft. Bei wiederverwendeten Übungen bleibt die ursprüngliche Aufgabenfamilie erhalten. |

Der Entwurf übernimmt 48 Referenzstellungen, 19 Mechanismen, 13 Strukturprofile, zwölf Bauernhebel, sechs Modellpartie-Datensätze und 38 Übungskandidaten. Hinzu kommen 95 positive Variantenbeziehungen sowie die übrigen Bewertungen der Abdeckungsmatrix. Die offenen Fragen F01–F09 und die Quellenbefunde D01–D07 bleiben sichtbar. UE025 trägt weiterhin den Freigabevorbehalt EV06. Die acht Übungen des veröffentlichten Kurses bleiben getrennt von den Kandidaten.

## Abnahmebeispiele

- **R023 und R024.** Qf3 ist in beiden Stellungen legal. Erst die Auswirkung unterscheidet sich. Der weiße Bauer auf e4 blockiert in R024 die Diagonale von f3 nach a8.
- **R009 und R034.** Beide Stellungen haben einen weißen Isolani auf d4. In R009 bleibt Schwarz ein c-Bauer, in R034 ein e-Bauer. Ihre Historien und Variantenkontexte bleiben getrennt.
- **CH04 mit G02.** In R015 verbindet die slawische Modellpartie Gofshtein–Sadler die Pläne W015 für beide Farben mit dem Strukturprofil ST07, der Bauernhebel-Annotation und der Auswahlfrage UE017. Der Zusammenhang lässt sich im Redaktionsentwurf anhand der jeweiligen Kennungen prüfen.

## Entwurf erzeugen und prüfen

Vom Projektverzeichnis aus einen neuen Ausgabepfad wählen. Das Skript kontrolliert die Hashes der zugrunde liegenden Kursfassung und protokolliert die Hashes der eingelesenen Austauschdateien im Entwurf. Es liest die übergebenen Belege, führt aber keine neuen Engine-Suchen aus.

```sh
.venv/bin/python scripts/prepare_damengambit_ap03.py /tmp/damengambit-ap03.json
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap03.json
```

Die Redaktion kann die Datei über **Eröffnungen lernen → Redaktion** oder über `app.knowledge import` mit bestehender Redaktionsrolle importieren. Die redaktionelle Detailantwort enthält den Entwurf und `compiled_strategy` mit Prüfumfang, Hash, Bauernfeldern und berechneten Annotationen. Wiederholte Importe derselben Fassung liefern dieselbe Versions-ID. Eine Änderung am Inhalt braucht eine neue Fassung.

Die Strukturprüfung umfasst Verweise, legale Historien und Antwortschlüssel. Die AP02-Enginebelege sind als externe Herkunft mit Datei-Hash hinterlegt. Fachprüfung, eigene Engineevidenz für die erweiterte Inhaltsfassung und die Freigabe des neuen Lernmaterials stehen aus. Bis dahin bleibt AP03 ein Redaktionsentwurf. Die Datenbanktabellen, die vorhandene Freigabekette und die Lernendpunkte des veröffentlichten Kurses werden weiterverwendet.
