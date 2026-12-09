# AOT-01 – Vertikaler Damengambit-MVP

## Erster nutzbarer Durchstich

Eine abgeschlossene Standardpartie auswählen oder wie heute aus Chess.com importieren. Die App ordnet Katalogfamilie und konkrete Kursvariante mit belegtem Matchply zu. Bei mehreren plausiblen Varianten ist die Auswahl offen sichtbar. Aus einer qualifizierten, eigenen, durch Spielzug und mindestens eine bessere Alternative bestätigten Position entsteht ein Fehlerbeleg. Ein überprüfbarer Regelbefund nennt Mechanismus und Konsequenz; optional erhält er eine getrennte, vorsichtig formulierte Ursachenhypothese. Eine passende freigegebene Theoriepassage führt zum interaktiven Versuch an der Originalstellung. Geeignete geprüfte Alternativen werden akzeptiert. Die Tagesrunde schreibt Versuch und gemäß S7 abgeleiteten Termin gemeinsam und bietet die Aufgabe bei Fälligkeit erneut an.

Die Architektur parametrisiert Modulversion/Quelle, Wiedererkennung und Regelprofil. Das Damengambit wird über die beim MVP explizit gewählte Inhaltsversion konfiguriert.

## Begrenzter fachlicher Fallback

Start mit wenigen durch die Redaktion und Fachprüfung abgenommenen exakten Referenzstellungen, Seiten, zulässigen Zügen, konkreten Gegenvarianten und Mechanismenreferenzen. AP11-Regelsätze als Ausgangsmaterial, das konkrete veröffentlichte Wissensstück als Rechts- und Quellenbezug verwenden. Spielpfad oder Umstellung muss zur Referenz passen, und Remis-/Historienunterschiede dürfen die Aussage nicht ändern. Kein beliebiges Patternmatching oder KI-Etikett. Technisch kann ein redaktioneller MVP-Test mit privater isolierter Testfassung laufen. Für öffentliche Nutzung braucht die Zuordnung eine veröffentlichte Fassung mit freigegebenen Aussagen und Regelprofil. 0.2.2 ist als kompiliertes Pilotmaterial prüfbar. Die 0.3.0-Strategieartefakte benötigen bisher fehlende Quellen-/Fach-/Enginefreigaben. Wenn die Pilotfassung keinen passenden fachlich freigegebenen Fall bietet, bleibt die öffentliche Vollabnahme offen, S4 darf separat seine bewährte Übung anbieten. [Freigabestand](AOT_AP01_Bestandsaufnahme.md) · [Matching-Vertrag](AOT_AP01_MechanismDetectionConcept.md)

## Konkreter Prüfkandidat

Nach `1.d4 d5 2.c4 e6 3.Nc3 Nf6 4.cxd5 exd5 5.Bg5` ist Schwarz am Zug. Der 0.2.2-Kurs enthält die Position bei Ply 9 in `CH02/P01` und `CH02/P11`. Im Strategieentwurf referenziert `R032/SE08` die Entwicklungszüge `…Be7` und `…Nbd7`; `…Ne4` ist ein geeignetes negatives Beispiel für die relative Fesselung. Die echte Stichprobe bestätigt den konkreten Damenverlust nach `…Ne4 Bxd8` mit einem Bewertungsverlust von über 500 cp. Beide Lernzüge lagen bei beiden Budgets innerhalb von 5 cp in dieser separaten Stichprobe. Die freie erste Wahl wechselte. Die S4-Regel für stabilen Bestzug und die AP06/AP07-Annahme mehrerer guter Lernantworten sind hier eigenständig zu prüfen. Für eine fachliche Freigabe müssen insbesondere die Folge `…Bb4`, die vollständige materielle Konsequenz und der konkrete Mechanismen-/Quellenbezug geprüft werden. Der Fall ist damit ein Prüf- und kein Abnahmenachweis. [Engine-Stichprobe](AOT_AP01_TestStrategy.md) · [0.2.2-Kurs](../../backend/data/knowledge/damengambit-0.2.2.json) · [SE08](../../backend/data/knowledge/damengambit-ap09-practice.json)

