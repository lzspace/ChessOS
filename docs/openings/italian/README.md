# Italienische Eröffnung · Italian Opening

Inhaltsversion **0.1.1**, erstellt am 9. Dezember 2026. Perspektive: **beide Farben**, Sprache: Deutsch. Einstieg mit Regelkenntnis; zusätzliche konkrete Theorie und Modellpartien für erfahrenere Spieler. Es wird keine unbelegte Ratinggrenze verwendet.

Das Paket verwendet den bestehenden `opening-knowledge-draft-v1`-Vertrag einschließlich `opening-strategy-draft-v1`. Der Status im Importpaket bleibt `draft`; die tatsächlichen Prüfungen und die redaktionelle Freigabe werden außerhalb des Recherchepakets gespeichert.

- [Importpaket](../../../backend/data/knowledge/italian-0.1.1.json)
- [Variantenlandkarte und Kursplanung](Italian_Recherche.md)
- [Quelleninventar mit Dateihashes und tatsächlichem Auswertungsumfang](Italian_Quelleninventar.json)
- [Wissensextraktion, Strukturen, Pläne und Übungsantworten](Italian_Wissensextraktion.json)
- [Referenzstellungen mit Historie, FEN und Annotationen](Italian_Referenzstellungen.json)
- [Variantenmatrix und Stellungsvergleiche](Italian_Variantenmatrix.json)
- [Eröffnungsübergreifender Transfer und Integrationsgrenzen](Italian_Transfer_und_Integration.md)
- [Drei kommentierte Modellpartien als PGN](Italian_Modellpartien.pgn)
- [Strukturelle Prüfung](Italian_Strukturpruefung.json)
- [Tatsächlich ausgeführte Engineprüfung](Italian_Enginepruefung.json)
- [Quellenkritik anhand tatsächlich ausgeführter Suchen](Italian_Quellenkritik.json)
- [Abnahme und Freigabestand](Italian_Abnahme.md)
- [Maschinenlesbarer Abschlussstand](Italian_Abnahme.json)
- [Lokaler Integrationsnachweis](Italian_Integration.json)

## Kursumfang

| Kapitel | Entscheidung am Brett |
|---|---|
| 1. Grundstellung | Einen bestehenden Angriff auf f7 von einem gerechtfertigten Opfer unterscheiden. |
| 2. Giuoco Pianissimo | Entwicklung und Nbd2–f1–g3 vorbereiten; Gegnerpläne vor dem Manöver prüfen. |
| 3. Schwarzes …d5 | Den Hebel anhand von Königssicherheit, Entwicklung und Diagonalen beurteilen. |
| 4. Offenes Italienisch | …Bb4+ beantworten; Aktivität und Blockade beim isolierten d-Bauern unterscheiden. |
| 5. Evans-Gambit | Tempi und Zentralspiel gegen Material abwägen; Annahme, Ablehnung und Rückgabe erkennen. |
| 6. Zweispringerspiel | …d5 und …Na5 verstehen; Mehrbauer und Initiative getrennt bewerten. |
| 7. Ruhiges Zweispringerspiel | …Be7-Aufbau und schottischen Übergang auseinanderhalten. |
| 8. Nebenwege und Gegenbeispiele | Schachs und Doppelangriffe vor Materialgewinn prüfen, einschließlich Legal-Motiv. |
| 9. Modellpartien und Transfer | Nach strukturellen Abtäuschen den Plan neu bestimmen und Übergänge weiterführen. |

Die Variante wird relativ zum klar begrenzten Umfang umfassend behandelt: **22 Theoriepfade, neun Kapitel, fünf Strukturprofile, 39 Referenzstellungen, drei vollständige Quellenpartien, elf Modulaufgaben und 15 strategische Aufgaben**. Keine vollständige ECO-Enzyklopädie oder garantierte aktuelle Turniervorbereitung wird behauptet.

21 Pfade beruhen auf konkreten Quellenfolgen. P22/E02 ist ein zusätzliches, ausdrücklich redaktionell konstruiertes Gegenbeispiel ab der belegten Grundstellung. Es wird weder als Autorenempfehlung noch als beobachteter häufiger Spielerfehler ausgegeben. Die beiden automatischen Fehlermuster sind das Quellenmotiv aus Legal und der separat geprüfte konstruierte Damenfehler. Die Blackburne-Folge und das frühe …d5 bleiben qualitative Warnungen.

## Quellen und Nutzung

Neun lokale PDF-Dateien wurden inventarisiert: acht italienische Materialien und MCO-15 als allgemeine Referenz. Sieben Dateien dienen unmittelbar als Inhaltsquellen; zusätzlich belegt der bestehende CC0-Startkatalog die drei Erkennungsstellungen. Der nicht identifizierte Tabellenautor und die pauschalen Vorteilsaussagen des WhyThisMove-Ausdrucks werden nicht als alleinige Theoriebelege verwendet.

MCO-15 stammt von 2008. Die Leseproben von Müller/Souleidis, Kalinin/Kalinichenko, Pavlovic und Emms sind **keine vollständigen Bücher**. Nicht gelieferte Kapitel bleiben außerhalb der behaupteten Quellenabdeckung. Dateiseiten und gedruckte Seiten werden getrennt geführt. Im Kurs stehen eigene Formulierungen und faktische Zugdaten; Buchseiten, Diagrammbilder und längere Originalkommentare werden nicht verteilt.

## Betrieb

Reproduzierbar erzeugen und ohne Datenbankänderung prüfen:

```sh
.venv/bin/python scripts/prepare_italian.py
PYTHONPATH=backend .venv/bin/python -m app.knowledge check backend/data/knowledge/italian-0.1.1.json
```

Eine tatsächliche, wiederaufnehmbare Engineprüfung in einer isolierten Datenbank:

```sh
.venv/bin/python scripts/validate_knowledge_file.py backend/data/knowledge/italian-0.1.1.json --state artifacts/italian-validation.db --report docs/openings/italian/Italian_Enginepruefung.json
```

Import mit bereits bestehender Redaktionsberechtigung:

```sh
PYTHONPATH=backend .venv/bin/python -m app.knowledge import backend/data/knowledge/italian-0.1.1.json --editor BENUTZERNAME
```

Die Redaktion findet die Fassung unter **Eröffnungen lernen → Redaktion → Lektionen ansehen** beziehungsweise **Strategische Übungen testen**. Der Import veröffentlicht nichts automatisch. Produktive Veröffentlichung folgt der [bestehenden Freigabekette](../../../backend/data/knowledge/README.md#freigabekette).

Versionshistorie: Die bereits lokal importierte Zwischenfassung [0.1.0](../../../backend/data/knowledge/italian-0.1.0.json) bleibt als Entwurf erhalten. Neue Prüfungen und die Abnahme beziehen sich auf **0.1.1**.
