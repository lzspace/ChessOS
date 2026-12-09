# AOT-AP01 – Übungen, Lernpfade und adaptive Wiederholung

## Wiederverwendungs- und Erweiterungsmatrix

| Bestehender Übungsweg | Interaktion, Bewertung und Nachweise | Eignung für AOT und offene Erweiterung |
| --- | --- | --- |
| S4 und S6, eigene Entscheidung | Privat erzeugte Einzugaufgaben aus Qualifikation und Enginebelegen. Figuren ziehen bzw. Ziel wählen. Begründung, Alternativzugprüfung, Replays, Hinweisstufen, Bedrohungspfeile und Link zu Partie/Stockfish im neuen Tab. Fortlaufende Reihe und gespeicherte Versuche. S6 filtert frühe wiederkehrende Entscheidungen. | Direkt für geprüfte Originalstellung und Wiederholung verwenden. Mechanismus, Ziel, freigegebene Theorie und Alternative mit Lösungskontext ergänzen. Aufgaben aus beliebigen Stellungshypothesen werden heute nicht angenommen. |
| S5, taktische Muster | Motive aus überprüften Varianten und eine eigene Qualifikationsstatistik für die technische Vorschau. | Gemeinsame Hinweise und S4-Übungsziele nutzen. Eine qualifizierte unmittelbare Bedrohung mit eigener Feldauswahl, plausiblem Gegenbeispiel und Lösungsprüfung ergänzen. |
| S6a, freigegebene Modulaufgaben | `move_choice`, `opponent_response`, einfache und Mehrfachauswahl. Aufgaben an Modulversion und Pfad. Legale Moves und Lösungshistorie, Antwortfeedback, Optionen, wiederholbare Sitzung, Hilfe-/Analyseexposition. | Öffentliche Theorie-/Wissensaufgaben und Mehrfachauswahl weiterverwenden. Eigenes Replay bleibt privater Aufgabenursprung. Lösungsdarstellung und Auswertung des vollständigen Zugsatzes beibehalten. |
| AP05–AP08, Varianten und Modellpartien | Lehrpfad, Positionsvergleich AP06 mit Auswahl, referenzgebundene zuschaltbare Pfeile/Felder, Modellreplay und Fundstellen. | Für Einführung und Transferkontrast wiederverwenden. Zurückgehaltene Gegenbeispiele und Übungsevidenz getrennt erfassen. Modellreplay ist Exposition. |
| AP09, strategische Redaktion | Feld-/Regionswahl, Pfeile, Figurenbewegung, Optionen, mehrzügiges Figurenmanöver mit kuratierter Antwort, Bauernhebel, Prophylaxe, Planwahl, Vergleich, Transfer und dreizügiges Sparring mit Engineantwort. Feedback mit geeigneten Zügen/Feldern, Hilfe und Analyse-Tab. Runde im Tab, AP10-Versuchsbelege in DB. | Wiederverwendbare Antwortadapter je Typ und Board-UI. Für Generierung aus eigenen Partien benötigen alle Typen expliziten Prüfer, Gegenbeleg und ein versioniertes Ziel. Praktische Umsetzung erfordert Antwortbreite, Zielprüfung und Abbruchzustand über den bisherigen Hebeltest hinaus. |
| S7, Tagesrunde | Fällige S4-Familien zuerst und neue nach Wiederkehr/Schwere. Budget, Tagesstatus und Wiederaufnahme; ohne Freitextantwort. | Ein Scheduler und ein Eintrag pro Item. Private Aufgaben mit Zielen koppeln, andere Origins gezielt integrieren. Hinweise, Lösungsexposition und Rundenzustand bis zum Abschluss erhalten. |

Alle Antworten laufen über Brett, Pfeile, Züge, Felder oder fokussierbare Auswahloptionen. Optionale Bestätigung/Widerlegung nutzt dieselben bedienbaren Auswahlmuster. Serverseitige Legalität und Antwortschlüssel sind verbindlich, Bewertungsdetails und Lösungen erscheinen im passenden Feedbackstadium. Analyse-Links öffnen die korrekte Quellrevision oder ihren zulässigen Snapshot. Auflösung in einem neuen Tab vor dem ersten Versuch zählt als Hilfe. [Training](../../backend/app/training.py) · [Antworttypen](../../backend/app/knowledge_practice.py) · [Modulaufgaben](../../backend/app/knowledge_learning.py) · [Training-UI](../../web/src/Training.tsx) · [Strategie-UI](../../web/src/StrategyPractice.tsx)

