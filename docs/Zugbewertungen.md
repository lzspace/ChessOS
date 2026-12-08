# Konzept: Nachvollziehbare Zugbewertungen

Stand: 30. November 2026. Status: Konzept; Stufen A und B implementiert, Stufe C (Brillant) noch offen. Ergänzung zum [technischen Konzept](../Chess.md), insbesondere Abschnitt 6 und Slice 3.

Implementierungsstand: `expected-points-v1` und `move-review-v1` klassifizieren beide Farben mit nativen WDL-Werten, Bestätigung und gezielter Vertiefung. Die Oberfläche zeigt die Klasse am zuletzt gespielten Originalzug und in der Notation. Großartig, Buch, erzwungen und verpasste Chance werden getrennt belegt. Ein validierter Opferdetektor fehlt weiterhin; Brillant wird nicht automatisch vergeben. Historische `decision-loss-v1`-Läufe bleiben unverändert. Technische Tests ersetzen weder den repräsentativen 100-Partien-Benchmark noch die fachliche Kalibrierung.

## 1. Ziel und fachliche Entscheidung

Jeder analysierte Halbzug erhält eine Qualitätsklasse und gegebenenfalls besondere Merkmale. Die Oberfläche zeigt eine Hauptbewertung, ihre Begründung und eine nachspielbare bessere Fortsetzung. Die Berechnung verwendet Stockfish und deterministische Regeln; ein Sprachmodell entscheidet keine Klasse.

Grundlage ist der Verlust an erwarteten Punkten gegenüber dem besten geprüften Zug. Centipawnwerte bleiben als zusätzliche Evidenz erhalten. Dadurch wiegt der Verlust eines kleinen, entscheidenden Vorteils stärker als ein gleich großer Centipawnverlust in einer weiterhin klar gewonnenen Stellung.

Chess.com veröffentlicht eine Expected-Points-Klassifikation mit Grenzen bei 0,02 / 0,05 / 0,10 / 0,20 sowie qualitative Regeln für Sonderklassen. [Q1] Dieses Konzept definiert ein eigenes reproduzierbares Modell. Die Quellen liefern keine vollständige Spezifikation für eine identische Nachbildung, insbesondere keine vollständig dokumentierte ratingabhängige Umrechnung oder numerische Opferprüfung.

Alle folgenden Toleranzen, Zusatzregeln und Qualitätsziele sind eigene Startheuristiken. Sie müssen vor Produktfreigabe kalibriert werden.

## 2. Messung einer Entscheidung

Sei `S` die Stellung vor dem Zug, `p` die ziehende Farbe und `m` der gespielte Zug.

1. Stockfish sucht in `S` ohne Einschränkung den besten geprüften Zug `m_best`.
2. Stockfish prüft `m` aus derselben Stellung mit `root_moves=[m]` beziehungsweise UCI `searchmoves`.
3. Beide Prüfungen verwenden dieselbe Engine-/NNUE-Version, dieselben Optionen, vergleichbare Nodebudgets und die vollständige relevante Zughistorie. Der Gegner spielt in beiden Varianten bestmöglich.
4. Bei widersprüchlichen Ergebnissen werden beide Suchen vertieft. Ein deutlich besser bewerteter gespielter Zug zeigt ein Suchproblem an und darf nicht still zu Verlust null werden.

Verwendet wird zunächst die bereits aktivierte Stockfish-Ausgabe `UCI_ShowWDL`. Sie ist an Enginepartien unter bestimmten Testbedingungen angepasst und beschreibt keine individuell kalibrierten Gewinnchancen eines Menschen. [Q2, Q3] In der Oberfläche heißt die Größe deshalb „enginebasierter Erwartungswert“.

Für WDL in Promille, immer aus Sicht von `p`:

```text
E = (W + 0,5 × D) / 1000
L_raw = E_best − E_played
```

`E` ist ein Punkterwartungswert zwischen 0 und 1: Sieg zählt 1, Remis 0,5 und Niederlage 0. Ein Wert von 0,70 ist deshalb keine Gewinnwahrscheinlichkeit von 70 Prozent.

