"""Editorially approved changes produce new drafts with immutable course ancestry."""
from typing import Annotated, Literal
import time

import chess
from pydantic import Field, StringConstraints, ValidationError
from sqlalchemy import select

from . import editorial_signals, knowledge
from .classification import classify_pair
from .db import EditorialProposal, OpeningKnowledgeModule, OpeningModuleVersion, identifier
from .knowledge_schema import DraftPackage
from .knowledge_strategy_schema import (ArrowAnswer, GuideTopic, MoveAnswer, PracticeChoice, SourceFile,
                                        SourcePassage, SourceWork, SquareAnswer, StrategyExercise)
from .knowledge_types import Identifier, Record
from .personal_lessons import digest
from .personal_strategy import MODULE

NONBLANK = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
AdditionalPassage = 'ADDITIONAL'
BUDGETS = (100_000, 500_000)
ENGINE_REVIEW_POLICY = 'editorial-move-v2'


class SourceNote(Record):
    title: NONBLANK
    author: NONBLANK
    locator: NONBLANK
    anchor: NONBLANK
    observation: NONBLANK


class Target(Record):
    chapter_id: Identifier
    topic: GuideTopic
    mechanism_id: Identifier
    source_note: SourceNote | None = None


class ExerciseDraft(Record):
    reference_id: Identifier
    objective_id: Identifier
    kind: Literal['plan', 'threat', 'key_square', 'development', 'pawn_break', 'prophylaxis']
    prompt: NONBLANK
    hint: NONBLANK
    explanation: NONBLANK
    answer: Annotated[PracticeChoice | ArrowAnswer | SquareAnswer | MoveAnswer, Field(discriminator='format')]


class Change(Record):
    rationale: NONBLANK
    text: NONBLANK
    passage_ids: list[Identifier] = Field(min_length=1, max_length=20)
    exercises: list[ExerciseDraft] = Field(max_length=2)
    source_comparison: NONBLANK | None


def version(s, version_id):
    row = s.get(OpeningModuleVersion, version_id)
    if (row is None or row.module_id != MODULE or not row.compiled.get('chapter_guides')
            or not row.compiled.get('practice_exercises')):
        raise knowledge.KnowledgeError('Für diese Version stehen keine Kursverbesserungen bereit.', 404)
    return row


def writable_version(s, version_id):
    row = version(s, version_id)
    if row.status == 'withdrawn':
        raise knowledge.KnowledgeError('Wähle eine verfügbare Ausgangsfassung.', 409)
    return row


def chapters(base):
    strategy = base.payload['strategy']
    names = {mechanism['id']: mechanism['name'] for mechanism in strategy['mechanisms']}
    refs = {ref['id']: set(ref['mechanism_ids']) for ref in strategy['references']}
    return [dict(id=chapter['id'], title=chapter['title'], sections=[
        dict(topic=section['topic'], mechanisms=[dict(id=key, name=names[key]) for key in guide['mechanism_ids']
            if any(key in refs[reference] for reference in section['reference_ids'])])
        for section in guide['sections']
    ]) for chapter in base.payload['chapters']
        if (guide := next((g for g in strategy['chapter_guides'] if g['chapter_id'] == chapter['id']), None))]


