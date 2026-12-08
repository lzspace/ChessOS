"""Compile AP06 teaching comparisons from the AP04 coverage and AP05 guides."""

from .knowledge_chapter_guides import is_reserved_reference, reserved_positions
from .knowledge_mechanisms import build_library


def compile_transfer(strategy, paths, exercises):
    if not strategy.chapter_guides:
        raise ValueError('Variantenvergleiche benötigen die Kapitel-Leitfäden.')
    guides = {row.chapter_id: {ref for section in row.sections for ref in section.reference_ids}
              for row in strategy.chapter_guides}
    reserved = reserved_positions(strategy.chapter_guides, paths, exercises)
    refs = {row.id: row for row in strategy.references}
    library = build_library(strategy.model_dump())
    matrix = {
        item['id']: {
            'name': item['name'],
            'cells': {row['variant_id']: row['relationship'] for row in item['coverage']},
        }
        for item in library['profiles']
    }

    by_chapter = {key: [] for key in guides}
    cross_variant_chapters = set()
    seen, answers = set(), {}
    for case in strategy.transfer_cases:
        key = case.comparison_id
        comparison = library['comparisons'][key]
        pair = set(case.reference_ids)
        if (key in seen or len(pair) != 2 or not pair <= set(comparison['references'])
                or not pair.intersection(guides[case.chapter_id]) or not comparison['mechanisms']
                or not all(text.strip() for text in (case.title, case.common, case.difference, case.boundary))):
            raise ValueError(f'Variantenvergleich {key} passt nicht zur Lektion oder zu seinen Referenzen.')
        seen.add(key)
        positions = [refs[ref] for ref in case.reference_ids]
        if any(is_reserved_reference(ref, paths, reserved) for ref in positions):
            raise ValueError(f'Variantenvergleich {key} enthält eine reservierte Stellung.')
        same_variant = positions[0].variant_id == positions[1].variant_id
        if not same_variant:
            cross_variant_chapters.add(case.chapter_id)
        mechanisms = comparison['mechanisms']
        position_data = [
            dict(id=ref.id, title=ref.title, fen=ref.fen, variant_id=ref.variant_id,
                 variant_name=library['variants'][ref.variant_id]['name'], side_to_move=ref.side_to_move)
            for ref in positions
        ]
        citations = []
        for passage_id in dict.fromkeys(key for position in positions for key in position.passage_ids):
            citation = library['citations'][passage_id]
            citations.append(dict(id=passage_id, title=citation['work']['title'], authors=citation['work']['authors'],
                                  file_id=citation['file_id'], pdf_pages=citation['pdf_pages'],
                                  book_pages=citation['book_pages'], anchor=citation['anchor']))
        result = dict(id=key, title=case.title, common=case.common, difference=case.difference,
                      boundary=case.boundary, positions=position_data, same_variant=same_variant,
                      same_position=positions[0].position_key == positions[1].position_key,
                      mechanism_ids=mechanisms, sources=citations)
        if case.check:
            check = case.check
            options = {option.id: option for option in check.options}
            if (not check.prompt.strip() or len(options) != len(check.options)
                    or check.correct_option_id not in options
                    or any(not option.text.strip() or not option.feedback.strip() for option in options.values())):
                raise ValueError(f'Variantenvergleich {key} enthält eine ungültige Selbstkontrolle.')
            result['check'] = dict(prompt=check.prompt,
                                   options=[dict(id=option.id, text=option.text) for option in check.options])
            answers[key] = {option.id: dict(correct=option.id == check.correct_option_id, feedback=option.feedback)
                            for option in check.options}
        by_chapter[case.chapter_id].append(result)
    if cross_variant_chapters != guides.keys():
        raise ValueError('Jede Lektion benötigt mindestens einen belegten Vergleich mit einer anderen Variante.')

    public = dict(chapters=by_chapter, matrix=matrix,
                  variants={key: row['name'] for key, row in library['variants'].items()})
    return public, answers
