"""Validate chapter revisions and resolve their references for the course reader."""
from typing import get_args

from .knowledge_strategy_schema import ChoiceAnswer, GuideTopic
from .openings import position_key


def reserved_positions(guides, paths, exercises):
    practice_paths = {exercises[row.practice_exercise_id]['path_id'] for row in guides}
    public = {position_key(context['fen']) for path in paths.values() if path['role'] != 'exercise'
              for context in path['contexts']}
    reserved = {position_key(context['fen']) for key, path in paths.items()
                if path['role'] == 'exercise' and key not in practice_paths for context in path['contexts']}
    return reserved - public


def is_reserved_reference(reference, paths, reserved):
    return (reference.position_key in reserved or
            bool(reference.existing_path_id and paths[reference.existing_path_id]['role'] == 'exercise'))


def compile_chapter_guides(strategy, course, paths, exercises):
    guides = strategy.chapter_guides
    chapter_ids = {row.id for row in course.chapters}
    if len(guides) != len(chapter_ids) or {row.chapter_id for row in guides} != chapter_ids:
        raise ValueError('Die Kapitelüberarbeitung benötigt genau einen Leitfaden je Kurskapitel.')

    references = {row.id: row for row in strategy.references}
    passages = {row.id: row for row in strategy.passages}
    files = {row.id: row for row in strategy.files}
    works = {row.id: row for row in strategy.works}
    mechanisms = {row.id: row for row in strategy.mechanisms}
    games = {row.id: row for row in strategy.model_games}
    candidates = {row.id: row for row in strategy.candidates}
    reserved_keys = reserved_positions(guides, paths, exercises)

    def public_reference(reference_id):
        reference = references[reference_id]
        if is_reserved_reference(reference, paths, reserved_keys):
            raise ValueError(f'Kapiteltext darf die reservierte Stellung {reference_id} nicht vorwegnehmen.')
        return reference

    def source(passage_id):
        passage = passages[passage_id]
        file = files[passage.file_id]
        work = works[file.work_id]
        return dict(id=passage.id, title=work.title, authors=work.authors, file_id=file.id,
                    pdf_pages=passage.pdf_pages, book_pages=passage.book_pages, anchor=passage.anchor)

    compiled = {}
    for guide in guides:
        if tuple(section.topic for section in guide.sections) != get_args(GuideTopic):
            raise ValueError(f'Kapitel {guide.chapter_id} benötigt die elf Abschnitte in Lernreihenfolge.')
        if any(not section.text.strip() for section in guide.sections):
            raise ValueError(f'Kapitel {guide.chapter_id} enthält einen leeren Abschnitt.')
        candidate = candidates[guide.practice_candidate_id]
        exercise = exercises[guide.practice_exercise_id]
        variant = public_reference(candidate.reference_position_id)
        if (candidate.editorial_hold or candidate.hold_check_ids or candidate.existing_exercise_id
                or not isinstance(candidate.answer, ChoiceAnswer)
                or candidate.existing_chapter_id != guide.chapter_id or exercise['chapter_id'] != guide.chapter_id
                or exercise['objective_id'] != candidate.existing_objective_id
                or exercise['type'] != 'single_choice'
                or exercise['prompt'] != candidate.prompt
                or exercise['correct_option_ids'] != [candidate.answer.correct_option_id]
                or exercise['options'] != [dict(id=option.id, text=option.text) for option in candidate.answer.options]
                or exercise['context']['initial_fen'] != variant.initial_fen
                or exercise['context']['history'] != variant.history_uci
                or exercise['transfer'] != 'original' or paths[exercise['path_id']]['role'] != 'exercise'
                or candidate.reference_position_id not in guide.sections[-1].reference_ids):
            raise ValueError(f'Kapitelübung {guide.practice_exercise_id} passt nicht zum AP02-Kandidaten.')

        referenced = {ref_id: public_reference(ref_id) for section in guide.sections for ref_id in section.reference_ids}
        applicable = {key for reference in referenced.values() for key in reference.mechanism_ids}
        if len(guide.mechanism_ids) != len(set(guide.mechanism_ids)) or not set(guide.mechanism_ids) <= applicable:
            raise ValueError(f'Kapitel {guide.chapter_id} hat Mechanismen ohne passende Referenzstellung.')
        model_refs = set(next(section.reference_ids for section in guide.sections if section.topic == 'model_games'))
        if any(not model_refs.intersection(games[key].reference_position_ids) for key in guide.model_game_ids):
            raise ValueError(f'Kapitel {guide.chapter_id} hat eine Modellpartie ohne passenden Abschnitt.')

        compiled[guide.chapter_id] = dict(
            sections=[dict(topic=section.topic, text=section.text, reference_ids=section.reference_ids,
                           sources=[source(key) for key in dict.fromkeys(
                               [key for ref_id in section.reference_ids for key in referenced[ref_id].passage_ids]
                               + (section.passage_ids or []))])
                      for section in guide.sections],
            references={ref_id: dict(title=entry.title, fen=entry.fen, description=entry.description)
                        for ref_id, entry in referenced.items()},
            mechanisms=[dict(id=key, name=mechanisms[key].name, goal=mechanisms[key].strategic_goal)
                        for key in guide.mechanism_ids],
            model_games=[dict(id=key, white=games[key].white, black=games[key].black, event=games[key].event,
                              year=games[key].year, complete=games[key].complete,
                              reference_ids=[ref_id for ref_id in games[key].reference_position_ids if ref_id in model_refs])
                         for key in guide.model_game_ids],
            practice=dict(prompt=exercise['prompt'], reference_id=candidate.reference_position_id),
        )
    return compiled
