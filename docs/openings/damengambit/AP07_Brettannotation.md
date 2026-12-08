# AP07 – Pläne und Bedrohungen am Brett

Der Kursentwurf `0.3.0-ap07.1` ergänzt die [AP05-Lektionen](AP05_Lektionsueberarbeitung.md) und die [AP06-Vergleiche](AP06_Variantenvergleich.md) um **54 Annotationen zu 45 Lehrstellungen**. Die Texte und Koordinaten stammen aus AP02 und den [AP07-Ergänzungen](../../../backend/data/knowledge/damengambit-ap07-annotations.json).

| Ebene | Darstellung |
| --- | --- |
| Spielpläne | Grüner Richtungspfeil für einen Plan, etwa b2–b4 im Karlsbader Minderheitsangriff |
| Angriffe und Drohungen | Durchgezogener roter Angriffspfeil für einen bestehenden Angriff, gestrichelter Pfeil für eine mögliche Drohung |
| Bauernhebel | Breiter blauer Pfeil zum Hebelfeld |
| Schlüsselfelder und Schwächen | Farbfläche für Schlüsselfelder, Feldumrandung für Schwächen und Blockaden |
| Ziele und Figurenfelder | Violette Feldumrandung |
| Zugkandidaten und Zugfolgen | Pfeil für einen konkreten Kandidaten, nummerierte Pfeile für eine nachspielbare Zugfolge |

Die Ebenen lassen sich pro Brett ein- und ausblenden. Bei den Vergleichsbrettern sind sie getrennt einstellbar. Vergleiche mit Selbstkontrolle zeigen die Annotationssteuerung nach der Antwortprüfung. Ein Pfeil für einen Plan bewertet weder den Zug noch behauptet er, dass die betreffende Seite gerade am Zug ist.

Der Zug-für-Zug-Leser ordnet die Markierungen der vollständigen Historie zu. P01 und P11 zeigen im gleichen Karlsbader Stellungsbild die Annotationen ihrer jeweiligen Referenz. Eine Zugfolge wird auf den geprüften Zwischenstellungen nachgespielt. Beim Turmschwenk in R045 stehen deshalb zuerst Ra3 und dann die konkrete schwarze Antwort auf dem Brett. Der Rücksprung stellt die unveränderte Referenz wieder her. Reservierte Teststellungen sind aus den Lehrannotation-Daten ausgeschlossen.

## Entwurf prüfen

```sh
.venv/bin/python scripts/prepare_damengambit_ap07.py /tmp/damengambit-ap07.json
PYTHONPATH=backend .venv/bin/python -m app.knowledge check /tmp/damengambit-ap07.json
```

Nach dem Import **Eröffnungen lernen → Redaktion → Lektionen ansehen** öffnen. Im Zug-für-Zug-Leser, im Kapitel-Leitfaden oder unter **Ähnliche Stellungen** erscheint **Annotationen einblenden**, sobald die gewählte Lehrstellung Markierungen hat. Die fachliche Freigabe und aktuelle Enginebelege für die erweiterte Inhaltsfassung stehen aus.