## Schnittstellen und Umsetzung

| Schicht | Minimaler Umfang |
| --- | --- |
| Datenobjekte | `Game/Move`, `GameOpening/PersonalOpeningMatch`, laufgebundener Bewertungsbeleg, stabiler privater Fehleranker mit Regel- und Wissensreferenz, `TrainingTask/TrainingAttempt`, `ReviewState/StudySession/StudyItem`. |
| API | Bestehende Spiele, Sync und Analyse lesen/auslösen. Eine additive private Leseprojektion je Spiel bzw. Entscheidung für Zuordnung, geprüften Befund, Theorie- und Aufgabenlink. Geprüfte Aufgabe einmalig materialisieren oder referenzieren. Bestehende Schreib-/Lesepfade für Tagesrunde, Hilfe, Antwort und erneuten Start beibehalten. |
| Backend | PGN-/Katalog-/Kursmatcher, bestätigte Entscheidungsselektion, enger Referenzadapter, idempotente Aufgabenverknüpfung, bestehender Prüfungsscheduler. Private Transaktionen und Referenz-/Freigabegate je neuem Lernschritt. |
| Frontend | Matchanalyse mit Kontext und `Stellung üben`, Kurslink auf konkrete Passage, bestehendes Trainingsbrett mit Lösung/Beleg und vorhandene Tagesrunde für das erneute Anbieten. |
| Voraussetzungen | AOT-AP02/03/04/05/06/07/08 im MVP-Umfang, Nutzer- und Versionsschutz aus AOT-AP16, vorhandene Basismigrationen, laufender Stockfish und freigegebener Pilotfall. AOT-AP09/13 nur für unmittelbare Kursverlinkung und bestehende Einstiege. |

## Akzeptanzfälle

| Test | Erwartung |
| --- | --- |
| MVP-01 Eigene Partie und Umstellung | Spiel gehört dem Nutzer, exakter Variantentreffer mit Quelle oder belegter Mehrdeutigkeit. PGN und Brett legal reproduzierbar. |
| MVP-02 Entscheidung und Alternative | Eigene Seite, Stellung vor dem Zug, zwei bestätigte vergleichbare Suchpaare, legale wirksame Gegenlinie. Gute Theorieabweichung bleibt ohne Fehlerdiagnose. |
| MVP-03 Wissensbezug | Mechanismus durch freigegebene Referenzregel, Theoriepassage im veröffentlichten Kurs, Erklärung verlinkt auf Beleg. Unzureichende oder zurückgezogene Version bleibt gesperrt. |
| MVP-04 Versuch | Zwei geeignete Lösungen akzeptieren. Hilfe getrennt speichern. Falscher Zug erhält nachvollziehbare Gegenlinie. Kein Freitext und keine Voraboffenlegung der Antwort. |
| MVP-05 Wiederholung | Versuch und Termin einmalig, bei erneutem Request dieselben Daten. Vor Fälligkeit kein entsprechender fälliger Slot, bei fälliger Zeit erneut in der Tagesrunde. |
| MVP-06 Revision und Zugriff | Reanalyse erzeugt keinen zweiten aktiven Fehler für dieselbe Entscheidung. Alte Versuche nachvollziehbar. Fremder Zugriff abgelehnt. Modulfortschritt und S4/S7-Altaufgaben bleiben abrufbar. |

Aus dem ersten Durchstich ausgegrenzt sind beliebige PGN-Uploads, allgemeine strategische Erkennung, alle 13 Diagnosetypen im Produkt, lernende Intervallmodelle, automatischer Transfer-/Sparringkatalog, neue Vollansichten, Wirksamkeitsauswertung und KI-Generierung. Die Roadmap trägt diese Erweiterungen nach dem Durchstich. [Referenztests](AOT_AP01_TestStrategy.md) · [Roadmap](AOT_ROADMAP.md)
