# AP04 – Variantenübergreifende Mechanismenbibliothek

Die Bibliothek verwendet die Mechanismendefinitionen aus AP02 und die geprüften Zuordnungen des [AP03-Strategieentwurfs](AP03_Eroeffnungswissensmodell.md). Ein Profil wird einmal je Inhaltsversion geführt. Die Zuordnungen ergänzen je Variante die Referenzstellungen, Quellenpassagen und Grenzen der Übertragung.

## Inhalt

Die 19 Profile decken alle 15 in AP04 vorgesehenen Themen ab. Hinzu kommen Forcierung und Tempi, Liniengeometrie, Planwechsel und Prophylaxe. Jedes Profil enthält Ziel, Spielrichtung, Voraussetzungen, typische Umsetzung, Gegenspiel, Alternativen, Risiken und Quellen. Die Bibliothek führt 95 belegte Variantenbeziehungen, ein Gegenbeispiel und 740 unzureichend untersuchte Beziehungen. Bei den hängenden Bauern (M07) und der strategischen Fesselung (M13) ist bisher jeweils eine Variante positiv belegt.

Die AP02-Kennungen bleiben verbindlich, weil Quellen, Stellungen und Übungen darauf verweisen. Die Reihenfolge der ursprünglichen AP04-Themenliste ist davon unabhängig.

| Thema aus AP04 | Kennung in AP02 bis AP04 |
| --- | --- |
| Minderheitsangriff, Durchbruch e4, Gegenhebel c5 | M01, M02, M03 |
| Spiel mit Isolani, Blockade, hängende Bauern | M05, M06, M07 |
| Damenläufer, Springerstützpunkte, Liniendruck | M08, M09, M10 |
| Gambitbauernrückgewinn, Königsflügelangriff, Befreiungszug e5 | M11, M12, M04 |
| Fesselung, Bauernketten, Figurenabtausch | M13, M14, M15 |

Der Minderheitsangriff illustriert die Unterscheidung. Im klassischen Damengambit-Abtausch mit Nf3 ist er charakteristisch, im Bf4-Aufbau situationsabhängig. Der slawische Abtausch mit R029 ist das Gegenbeispiel. In R002 und R003 ist die Endstellung identisch. Beide Zugfolgen bleiben abrufbar.

## In der Redaktion nutzen

Den AP03-Entwurf unter **Eröffnungen lernen → Redaktion** importieren und bei seiner Version **Mechanismenbibliothek** öffnen. Nach Variante oder Mechanismus suchen. Der Schalter für offene Zuordnungen blendet zusätzlich Gegenbeispiele und unzureichend untersuchte Beziehungen ein. Die zugehörigen Stellungen lassen sich am Brett ansehen. Quellenpassagen, Stellungsvergleiche und verknüpfte Modellpartien stehen beim Profil.

Die Redaktion liest die Bibliothek über `GET /v1/admin/opening-module-imports/{version_id}/mechanisms`. Die Ansicht wird aus der unveränderlichen Inhaltsversion abgeleitet und ist auch für bereits importierte AP03-Entwürfe verfügbar. Änderungen an Definitionen oder Quellen gehören in eine neue Inhaltsversion.

## Eigenständiger Export

```sh
.venv/bin/python scripts/export_damengambit_mechanisms.py /tmp/damengambit-ap04.json
```

Mit `--draft DATEI` lässt sich ein bestimmter AP03-Entwurf exportieren. Der Export führt zunächst die AP03-Verweis- und Legalitätsprüfungen aus. Der redaktionelle Profilcheck weist fehlende Quellen, Voraussetzungen, Referenzen oder belegte Variantenanwendungen aus. Die fachliche Freigabe und die aktuelle Engineevidenz liegen weiterhin bei der bestehenden Freigabekette. Die veröffentlichten Kurslektionen und Lernstände bleiben ihrer bisherigen Inhaltsversion zugeordnet.