Gespeicherte WDL-Werte liegen aktuell aus Weißsicht vor. Für einen schwarzen Zug werden W und L vertauscht; D bleibt unverändert. Bei einem Vergleich mit einer bereits erreichten Folgestellung muss deren Perspektive ebenfalls ausdrücklich umgerechnet werden.

Für exakte Grenzvergleiche kann intern ganzzahlig `Q = 2W + D` im Bereich 0 bis 2000 verwendet werden. Die Verlustgrenzen entsprechen dann 40, 100, 200 und 400 Einheiten. Klassifikation erfolgt vor der Rundung für die Anzeige.

`L_raw < −0,005` führt zunächst zur Nachanalyse; kleine negative Abweichungen innerhalb der Toleranz werden protokolliert und für die Basisklasse auf null begrenzt. Besteht der Widerspruch fort, lautet der Status `uncertain`.

## 3. Basisklassen

Die Startgrenzen orientieren sich an der veröffentlichten Skala. [Q1] Die halboffenen Intervalle und die Bestzugtoleranz sind Festlegungen unseres Modells.

| Kennung | Anzeige | Regel |
|---|---|---|
| `best` | Bester Zug | bestätigter Spitzenzug oder gleichwertige Alternative gemäß Regel unten |
| `excellent` | Ausgezeichneter Zug | kein Bestzug und `0 ≤ L < 0,02` |
| `good` | Guter Zug | `0,02 ≤ L < 0,05` |
| `inaccuracy` | Ungenauigkeit | `0,05 ≤ L < 0,10` |
| `mistake` | Fehler | `0,10 ≤ L < 0,20` |
| `blunder` | Grober Fehler | `L ≥ 0,20` |

**Bester Zug:** Der gespielte Zug ist der bestätigte Spitzenzug oder liegt höchstens 10 cp und höchstens 0,005 Erwartungspunkte dahinter. Bei gleichwertigen Alternativen müssen beide Bedingungen erfüllt sein. Sie werden bei höherem Budget überprüft. Bei Matt werden Mattstatus und stabile Mattdistanz separat verglichen. Eine Alternative darf kein forciertes besseres Ergebnis aufgeben.

Ein Verlust von null nach gerundeten oder gesättigten WDL-Werten reicht allein nicht für „Bester Zug“. Sonst würde in sehr gewonnenen oder verlorenen Stellungen beinahe jeder Zug diese Auszeichnung erhalten.

Beispiele mit hypothetischen Erwartungswerten:

| `E_best` | `E_played` | Verlust | Basisklasse |
|---:|---:|---:|---|
| 0,70 | 0,69 | 0,01 | Ausgezeichneter Zug, sofern kein Bestzug |
| 0,70 | 0,66 | 0,04 | Guter Zug |
| 0,70 | 0,62 | 0,08 | Ungenauigkeit |
| 0,70 | 0,55 | 0,15 | Fehler |
| 0,70 | 0,45 | 0,25 | Grober Fehler |
| 0,99 | 0,96 | 0,03 | Guter Zug trotz möglicherweise großem cp-Verlust |

## 4. Besondere Merkmale

Basisklasse und Merkmale werden getrennt gespeichert. Eine verpasste Chance bleibt beispielsweise zusätzlich ein Fehler. Sondermerkmale ersetzen keine Analysequalität.

### Großartiger Zug (!)

Startregel für das Finden einer kritischen einzigen Fortsetzung:

- `L ≤ 0,02` und `E_played ≥ 0,45`.
- Mindestens zwei legale Züge sind verfügbar.
- Die beste Alternative ohne den gespielten Zug liegt mindestens 0,15 Erwartungspunkte zurück.
- Alle Bedingungen bleiben nach Vertiefung bestehen.

