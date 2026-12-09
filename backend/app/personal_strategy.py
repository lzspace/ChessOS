"""Mechanism-level lesson evidence, using current analysis of the learner's own moves."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from typing import Literal

import chess
from pydantic import Field, TypeAdapter
from sqlalchemy import select

from . import knowledge_competencies as competencies
from .classification import MODEL, classify_pair
from .db import KnowledgeEditor, OpeningModuleVersion, PositionEvaluation, StrategyPracticeAttempt
from .knowledge import KnowledgeError
from .knowledge_chapter_guides import is_reserved_reference, reserved_positions
from .knowledge_strategy_schema import StrategyDraft
from .knowledge_types import Identifier, Record, Uci

POLICY = 'personal-strategy-focus-v1'
MODULE = 'damengambit-basis-both'
RULES = Path(__file__).resolve().parents[1] / 'data/knowledge/damengambit-ap11-decisions.json'
# Each structure suggests one mechanism from AP04. This is a thematic association.
STRUCTURE_TOPICS = {
    'ST01': ('M01', 'CH02', 'strategic_plans'),
    'ST02': ('M06', 'CH03', 'pawn_structures'),
    'ST03': ('M06', 'CH03', 'pawn_structures'),
    'ST04': ('M06', 'CH03', 'pawn_structures'),
    'ST05': ('M07', 'CH03', 'pawn_structures'),
    'ST06': ('M10', 'CH03', 'strategic_plans'),
    'ST07': ('M02', 'CH04', 'pawn_breaks'),
    'ST08': ('M10', 'CH02', 'pawn_structures'),
    'ST09': ('M14', 'CH06', 'pawn_structures'),
    'ST10': ('M06', 'CH03', 'pawn_structures'),
    'ST11': ('M09', 'CH04', 'piece_maneuvers'),
    'ST12': ('M02', 'CH05', 'pawn_breaks'),
}
FINDING_ORDER = {'confirmed_gap': 4, 'applied': 3, 'alternative': 3, 'reference': 2, 'structure': 1}


class DecisionRule(Record):
    reference_id: Identifier
    chapter_id: Identifier
    mechanism_id: Identifier
    dimension: Identifier
    kind: Literal['threat', 'opportunity', 'plan']
    candidates: list[Uci] = Field(min_length=1)
    error_moves: list[Uci]
    explanation: str = Field(min_length=1)


@lru_cache(maxsize=1)
def decision_rules():
    raw = RULES.read_bytes()
    return TypeAdapter(list[DecisionRule]).validate_json(raw), hashlib.sha256(raw).hexdigest()


def version_decision_rules(version):
    """Use legacy curated rules only for their own course, otherwise exact errors.

    Published packages have already passed the engine gates. An unplayed plan
    never becomes an error merely because a reference names a mechanism.
    """
    if version.module_id == MODULE:
        return decision_rules()
    strategy = version.payload['strategy']
    guides = {row['chapter_id']: row for row in strategy['chapter_guides']}
    rules = []
    for pattern in version.compiled['errors'].values():
        chapter = guides.get(pattern['chapter_id'])
        if not chapter:
            continue
        public = {key for section in chapter['sections'] for key in section['reference_ids']}
        key = chess.Board(pattern['context']['fen']).epd(en_passant='legal')
        reference = next((ref for ref in strategy['references']
                          if ref['id'] in public and ref['position_key'] == key and ref['mechanism_ids']), None)
        if reference:
            rules.append(DecisionRule(reference_id=reference['id'], chapter_id=pattern['chapter_id'],
                mechanism_id=reference['mechanism_ids'][0], dimension='threat_recognition', kind='threat',
                candidates=pattern['better_moves'], error_moves=[pattern['move']], explanation=pattern['explanation']))
    canonical = json.dumps([rule.model_dump() for rule in rules], sort_keys=True, ensure_ascii=False)
    return rules, hashlib.sha256(canonical.encode()).hexdigest()


def available(s, user_id, version_id, preview):
    if preview and not s.get(KnowledgeEditor, user_id):
        raise KnowledgeError('Redaktionsberechtigung erforderlich.', 403)
    version = s.get(OpeningModuleVersion, version_id)
    if (version is None or not version.compiled.get('practice_exercises')
            or not version.compiled.get('chapter_guides')
            or version.status == 'withdrawn' or not preview and version.status != 'published'):
        raise KnowledgeError('Strategischer Lernfokus ist für diese Kursversion nicht verfügbar.', 404)
    return version


def pawn_key(board):
    return int(board.pieces(chess.PAWN, chess.WHITE)), int(board.pieces(chess.PAWN, chess.BLACK))


def course_index(version):
    strategy = StrategyDraft.model_validate(version.payload['strategy'])
    paths, exercises = version.compiled['paths'], version.compiled['exercises']
    guides = {chapter['id']: version.compiled['chapter_guides'][chapter['id']]
              for chapter in version.payload['chapters']
              if any(paths[key]['role'] != 'exercise' for key in chapter['path_ids'])}
    reserved = reserved_positions(strategy.chapter_guides, paths, exercises)
    refs = {ref.id: ref for ref in strategy.references if not is_reserved_reference(ref, paths, reserved)}
    definitions = {item.id: item for item in strategy.mechanisms}
    variants = defaultdict(set)
    for variant in strategy.variants:
        for path_id in variant.existing_path_ids:
            path = paths[path_id]
            if path['role'] != 'exercise':
                for ctx in path['contexts']:
                    variants[chess.Board(ctx['fen']).epd()].add(variant.id)

    exact_variants = defaultdict(set)
    for ref in refs.values():
        exact_variants[ref.position_key].add(ref.variant_id)
    variants.update(exact_variants)

    decisions = defaultdict(list)
    rules, rules_sha = version_decision_rules(version)
    for rule in rules:
        ref = refs.get(rule.reference_id)
        if ref is None or rule.chapter_id not in guides or ref.id not in guides[rule.chapter_id]['references']:
            continue
        if rule.mechanism_id not in ref.mechanism_ids or rule.dimension not in competencies.DIMENSIONS:
            continue
        board = chess.Board(ref.fen)
        moves = rule.candidates + rule.error_moves
        if len(set(moves)) != len(moves) or any(chess.Move.from_uci(move) not in board.legal_moves for move in moves):
            continue
        decisions[ref.position_key].append(rule)

    structures = defaultdict(list)
    for structure in strategy.structures:
        topic = STRUCTURE_TOPICS.get(structure.id) if version.module_id == MODULE else next((
            (mechanism, chapter_id, 'pawn_structures')
            for chapter_id, guide in guides.items() for mechanism in structure.mechanism_ids
            if mechanism in definitions and any(ref_id in guide['references'] for ref_id in structure.reference_position_ids)
        ), None)
        if not topic:
            continue
        mechanism_id, chapter_id, dimension = topic
        if mechanism_id not in structure.mechanism_ids or mechanism_id not in definitions or chapter_id not in guides:
            continue
        for ref_id in structure.reference_position_ids:
            ref = refs.get(ref_id)
            if ref and ref_id in guides[chapter_id]['references']:
                structures[pawn_key(chess.Board(ref.fen))].append(dict(
                    reference_id=ref_id, structure=structure.name, mechanism_id=mechanism_id,
                    chapter_id=chapter_id, dimension=dimension, explanation=structure.identifying_features))
    return refs, variants, decisions, structures, rules_sha


def pair_evidence(move, grade, evaluations):
    if not grade or grade.model_version != MODEL or grade.expected_loss is None:
        return None
    phases = ('confirm', 'refine') if grade.comparisons.get('refined') else ('scan', 'confirm')
    pairs = []
    for phase in phases:
        best = evaluations.get((grade.run_id, move.ply, phase + '_best'))
        played = evaluations.get((grade.run_id, move.ply, phase + '_played'))
        if (not best or not played or best.id not in grade.evidence_ids or played.id not in grade.evidence_ids
                or not best.pv or not played.pv or played.pv[0]['uci'] != move.uci):
            return None
        values = lambda row: dict(score_white=row.score_white, bound=row.bound, complete=row.complete,
                                  pv=row.pv, wdl_white=row.wdl_white)
        result = classify_pair(values(best), values(played), move.fen_before.split()[1] == 'w', move.uci)
        if result['status'] != 'provisional':
            return None
        board = chess.Board(move.fen_before)
        try:
            best_move = board.parse_uci(result['best_move_uci'])
        except ValueError:
            return None
        pairs.append(dict(best=result['best_move_uci'], san=board.san(best_move),
                          loss=result['expected_loss'], cp_loss=result['cp_loss'],
                          best_id=best.id, played_id=played.id))
    if pairs[-1]['best'] != grade.best_move_uci or abs(pairs[-1]['loss'] - grade.expected_loss) > 0.00001:
        return None
    return pairs


def decision_status(move, rule, grade, pairs):
    if not pairs:
        return 'reference'
    reliable = all(pair['loss'] <= .02 and (pair['cp_loss'] is None or pair['cp_loss'] <= 50) for pair in pairs)
    if reliable:
        return 'applied' if move.uci in rule.candidates else 'alternative'
    if (not rule.error_moves or move.uci in rule.error_moves) and grade.base_class in ('mistake', 'blunder'):
        if all(pair['loss'] >= .10 and pair['best'] in rule.candidates for pair in pairs):
            return 'confirmed_gap'
    return 'reference'


def find_contexts(version, games, moves, runs, grades, recognition):
    refs, variants, decisions, structures, rules_sha = course_index(version)
    decisions_to_check, findings = [], []
    for game in games:
        if game.parse_status != 'ok':
            continue
        run = runs.get(game.id)
        active, variant_id = False, None
        for move in moves[game.id]:
            board = chess.Board(move.fen_before)
            key = board.epd(en_passant='legal')
            active = active or key in recognition
            if not active:
                continue
            variants_here = variants.get(key, ())
            if len(variants_here) == 1:
                variant_id = next(iter(variants_here))
            if board.turn != (game.color == 'white'):
                continue
            base = dict(game_id=game.id, white=game.white, black=game.black, ply=move.ply, color=game.color, san=move.san, uci=move.uci,
                        fen=move.fen_before, variant_id=variant_id, run_id=run.id if run else None)
            for match in structures.get(pawn_key(board), ()):
                ref = refs[match['reference_id']]
                status = 'reference' if key == ref.position_key else 'structure'
                findings.append(dict(base, **match, status=status, kind='structure'))
            for rule in decisions.get(key, ()):
                grade = grades.get((run.id, move.ply)) if run else None
                decisions_to_check.append((base, move, rule, grade))
    return decisions_to_check, findings, rules_sha


def collect(s, user_id, version, preview, games, moves, runs, grades, recognition):
    checks, findings, rules_sha = find_contexts(version, games, moves, runs, grades, recognition)
    evidence_ids = sorted({key for _, _, _, grade in checks if grade for key in grade.evidence_ids})
    evaluations = {}
    for start in range(0, len(evidence_ids), 500):
        for row in s.scalars(select(PositionEvaluation).where(PositionEvaluation.id.in_(evidence_ids[start:start + 500]))):
            evaluations[(row.run_id, row.ply, row.phase)] = row
    for base, move, rule, grade in checks:
        pairs = pair_evidence(move, grade, evaluations)
        status = decision_status(move, rule, grade, pairs)
        findings.append(dict(base, reference_id=rule.reference_id, mechanism_id=rule.mechanism_id,
                             chapter_id=rule.chapter_id, dimension=rule.dimension, kind=rule.kind,
                             status=status, explanation=rule.explanation, comparisons=pairs or [],
                             loss=grade.expected_loss if pairs else None))

    # A long game in an unchanged structure contributes just one observation per topic.
    selected = {}
    for finding in findings:
        key = finding['mechanism_id'], finding['game_id']
        rank = lambda item: (FINDING_ORDER[item['status']], item.get('loss') or 0, -item['ply'])
        if key not in selected or rank(finding) > rank(selected[key]):
            selected[key] = finding

    attempt = StrategyPracticeAttempt
    rows = list(s.execute(competencies.evidence_rows(user_id).where(
        attempt.version_id == version.id, attempt.preview == preview).order_by(attempt.created_at, attempt.id)))
    levels = {item['id']: item['level'] for item in competencies.aggregate(version, rows, preview)['dimensions']}
    attempts = [dict(id=row.id, exercise_id=row.exercise_id, completed_at=row.completed_at,
                     level=row.assessment['level'], independent=row.assessment['independent']) for row in rows]
    return dict(preview=preview, rules_sha=rules_sha, competency_policy=competencies.POLICY,
                findings=[selected[key] for key in sorted(selected)], levels=levels, attempts=attempts)


def build(version, data):
    strategy = version.payload['strategy']
    mechanisms = {row['id']: row for row in strategy['mechanisms']}
    refs = {row['id']: row for row in strategy['references']}
    variants = {row['id']: row['name'] for row in strategy['variants']}
    passages = {row['id']: row for row in strategy['passages']}
    files = {row['id']: row for row in strategy['files']}
    works = {row['id']: row for row in strategy['works']}
    chapters = {row['id']: row for row in version.payload['chapters']}
    paths = version.compiled['paths']
    exercises = version.compiled['practice_exercises']
    attempted = {row['exercise_id'] for row in data['attempts'] if row['completed_at'] is not None}
    grouped = defaultdict(list)
    for row in data['findings']:
        grouped[row['mechanism_id']].append(row)

    def source(passage_id):
        passage = passages[passage_id]
        work = works[files[passage['file_id']]['work_id']]
        return dict(title=work['title'], authors=work['authors'], anchor=passage['anchor'],
                    book_pages=passage['book_pages'], pdf_pages=passage['pdf_pages'])

    def example(row):
        ref = refs[row['reference_id']]
        return dict(row, variant=variants.get(row['variant_id']),
                    reference=dict(title=ref['title'], fen=ref['fen']))

    items = []
    for mechanism_id, findings in grouped.items():
        ranked = sorted(findings, key=lambda row: (
            -FINDING_ORDER[row['status']], -(row.get('loss') or 0), row['ply'], row['game_id']))
        relevant = ranked[0]
        reference = refs[relevant['reference_id']]
        chapter = chapters[relevant['chapter_id']]
        chapter_paths = [key for key in chapter['path_ids'] if paths[key]['role'] != 'exercise']
        path_id = reference['existing_path_id'] if reference['existing_path_id'] in chapter_paths else chapter_paths[0]
        ply = reference['ply'] if reference['existing_path_id'] == path_id else 0
        dimension = relevant['dimension']
        level = data['levels'][dimension]
        gaps = sum(row['status'] == 'confirmed_gap' for row in ranked)
        related = [task for task in exercises.values() if mechanism_id in {m['id'] for m in task['mechanisms']}]
        related.sort(key=lambda task: (task['id'] in attempted,
            dimension not in competencies.exercise_dimensions(version, task),
            task['chapter_id'] != chapter['id'], task['id']))
        exercises_to_do = [{'id': task['id'], 'prompt': task['prompt']} for task in related[:3]]
        items.append(dict(
            mechanism_id=mechanism_id, title=mechanisms[mechanism_id]['name'], goal=mechanisms[mechanism_id]['strategic_goal'],
            alternatives=mechanisms[mechanism_id]['alternative_plans'],
            chapter=dict(id=chapter['id'], title=chapter['title'], path_id=path_id, ply=ply),
            dimension=dict(id=dimension, label=competencies.DIMENSIONS[dimension], level=level),
            sources=[source(key) for key in dict.fromkeys(
                passage_id for row in ranked[:3] for passage_id in refs[row['reference_id']]['passage_ids'])],
            games=len(findings), gap_games=gaps, exercises=exercises_to_do,
            examples=[example(row) for row in ranked[:3]],
        ))
    items.sort(key=lambda item: (-item['gap_games'], item['dimension']['level'], -item['games'], item['mechanism_id']))
    return items[:3]


def remeasure(items, before, current):
    previous_attempts = {row['id'] for row in before['attempts'] if row['completed_at'] is not None}
    result = []
    for item in items:
        task_ids = {row['id'] for row in item['exercises']}
        new = [row for row in current['attempts'] if row['completed_at'] is not None
               and row['id'] not in previous_attempts and row['exercise_id'] in task_ids]
        result.append(dict(item, remeasurement=dict(
            previous_level=item['dimension']['level'],
            current_level=current['levels'][item['dimension']['id']],
            completed=len({row['exercise_id'] for row in new}),
            independent=len({row['exercise_id'] for row in new if row['independent'] and row['level'] >= 2}),
        )))
    return result
