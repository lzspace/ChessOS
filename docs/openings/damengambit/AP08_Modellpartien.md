# AP08 – Kommentierte Modellpartien

Der Kursentwurf `0.3.0-ap08.1` macht die vier vollständigen Partien und zwei Ausschnitte aus dem [AP02-Partienbestand](AP02_Modellpartien.pgn) nachspielbar. Jede Partie hat sieben Lernphasen, von der Entstehung der Eröffnungsstellung bis zur Bewertung der entstandenen Stellung. Die Kommentare erklären den konkreten Zweck am Brett. Kritische Entscheidungen aus AP02 bleiben am jeweiligen Halbzug sichtbar.

| Partie | Kapitel | Lernschwerpunkt |
| --- | --- | --- |
| G01 · Ponomariov–Sokolov | CH03 und CH05 | Entwicklung nach 3.e4, Grenzen von Qf3, zentraler Freibauer und konkrete Gegenchancen |
| G02 · Gofshtein–Sadler | CH04 | Slawischer e4-Aufbau, Vorbereitung von …e5 und schwarzes Gegenspiel nach h4–h5 |
| G03 · Parligras–Solak | CH04 | Ne5-Aufbau und Planwechsel mit …f5, der den Läufer h7 aktiviert |
| G04 · Berkes–Zhang Pengxiang | CH04 | Springerroute nach b4, relative Fesselung auf f3 und Folgen des Angriffs auf der h-Linie |
| G05 · Pinchuk–Horvath | CH03 | Ausschnitt zu …c5, Isolani, Blockade und Strukturwechsel nach bxc3 |
| G06 · Tregubov–Tkachev | CH03 | Ausschnitt zu Bauernrückgewinn, Damentausch und offenen Linien |

Die Kapitel greifen auf dieselbe Partie-ID zu. G01 kann so aus beiden Lektionen geöffnet werden. AP07-Markierungen stehen an exakt passenden Halbzügen zur Verfügung. Ausschnitte enden am letzten belegten Zug und zeigen den Ausgang als offen.

## Abdeckung

Die Kommentare belegen **17 der 19 Mechanismen**. Für 14 gibt es eine vollständige Modellpartie. Für M03, M05 und M06 steht der Ausschnitt G05 zur Verfügung. Für **M01 (Minderheitsangriff)** und **M07 (hängende Bauern)** fehlt im bisherigen Quellenbestand eine passende kommentierte Modellpartie. Die Lücken aus F02 und F09 bleiben deshalb offen. Der Mechanismenfilter in der Kapitelübersicht zeigt die Abdeckung getrennt nach vollständigen Partien und Ausschnitten.

## Entwurf prüfen

```sh
.venv/bin/python scripts/prepare_damengambit_ap08.py /tmp/damengambit-ap08.json
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap08.json
```

Nach dem Import **Eröffnungen lernen → Redaktion → Lektionen ansehen** öffnen. **Modellpartien nach Mechanismus** führt zur Sammlung. Im Kapitel-Leitfaden öffnet **Modellpartien** die jeweils zugeordneten Spiele. Lernphasen und Halbzüge lassen sich einzeln anwählen, und die Fundstellen stehen unter dem Brett.

Die [AP08-Kommentare](../../../backend/data/knowledge/damengambit-ap08-model-games.json) und der AP02-Partienbestand werden gemeinsam versioniert. Die Prüfung kontrolliert Legalität, Halbzuggrenzen, Mechanismenverweise und den Schutz reservierter Übungsstellungen. Das Nachspielen schreibt keine Lernversuche. Die fachliche Freigabe und aktuelle Enginebelege für die erweiterte Inhaltsfassung stehen aus.
