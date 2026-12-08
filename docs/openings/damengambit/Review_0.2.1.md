# Damengambit 0.2.1: Redaktions- und Freigabevermerk

Stand: 1. Dezember 2026. Prüfart: **KI-gestützte fachliche und didaktische Gegenprüfung durch Codex**, ergänzt um tatsächliche Parser-/Stockfishläufe. Ein unabhängiges menschliches Fachreview oder eine empirisch bestätigte Trainingswirkung wird ausdrücklich nicht behauptet. Diese begrenzte Pilotfreigabe erfolgt im Rahmen des Nutzerauftrags zur Finalisierung.

## Überarbeitete Inhalte

- Alle fünf bereitgestellten Transkripte gelesen und über Dateihash, Textanker sowie Zeichenposition in `Transkript_Abgleich_0.2.1.json` referenziert. Ursprüngliche Video-URLs, Zeitmarken und Sprecheridentitäten sind nicht vollständig mitgeliefert und werden nicht erfunden.
- Kapiteltexte, Kapitel-/Pfadzuordnung, Brettveränderung, Gegenspiel, Alternativen und Zugreihenfolge ergänzt. Die Transkripte werden nicht neu veröffentlicht; die Kommentare sind eigenständig formulierte, stellungsbezogene Paraphrasen.
- Zusätzlich P14: 3.Nf3 im angenommenen Damengambit als legal nachgespielte Zugumstellung zum bereits enthaltenen Aufbau. Erläutert werden Kontrolle von e5, Deckung von d4 und der zeitversetzte Bauernrückgewinn.
- 3.e3 und 3.e4 werden nicht verwechselt. Die unterschiedliche Blockade der Diagonale f3–a8 bleibt im Gegenbeispiel sichtbar.
- Nf3-Aufbau und Ne2/f3/e4-Plan getrennt. Ein Isolani wird erst nach passenden tatsächlichen Abtäuschen benannt; ein Eröffnungsname allein belegt keine Bauernstruktur.
- Aussagen wie „immer“, „unbreakable“, pauschal schlechter Tarrasch-Aufbau oder automatischer Königsangriff nicht als objektive Urteile übernommen.
- Die bekannte Qf3-Gelegenheit wird als konkreter Materialvorteil erläutert. Verschiedene schwarze Verteidigungen verlieren nicht notwendig denselben Materialtyp.
- Im Albin-Beispiel sind Ke2 und Rxg1 illustrative Reaktionen, keine Behauptungen der einzig legalen oder besten Verteidigung. fxe3 und Springerumwandlung mit Schach werden gezielt geprüft.

## Aufgaben und Nutzerführung

X01/X05/X07 sind echte Einfachauswahlfragen, X08 eine Mehrfachauswahl mit exaktem Mengenvergleich. X02/X03/X04/X06 bleiben Zugaufgaben. Unbekannte legale Alternativen werden bei Bedarf mit der festgelegten Engineidentität nachgeprüft. Ein unsicheres Ergebnis wird nicht automatisch als falsch gewertet.

Vor der Antwort werden keine Lösungsschlüssel ausgeliefert. Hinweise, vorher gelesene Theorie und frühere Versuche werden als Hilfen beziehungsweise Exposition berücksichtigt. X06 bleibt eine reservierte Vergleichsstellung, deren Transferwirkung noch nicht gemessen ist. Ein unmittelbarer Wiederholungsversuch ist kein unabhängiger Transfernachweis.

Beispielantworten und Fehlzüge sind im Lernmodus gekennzeichnet. Die Übungsfolge wird nach der Rückmeldung fortgesetzt; eine Analyse öffnet im neuen Tab und erhält den Sitzungsbezug.

## Tatsächliche technische Prüfung

Das aktuelle Prüfprotokoll steht in `Freigabepruefung_0.2.1.json`. Eingehende Forschungsprotokolle vergeben keine Freigabe. Die Pipeline spielt alle Pfade legal nach und prüft Lösungen, Korrekturen und Widerlegungen aus ihrem vollständigen Zugkontext.

Identische Engine-Spitzenzüge verwenden denselben beobachteten Wurzelwert; ein solcher Verweis wird als Alias protokolliert und nicht als zusätzliche ausgeführte Suche ausgegeben. Tatsächlich verschiedene Kandidaten werden separat verglichen. Lokale, bereits ausgeführte Worker-Suchen können mit identischer Engineidentität, Historie, Einschränkung und Nodebudget wiederverwendet werden; die Freigabekriterien werden erneut berechnet.

Für **Theoriezüge** wird eine stabile Qualitätsklasse im Bereich höchstens 0,05 Erwartungspunkte und 50 cp Verlust verlangt, nicht ausnahmslos das Label „Bester Zug“. Für **Aufgabenlösungen und Korrekturen** bleiben 0,02 und 50 cp sowie numerische Stabilität maßgeblich. **Fehlermuster** müssen mindestens 0,10 verlieren und werden mindestens zwischen 1 und 3 Millionen Nodes verglichen, bei Bedarf bis 8 Millionen. Die numerische Verlusttoleranz bleibt 0,01. Absichtlich gezeigte nicht optimale Beispielantworten werden berechnet und als Illustration ausgewiesen; sie erhalten keine Bestzugbehauptung.

Diese Unterscheidung ist eine dokumentierte didaktische Policyentscheidung: Ein sachgerechter Entwicklungspfad braucht keine Folge ausschließlich enginebester Züge. Eine konkrete Testlösung und die behauptete Schwere eines Fehlers benötigen dagegen die strengere Evidenz. Es werden keine Schwellen nur für E01 verschoben.

## Grenzen der Pilotfassung

Explorerstatistiken, vollständiger externer ECO-Abgleich, Modulwiederholungen im S7-Scheduler und ein unabhängiges menschliches Fachreview bleiben Ausbaupunkte. Die Fassung behauptet weder Häufigkeiten noch vollständige Damengambit-Theorie oder bereits gemessene Lernwirkung. Diese Grenzen sind im Modul ausdrücklich ausgewiesen. Die vorherigen Recherchestände 0.1.0/0.2.0 bleiben historische Entwürfe.
