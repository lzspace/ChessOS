"""Generate the commented model-game collection from the AP07 course."""
import argparse
import hashlib
from pathlib import Path

if __package__:
    from .prepare_damengambit_ap07 import ROOT, build_ap07_draft
else:
    from prepare_damengambit_ap07 import ROOT, build_ap07_draft

from app.knowledge import compile_package
from app.knowledge_strategy_schema import ModelGameStudy
from app.knowledge_types import Identifier, Record

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap08-model-games.json'
VERSION = '0.3.0-ap08.1'


class ModelGameContent(Record):
    additional_mechanisms: dict[Identifier, list[Identifier]]
    studies: list[ModelGameStudy]


def build_ap08_draft(content=CONTENT):
    data = content.read_bytes()
    curated = ModelGameContent.model_validate_json(data)
    draft = build_ap07_draft()
    draft.module.version = VERSION
    draft.strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    games = {game.id: game for game in draft.strategy.model_games}
    for key, mechanisms in curated.additional_mechanisms.items():
        games[key].mechanism_ids.extend(mechanisms)
    draft.strategy.model_game_studies = curated.studies
    return draft


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_ap08_draft()
    compile_package(draft)
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
