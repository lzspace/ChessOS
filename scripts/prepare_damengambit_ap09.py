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

from app.classification import is_exact
from app.engine import Stockfish
from app.knowledge import board_from_context, compile_package
from app.knowledge_strategy_schema import StrategyExercise

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap09-practice.json'
VERSION = '0.3.0-ap09.1'
BUDGETS = (100_000, 500_000)


def build_ap09_draft(content=CONTENT):
    data = content.read_bytes()
    draft = build_ap08_draft()
    draft.module.version = VERSION
    draft.strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    draft.strategy.practice_exercises = TypeAdapter(list[StrategyExercise]).validate_json(data)
    return draft


def positions_for_check(task):
    board = board_from_context(task['context'])
    answer = task['answer']
    fmt = answer['format']
    if fmt == 'move':
        yield board, [item['uci'] for item in answer['moves']]
    elif fmt == 'sparring':
        yield board, answer['goal_moves']
    elif fmt == 'guided_board_sequence':
        for ply, uci in enumerate(answer['accepted_sequence_uci']):
            if ply in answer['learner_move_indices']:
                yield board, [uci]
            board.push_uci(uci)


def check_engine(tasks):
    """Report concrete score losses for each intended learner move."""
    engine = Stockfish()
    checks = []
    try:
        for task in tasks.values():
            for board, moves in positions_for_check(task):
                for budget in BUDGETS:
                    best = engine.evaluate(board, budget, 10)
                    for uci in moves:
                        move = board.parse_uci(uci)
                        played = engine.evaluate(board, budget, 10, move)
                        if not is_exact(best) or not is_exact(played):
                            raise ValueError(f'Unvollständige Suche für {task["id"]} {uci} ({budget} Knoten).')
                        first, second = best['score_white'], played['score_white']
                        if first['type'] != 'cp' or second['type'] != 'cp':
                            raise ValueError(f'Mattbewertung für {task["id"]} {uci} gesondert prüfen.')
                        loss = (first['value'] - second['value']) * (1 if board.turn else -1)
                        if not -50 <= loss <= 50:
                            raise ValueError(f'Engineabweichung bei {task["id"]} {uci}: {loss} cp ({budget} Knoten).')
                        checks.append(dict(exercise=task['id'], san=board.san(move), budget=budget, cp_loss=loss))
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