## Ist-Fortschritt und Zielkompetenzen

`ModuleLearningProgress` speichert Lese-/Kapitelstand und Übungsabschluss je Modulversion mit letzter Berührung. Die Modulversuche liefern Antwort und Hilfen, `TrainingAttempt` die S4-/S7-Fehlerhistorie, `ReviewState` die bisherige Fälligkeit. `StrategyPracticeAttempt` persistiert Hilfe, Antworten, Zeitpunkte, frühere Exposition und vom AP10-Bewerter abgeleitete Stufe. AP10-Achsen beschreiben vornehmlich Themen wie Bauernstrukturen, Figurenmanöver, Hebel oder Gegenspiel. Aggregation nach Modulversion blendet Vorschau in öffentlichen Profilen aus. Lernziele und Mechanismen sind teilweise über Aufgaben-/Kursdaten auflösbar. Fehlende Dimensionsnachweise fallen im bestehenden Aggregat auf Stufe 0 mit der Beschriftung „Noch nicht gelernt“. Ein gesonderter Status für unbeobachtete Fähigkeiten, ein einheitlicher Kompetenzverlauf und ein gemeinsamer Nenner der Versuche fehlen. [Fortschritt](../../backend/app/knowledge_progress.py) · [AP10](../../backend/app/knowledge_competencies.py) · [Versuchsservice](../../backend/app/knowledge_practice_attempts.py)

| Neue Nachweisdimension | Minimaler Nachweis und Grenze |
| --- | --- |
| Eröffnungstheorie | Versionierte Kante oder Theorieentscheidung mit vertretbaren Alternativen. Kürzlich vorgezeigte Lösung als Exposition. |
| Strategisches Verständnis | Quelle/Mechanismus und kontrastierende Entscheidung mit Begründungsoptionen. Einzelner Zug allein lässt das Verständnis offen. |
| Erinnerung an bekannte Stellungen | Identisches Lernziel nach Speicherdauer und ohne Hilfe, Zeit und Exposition erhalten. |
| Selbstständige Planwahl | Erstentscheidung an unveröffentlichter Prüfstellung, zutreffende Plan-/Alternative und Gegenspiel. |
| Bedrohungserkennung | Relevante Stelle oder legaler Gegnerzug ohne vorab sichtbaren Lösungspfeil. |
| Wissenstransfer | Vorwissen belegt, gleiche Regel in unabhängig zurückgehaltener anderer Stellung, Ergebnis mit Expositionsprüfung. |
| Praktische Anwendung | Zielerreichung gegen Engine oder in vergleichbarer eigener Partie. Belegquelle getrennt halten. |
| Langfristige Wissensfestigung | Wiederholte späte, unabhängige Abrufe oder praktische Gelegenheiten. Zeitfenster und Anzahl sichtbar. |

Für jede Achse bieten wir `unbeobachtet`, Belegstufe und Beleganzahl/Frische. Fehler können den Bedarf erhöhen. Unbeobachtete Achsen erzeugen keine schlechte Punktzahl, Kursabschluss und Spielresultat ersetzen keine Kompetenzmessung. Themen aus AP10 als getrennte Filter nutzen, ohne bestehende Stufen rückwirkend umzudeuten.

## Scheduling

Aktuell speichert S7 `ReviewState(user_id, family)` und trennt Tagesrunde/Item/Versuch. Die Familie ist der Hash des normalisierten Brettschlüssels. Ohne Hilfe akzeptiert steigt die Stufe über 1/3/7/14/30 Tage. Bei falsch zurück auf Stufe 0 mit einem Tag, bei Hilfe ohne Aufstieg ein Tag, bei unsicherer Entscheidung bleibt der Zustand stehen. Zeitbudget und Präsenzzustand sind getrennt und fällige Familien werden zuerst gewählt. [S7](../../backend/app/study.py)