def prepare(s, base, target):
    strategy = base.payload['strategy']
    guide = next((row for row in strategy['chapter_guides'] if row['chapter_id'] == target.chapter_id), None)
    if not guide or target.mechanism_id not in guide['mechanism_ids']:
        raise knowledge.KnowledgeError('Kapitel und Mechanismus passen nicht zusammen.')
    section = next(row for row in guide['sections'] if row['topic'] == target.topic)
    mechanism = next(row for row in strategy['mechanisms'] if row['id'] == target.mechanism_id)
    chapter = next(row for row in base.payload['chapters'] if row['id'] == target.chapter_id)
    refs = [row for row in strategy['references'] if row['id'] in section['reference_ids']
            and target.mechanism_id in row['mechanism_ids']]
    if not refs:
        raise knowledge.KnowledgeError('Dieser Abschnitt enthält keine Referenz zum gewählten Mechanismus.')

    passage_ids = set(mechanism['passage_ids']) | set(section.get('passage_ids', []))
    for ref in refs:
        passage_ids.update(ref['passage_ids'])
    files = {row['id']: row for row in strategy['files']}
    works = {row['id']: row for row in strategy['works']}
    passages = [dict(passage, work=works[files[passage['file_id']]['work_id']],
                     locator=files[passage['file_id']]['locator']) for passage in strategy['passages']
                if passage['id'] in passage_ids]
    if target.source_note:
        passages.append(dict(id=AdditionalPassage, note=target.source_note.model_dump()))

    bank = base.compiled['practice_exercises']
    related = [task for task in bank.values() if task['chapter_id'] == target.chapter_id
               and any(item['id'] == target.mechanism_id for item in task['mechanisms'])]
    games = [game for game in strategy['model_games'] if game['id'] in guide['model_game_ids']
             and target.mechanism_id in game['mechanism_ids']]
    signals = editorial_signals.summarize(s, base)
    key = target.mechanism_id
    target_signals = dict(window_days=signals['window_days'], minimum_learners=signals['minimum_learners'],
                          ap10=signals['ap10'].get(key), ap11=signals['ap11'].get(key))
    gaps = []
    if not related:
        gaps.append('In diesem Kapitel fehlt eine strategische Übung zum gewählten Mechanismus.')
    if not games:
        gaps.append('Für diesen Mechanismus ist im Kapitel keine kommentierte Modellpartie verknüpft.')
    if target_signals['ap10'] and target_signals['ap10']['bis_stufe_2']:
        gaps.append('AP10 zeigt bisher Verständnisnachweise bis Stufe 2 bei einer Gruppe von Lernenden.')
    if target_signals['ap11']:
        gaps.append('AP11 zeigt bestätigte Fehlerbefunde zu diesem Mechanismus bei mehreren Lernenden.')
    return dict(base_hash=base.content_hash, target=target.model_dump(), chapter_title=chapter['title'],
                before_text=section['text'], sources=passages, objectives=chapter['objective_ids'],
                references=[dict(id=ref['id'], title=ref['title'], fen=ref['fen'],
                                 description=ref['description'], passage_ids=ref['passage_ids']) for ref in refs],
                mechanism=mechanism, signals=target_signals, gaps=gaps,
                exercises=[dict(id=task['id'], prompt=task['prompt'], kind=task['kind']) for task in related],
                model_games=[dict(id=game['id'], white=game['white'], black=game['black'],
                                  passage_ids=game['passage_ids']) for game in games])


def course_package(base, row, change, content_version=None):
    context = row.context
    target = Target.model_validate(context['target'])
    if context['base_hash'] != base.content_hash:
        raise knowledge.KnowledgeError('Die Ausgangsfassung ist veraltet.', 409)
    allowed_passages = {source['id'] for source in context['sources']}
    if (len(set(change.passage_ids)) != len(change.passage_ids)
            or not set(change.passage_ids) <= allowed_passages):
        raise knowledge.KnowledgeError('Verwende die belegten Fundstellen dieses Vorschlags.')
    if target.source_note and (not change.source_comparison or AdditionalPassage not in change.passage_ids):
        raise knowledge.KnowledgeError('Der zusätzliche Quellenhinweis benötigt einen Quellenabgleich und eine Zuordnung zum Abschnitt.')
    if (change.text == context['before_text'] and not change.exercises and not target.source_note):
        raise knowledge.KnowledgeError('Der Vorschlag enthält keine Änderung.')
    allowed_refs = {ref['id']: ref for ref in context['references']}
    package = DraftPackage.model_validate(base.payload)
    if content_version is not None:
        package.module.version = content_version
    strategy = package.strategy
    guide = next(item for item in strategy.chapter_guides if item.chapter_id == target.chapter_id)
    section = next(item for item in guide.sections if item.topic == target.topic)
    section.text = change.text
    prefix = 'AP12-' + row.id
    section.passage_ids = [prefix + '-passage' if key == AdditionalPassage else key for key in change.passage_ids]
    if target.source_note:
        note = target.source_note
        strategy.works.append(SourceWork(id=prefix+'-work', title=note.title, authors=[note.author]))
        strategy.files.append(SourceFile(id=prefix+'-file', work_id=prefix+'-work', locator=note.locator,
                                         inspection_method='editorial_observation'))
        strategy.passages.append(SourcePassage(id=prefix+'-passage', file_id=prefix+'-file', pdf_pages=[],
                                               book_pages=None, anchor=note.anchor, scope=note.observation))
    new_exercises = []
    for index, exercise in enumerate(change.exercises, 1):
        ref = allowed_refs.get(exercise.reference_id)
        if not ref or exercise.objective_id not in context['objectives']:
            raise knowledge.KnowledgeError('Die Übung benötigt eine Referenz und ein Lernziel aus diesem Abschnitt.')
        key = f'{prefix}-{index}'
        strategy.practice_exercises.append(StrategyExercise(
            id=key, chapter_id=target.chapter_id, mechanism_ids=[target.mechanism_id],
            candidate_id=None, passage_ids=ref['passage_ids'], **exercise.model_dump()))
        new_exercises.append(key)
    strategy.artifacts[f'{prefix}.json'] = digest(dict(base_hash=context['base_hash'], target=context['target'],
                                                     change=change.model_dump()))
    try:
        package = DraftPackage.model_validate(package.model_dump())
        compiled = knowledge.compile_package(package)
    except ValidationError:
        raise knowledge.KnowledgeError('Der Vorschlag widerspricht dem Kursschema.') from None
    return package, [compiled['practice_exercises'][key] for key in new_exercises]


