# AP05 – Überarbeitete Damengambit-Lektionen

Der Kursentwurf `0.3.0-ap05.1` erweitert die sechs vorhandenen Kapitel von `0.2.2` mit [AP02-Stellungsbelegen](AP02_Lektionserweiterungen.md) und Kennungen der [AP04-Mechanismenbibliothek](AP04_Mechanismenbibliothek.md). Jede Lektion führt von der Grundidee über Bauernstruktur, Pläne, Gegenspiel, Entwicklung und Bauernhebel zu Theorie, typischen Fehlern, Modellpartien, gemeinsamen Mechanismen und einer Übung. Die bisherigen Theoriepfade und Aufgaben sind in der neuen Fassung weiter enthalten.

| Lektion | Zentrale Überarbeitung | Ergänzte Aussagewahl |
| --- | --- | --- |
| CH01 · Zentrum und Varianten | Vier schwarze Antworten nach Zentralfunktion und Läuferentwicklung unterscheiden. Relative Fesselung und Zwischenschach begrenzen die Entwicklungsregeln. | UE001 · Wirkung von …c6 und …e6 auf den Läufer c8 |
| CH02 · Karlsbader Struktur | Nf3 und Ne2 als bedingte Alternativen behandeln. Den Minderheitsangriff mit schwarzem …b5/…a5 und dem slawischen Strukturgegenbeispiel vergleichen. | UE004 · Wann b4–b5 vorbereitet ist |
| CH03 · Angenommenes Damengambit | e3, Nf3 und e4 mit Rückgewinn und Zentraldruck verbinden. Den Isolani mit schwarzem c- oder e-Restbauern und den Übergang zu c3/d4 unterscheiden. | UE012 · R009 und R034 vergleichen, direkt für O03 |
| CH04 · Slawische Verteidigung | Den Hauptpfad mit der e4-Entscheidung und schwarzem Gegenspiel verbinden. Die Ne5- und …Na6-Stellungen bleiben getrennte Anschauungsfälle. | UE017 · Gegenspiel nach der Zentralbesetzung |
| CH05 · Konkrete Gelegenheit | Freie und blockierte Qf3-Diagonale vergleichen, Verteidigungen auseinanderhalten und Nc3 als Entwicklungsplan zeigen. | UE024 · Entwicklungsentscheidung bei blockierter Diagonale |
| CH06 · Albin | Raumkeil und reguläre Entwicklung von der Lasker-Sequenz trennen. Bauernschach und Unterverwandlung am Brett begründen. | UE026 · Wirkung des Keilbauern, direkt für O05 |

CH03 bis CH05 verweisen auf sechs belegte Modellpartie-Datensätze. G05 und G06 sind Ausschnitte. Bei Karlsbad und regulärem Albin bleiben die offenen Modellpartiefragen F02 und F01 sichtbar. CH01 verwendet Stellungsvergleiche. UE025 bleibt wegen EV06 gesperrt. Die sechs neuen Aufgaben prüfen die Anwendung im gezeigten Kontext. Sie werden als vertraute Übungen geführt.

## Redaktionelle Vorschau

Der erzeugte Entwurf lässt sich über **Eröffnungen lernen → Redaktion** importieren. **Lektionen ansehen** öffnet die Kapitelansicht mit dem bestehenden Zug-für-Zug-Leser. Im Kapitel-Leitfaden lassen sich Referenzstellungen, Quellen und Mechanismen prüfen. Die Vorschau speichert keine Lernsitzung und keinen Fortschritt. Der Lernkatalog zeigt weiterhin freigegebene Fassungen.

```sh
.venv/bin/python scripts/prepare_damengambit_ap05.py /tmp/damengambit-ap05.json
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap05.json
```

Die redaktionellen Texte sind in [damengambit-ap05-guides.json](../../../backend/data/knowledge/damengambit-ap05-guides.json) versioniert. Die Prüfung kontrolliert die Referenzen und Antwortschlüssel, schützt reservierte Teststellungen und erhält die Originalpfade und Aufgabenfamilien. Für eine Veröffentlichung stehen die fachliche Freigabe, die Prüfung der Quellenrechte und aktuelle Enginebelege für die erweiterte Inhaltsfassung aus.
