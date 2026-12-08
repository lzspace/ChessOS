# S5 – Detektorprüfung vor Veröffentlichung

`tactical-pv-v1` ist technisch implementiert und standardmäßig **nicht freigegeben**. Die Entwicklungstests in `backend/tests/test_motifs.py` sind kein zurückgehaltener Prüfsatz. Spiegelungen zählen dort als Symmetrieprüfung, nicht als unabhängige Validierungsfälle.

Die drei bewusst begrenzten Muster sind:

- **Gabel:** erster Zug greift mindestens zwei gegnerische Nichtbauern einschließlich König an; dieselbe Figur schlägt beim unmittelbar nächsten eigenen Zug eines dieser Ziele. Innerhalb der ersten acht Halbzüge bleibt mindestens ein Bauer Materialgewinn erhalten.
- **Absolute Fesselung:** der erste Zug schlägt eine zum König gefesselte gegnerische Figur; Materialgewinn bleibt erhalten. Relative und neu aufgestellte Fesselungen sind nicht abgedeckt.
- **Ungedeckte Figur:** der erste Zug schlägt eine gegnerische Leicht-/Schwerfigur ohne legale unmittelbare Rücknahme auf diesem Feld; Materialgewinn bleibt erhalten. Bauerngewinne sind nicht abgedeckt.

Zwei vollständige exakte Suchnachweise mit steigenden Knotenbudgets müssen denselben Anfangszug und dieselben Zielfelder belegen. Das ist eine Evidenzstufe, keine kalibrierte Eintrittswahrscheinlichkeit. Die begrenzte PV ist kein vollständiger Beweisbaum.

## Zurückgehaltener Prüfsatz

Erst nach eingefrorener Detektorversion einen unabhängig kuratierten Satz als `heldout.json` bereitstellen. Mindestens 30 positive und 30 negative Fälle **je Motiv**, mit einzigartigen Aufgabenfamilien pro Motiv; Entwicklungsstellungen, bloße Spiegelungen und Varianten derselben Stellung nicht als neue Familien verwenden. Labels müssen fachlich geprüft sein. Herkunft, Nutzungsrechte, Kurator und Engine-Provenienz im Datensatz dokumentieren. Alle PVs aus tatsächlich gelaufenen, gleich konfigurierten Engineprüfungen übernehmen, nicht nachträglich passende Varianten erfinden.

Format:

```json
{
  "detector_version": "tactical-pv-v1",
  "split": "heldout",
  "reviewed_by": "Name oder Review-ID nach abgeschlossener fachlicher Prüfung",
  "cases": [
    {
      "id": "eindeutige-fall-id",
      "family": "unabhaengige-stellungsfamilie",
      "motif": "fork",
      "positive": true,
      "fen": "legale FEN",
      "evaluations": [
        {"budget": 100000, "complete": true, "bound": "exact", "score_white": {"type": "cp", "value": 200}, "pv": [{"uci": "legaler Zug"}]},
        {"budget": 1000000, "complete": true, "bound": "exact", "score_white": {"type": "cp", "value": 210}, "pv": [{"uci": "legaler Zug"}]}
      ]
    }
  ]
}
```

Das Beispiel ist nur ein Schema und enthält keine verwendbare Schachstellung. Motive: `fork`, `pin`, `loose_piece`. Prüfung: `PYTHONPATH=backend .venv/bin/python -m app.motifs --validate backend/data/motifs/heldout.json`. Der Bericht nennt TP/FP/FN/TN, Präzision, Recall und Wilson-Intervalle (95 %). Freigabe erfordert einen benannten fachlichen Review, ausreichende unabhängige Fallzahlen und mindestens 90 % gemessene Präzision je Motiv. Ein hoher Wert bei kleinem Prüfsatz genügt nicht. Bei Änderung der Detektorversion ist eine erneute unabhängige Prüfung nötig. SHA256 des Freigabedatensatzes wird über die API ausgewiesen.

Bis diese Abnahme vorliegt, bleibt die Oberfläche ausdrücklich eine technische Vorschau. „Wiederkehrend“ wird erst nach Freigabe und mindestens drei unterschiedlichen belegten Partien verwendet; diese Grenze ist eine Startheuristik. Fehlende Treffer beweisen weder Fehlerfreiheit noch fehlendes Wissen.

## Zähler und Grenzen

Eigene Chancen: nur erkannte Materialgewinn-Varianten mit stabiler eigener Zugklassifikation; bis 0,02 Erwartungspunkte Verlust als genutzt, ab 0,10 als verpasst. Zwischenwerte werden nicht als bewertete Gelegenheiten gezählt. Quote nach Freigabe: verpasste / erkannte geprüfte Chancen, nicht / alle Züge.

Gegnerische Drohungen: nur konkrete Antworten nach dem gespielten eigenen Zug, bei bestätigtem Verlust ab 0,10. Das Motiv muss in beiden Budgets auftreten und nach der besten geprüften Alternative fehlen. Ein vollständiger Nenner abgewendeter Drohungen ist damit nicht erhoben; deshalb wird **keine Drohungsquote** ausgegeben. Das ist eine bewusste Grenze der ersten Implementierung und erfüllt noch keine vollständige S5-Abnahme.