def validate_structure(base, row, change):
    _, tasks = course_package(base, row, change)
    pending = any(task['answer']['format'] == 'move' for task in tasks)
    return dict(revision=row.revision, status='engine_required' if pending else 'passed', checks=[],
                engine_required=pending)


def engine_checks(tasks, factory):
    moves = [task for task in tasks if task['answer']['format'] == 'move']
    if not moves:
        return dict(status='passed', engine_required=False, checks=[])
    engine = factory()
    checks = []
    try:
        for task in moves:
            board = knowledge.board_from_context(task['context'])
            for budget in BUDGETS:
                best = engine.evaluate(board, budget, 6)
                for solution in task['answer']['moves']:
                    uci = solution['uci']
                    move = chess.Move.from_uci(uci)
                    played = best if best.get('pv') and best['pv'][0]['uci'] == uci else engine.evaluate(board, budget, 6, move)
                    result = classify_pair(best, played, board.turn, uci)
                    passed = bool(result['status'] == 'provisional' and played.get('pv')
                        and played['pv'][0]['uci'] == uci and result['expected_loss'] <= .02
                        and (result['cp_loss'] is None or result['cp_loss'] <= 50)
                        and not result['features'].get('missed_mate') and not result['features'].get('allows_mate'))
                    checks.append(dict(exercise_id=task['id'], uci=uci, san=board.san(move), budget=budget,
                                       best=result['best_move_uci'], expected_loss=result['expected_loss'],
                                       cp_loss=result['cp_loss'], passed=passed,
                                       best_score=best.get('score_white'), played_score=played.get('score_white'),
                                       reason_codes=[*result['reason_codes'], *(
                                           feature for feature in ('missed_mate', 'allows_mate') if result['features'].get(feature))]))
        return dict(status='passed' if all(check['passed'] for check in checks) else 'failed', policy=ENGINE_REVIEW_POLICY,
                    engine_required=True, engine=engine.identity, checks=checks)
    finally:
        engine.close()


def record(row, action, actor, note, **data):
    row.history = [*row.history, dict(action=action, actor=actor, note=note, revision=row.revision,
                                      at=time.time(), **data)]


def create(s, base, context, change, actor, origin):
    row = EditorialProposal(id=identifier(), base_version_id=base.id, status='pending', revision=1,
                            context=dict(context, origin=origin), change=change.model_dump(), history=[])
    row.validation = validate_structure(base, row, change)
    record(row, 'created', actor, change.rationale, change=row.change, validation=row.validation)
    s.add(row)
    s.flush()
    return row


