"""Generate AP07 teaching boards from the AP06 course and its annotated references."""
import argparse
import hashlib
from pathlib import Path
from typing import Literal

if __package__:
    from .prepare_damengambit_ap06 import ROOT, build_ap06_draft
else:
    from prepare_damengambit_ap06 import ROOT, build_ap06_draft

from pydantic import TypeAdapter

from app.knowledge import compile_package
from app.knowledge_strategy_schema import BoardAnnotation
from app.knowledge_types import Identifier

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap07-annotations.json'
VERSION = '0.3.0-ap07.1'


class TeachingAnnotation(BoardAnnotation):
    display_stage: Literal['explanation_after_answer'] = 'explanation_after_answer'


def build_ap07_draft(content=CONTENT):
    data = content.read_bytes()
    marks = TypeAdapter(dict[Identifier, list[TeachingAnnotation]]).validate_json(data)
    draft = build_ap06_draft()
    draft.module.version = VERSION
    draft.strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    references = {ref.id: ref for ref in draft.strategy.references}
    for ref_id, annotations in marks.items():
        references[ref_id].annotations.extend(annotations)

    chapter = next(guide for guide in draft.strategy.chapter_guides if guide.chapter_id == 'CH03')
    development = next(section for section in chapter.sections if section.topic == 'development')
    development.reference_ids.extend(['R045', 'R040'])
    development.text += (' Die belegte Turmroute Ra3–h3 lässt sich mit den schwarzen Antworten nachspielen. '
                         'Der zurückgekehrte Springer f6 schützt anschließend den Königsflügel.')
    return draft


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_ap07_draft()
    compiled = compile_package(draft)
    ids = {key for guide in compiled['chapter_guides'].values() for key in guide['references']}
    ids.update(position['id'] for cases in compiled['variant_study']['chapters'].values()
               for case in cases for position in case['positions'])
    if ids != compiled['study_boards']['references'].keys():
        raise ValueError(f'Lehrstellungen ohne Annotation: {sorted(ids - compiled["study_boards"]["references"].keys())}')
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