Die beste Alternative wird durch eine separate Suche mit allen legalen Wurzelzügen außer `m` bestimmt. Nur die ersten drei MultiPV-Varianten anzusehen belegt keine Einzigartigkeit. Eine einzelne legale Schachabwehr wird als „erzwungen“ gekennzeichnet und erhält dieses Merkmal nicht.

Eine Erweiterung kann später mehrere gleichwertige Gewinnzüge in einer schwierigen Stellung würdigen. V1 beschränkt sich bewusst auf die prüfbare Einzigartigkeitsregel. Ein eigener optimaler Zug steigert bei perfekter Suche nicht plötzlich den objektiven Wert seiner Ausgangsstellung; er erhält eine vorhandene Chance.

### Brillanter Zug (!!)

Startregel für ein starkes, belegtes Figurenopfer:

1. `L ≤ 0,02` und `E_played ≥ 0,50`.
2. Ein legaler Annahmepfad des Opfers existiert. Eine gegnerische Figur kann eigenes Material nehmen; ein bloß angegriffenes Feld genügt nicht.
3. Der Opferpfad zeigt gegenüber der Ausgangsbilanz einen relativen Materialverlust von mindestens 2 Bauerneinheiten, beteiligt ist mindestens eine eigene Leichtfigur, ein Turm oder die Dame. Startwerte: B=1, S=3, L=3, T=5, D=9.
4. Nach offensichtlichen Rücknahmen bleibt ein echtes Opfer übrig oder eine legale, forcierte Variante belegt konkrete Kompensation bis zum Matt. Abtausch, einfaches Rückschlagen, bereits unvermeidbarer Figurenverlust und erzwungene Einzelzüge reichen nicht.
5. Auch nach gezielt geprüfter Annahme bleibt der Erwartungswert mindestens 0,50. Die Hauptanalyse prüft zusätzlich die beste Verteidigung, die das Opfer ablehnen darf.
6. Die beste Alternative ohne das Opfer liegt unter 0,90. Damit erhält ein unnötiges Opfer in einer ohnehin klar gewonnenen Stellung keine Auszeichnung.

Kandidaten entstehen durch legale Schlagzüge des Gegners unmittelbar nach `m` und durch einen begrenzten, versionierten Variantenbaum. Startgrenze: 12 Halbzüge, Vertiefung für Schachgebote und Schlagfolgen bis maximal 24 Halbzüge. Der Materialverlust muss nach einer plausiblen Rücknahmephase bestehen bleiben; eine starre Momentaufnahme nach einem einzelnen Schlagzug ist unzureichend. Matt darf den Materialnachteil beenden. Ist innerhalb des Limits kein verständlicher Beleg möglich, bleibt das Merkmal aus.

Der Detektor ist absichtlich unvollständig. Späte, positionelle und schwer belegbare Opfer werden zunächst nicht ausgezeichnet. Die Qualitätsklasse des Zuges bleibt davon unberührt. Es wird keine psychologische Aussage über Absicht oder Schwierigkeit des Spielers getroffen.

### Verpasste Chance

Startregel für das Auslassen eines durch den unmittelbar vorherigen gegnerischen Fehler entstandenen Vorteils:

- Gegnerischer Zug verliert aus dessen Sicht mindestens 0,10 Erwartungspunkte.
- Vor dessen Fehler lag der eigene Erwartungswert unter 0,70; danach besteht `E_best ≥ 0,70`.
- Der eigene Zug erzielt nur `E_played ≤ 0,55` und verliert mindestens 0,15 Erwartungspunkte.
- Eine konkrete bessere Fortsetzung ist bestätigt.

Damit wird nicht jeder schlechte Zug zusätzlich zur verpassten Chance. Das Merkmal verlangt eine neu entstandene Gelegenheit. Ohne ausreichende Analyse des vorherigen gegnerischen Zuges bleibt es unbekannt.

### Buchzug und erzwungener Zug

`book` bezeichnet einen Zug, dessen Stellung und Fortsetzung im versionierten Eröffnungskatalog belegt sind. Die bekannte Stellung vor dem Zug allein genügt nicht. Der vorhandene kleine Startkatalog erlaubt nur eine entsprechend begrenzte Abdeckung. Ein Buchtreffer ist keine Qualitätsgarantie und verdeckt keine negative Basisklasse.

