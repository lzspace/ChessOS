# AP02 → AP03 – Fachliche Anforderungen an das Eröffnungswissensmodell

Stand: 8. Dezember 2026. Diese Übergabe beschreibt Anforderungen, keine produktive Migration. Grundlage sind die AP01-Bestandsaufnahme und die AP02-Austauschdateien. Der bestehende Kurs bleibt Version 0.2.2.

## 1. Bestehende Architektur weiterverwenden

`OpeningModuleVersion` speichert Payload, Originalpaket, kompilierten Graph, Engineevidenz und Audit getrennt. `knowledge_schema.py`, `knowledge.py` und `knowledge_adapter.py` bilden den Importvertrag. Referenzen und legale Historien werden bereits geprüft. Die Kursoberfläche kann Halbzüge erklären und Zug-/Auswahlübungen ausführen. Private Fortschritte, Versuche und persönliche Lernpläne sind Inhaltsversionen zugeordnet.

AP03 soll diese Grenzen erhalten. Eine neue Struktur- oder Quellenbehauptung aus JSON darf keine Systemfreigabe erteilen. Eine Änderung veröffentlichter Inhalte braucht eine neue Inhaltsversion; bestehende Versuche behalten ihre ursprüngliche Version und Aufgabenfamilie.

## 2. Benötigte Wissensobjekte

| Objekt | Vorhandene Grundlage | Benötigte Ergänzung |
| --- | --- | --- |
| SourceWork | `Source` | Autor, Ausgabe, Werkidentität; N03/N09 sind ein Werk, zwei Dateien |
| SourceFile | URI und Nutzungsvermerk | Hash, Zugriffsmethode, Volltext/Auszug, Druck-/PDF-Seiten, tatsächlicher Bearbeitungsumfang |
| SourcePassage | `locator` als Freitext | Stabile Datei-/Seiten-/Textanker; belegte Aussage und verfügbare Kapitel unterscheiden |
| KnowledgeClaim | `Claim` | Aussageart: explizite Quellenparaphrase, Synthese, Interpretation, Hypothese; Quellenbeleg und Engineevidenz nicht vermischen |
| VariantContext | `Path.selection_reason` | Fachliche Varianten-ID, Unterfall, Perspektive, eingeschlossener Umfang und Ausschlüsse; mehrere Pfade dürfen denselben Kontext erreichen |
| MechanismDefinition | Nur Textfelder | Wiederverwendbare Funktion mit Bedingungen, Ziel, Unterstützern, Gegenspiel, Risiken, Alternativen und Transfergrenze |
| PlanApplication | `Move.counterplay/rule` | Mechanismus an konkreter Position, eigene/gegnerische Seite, Vorbereitung, Durchführung, Unterbrechung und Planwechsel |
| StructureProfile | `structures: list[dict]` | Typisiert, referenzgeprüft, mit Herkunft, tatsächlichen Bauern/Feldern und strukturellen Übergängen; Profile können überlappen |
| PawnBreak | Bisher in Kommentaren | Ausführender Bauer, Ausgangsstellung, Vorbereitung, Unterstützer, Gegenreaktionen und neue Struktur |
| ReferencePosition | `Position`, Wurzel, Pfadkontext | FEN plus vollständige Historie und Quelle; gleiche Position ist nicht automatisch gleicher Analysekontext |
| BoardAnnotation | Unmittelbare Schlagpfeile zur Laufzeit | Redaktionelle Richtung/Absicht, konkrete Angriffe, Figuren-/Hebelziele, schwache Felder, nummerierte Sequenz; zeitliche Gültigkeit |
| ModelGame / GameSection | Kein eigenes Kursobjekt | Spieler/Event/Jahr soweit belegt, Hauptlinie, Vollständigkeit, Resultat bekannt/unbekannt, Abschnitte und eigene Lehrkommentare |
| ExerciseCandidate | `Exercise` | Aussagewahl, Brettsequenz, Feld-/Pfeilauswahl ohne Texteingabe; plausible Ablenkantworten und alternative Lösungen mit eigenem Prüfstatus |
| ValidationRecord | Workerbeleg und Review | Typ, Zielobjekt, Eingabefassung/-hash, ausführender Prüfer, Budget, Status, Zeitpunkt und Reichweite |
| CoverageDecision | `coverage` | Je Variante und Wissensdimension konkrete Belege oder offener Bedarf; globale Modulschwellen bleiben davon getrennt |

