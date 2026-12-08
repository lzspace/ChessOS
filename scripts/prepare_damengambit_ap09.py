"""Generate and optionally check the Damengambit strategy practice draft."""
import argparse
import hashlib
import json
from pathlib import Path

from pydantic import TypeAdapter

if __package__:
    from .prepare_damengambit_ap08 import ROOT, build_ap08_draft
else:
    from prepare_damengambit_ap08 import ROOT, build_ap08_draft

from app.engine import Stockfish
from app.knowledge import compile_package
from app.knowledge_practice import PRACTICE_ENGINE_BUDGETS, practice_engine_cases, practice_move_loss
from app.knowledge_strategy_schema import StrategyExercise

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap09-practice.json'
VERSION = '0.3.0-ap09.1'


def build_ap09_draft(content=CONTENT):
    data = content.read_bytes()
    draft = build_ap08_draft()
    draft.module.version = VERSION
    draft.strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    draft.strategy.practice_exercises = TypeAdapter(list[StrategyExercise]).validate_json(data)
    return draft


def check_engine(tasks):
    """Report concrete score losses for each intended learner move."""
    engine = Stockfish()
    checks = []
    try:
        for key, board, uci in practice_engine_cases(tasks):
            move = board.parse_uci(uci)
            for budget in PRACTICE_ENGINE_BUDGETS:
                best = engine.evaluate(board, budget, 10)
                played = engine.evaluate(board, budget, 10, move)
                try:
                    loss = practice_move_loss(board, best, played)
                except ValueError as error:
                    raise ValueError(f'{key} ({budget} Knoten): {error}') from error
                checks.append(dict(exercise=key.split(':')[0], san=board.san(move), budget=budget, cp_loss=loss))
        return dict(engine=engine.identity, checks=checks)
    finally:
        engine.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--check-engine', action='store_true')
    args = parser.parse_args()
    draft = build_ap09_draft()
    compiled = compile_package(draft)
    if args.check_engine:
        print(json.dumps(check_engine(compiled['practice_exercises']), ensure_ascii=False, indent=2))
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