`forced` wird gesetzt, wenn genau ein legaler Zug existiert. Die Basisklasse wird berechnet; besondere Leistungsauszeichnungen werden unterdrückt. Erzwungene Züge zählen separat von frei getroffenen Entscheidungen.

## 5. Matt, Remis und Analyseunsicherheit

- Matt ist ein eigener Ergebnistyp; keine Umwandlung in willkürliche Werte wie ±100.000 cp.
- Ein tatsächlich erreichtes Matt liefert E=1 oder E=0; ein regelgerecht beendetes Remis E=0,5. Bei Engine-Mattbewertungen gelten dieselben Zielwerte erst nach stabiler Bestätigung.
- Der Wechsel von haltbarer Stellung zu gegnerischem Zwangsmatt erhält zusätzlich `allows_mate`. Die Schwere ergibt sich aus dem tatsächlichen Erwartungsverlust.
- Ein verlorenes eigenes Zwangsmatt erhält `missed_mate`. Bleibt eine klar gewonnene Stellung, ist das nicht automatisch ein grober Fehler. Ein längeres, weiterhin forciertes Matt wird ebenfalls nicht pauschal bestraft.
- In bereits verlorenen Stellungen wird regulär bewertet. Ein geringer weiterer Erwartungsverlust ist möglich; die Trainingspriorität kann trotzdem niedrig bleiben.
- Patt, Wiederholung, 50-/75-Züge-Regel und beanspruchbares versus automatisches Remis benötigen explizite Regelbehandlung und vollständige Historie. Tablebases sind eine spätere Erweiterung; ihre Resultate müssen die relevanten Remisregeln berücksichtigen.
- Aufgabe oder Zeitüberschreitung beendet die Partie, macht die Brettstellung aber nicht automatisch zu einem bewiesenen Matt oder Verlust.
- Fehlende WDL-Ausgabe erzeugt keinen erfundenen Erwartungswert. Ohne verifizierten versionsgebundenen Fallback bleibt die Klasse offen; cp-/Matt-Evidenz darf angezeigt werden.

Die vorhandene Kennzeichnung `bound="exact"` bedeutet: kein Such-Bound. Sie beweist weder objektive Wahrheit noch ausreichende Suchtiefe.

## 6. Rechenbudget und Verlässlichkeit

Die bestehenden Startbudgets werden übernommen: 100.000 Nodes je Suchlauf für den Scan, 1.000.000 zur Bestätigung und bis 3.000.000 für schwierige beziehungsweise besondere Entscheidungen. Die Limits sind Benchmarktoleranzen, keine Qualitätsgarantie.

| Status | Bedeutung |
|---|---|
| `pending` | nicht oder unvollständig analysiert; kein Qualitätsurteil |
| `provisional` | erste Klasse aus dem Scan; darf sich ändern |
| `confirmed` | vergleichbare Prüfungen mit höherem Budget stabil |
| `uncertain` | Widerspruch, wechselnde Klasse, Timeout oder Bound |

Für bestätigte Basisklassen muss die Klasse bei Scan und Bestätigung gleich bleiben und der Verlust um höchstens 0,01 schwanken. Für `best` gelten zusätzlich die cp-/Mattkriterien. Ein Wechsel bei 1 Mio. Nodes löst, soweit das Gesamtbudget reicht, die 3-Mio.-Prüfung aus; dann werden die beiden höheren Budgetstufen verglichen. Ohne stabile Ergebnisse gibt es keine endgültige Klasse. Das ist eine Stabilitätsheuristik, kein statistisches Konfidenzintervall.

