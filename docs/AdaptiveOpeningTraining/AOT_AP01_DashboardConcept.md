# AOT-AP01 – Informationsarchitektur und Navigation

Der bestehende Einstieg im Dashboard bleibt, dort pro Nutzer die nächste sinnvolle Aktion anbieten. `ContinueLearning` bündelt Kurswiederaufnahme und persönliche Lernempfehlung, daneben stehen Repertoire und Tagesrunde. `StrategyCompetencies` liefert die bestehende Kompetenzübersicht. `#wissen`, `#partien`, Repertoire, Matchanalyse und Training bleiben an ihren vorhandenen Zielseiten. [Navigation](../../web/src/main.tsx) · [Wiederaufnahme](../../web/src/ContinueLearning.tsx) · [Designkonventionen](../UI_Design.md)

| Stelle | Inhalt und Aktion |
| --- | --- |
| Startdashboard | Kurs fortsetzen, fällige Übungen oder eine neue geprüfte Aufgabe. Kompetenzprofil und letzte Aktivitäten in vorhandene Karten einbinden. Fälligkeit und neue Aufgaben getrennt kennzeichnen. |
| Kursübersicht im bestehenden Kurs | Allgemeine Kapitel/Varianten und empfohlene Theorie. Persönlicher Lernpfad daneben als kontextabhängiger Abschnitt. Relevante Partien mit Farbe und Zeitformat in bestehende Partienliste durchreichen. |
| Persönlicher Abschnitt im Kurs | Eigene Fehler mit verifizierter Konsequenz und markierter Hypothese, wiederkehrende Muster mit Nenner, gefilterte Kompetenzen und Zeitverlauf. Fehlerdetail in der bestehenden Match-/Übungsnavigation öffnen. Filter für eigene Seite, Zeitraum und Variante, Mehrdeutigkeit sichtbar. |
| Tagesrunde und Übungsmodus | Fällige sowie neue verifizierte Aufgaben, Rücksprung zum Spiel und zur Theorie, gespeicherte Fortsetzung. Später Transfer und praktisches Stockfish-Training als klar beschriftete Aufgabenarten. |
| Matchanalyse | Eigene entscheidende Stellung, Belege und geprüfte Alternativen, Link zu freigegebenem Kapitel und `Stellung üben` bei geeigneter Aufgabe. Unvollständige Analyse zeigt Status und nächste prüfbare Aktion. |
| Entwicklung | Vergleichbare Fehlergelegenheiten nach Zeit und Ausführungsrolle. Trainings- und Spielbelege separat. Beispiel `2 von 9 vergleichbaren Gelegenheiten` statt einer unqualifizierten Fehlerquote. |

Brett, Navigation, Tastatur-/Fokusverhalten, deutsche Beschriftungen, Responsive-Stile und Versionstiefenlinks aus bestehenden Komponenten wiederverwenden. Leere/gesperrte Datenzustände klar formulieren. Keine Kompetenzzahl bei leerer Evidenz, keine erzwungene Variantenzuordnung. Bei zurückgezogener Kursfassung bleiben eigene Übungshistorie und ihre Verfügbarkeit unterscheidbar. Entwurfsdaten erscheinen nur in der Redaktion. [Lernkonzept](AOT_AP01_AdaptiveLearningConcept.md) · [MVP](AOT_AP01_MVP.md)
