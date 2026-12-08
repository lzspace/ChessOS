"""Generate the six revised Damengambit lessons as a new editorial draft."""
import argparse
import hashlib
from pathlib import Path

if __package__:
    from .prepare_damengambit_ap03 import ROOT, build_draft
else:
    from prepare_damengambit_ap03 import ROOT, build_draft

from pydantic import Field, TypeAdapter

from app.knowledge import compile_package
from app.knowledge_schema import ChoiceOption, Claim, Exercise, Path as CoursePath, Position, Root, Source
from app.knowledge_strategy_schema import ChapterGuide, ChoiceAnswer, GuideSection
from app.knowledge_types import Identifier, Record, Text

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap05-guides.json'
VERSION = '0.3.0-ap05.1'


class ChapterRevision(Record):
    chapter_id: Identifier
    introduction: Text
    sections: list[GuideSection]
    mechanism_ids: list[Identifier]
    model_game_ids: list[Identifier]
    practice_candidate_id: Identifier
    hints: list[Text] = Field(min_length=3, max_length=3)


def build_ap05_draft(content=CONTENT):
    data = content.read_bytes()
    revisions = TypeAdapter(list[ChapterRevision]).validate_json(data)
    draft = build_draft()
    draft.module.version = VERSION
    draft.coverage.pop('review_kind', None)
    strategy = draft.strategy
    strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    strategy.chapter_guides = []
    chapters = {row.id: row for row in draft.chapters}
    candidates = {row.id: row for row in strategy.candidates}
    references = {row.id: row for row in strategy.references}
    passages = {row.id: row for row in strategy.passages}
    files = {row.id: row for row in strategy.files}
    works = {row.id: row for row in strategy.works}
    sources = {row.id for row in draft.sources}
    for revision in revisions:
        chapter = chapters[revision.chapter_id]
        chapter.introduction = revision.introduction
        candidate = candidates[revision.practice_candidate_id]
        reference = references[candidate.reference_position_id]
        answer = candidate.answer
        if not isinstance(answer, ChoiceAnswer):
            raise ValueError(f'{candidate.id} kann im aktuellen Kurs nur als Aussagewahl eingebunden werden.')
        root_id = f'AP05-ROOT-{candidate.id}'
        node_id = f'AP05-NODE-{candidate.id}'
        path_id = f'AP05-PATH-{candidate.id}'
        exercise_id = f'AP05-X-{candidate.id}'
        claim_id = f'AP05-CLAIM-{candidate.id}'
        draft.roots.append(Root(id=root_id, initial_fen=reference.initial_fen, history=reference.history_uci))
        draft.positions.append(Position(id=node_id, fen=reference.fen))
        draft.paths.append(CoursePath(id=path_id, root_id=root_id, start_node=node_id, role='exercise',
                                      move_ids=[], selection_reason='Kontext der Kapitelübung.',
                                      end_condition='Übungsstellung erreicht.'))
        for passage_id in dict.fromkeys(candidate.passage_ids):
            if passage_id in sources:
                continue
            passage = passages[passage_id]
            file = files[passage.file_id]
            work = works[file.work_id]
            locator = ' · '.join(filter(None, (passage.anchor,
                f'S. {passage.book_pages}' if passage.book_pages else None,
                f'PDF-S. {", ".join(map(str, passage.pdf_pages))}' if passage.pdf_pages else None)))
            draft.sources.append(Source(id=passage_id, uri=file.locator, title=work.title,
                author=', '.join(work.authors) or None, locator=locator, access='excerpt',
                role='analysis', usage='open', usage_note=file.usage or 'AP02-Fundstelle. Redaktionelle Freigabe offen.'))
            sources.add(passage_id)
        draft.claims.append(Claim(id=claim_id, text=candidate.rationale, context=reference.title,
            source_ids=candidate.passage_ids, kind='editorial_judgment', status='pending'))
        draft.exercises.append(Exercise(id=exercise_id, objective_id=candidate.existing_objective_id,
            chapter_id=chapter.id, node_id=node_id, path_id=path_id, ply=0, type='single_choice',
            prompt=candidate.prompt, options=[ChoiceOption(id=option.id, text=option.text) for option in answer.options],
            correct_option_ids=[answer.correct_option_id], hints=revision.hints, explanation=candidate.rationale,
            claim_ids=[claim_id], transfer='original', family=candidate.existing_family or candidate.id))
        strategy.chapter_guides.append(ChapterGuide(chapter_id=chapter.id, sections=revision.sections,
            mechanism_ids=revision.mechanism_ids, model_game_ids=revision.model_game_ids,
            practice_candidate_id=candidate.id, practice_exercise_id=exercise_id))
    return draft


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_ap05_draft()
    compile_package(draft)
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