Die vollständige Review benötigt für bestätigte Bewertungen aller Züge entsprechend Bestätigungsarbeit an allen Entscheidungen. Nur Fehlerkandidaten zu vertiefen genügt nicht, um anschließend jeden anderen Zug als bestätigt gut auszuweisen. Sonderklassen erfordern die zusätzliche Prüfung ihrer jeweiligen Evidenz. Nahe einer Grenze wird Unsicherheit sichtbar und keine Schwelle auf einen erwünschten Wert verschoben.

Engine-/NNUE-Version, Optionen, CPU-Architektur, Suchbudget, Verlauf und Policy werden protokolliert. Ein Thread, definierter Hashzustand und feste Versionen vermindern Schwankungen; eine plattformübergreifende bitgenaue Reproduzierbarkeit wird nicht versprochen.

## 7. Einbindung in den vorhandenen Stand

Ausgangsstand des Entwurfs waren Stockfish 17.1, WDL aus Weißsicht, eingeschränkte Wurzelsuche, Scan/Bestätigung und versionierte Analyseläufe. Die bisherige Policy `decision-loss-v1` dient der Auswahl von Trainingsfehlern anhand von cp-/Mattverlusten. Sie wird durch eine Zugklassifikation fachlich ergänzt.

Im Konzept vorgesehene Erweiterungen (Punkte 1–6 sind für Stufen A/B inzwischen umgesetzt):

1. Eigenes Modul `backend/app/classification.py`: Perspektivumrechnung, Erwartungswerte, Basisklassen und Sonderregeln, ohne externe Dienste.
2. Eigene Entität `MoveClassification`, eindeutig je `run_id`, `ply` und `classification_policy_version`. Felder: `base_class`, `display_class`, `features`, `status`, `expected_best`, `expected_played`, `expected_loss_raw`, `expected_loss`, `cp_loss`, `best_move_uci`, `reason_codes`, `evidence_ids`, Modell-/Katalog-/Detektorversion und optionale Vergleichsvariantenevidenz.
3. Engineadapter um mehrere erlaubte Wurzelzüge erweitern, damit die beste Alternative ohne den gespielten Zug direkt gesucht werden kann. Zusätzliche Suchen brauchen eigene gespeicherte Identitäten; das bisherige Schema mit vier Standardphasen genügt für Opferbäume nicht.
4. Worker für neue Reviews auf beide Farben erweitern (umgesetzt); historische Läufe analysieren weiterhin nur eigene Entscheidungen. Für Bewertungen des Gegners und „Verpasste Chance“ ist das ausdrücklich erforderlich. Coverage nennt dann Halbzüge beziehungsweise Entscheidungen pro Farbe, statt alte Nenner weiterzuverwenden.
5. API pro Zug um die Klassifikation erweitern. Statistiken nennen bestätigte, vorläufige, unsichere und ungeprüfte Züge getrennt. Auszeichnungen für beide Spieler beziehen sich jeweils auf deren Perspektive.
6. Historische Analysen behalten ihre Policy und ihre Werte. Aus vorhandenen Bewertungen kann eine neue Klasse abgeleitet werden, wenn die Evidenz vollständig ist; fehlende Prüfungen führen zu einem neuen Lauf oder einem offenen Status.

Trainingsrelevanz bleibt eine separate Entscheidung: Erwartungsverlust, konkretes Motiv, Wiederholung, klar belegte Lösung und Lernziel bestimmen die Auswahl. Eine gute Zugklasse verhindert nicht automatisch eine sinnvolle Trainingsaufgabe; eine niedrige Trainingspriorität löscht keinen nachgewiesenen Fehler.

## 8. Anzeige und Erklärung

Eine Hauptbewertung wird mit kurzer Begründung angezeigt. Reihenfolge: bestätigtes `brilliant`, bestätigtes `great`, passende negative Basisklasse gegebenenfalls mit „Verpasste Chance“, `book` bei positiver Basisklasse, sonst Basisklasse. Buch, erzwungen und Mattmerkmale bleiben zusätzlich sichtbar. Die API enthält immer die zugrunde liegende Basisklasse.

