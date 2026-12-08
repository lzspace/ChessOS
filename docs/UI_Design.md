# Oberfläche: Kursbereich und gemeinsames Farbsystem

Stand: 1. Dezember 2026. Gestalterische Orientierung: die vom Nutzer bereitgestellten Kursübersichten. Eigenständige Umsetzung mit dunklen Flächen, Türkisakzenten, klarer Typografie und nummerierten Kapiteln; keine übernommenen Markenbilder, fremden Kursinhalte oder fingierten Zusatzfunktionen.

## Umgesetzte Ansichten

- Gemeinsames Farbsystem in `web/src/theme.css`: Hintergrund, Flächen, Text, Rahmen, Aktionen und Rückmeldung über CSS-Variablen. Anmeldung, Navigation, Dashboard, Repertoire, Partieanalyse und Training verwenden dieselbe Grundgestaltung. SVG-Icons benötigen keine zusätzliche Bibliothek und keine externen Ressourcen.
- Kurskatalog: Suche über Titel/Umfang, Farbfilter, reale Zahl verfügbarer Kurse, Kurskarten und Einstieg in die Übungen. Eine einzelne verfügbare Karte verwendet auf großen Bildschirmen die volle Zeilenbreite. Empfehlungen erscheinen nur mit tatsächlicher API-Evidenz. Es werden weder Kursfortschritt noch Schwächen oder Häufigkeiten erfunden.
- Kursübersicht: nummerierte Kapitel, tatsächliche Zahl sichtbarer Lernpfade, Variantenwahl und eigener Übungseinstieg. Reservierte Vergleichspfade bleiben entsprechend dem API-Vertrag im Erklärmodus verborgen.
- Lernansicht: Brett und Notation neben der Kernerklärung; Zweck und Prüffrage direkt sichtbar, Gegenspiel/Alternativen/Zugreihenfolge und weitere Details aufklappbar. Stockfishanalyse öffnet weiterhin einen neuen Tab.
- Aufgaben: tatsächlicher Bearbeitungsfortschritt, Auswahlkarten und Rückmeldung einschließlich Kennzeichnung richtiger sowie falsch gewählter Antworten. Antworten werden erst nach dem Versuch hervorgehoben. Abschlussansicht ohne erfundene Lernwirkung.
- Kleine Bildschirme: Navigation horizontal scrollbar, Inhalte und Brett untereinander, flexible Karten, Fokusmarkierungen und Beachtung reduzierter Bewegung. Kennzeichnung des Pilotstatus sowie Quellen und Umfangsgrenzen bleiben zugänglich.

Die Komponentengestaltung ändert keine Kursinhalte, Freigaben, Antwortschlüssel oder privaten Lerndaten.

## Prüfung und Grenzen

`npm run build --prefix web` besteht einschließlich TypeScriptprüfung und Vite-Produktionsbuild. `git diff --check` besteht. Textkontraste der gemeinsamen Hauptfarben wurden rechnerisch nach relativer sRGB-Luminanz geprüft; dies ersetzt keine vollständige Barrierefreiheitsprüfung.

Die neue Browserprüfung in `web/tests/knowledge_design.spec.ts` deckt Suche, Farbfilter, Kapitelwahl, Zugerklärung, Analyseverknüpfung, Aufgabenwechsel und mobile Seitenbreite ab. Sie ist **noch nicht erfolgreich ausgeführt**: Der automatisierte Chrome-Prozess bricht in der lokalen Sandbox beim Start ab (SIGABRT/EPERM); die separate Browserverbindung wurde vor der Sichtprüfung der neuen Ansichten unterbrochen. Für diesen ursprünglichen Prüfstand lagen keine bestätigten Screenshots vor. Die spätere manuelle Browserprüfung der textfreien Übungsansichten ist unten dokumentiert; sie ersetzt keine erfolgreiche Ausführung der gesamten Playwrightsuite.

## Isolierte Vorschau und Wiederholung der Prüfung

Die Vorschau verwendet die tatsächliche versionierte Inhaltsfassung mit simulierten API-Antworten. Sie liest keine Nutzerdatenbank und leitet keine API-Anfrage an den echten Backendserver weiter. Der Vorschaupfad liegt unter `web/tests`, ist kein Produktions-Build-Einstieg und vergibt keine Anmeldung im Trainer. Die generierte Fixture ist ignoriert und kann neu erstellt werden.

```sh
.venv/bin/python scripts/prepare_ui_preview.py
npm run dev --prefix web -- --port 5173
```

Mit laufendem Vite-Server: `http://127.0.0.1:5173/tests/ui-preview.html#wissen`. Der Benutzername „Vorschau“ kennzeichnet die simulierte Ansicht. Sie dient der Oberflächenprüfung, nicht als Kursfreigabe- oder Lernerfolgsnachweis.

In einer Umgebung mit startbarem Playwrightbrowser:

```sh
cd web
npx playwright test --config playwright.preview.config.ts
```

