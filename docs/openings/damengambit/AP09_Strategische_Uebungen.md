# AP09 – Strategische Übungen

Der Damengambit-Entwurf `0.3.0-ap09.1` ergänzt den Kurs um 24 Aufgaben in sechs Kapiteln. Zehn gehören zum Karlsbad-Kapitel. Jede Aufgabe verknüpft eine konkrete Stellung mit einem Lernziel, Mechanismen aus AP04 und Fundstellen aus der AP02-Recherche. [Aufgabenkatalog](../../../backend/data/knowledge/damengambit-ap09-practice.json)

| Übungstyp | Interaktion und Beispiel |
| --- | --- |
| Bedrohung erkennen | Angriffspfeil vom schwarzen c5-Bauern zum weißen d4-Bauern ziehen |
| Spielrichtung bestimmen | Den Damenflügel für den Karlsbader Minderheitsangriff auswählen |
| Schlüsselfeld erkennen | Das Blockadefeld vor einem Isolani markieren |
| Figurenentwicklung | In Karlsbad mit …Be7 oder …Nbd7 entwickeln |
| Figurenmanöver | Den Turm über a3 nach h3 führen. Die belegte schwarze Antwort wird automatisch gespielt. |
| Bauernhebel erkennen | Den schwarzen c-Bauernhebel oder den weißen Hebel e4 ausführen |
| Prophylaxe | Mit fxe3 das drohende …exf2+ in der Albin-Stellung unterbinden |
| Plan auswählen | Bei hängenden Bauern zwischen vorbereitetem Vorstoß und Halten der Spannung entscheiden |
| Stellung vergleichen | Unter drei Brettern die passende Bauernstruktur finden |
| Fehler erkennen | Das Feld markieren, das den geplanten Vorstoß oder die Angriffsdiagonale blockiert |
| Transfertraining | Einen vertrauten Mechanismus in einer neuen Karlsbader oder QGA-Stellung prüfen |
| Praktisches Training | Drei eigene Züge mit einem Zentralhebel gegen Stockfish spielen |

Züge und Pfeile lassen sich ziehen oder über zwei Felder auswählen. Feldwahl, Brettbereiche und Antwortoptionen sind per Tastatur erreichbar. Die Rückmeldung begründet die Entscheidung, markiert passende Felder oder Züge und zeigt die Fundstellen. Wer Hilfe möchte, kann einen Hinweis oder Pfeile für unmittelbare gegnerische Schläge und aktuelle Schachgebote einblenden. **Mit Stockfish analysieren** öffnet die aktuelle Stellung mit ihrer Zuggeschichte in einem eigenen Tab.

Bei SE08 werden zwei Entwicklungszüge mit je eigener Begründung akzeptiert. SE18 lässt zwei bedingte Pläne zu. Bei SE15 folgen die schwarzen Antworten der Quelle. Bei SE23 und SE24 berechnet Stockfish die Antworten auf die tatsächlich gespielten Züge. Die Auswertung zeigt, ob der benannte Hebel gespielt wurde.

Die zwei zusätzlichen Transferstellungen sind redaktionelle Fortsetzungen. Beim Import wird geprüft, dass sie in keinem Theorie- oder Aufgabenpfad, keiner Referenzstellung und keiner Modellpartie des Kurspakets vorkommen. Die Runde ermöglicht das Üben an diesen Stellungen. AP10 leitet aus neuen Übungsversuchen Nachweise für das persönliche Kompetenzprofil ab. [AP10-Kompetenzmodell](AP10_Kompetenzmodell.md)

## Entwurf prüfen

```sh
PYTHONPATH=backend .venv/bin/python scripts/prepare_damengambit_ap09.py /tmp/damengambit-ap09.json --check-engine
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap09.json
```

Den erzeugten Entwurf in **Eröffnungen lernen → Redaktion** importieren und **Strategische Übungen testen** wählen. Über **Lektionen ansehen → Strategische Kapitelübungen** lässt sich die Runde auf ein Kapitel begrenzen. Die aktuelle Position in der Runde bleibt im geöffneten Tab. AP10 speichert die Nachweise neuer Versuche privat und versionsgebunden. Die bisherigen Versuche und Kursfortschritte liegen weiterhin in ihren jeweiligen Kursversionen.

Stockfish 17.1 hat die vorgesehenen Lernzüge mit je 100.000 und 500.000 Knoten gegen die freie Suche geprüft. Alle 18 Vergleiche lagen bei höchstens 13 Centipawns Verlust aus Sicht der ziehenden Seite. Unterschiede durch das jeweilige Suchbudget sind im Prüfbericht des Generators sichtbar. Die Engineprüfung ergänzt die fachlichen Begründungen. Die redaktionelle Freigabe des Entwurfs steht aus.

## Pilotfassung 0.3.0

`scripts/prepare_damengambit_release.py` erzeugt die zur Freigabe bestimmte Inhaltsfassung. Der [Redaktionsvermerk](Review_0.3.0.md) dokumentiert die sechs Kapitelentscheidungen und die Nutzung der Quellen für eigene Erläuterungen. Der Freigabeworker prüft die bisherigen Modulzüge und die vorgesehenen Lernzüge der strategischen Runde. Eine Veröffentlichung gilt für die Anwendungsdatenbank, an die das Freigabeskript angeschlossen ist.