Beispiel: „Fehler: Dein Zug senkt den enginebasierten Erwartungswert von 0,70 auf 0,55. Besser war …“ Dazu zeigt das Brett die tatsächlich geprüfte Variante. Bei Brillant werden angebotene Figur, Annahme und Kompensation genannt; bei Großartig der Unterschied zur besten Alternative. Kein numerischer Schwierigkeits- oder Konfidenzwert ohne validiertes Modell.

Ratingabhängigkeit bleibt zunächst ausgeschaltet. Später können menschliche Partien mit bekanntem Rating, Zeitformat und Ergebnis ein separat versioniertes und auf unabhängigen Spielern sowie Zeiträumen validiertes WDL-Modell liefern. Rating wird nicht durch willkürliche Multiplikation der Fehlerschwellen simuliert. Ein Partie-Accuracy-Wert benötigt ein eigenes Konzept und wird nicht aus diesen Labels behauptet.

## 9. Umsetzung und Abnahme

**Stufe A:** Erwartungswerte, sechs Basisklassen, Status, Datenmodell, API und Anzeige. **Stufe B:** beste Alternative, Großartig, Buch und verpasste Chance. **Stufe C:** konservativer Opferdetektor und Brillant.

Fachliche Abnahmekriterien (Kalibrierung, repräsentativer Benchmark und Opferprüfung stehen noch aus):

- Grenztests exakt bei 0,02 / 0,05 / 0,10 / 0,20 sowie Bestzugtoleranz, fehlende WDL und negative Suchdifferenzen.
- Identische fachliche Ergebnisse bei korrekt umgerechneten Weiß-/Schwarzreferenzen; kein Wechsel der Perspektive im Vergleich.
- Referenzfälle für gleichwertige Alternativen, WDL-Sättigung, einzig legalen Zug, Matt erhalten/verlieren/zulassen, Patt und relevante Remisregeln.
- Opferreferenzen mit echtem Opfer, direktem Rücktausch, vergifteter Figur, ablehnbarem Opfer, bereits verlorenem Material und unstabiler Kompensation.
- Mindestens 100 repräsentative Partien für Kosten, Coverage und Stabilität; zusätzlich ein kuratierter Stellungssatz mit fachlicher Beurteilung. Enthalten sind beide Farben, verschiedene Partiephasen und Blitz/Rapid.
- Für Brillant zunächst mindestens 95 % fachlich bestätigte positive Treffer auf einem zurückgehaltenen, von zwei qualifizierten Prüfpersonen beurteilten Satz. Zielwert, keine bereits gemessene Leistung; Stichprobengröße und Unsicherheitsintervall mitberichten. Meinungsunterschiede gesondert dokumentieren.
- Fehlerbilder, Klassenverteilung und CPU-Aufwand entscheiden über Anpassungen. Jede Anpassung erzeugt eine neue Policyversion. Niedrige Trefferzahl allein rechtfertigt keine Lockerung von Brillant.

## Quellen

Abgerufen am 30. November 2026. Die Quellen begründen das allgemeine Modell und technische Eigenschaften; unsere Zusatzschwellen stammen aus diesem Entwurf.

- Q1: [Chess.com: How are moves classified?](https://support.chess.com/en/articles/8572705-how-are-moves-classified-what-is-a-blunder-or-brilliant-etc) — veröffentlichte Verlustgrenzen, ratingabhängiger Ansatz und qualitative Sonderklassen.
- Q2: [Stockfish: WDL model](https://github.com/official-stockfish/WDL_model) — Ursprung und Kalibrierung der Engine-WDL-Werte.
- Q3: [Stockfish: Useful Data](https://official-stockfish.github.io/docs/stockfish-wiki/Useful-data.html) — WDL und Kosten von MultiPV; die aktuelle Dokumentation ersetzt keine Versionsbindung der eingesetzten Engine.
- Q4: [Chess.com: Why did my move classification change in Game Review?](https://support.chess.com/en/articles/11845102-why-did-my-move-classification-change-in-game-review) — unterschiedliche Analysetiefe kann Bewertungen verändern.
