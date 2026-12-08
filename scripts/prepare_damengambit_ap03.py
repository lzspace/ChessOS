"""Generate an importable AP03 editorial draft from the checked-in AP02 exchange."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))

from app.knowledge import compile_package
from app.knowledge_schema import DraftPackage
from app import knowledge_strategy_schema as schema

BASELINE = ROOT / 'backend/data/knowledge/damengambit-0.2.2.json'
EXCHANGE = ROOT / 'docs/openings/damengambit'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def project(model, row, **fields):
    return model.model_validate({**{key: row[key] for key in model.model_fields if key in row}, **fields})


def model_lines(path):
    games = {}
    stream = io.StringIO(path.read_text())
    while (game := chess.pgn.read_game(stream)) is not None:
        key = game.headers['AP02Id']
        if game.errors or key in games:
            raise ValueError(f'Ungültige oder doppelte Modellpartie: {key}')
        games[key] = game
    return games


def build_draft(baseline=BASELINE, exchange=EXCHANGE):
    baseline_bytes = baseline.read_bytes()
    base_hash = sha256(baseline_bytes)
    course = DraftPackage.model_validate_json(baseline_bytes)
    course.coverage.pop('review_kind', None)
    families = {exercise.id: exercise.family for exercise in course.exercises}
    artifacts = {}

    def read(name):
        path = exchange / ('AP02_' + name + '.json')
        data = path.read_bytes()
        artifacts[path.name] = sha256(data)
        parsed = json.loads(data)
        if parsed['baseline_sha256'] != base_hash:
            raise ValueError(f'{path.name} gehört zu einer anderen Kursfassung.')
        return parsed

    inventory, extracted, definitions = (read(name) for name in (
        'Quelleninventar', 'Wissensextraktion', 'Mechanismenbibliothek'))
    matrix, reference_data, task_data, evidence = (read(name) for name in (
        'Variantenmatrix', 'Referenzstellungen', 'Uebungskandidaten', 'Enginepruefung'))
    pgn_path = exchange / 'AP02_Modellpartien.pgn'
    artifacts[pgn_path.name] = sha256(pgn_path.read_bytes())
    pgn_games = model_lines(pgn_path)
    if {row['id'] for row in reference_data['model_games']} != pgn_games.keys():
        raise ValueError('Modellpartien und PGN-Datei stimmen nicht überein.')

    works, files, passages = {}, [], {}
    for row in inventory['sources']:
        work_id = row['work_id']
        if work_id not in works or row['id'] == work_id:
            works[work_id] = project(schema.SourceWork, row, id=work_id, authors=row.get('authors') or [])
        files.append(project(schema.SourceFile, row, locator=row['path'], access=row.get('text_access')))

    def passage_ids(row):
        ids = []
        for source in row['source_refs']:
            identity = {key: source.get(key) for key in ('source_id', 'pdf_pages', 'book_pages', 'anchor')}
            passage_id = 'passage-' + sha256(json.dumps(identity, sort_keys=True).encode())[:24]
            passage = schema.SourcePassage(id=passage_id, file_id=source['source_id'],
                pdf_pages=source['pdf_pages'], book_pages=source['book_pages'], anchor=source['anchor'],
                scope=source['epistemic_scope'])
            if passage_id in passages and passages[passage_id] != passage:
                raise ValueError(f'Widersprüchliche Fundstelle {passage_id}.')
            passages[passage_id] = passage
            if passage_id not in ids:
                ids.append(passage_id)
        return ids

    def cited(model, row, **fields):
        return project(model, row, passage_ids=passage_ids(row), **fields)

    variants = [project(schema.VariantContext, row, perspective=course.module.perspective)
                for row in matrix['variants']]
    mechanisms = [cited(schema.MechanismDefinition, row) for row in definitions['items']]
    structures = [cited(schema.StructureProfile, row) for row in extracted['structure_profiles']]
    pawn_breaks = [cited(schema.PawnBreak, row) for row in extracted['pawn_break_profiles']]
    coverage = [cited(schema.VariantMechanism, row) for row in matrix['assignments']]
    disagreements = [cited(schema.SourceDisagreement, row) for row in extracted['disagreements']]

    conditions = {
        'R023': [schema.ClearRay(kind='clear_ray', from_square='f3', to_square='a8')],
        'R024': [schema.ClearRay(kind='clear_ray', from_square='f3', to_square='a8', expected=False),
                 schema.PieceAt(kind='piece_at', square='e4', piece='P')],
        'R009': [schema.PieceAt(kind='piece_at', square='c7', piece='p'),
                 schema.PieceAt(kind='piece_at', square='e6', piece='p', expected=False)],
        'R034': [schema.PieceAt(kind='piece_at', square='e6', piece='p'),
                 schema.PieceAt(kind='piece_at', square='c7', piece='p', expected=False)],
    }
    references = [cited(schema.ReferencePosition, row, conditions=conditions.get(row['id'], []),
                        annotations=[project(schema.BoardAnnotation, a) for a in row['annotations']])
                  for row in reference_data['items']]
    model_games = []
    for row in reference_data['model_games']:
        game = pgn_games[row['id']]
        line = [move.uci() for move in game.mainline_moves()]
        if game.headers['Result'] != row['result'] or len(line) != row['halfmoves']:
            raise ValueError(f'Die PGN-Metadaten widersprechen {row["id"]}.')
        model_games.append(cited(schema.ModelGame, row, mainline_uci=line, initial_fen=game.board().fen()))

    claims, plans = [], []
    for row in extracted['items']:
        claims.append(cited(schema.KnowledgeClaim, row, external_check_ids=row['validation']['engine_evidence_ids']))
        for side, opponent in [('white', 'black'), ('black', 'white')]:
            threats = {kind: [project(schema.ConditionalThreat, item) if isinstance(item, dict) else item
                              for item in row['threats'][side][kind]] for kind in ('immediate', 'potential', 'strategic')}
            plans.append(schema.PlanApplication(
                id=f'{row["id"]}-{side}', claim_id=row['id'], reference_position_ids=row['reference_position_ids'],
                mechanism_ids=row['mechanism_ids'], side=side, plan=row[f'{side}_plan'],
                counterplay=row[f'{opponent}_plan'], preparation=row['prophylaxis'], maneuvers=row['maneuvers'],
                threats=threats, interrupt_conditions=row['plan_interrupt_conditions'],
                alternatives=row['alternative_plans'], transfer_limits=row['transfer_boundaries']))

    candidates = []
    answer_types = {'single_choice': schema.ChoiceAnswer, 'guided_board_sequence': schema.SequenceAnswer,
                    'square_select': schema.SquareAnswer, 'arrow_select': schema.ArrowAnswer}
    for row in task_data['items']:
        answer = dict(row['solution'], format=row['format'])
        if row['format'] == 'single_choice':
            correct, = row['solution']['correct_option_ids']
            answer.update(correct_option_id=correct, options=[project(schema.CandidateChoiceOption, option)
                          for option in row['options']])
            if [option['id'] for option in row['options'] if option['correct']] != [correct]:
                raise ValueError(f'Widersprüchliche Auswahlantwort in {row["id"]}.')
        exercise_id = row['existing_exercise_id']
        hold = row['validation_status'] if row['validation_status'].startswith('hold_') else None
        candidates.append(cited(schema.ExerciseCandidate, row, existing_family=families[exercise_id] if exercise_id else None,
            answer=project(answer_types[row['format']], answer), rationale=row['solution']['rationale'],
            editorial_hold=hold, hold_check_ids=re.findall(r'EV\d+', hold) if hold else []))

    course.strategy = schema.StrategyDraft(
        schema_version='opening-strategy-draft-v1', base_version=course.module.version,
        baseline_sha256=base_hash, artifacts=artifacts, works=list(works.values()), files=files,
        passages=list(passages.values()), variants=variants, mechanisms=mechanisms, claims=claims,
        plan_applications=plans, references=references, structures=structures, pawn_breaks=pawn_breaks,
        model_games=model_games, candidates=candidates, coverage=coverage, disagreements=disagreements,
        external_checks=[project(schema.ExternalCheck, case) for case in evidence['cases']],
        comparisons=[project(schema.VariantComparison, row) for row in matrix['comparisons']],
        open_questions=[project(schema.OpenQuestion, row) for row in extracted['open_questions']],
        lessons=[schema.LessonApplication(chapter_id='CH04', reference_position_id='R015',
            plan_ids=['W015-white', 'W015-black'], structure_ids=['ST07'], model_game_id='G02',
            candidate_id='UE017')])
    course.module.version = '0.3.0-ap03.1'
    return course


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_draft()
    compile_package(draft)
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
