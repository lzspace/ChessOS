# AP06 – Variantenvergleich und Wissenstransfer

Der Kursentwurf `0.3.0-ap06.1` ergänzt die sechs [AP05-Lektionen](AP05_Lektionsueberarbeitung.md) um **Ähnliche Stellungen**. Zwei Referenzbretter zeigen, welche Idee sich übertragen lässt und welches Stellungsmerkmal eine neue Entscheidung verlangt. Die [AP04-Mechanismenbibliothek](AP04_Mechanismenbibliothek.md) liefert die Zuordnungen und Referenzen. Die bisherigen Theoriepfade und Modulübungen sind weiterhin Teil der Fassung.

| Kapitel | Vergleiche |
| --- | --- |
| CH01 · Zentrum und Varianten | Läuferaktivierung im abgelehnten Damengambit und in Slawisch. Relative Fesselung und Entwicklungsreihenfolge erfüllen unterschiedliche Aufgaben. |
| CH02 · Karlsbader Struktur | Karlsbad und Slawisch-Abtausch, P01/P11 als Zugumstellung sowie Nf3- und Ne2-Aufbau als bedingte Planwahl. |
| CH03 · Angenommenes Damengambit | Blockade bei weißem und schwarzem Isolani, unterschiedliche schwarze Restbauern, die Zugumstellung P02/P14 und der Strukturwechsel nach bxc3. |
| CH04 · Slawische Verteidigung | a4 gegen …b5 im Vergleich zum angenommenen Damengambit. Die Springerroute nach b4 kann der Preis der Prophylaxe sein. |
| CH05 · Konkrete Gelegenheit | Qf3 bei freier und durch e4 blockierter Diagonale. Beide Züge sind legal, ihre Wirkung auf a8 unterscheidet sich. |
| CH06 · Albin | Bauernschach im Albin und Damenschach im frühen …Bf5-Aufbau. Die Prüfroutine für forcierende Tempi bleibt an das Zugrecht und das konkrete Brett gebunden. |

Die Mechanismenmatrix vergleicht **44 Varianten und 19 Mechanismen** paarweise. Sie übernimmt alle 836 Zuordnungen aus AP04. Unter anderem trennt sie „Nicht charakteristisch“ von „Unzureichend untersucht“. Für zwei tatsächlich gleiche Stellungen wird die Zugumstellung ausgewiesen. Die unterschiedlichen Historien bleiben in den zugrunde liegenden Referenzen erhalten.

## Redaktionell prüfen

```sh
.venv/bin/python scripts/prepare_damengambit_ap06.py /tmp/damengambit-ap06.json
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap06.json
```

Nach dem Import **Eröffnungen lernen → Redaktion → Lektionen ansehen** öffnen, ein Kapitel wählen und **Ähnliche Stellungen** anklicken. Die elf Vergleiche enthalten Quellen und Transfergrenzen. Sechs Vergleichsfragen geben nach der Auswahl unmittelbare Rückmeldung. Sie sind Selbstkontrollen zu bekannten Lehrstellungen und speichern weder Versuche noch Lernfortschritt. Die Lösungsschlüssel werden erst serverseitig für die gewählte Antwort ausgewertet.

Die Strukturprüfung verlangt in jeder Lektion einen Vergleich mit einer anderen Variante und hält reservierte Teststellungen aus der Lektionsansicht heraus. Die zusätzlichen Vergleiche und Erklärungstexte sind in [damengambit-ap06-comparisons.json](../../../backend/data/knowledge/damengambit-ap06-comparisons.json) versioniert. Die fachliche Freigabe und aktuelle Enginebelege für die erweiterte Inhaltsfassung stehen aus.
