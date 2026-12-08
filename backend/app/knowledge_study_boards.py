"""Project verified reference annotations onto their exact lesson contexts."""
from collections import defaultdict


def compile_study_boards(strategy, compiled):
    guides = compiled.get('chapter_guides', {})
    study = compiled.get('variant_study', {})
    reference_ids = {key for guide in guides.values() for key in guide['references']}
    reference_ids.update(position['id'] for cases in study.get('chapters', {}).values()
                         for case in cases for position in case['positions'])
    references = {}
    by_history = defaultdict(list)
    for reference in strategy.references:
        # The guide and comparison compilers already exclude reserved test positions.
        if reference.id not in reference_ids or not reference.annotations:
            continue
        steps = compiled['strategy']['reference_facts'][reference.id]['annotation_steps']
        references[reference.id] = [
            dict(id=mark.id, kind=mark.kind, label=mark.label, mechanism_id=mark.mechanism_id,
                 from_square=mark.from_square, to_square=mark.to_square, promotion=mark.promotion,
                 steps=steps[mark.id])
            for mark in reference.annotations
        ]
        by_history[reference.initial_fen, tuple(reference.history_uci)].append(reference.id)

    paths = {}
    for key, path in compiled['paths'].items():
        if path['role'] == 'exercise':
            continue
        matches = {}
        for ply, context in enumerate(path['contexts']):
            ids = by_history.get((context['initial_fen'], tuple(context['history'])))
            if ids:
                matches[str(ply)] = ids
        if matches:
            paths[key] = matches
    return dict(references=references, paths=paths)
