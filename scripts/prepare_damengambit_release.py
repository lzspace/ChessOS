"""Build the reviewed Phase II pilot from the versioned AP09 draft."""
import argparse
import hashlib
from pathlib import Path

if __package__:
    from .prepare_damengambit_ap09 import ROOT, build_ap09_draft
else:
    from prepare_damengambit_ap09 import ROOT, build_ap09_draft

from app.knowledge import compile_package

VERSION = '0.3.0'
REVIEW_DATE = '2026-12-08'
REVIEW = ROOT / 'docs/openings/damengambit/Review_0.3.0.md'
EXPLANATIONS = {
    'UE001': 'Der Bauer c6 deckt d5. Die Felder d7 und e6 bleiben frei, sodass der Läufer c8 zunächst über diese Diagonale herauskommen kann. Nach …e6 endet seine Reichweite in dieser Richtung vor dem eigenen Bauern.',
    'UE004': 'Die Bauernverteilung bietet Weiß den Plan b4–b5. Vor dem Vorstoß prüft Weiß, ob Schwarz in der Mitte Linien öffnen oder gegen den König angreifen kann. Hat Schwarz eine konkrete Drohung, kann ihre Abwehr Vorrang haben.',
    'UE012': 'In beiden Brettern steht der weiße d4-Bauer ohne eigenen c- oder e-Bauern. In dieser Stellung ist der schwarze c-Bauer auf c7 geblieben. In der Vergleichsstellung R034 steht dafür ein schwarzer e-Bauer auf e6.',
    'UE017': 'e4 gewinnt Raum und greift den Läufer f5 an. Sadler zieht den Läufer nach g6 zurück und hält seine Figuren aktiv. Weiß sollte vor dem Vorstoß prüfen, welche zentralen Gegenschläge Schwarz mit dieser Aufstellung vorbereiten kann.',
    'UE024': 'Schon der weiße Bauer auf e4 unterbricht die Diagonale f3–a8. Das Beispiel zeigt 6.Nc3: Weiß bringt eine Leichtfigur ins Spiel und stützt den Bauern e4.',
    'UE026': 'Von d4 aus greift ein schwarzer Bauer diagonal in Richtung der weißen Grundreihe. Er kontrolliert deshalb c3 und e3. Das beeinflusst etwa die Entwicklung des weißen Springers nach c3.',
}


def build_release():
    draft = build_ap09_draft()
    draft.module.version = VERSION
    draft.module.scope = ('Begrenzter Damengambit-Pilot für beide Seiten mit sechs Kapiteln, '
                          'Variantenvergleichen, Modellpartien und 24 strategischen Übungen.')
    draft.module.exclusions += [
        'Vollständige Modellpartien zum Karlsbader Minderheitsangriff, zu hängenden Bauern und zum regulären Albin-Aufbau folgen bei geeigneten Belegen.',
        'Fortschritt in der strategischen Runde gilt für den geöffneten Tab. Die Transferwirkung wurde nicht gemessen.',
    ]
    draft.coverage.update(review_kind='ai_assisted_editorial_pilot', human_review='not_performed',
                          content_version=VERSION, validation_status='see_version_validation',
                          path_count=len(draft.paths), unique_positions=len(draft.positions),
                          unique_annotated_moves=len(draft.moves), exercise_count=len(draft.exercises),
                          strategy_exercise_count=len(draft.strategy.practice_exercises))
    draft.coverage.pop('halfmove_occurrences', None)
    draft.coverage.pop('engine_search_count', None)
    draft.strategy.artifacts[REVIEW.name] = hashlib.sha256(REVIEW.read_bytes()).hexdigest()

    files = {item.id: item for item in draft.strategy.files}
    passages = {item.id: item for item in draft.strategy.passages}
    for source in draft.sources:
        if source.id not in passages or source.usage != 'open':
            continue
        file = files[passages[source.id].file_id]
        if not file.sha256 or hashlib.sha256((ROOT / file.locator).read_bytes()).hexdigest() != file.sha256:
            raise ValueError(f'Quellenbeleg stimmt nicht mit der AP02-Datei überein: {source.id}')
        source.accessed_at = REVIEW_DATE
        source.usage = 'cleared'
        source.usage_note = ('Publikationsumfang laut Review_0.3.0.md: bibliografische Angaben, '
                             'Stellungsfakten und eigenständig formulierte Erläuterungen.')
        source.uri = f'urn:chessos:source:{file.id.lower()}'

    for candidate in draft.strategy.candidates:
        if candidate.id not in EXPLANATIONS:
            continue
        claim = next(row for row in draft.claims if row.id == f'AP05-CLAIM-{candidate.id}')
        exercise = next(row for row in draft.exercises if row.id == f'AP05-X-{candidate.id}')
        explanation = EXPLANATIONS[candidate.id]
        claim.text, claim.status = explanation, 'supported'
        exercise.explanation = candidate.rationale = explanation
        if candidate.id == 'UE024':
            exercise.prompt = candidate.prompt = 'Welche Entwicklungsentscheidung zeigt Weiß nach dem Ausfall des Damenmotivs?'

    return draft


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_release()
    compile_package(draft)
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