Bei Nutzung eines bereits installierten unterstützten Chrome kann `CHESS_TEST_BROWSER_CHANNEL=chrome` gesetzt werden. Die Tests erzeugen bei erfolgreichem Browserstart Desktop-/Mobilaufnahmen unter dem ignorierten Verzeichnis `web/test-results`. Die normale Anwendung bleibt unter `http://127.0.0.1:5173/` erreichbar; für die Anzeige der Änderungen genügt beim laufenden Entwicklungsserver ein Neuladen.

## Nachkorrektur: Kapitel und Wiederholungen

Beim Öffnen eines Kapitels weicht die vollständige Kapitelübersicht einer kompakten nummerierten Navigation. Das aktive Kapitel ist hervorgehoben; Varianten und Einleitung bleiben innerhalb des Kapitels verfügbar. Die Übersicht ist über einen eigenen Zurückbutton erreichbar.

Nach einer Zugantwort lässt sich die Ausgangsstellung erneut bearbeiten. Modulwiederholungen erhalten eine separate, als exponiert markierte Sitzung; der ursprüngliche Versuch und der Fortschritt der ursprünglichen Runde bleiben erhalten. Die Stockfishverknüpfung übernimmt den aktuell angezeigten Variantenpräfix, einschließlich des Lösungszuges nach „Richtigen Zug zeigen“.

## Gespeicherter Modulfortschritt und Zugnavigation

Migration 0010 ergänzt privaten Fortschritt je Nutzer/Inhaltsversion. Ein Modulstart wird beim Öffnen der Kapitel oder Starten der Übungen dokumentiert. Gespeichert werden erreichte Pfadenden, der zuletzt betrachtete Halbzug und der Bezug zur Übungssitzung. Bearbeitete Aufgaben werden aus den tatsächlichen Versuchen über diese Inhaltsversion abgeleitet; Wiederholungen zählen pro Aufgabe nur einmal.

100 Prozent bedeuten: mindestens ein öffentlicher Lernpfad je Kapitel bis zum Ende betrachtet und alle Modulübungen bearbeitet. Dies ist eine Bearbeitungsanzeige, keine Beherrschungs- oder Transfermessung. Das Dashboard zeigt begonnene, veröffentlichte Module unter „Hier geht’s weiter“ und entfernt sie bei 100 Prozent aus diesem Bereich. Der gespeicherte Verlauf bleibt erhalten. Bei mehreren gestarteten Versionen derselben Modulfamilie erscheint die zuletzt aktive Version.

`GET /v1/learning-progress` liefert ausschließlich den eigenen aktiven Fortschritt. `PUT /v1/opening-modules/{version_id}/progress` speichert einen validierten öffentlichen Pfad/Halbzug. Verborgene Übungspfade werden nicht als Lesefortschritt akzeptiert. Dashboardlinks setzen den gespeicherten Kapitelpfad beziehungsweise eine unvollständige Übungssitzung fort. Bestehende Modulstarts werden bei der Migration übernommen.

In der Kapitelansicht und beim Nachspielen einer Aufgabenvariante stehen oberhalb des Brettes zusätzlich „Vorherigen Zug“ und „Nächsten Zug zeigen“ bereit. Pfeiltasten links/rechts bedienen denselben Variantenstand. Eingabefelder, Textbereiche und Auswahlfelder behalten ihre normale Tastaturbedienung.


## Textfreie, fokussierte Übungsansicht

Das optionale Reflexionsfeld wurde aus der gemeinsamen Zugaufgabe entfernt. Modulübungen, normale Quellaufgaben und Tagestraining benötigen damit keine Freitexteingabe. Die Oberfläche sendet auch kein Reflexionsfeld mehr mit der Antwort; vorhandene historische Einträge und der kompatible Backendvertrag bleiben erhalten.

Zugaufgaben und Auswahlfragen verwenden dieselbe Aufgabenkarte mit Zugrecht, kompakter Frage, abgesetzten Hinweisen und gebündelten Aktionen. Die Karte streckt sich nicht mehr künstlich auf Bretthöhe. Rückmeldung, erneuter Versuch, Lösung, Varianten-/Pfeiltastennavigation und Stockfishverknüpfung bleiben nutzbar. Auswahlfragen behalten Radio-/Checkboxantworten, Umwandlungszüge ihre Figurenauswahl. Es gibt keine zusätzlichen Freitextfelder in der Übung. Die übergeordnete Beschriftung ist während der Übungen kompakter, damit das Brett früher sichtbar wird.

Tatsächlich geprüft am 1. Dezember 2026: TypeScript-/Produktionsbuild und `git diff --check`. Außerdem manuelle Bedien-/Sichtprüfung über den In-App-Browser mit der isolierten UI-Vorschau: Modul-Auswahlfrage inklusive Antwortprüfung, Modul-Zugaufgabe inklusive Hinweis, normales Training und Tagestraining. In den geprüften Aufgaben wurden jeweils null Freitextfelder festgestellt. Bei 390 × 844 Pixeln: einspaltiges Layout, Kartenbreite 354 Pixel, Dokumentbreite 390 Pixel; kein horizontaler Seitenüberlauf. Die Vorschau simuliert Antworten und belegt weder Enginequalität noch tatsächlichen Lernerfolg. Die automatisierten Playwrighttests sind ergänzt, aber hier weiterhin nicht als erfolgreich ausgeführt ausgewiesen.