Die Austausch-IDs W/ST/PB/M/R/G/UE sind fachliche IDs. AP03 sollte sie stabil mit produktiven IDs verbinden; sie sind noch kein verbindliches SQL- oder API-Schema.

## 3. Beziehungen und Mehrfachzuordnungen

| Beziehung | Kardinalität / Beispiel |
| --- | --- |
| Werk → Datei → Passage | 1:n:n; zwei Dateien derselben Dlugy-Leseprobe zählen nicht als unabhängige Bestätigung |
| Aussage ↔ Passage | n:m; eine Synthese nennt mehrere Quellen und macht die Schlussfolgerung explizit |
| Variante ↔ Mechanismus | n:m; jede positive Verbindung enthält Stellung, Quelle, Beziehungstyp und Transfergrenze |
| Mechanismus ↔ Plananwendung ↔ Referenz | Eine Definition kann in mehreren Stellungen unterschiedlich ausgeführt werden |
| Struktur ↔ Referenz | n:m; ST01 und ST13 sind überlappende Ansichten derselben Karlsbader Stellung |
| Modellpartie → Abschnitt → Referenz | Ein konkreter Halbzug und seine vollständige Historie müssen wiederauffindbar bleiben |
| Übung → Referenz, Lernziel, Mechanismus | Jede Aufgabe braucht mindestens eine gültige Stellung und einen fachlich überprüfbaren Schlüssel |
| Lektion ↔ Plan/Struktur/Mechanismus | Wissen gemeinsam nutzen, ohne gleiche Züge oder gleiche Spielrichtung zu behaupten |
| Validierung → Objektfassung | Kein Prüfergebnis gilt nach einer bedeutungsrelevanten Änderung automatisch weiter |

VG01/VG02 sind tatsächliche Zugumstellungen. VG03–VG09 sind Ähnlichkeiten, Unterschiede oder Übergänge, keine identischen Positionen. Ein gemeinsamer Eröffnungsname oder erster Zug reicht nicht als fachlicher Zuordnungsbeleg.

## 4. Stellungsabhängige Voraussetzungen

Teilweise maschinenprüfbar: Figur auf e4, freier Strahl f3–a8, Zugrecht, legale Rochaderechte, isolierter d-Bauer und tatsächlich vorhandene Nachbarbauern. Andere Voraussetzungen bleiben redaktionell: hinreichende Königssicherheit, günstiger Abtausch oder ein tragfähiger Königsangriff.

Beide Arten sollen getrennt gespeichert werden. Ein lesbarer Autorenkommentar ist kein ausführbares Prädikat. Freitext darf nicht als beliebiger Code, SQL oder Zugrechtstrick ausgeführt werden. Falls AP03 deklarative Bedingungen einführt, soll es eine begrenzte, versionierte Menge verständlicher Brettprädikate geben.

R023/R024 liefern den ersten konkreten Abnahmetest: Mit e3 ist die Diagonale nach Qf3 frei; mit e4 wird sie blockiert. Ein zukünftiger Plan darf nicht allein wegen ähnlicher Bauernzüge zusammengefasst werden. R009/R034 testen den Unterschied zwischen schwarzem c- und e-Restbauern.

## 5. Brettannotation und zeitliche Bedeutung

- Ein Richtungspfeil bezeichnet einen Plan, keinen bereits legalen oder guten Zug.
- Ein potenzieller Angriff braucht Bedingung, Seite und Zeitbezug. Nach einer gegnerischen Antwort wird er neu geprüft.
- Ein konkreter Zugkandidat muss im passenden Zugrecht legal sein. Bei Umwandlung gehört die Figur zur Identität des Zuges.
- Eine nummerierte Sequenz besitzt Zwischenstellungen; spätere Pfeile werden erst in diesen Zwischenstellungen gezeichnet.
- R040 zeigt die Angriffsrichtung gegen h7, beweist aber kein korrektes Opfer. R022 trennt Springerumwandlung mit Schach und Damenumwandlung ohne Schach.
- Sichtbarkeit ist Teil der Übung: erklärende Pfeile/Lösungen werden erst nach dem Versuch gezeigt oder als Hilfe protokolliert.

Die vorhandene Funktion `training.threats` listet unmittelbare gegnerische Schläge und aktuelle Schachgebote. Sie ersetzt weder redaktionelle langfristige Drohungen noch eine vollständige taktische Berechnung. Die API darf diese Bedeutungen nicht unter einem unspezifizierten Pfeiltyp vermischen.

## 6. Validierung und administrative Freigabe