| Verfahren | Eignung |
| --- | --- |
| Feste Intervalle | Einfacher Vergleich und initiale Baseline, geringe Anpassung an Fehler und Hilfe. |
| Regelbasierte adaptive Intervalle | Vorhandener implementierter S7-Mechanismus, reproduzierbar und geringe Datenerfordernisse. Für MVP geeignet. |
| SM-2 | Leichte adaptive Qualitätsskala, erfordert konsistente Antwortgrade. Für Mehrzüge, Hilfen und weiche Lernziele separat kalibrieren. |
| FSRS | Potenzial für Erinnerungsintervalle bei langen und konsistenten Reviewverläufen. Bedarf Zeit-/Bewertungsverlauf, Vergleichsstichprobe und Revisionskontrolle. |
| Hybrid | Gedächtnis je Aufgabenfamilie mit getrenntem Mechanismen-/Transferbedarf verbinden. Priors und Nenner aus späterem Belegmaterial, getrennte Beurteilung vor Umstieg. |

**MVP-Regel.** S7-Intervalle für konkrete Originalstellung und Lernziel wiederverwenden. `new / due / scheduled / paused / retired`, `due_at` in UTC, Zeitzone für nächste lokale Sitzung, letzter Wertungsversuch, Policy und Versionszähler, Hilfs- und Expositionsgrad, Stufe und Zielrevision. `uncertain` bleibt nachvollziehbar und kann erneut geprüft werden. Nutzerantwort und beurteilbarer Reviewzustand werden gemeinsam aktualisiert. Quellenrückzug oder entwertete Aufgabe pausiert ihren Slot, Versuch bleibt historisch.

**Reihenfolge.** Fällige Items nach Überfälligkeit, danach Häufigkeit über verschiedene Partien, objektive Schwere, didaktische Relevanz, Repertoirebezug und jüngste belastbare Wiederkehr sortieren. Zeitfenster und jüngste Hilfe steuern Termin bzw. Gewicht, nachgewiesener Transfer reduziert den Bedarf im Mechanismusziel. Älteres Wiederauftreten öffnet den Mechanismenbedarf wieder, ohne historische Zielleistungen zu löschen. Pro Sitzung Budget und eng verwandte Aufgabenfamilien begrenzen. Neue Aufgaben können erst nach Prüfung in die Warteschlange.

**Später.** Wiederholung eines bekannten Zuges misst Abruf der konkreten Position. Mechanismenbeherrschung verlangt mehrere verschiedene Stellungen und Anwendungsepisoden. FSM-/Intervallvergleich oder FSRS zunächst mit versioniertem Offline-Replay und zukünftiger Evaluationsgruppe prüfen. Getrennte Retentions-, Transfer- und Repertoiremaße verwenden.

## Drei Lernbereiche

| Bereich | Aufbau und Verlauf |
| --- | --- |
| Allgemeiner Eröffnungskurs | Freigegebener, belegter Inhalt im vorhandenen Kurskatalog, auch ohne eigene Partiebelege aufrufbar. |
| Individueller Lernpfad | AL1-Snapshot mit Repertoire-/Spielseitenfilter und Auswahlgründen, erweitert über bestätigte eigene Entscheidungen. Reihenfolge aus benötigten Vorkenntnissen, priorisierten Lernzielen und vorhandenen Inhalten. Planrevisionen behalten den genauen Quellstand und zeigen veraltete Bezüge. |
| Adaptiver Wiederholungspfad | Tagesrunde füllt geprüfte Originalstellungen und später wechselnde Ziele, neue Transfer-/Praxisaufgaben und Reviewhistorie ein. Prioritäten werden mit neuen Partien und Versuchen aktualisiert. |

Ein persönlicher Eintrag enthält Lernbedarfsgrund, eigene Stellung, aktuelle freigegebene Fundstelle, sachliche Konsequenz und separat Hypothese, Mechanismus, vergleichbare Modellpartie, Verständnisaufgabe, Originalwiederholung und Transferaufgabe gemäß Verfügbarkeit. Zuerst vorhandene verknüpfte Inhalte auswählen. Fehlender Fachbeleg führt zu gekennzeichnetem Grundlagenangebot oder ausgelassenem Segment. Eigene Empfehlungen verändern keine Kursversion. [AL1](../../backend/app/personal_lessons.py) · [MVP](AOT_AP01_MVP.md)
