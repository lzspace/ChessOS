# AP10 – Strategisches Kompetenzmodell

Das persönliche Profil zeigt acht Fähigkeiten aus den [AP09-Übungen](AP09_Strategische_Uebungen.md). Jede Fähigkeit hat eine Stufe von 0 bis 5 und aufklappbare Nachweise mit der konkreten Aufgabe, der Bewertung und verwendeten Hilfen. Im Dashboard erscheint das Profil nach dem ersten Nachweis. Im geführten Lernpfad findest du es unter **Kursmaterial und weitere Übungen → Kompetenzprofil ansehen**. Dieselbe Schaltfläche gibt es in der freien Übungsrunde.

## Stufen und Nachweise

| Stufe | Aussage | Voraussetzung |
| --- | --- | --- |
| 0 | Noch nicht gelernt | Für diese Fähigkeit liegt noch kein Nachweis vor. |
| 1 | Konzept kennengelernt | Hinweis, Bedrohungspfeile oder Analyse aufgerufen oder einen bewerteten Versuch abgeschlossen. |
| 2 | Konzept verstanden | Eine Plan- oder Vergleichsfrage beim ersten Versuch ohne Hilfe gelöst. |
| 3 | In bekannten Stellungen angewendet | Eine Brettaufgabe beim ersten Versuch ohne Hilfe gelöst oder den vorgesehenen Planzug im Stockfish-Training gespielt. |
| 4 | Auf eine zurückgehaltene Stellung übertragen | Eine AP09-Transferaufgabe im ersten Versuch ohne Hinweis, Bedrohungspfeile oder Analyse gelöst. |
| 5 | Wiederholt praktisch angewendet | In zwei vollständigen Stockfish-Aufgaben aus unterschiedlichen Startstellungen jeweils beim ersten Versuch ohne Hilfe den vorgesehenen Planzug gespielt. |

In AP09 sind Eröffnungstheorie, Bauernstrukturen, strategische Spielpläne, Figurenmanöver, Bauernhebel, Bedrohungserkennung, gegnerisches Gegenspiel und variantenübergreifender Transfer den jeweiligen Aufgaben zugeordnet. So liefert etwa SE21 mit `fxe3` einen Nachweis zu Gegenspiel und Bedrohungserkennung. SE23 und SE24 liefern gemeinsame Praxisnachweise für Spielpläne und Bauernhebel. Welche Stufen eine einzelne Fähigkeit erreichen kann, hängt von den Aufgaben der Kursversion ab.

Jede Fähigkeit zeigt die höchste bisher belegte Stufe. Die Anzahl bearbeiteter Aufgaben zählt Aufgabennummern einmal. Ein Fehlversuch sowie eine unterstützte oder bereits bekannte Wiederholung bleiben nachvollziehbar. Die Stufe 4 bezieht sich auf die in AP09 gegenüber dem Kursmaterial zurückgehaltenen Stellungen. Die Prüfung umfasst die im Übungssystem beobachtete Vorgeschichte und seit AP11 exakte Stellungen aus eigenen importierten Partien. Eine frühere Kenntnis außerhalb der App lässt sich daraus nicht ableiten.

## Daten und Betrieb

Migration `0012` fügt `strategy_practice_attempts` hinzu. Sie speichert Versuche mit Nutzer, Kursversion, Aufgabe, gespielten Zügen, Hilfen und der angewendeten Bewertungsregel `strategy-competencies-v1`. Bei mehrteiligen Aufgaben muss jeder weitere Zug an die vom Server bestätigte Historie anschließen. Derselbe bestätigte Schritt kann nach einem Netzwerkfehler erneut angefragt werden. Gleichzeitige Versuche zu einer Transferaufgabe liefern höchstens einen selbstständigen Erstnachweis.

Die API liefert das eigene Profil über `GET /v1/strategy-competencies` und das Profil zur laufenden Kursversion über `GET /v1/opening-modules/{version_id}/strategy-practice/competencies`. Redaktionsversuche erscheinen nach Anmeldung mit Redaktionsrolle als eigene **Redaktionelle Vorschau**. Der Lernfortschritt im Dashboard verwendet weiter seine bestehenden Kursdaten und Fortsetzungslinks.

Nach der Migration können bereits importierte AP09-Entwürfe weiterverwendet werden. Frühere AP09-Antworten aus einem alten Tab wurden lokal gehalten. Die Nachweise beginnen daher mit den neuen Versuchen. Der redaktionelle Freigabestatus des Entwurfs gilt weiterhin.