Vier getrennte Prüfungen sind erforderlich: Struktur/Referenzen, legales Nachspielen, konkrete Engineprüfung und fachliches/didaktisches Review. Die Engine prüft keine deutsche Antwortsemantik und bestätigt keine allgemeine Strategie. Für statistische Begriffe braucht es belegte Autorenformulierungen oder eigene angemessen erhobene Daten; AP02 liefert keine Explorerfrequenzen.

Die bestehende Freigabekette `draft → researched → validated → reviewed → published` und Rückzug bleiben erhalten. Erweiterte Objekte müssen ebenso hash- und versionsgebunden geprüft werden. Eingehende JSON-Angaben wie „validiert“ sind Herkunftsinformationen, keine Systemberechtigung. Eigene Rekonstruktionen dürfen nach Legalitätsprüfung nicht als Autorvarianten erscheinen.

Vor einer Veröffentlichung müssen offene Inhalte geschlossen oder aus dem konkreten Umfang ausgegliedert werden. UE025 ist wegen EV06 ausdrücklich gesperrt. Die numerisch instabilen Kandidaten aus EV02/EV07/EV08/EV10 dürfen keine stabile Bestzugklasse aus dieser Teilprüfung erhalten. Bestehende Freigabebelege bleiben getrennt von AP02-Evidenz.

## 7. Übungen und Nutzerfortschritt

AP02 liefert 35 Auswahlfragen sowie eine geführte Brettsequenz, eine Feldwahl und eine Pfeilwahl. Alle kommen ohne Texteingabe aus. Auswahlfragen prüfen Aussagen; falsche Aussagen dürfen nicht zu pauschalen Urteilen über andere legale Schachzüge umgedeutet werden. Strategische Mehrdeutigkeit muss durch passende Antwortform oder mehrere akzeptierte Antworten erhalten bleiben.

UE022/023/027/028/029 sind Wiederverwendungen vorhandener Aufgaben. Ihre Familien und Expositionshistorie sind zu berücksichtigen. Keine in der Theorie gezeigte Stellung wird durch eine neue ID zu einem unbekannten Transferfall. Neue Transferaufgaben benötigen getrennte Familien-/Stellungsplanung und dokumentierte Exposition.

`ModuleLearningProgress` bezeichnet Bearbeitung, nicht Beherrschung. AP03 darf alte Fortschritte nicht löschen, auf eine neue Fassung umetikettieren oder aus gelesenem Planwissen einen bestandenen Transfer ableiten. Erweiterungen brauchen eine nachvollziehbare Beziehung zur bisherigen Inhaltsversion.

## 8. Anforderungen an spätere individuelle Partienanalyse

Persönliche Zuordnung benötigt Stellung, Farbe, konkrete Entscheidung, Historie und bestätigte aktuelle Analyse. Eine bloße Variantenklassifikation darf keine persönliche strategische Schwäche diagnostizieren. Strukturähnlichkeit kann eine thematische Empfehlung begründen, aber keinen exakten Fehlernachweis.

Die Auswertung soll belegte vorhandene Wissensobjekte priorisieren. Neue aus Partien vorgeschlagene Erklärungen bleiben redaktionelle Vorschläge mit Herkunft, Revision und Freigabe. Private Partien/Versuche werden nicht ohne bewusste redaktionelle Entscheidung zu allgemeinen Modellpartien oder öffentlichen Daten.

## 9. Reihenfolge und Abnahmevorschlag für AP03

1. Fachliche Austauschdateien einlesen und Querverweise prüfen, ohne Status aus ihnen zu übernehmen.
2. Werk/Datei/Passage, Variantenkontext, Mechanismus und Plananwendung getrennt modellieren.
3. R023/R024 sowie R009/R034 als Prüfung korrekter Voraussetzungen durch alle Schichten führen.
4. Ein vertikales Beispiel mit Plan, Gegenspiel, Struktur, Annotation und Aufgabe umsetzen, etwa CH04 mit G02.
5. Administrative Fassung, Review und spätere Veröffentlichung mit aktueller Engine-/Inhaltsevidenz verbinden.
6. Alte Modulversionen, IDs, Aufgabenversuche und Fortschritte nachweislich erhalten.

Die Entscheidungen F01–F09 und D01–D07 aus dem Validierungsbericht gehören zur Übergabe. Sie dürfen beim Import nicht verschwinden. Tarrasch, Halbslawisch und andere zusätzliche Systeme bleiben ohne hinreichenden Kapitelbeleg offene Erweiterungskontexte. AP03 soll keine Vollständigkeit aus der Existenz eines Variantenlabels ableiten.