def pending(row, expected_revision):
    if row.status != 'pending' or row.revision != expected_revision:
        raise knowledge.KnowledgeError('Der Vorschlag hat sich geändert. Lade die aktuelle Fassung.', 409)


def revise(base, row, change, expected_revision, actor, note):
    pending(row, expected_revision)
    row.revision += 1
    row.validation = validate_structure(base, row, change)
    row.change = change.model_dump()
    record(row, 'edited', actor, note, change=row.change, validation=row.validation)


def successor(s, base_id):
    return s.scalar(select(EditorialProposal).where(
        EditorialProposal.base_version_id == base_id, EditorialProposal.result_version_id.is_not(None)).limit(1))


def reserve_version(s, base, *, restore=False):
    s.scalar(select(OpeningKnowledgeModule.id).where(OpeningKnowledgeModule.id == base.module_id).with_for_update())
    s.refresh(base, with_for_update=True)
    if (base.status == 'withdrawn' and not restore) or successor(s, base.id):
        raise knowledge.KnowledgeError('Wähle die aktuelle Fassung dieses redaktionellen Versionszweigs.', 409)
    prefix = base.content_version.partition('-')[0] + '-ap12.'
    taken = set(s.scalars(select(OpeningModuleVersion.content_version).where(
        OpeningModuleVersion.module_id == base.module_id, OpeningModuleVersion.content_version.like(prefix + '%'))))
    number = max((int(value.removeprefix(prefix)) for value in taken
                  if value.removeprefix(prefix).isdigit()), default=0) + 1
    return prefix + str(number)


def apply(s, base, row, package, actor, note, action):
    new = knowledge.import_package(s, package, actor)
    row.status, row.result_version_id = 'approved', new.id
    audit = dict(action=action, editor_id=actor, note=note, proposal_id=row.id,
                 base_version_id=base.id, base_hash=base.content_hash, hash=new.content_hash)
    new.audit = [*new.audit, dict(audit, at=new.created_at)]
    record(row, action, actor, note, result_version_id=new.id, result_content_hash=new.content_hash,
           **({'attested': True, 'validation': row.validation} if action == 'proposal_approved' else {}))
    return new


def review_ready(row):
    evidence = row.validation
    return (evidence.get('status') == 'passed' and evidence.get('revision') == row.revision
            and (not evidence.get('engine_required') or evidence.get('policy') == ENGINE_REVIEW_POLICY))


def approve(s, base, row, expected_revision, actor, note, attest):
    pending(row, expected_revision)
    if not attest or not review_ready(row):
        raise knowledge.KnowledgeError('Freigabe erfordert die Fachbestätigung und einen bestandenen Prüfstand dieser Revision.', 409)
    content_version = reserve_version(s, base)
    package, _ = course_package(base, row, Change.model_validate(row.change), content_version)
    return apply(s, base, row, package, actor, note, 'proposal_approved')


def restore(s, base, actor, note):
    previous = s.scalar(select(EditorialProposal).where(EditorialProposal.result_version_id == base.id))
    if not previous:
        raise knowledge.KnowledgeError('Für diese Version ist keine redaktionelle Vorgängerfassung hinterlegt.', 409)
    content_version = reserve_version(s, base, restore=True)
    original = version(s, previous.base_version_id)
    package = DraftPackage.model_validate(original.payload)
    package.module.version = content_version
    row = EditorialProposal(id=identifier(), base_version_id=base.id, revision=1, status='pending',
                            context=dict(origin={'provider': 'restore'}, base_hash=base.content_hash),
                            change=dict(restored_version_id=original.id, restored_version=original.content_version,
                                        restored_hash=original.content_hash), validation=dict(status='restored'), history=[])
    s.add(row)
    s.flush()
    return apply(s, base, row, package, actor, note, 'content_restored')


def proposal_json(s, row):
    result = s.get(OpeningModuleVersion, row.result_version_id) if row.result_version_id else None
    return dict(id=row.id, status=row.status, revision=row.revision, created_at=row.created_at,
                context=row.context, change=row.change, validation=row.validation, history=row.history,
                review_ready=row.status == 'pending' and review_ready(row),
                result=knowledge.version_json(result) if result else None)
