# AP13 – Validierung und Veröffentlichung

Am 9. Dezember 2026 wurde die Veröffentlichung von **Damengambit 0.3.0** als Pilotkurs in der lokalen ChessOS-Anwendung überprüft. Angemeldete Lernende finden ihn unter **Eröffnungen lernen → Damengambit**. AP10 bis AP12 ergänzen Lern- und Redaktionsfunktionen auf derselben unveränderlichen Inhaltsfassung, sodass bestehende Kursstände und gespeicherte Pläne zugeordnet bleiben.

[Importpaket 0.3.0](../../../backend/data/knowledge/damengambit-0.3.0.json) · [Redaktionsvermerk 0.3.0](Review_0.3.0.md) · [Betrieb und Freigabekette](../../../backend/data/knowledge/README.md#freigabekette)

Der kanonische SHA-256-Inhalts-Hash `b0a9ebecdc08999de4f035b48d77edcc9cbdd5d7e63bcf08877c0a1f099ca3c9` verknüpft das Importpaket, die lokale Katalogfassung und die auf separater Datenbank nachvollzogene Veröffentlichung.

## Abnahme

| Bereich | Geprüft |
| --- | --- |
| Kurs, Aufgaben und Quellen | Sechs Kapitel, 14 sichtbare Theoriepfade, 14 Modulaufgaben und 24 strategische Übungen waren über die API der veröffentlichten Fassung erreichbar. Lösungsdaten blieben vor der Eingabe verborgen. Auswahl, Zugantworten, Sparring mit Stockfish, Speicherung und wiederholte Requests wurden geprüft. Der Katalog liefert eigene Erläuterungen und bibliografische Fundstellen. |
| Stockfish | Die Freigabe ist an Stockfish 17.1, die Engine-Identität und den Inhalts-Hash gebunden. Die Wiederholungsfreigabe berechnete alle 211 Modulprüfungen und neun strategischen Zugprüfungen erneut auf Basis der 346 lokal ausgeführten, identitätsgebundenen Suchnachweise. |
| AP10 | Das veröffentlichte Modul lieferte für ein neues Testkonto acht Fähigkeiten auf Stufe 0. Nach Bearbeitung der Kursaufgaben waren für alle acht Fähigkeiten Belege vorhanden. Ein zweites Konto erhielt sein eigenes leeres Profil. |
| AP11 | Der Plan konnte erstellt, aufgelistet und erneut geöffnet werden. Für ein leeres Konto wurden keine Partie-Schwerpunkte abgeleitet. Ein zweites Konto erhielt keinen Zugriff. Automatisierte Fälle mit eigenen Analysebelegen decken Varianten, bestätigte Fehler, veraltete Belege und Nachmessung ab. |
| AP12 | Normale Lernkonten erhielten keinen Redaktionszugriff. Automatisierte Fälle prüfen Vorschlagsrevisionen, Prüfbelege, Fachbestätigung, die neue Entwurfsfassung und die Wiederherstellung. |
| Datenbank und Betrieb | Die Migration einer Kopie von 0011 auf 0013 erhielt die vorhandenen Kurse, Versuche, Fortschritte und Lernpläne. Der Vergleich mit den Datenbankmodellen, der SQLite-Integritätscheck und die Compose-Konfigurationsprüfung waren erfolgreich. PostgreSQL-DDL wurde offline erzeugt. |

305 Backendtests mit der installierten Stockfish-Version, 21 Chrome-Browsertests und der Frontend-Build waren erfolgreich.

Die Prüfart der veröffentlichten Fassung ist `ai_assisted_editorial_pilot`. Eine unabhängige menschliche Fachabnahme und eine gemessene Trainingswirkung stehen aus. Die Tests der Modellanbindung verwenden simulierte Antworten. Für einen Live-Aufruf war kein Modellzugang konfiguriert. Eine externe Anwendungsinstanz und ein PostgreSQL-Server waren für diese Abnahme nicht verfügbar.

## Freigabe auf einer weiteren Instanz

Das Paket wird im Status **Entwurf** importiert. Die Redaktion prüft die Recherche, startet die Modulprüfung, dokumentiert die tatsächliche fachliche und didaktische Prüfung und veröffentlicht die Fassung anschließend. Der Prüfworker wird sowohl von `make dev` als auch von Docker Compose gestartet. Für eine technische Gegenprobe kann `scripts/smoke_knowledge_course.py --version 0.3.0 --report <Pfad>` die veröffentlichte Fassung auf einer temporären Kopie der lokalen SQLite-Datenbank durchspielen.
