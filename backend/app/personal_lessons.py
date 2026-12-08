"""AL1: deterministic, private chapter focus; no generation or grading authority."""
import hashlib
import json
import time
from collections import defaultdict
from sqlalchemy import select
from .db import (Game, Move, AnalysisRun, MoveClassification, MistakeEvent, ModuleExercise,
                 ModuleLearningSession, ModuleLearningAttempt, OpeningModuleVersion, KnowledgeEditor,
                 LearningEvidenceSnapshot, PersonalLessonPlan)
from . import personal_strategy
from .analysis import source_hash
from .openings import position_key
from .knowledge import available, version_json, KnowledgeError
from .classification import VERSION as CLASSIFICATION_POLICY

POLICY = 'personal-opening-focus-v1'
LIMIT = 1000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def capture(s, user_id, version, color=None, time_class=None, now=None, *, strategic=False, preview=False):
    now = time.time() if now is None else now
    perspective = version.payload['module']['perspective']
    if perspective != 'both':
        if color and color != perspective:
            raise KnowledgeError('Farbe passt nicht zur Trainingsperspektive.')
        color = perspective
    query = select(Game).where(Game.user_id == user_id, Game.variant == 'chess',
        Game.time_class.in_(('blitz', 'rapid')), Game.ended_at >= now - 90*86400, Game.ended_at <= now)
    if color: query = query.where(Game.color == color)
    if time_class: query = query.where(Game.time_class == time_class)
    selected = list(s.scalars(query.order_by(Game.ended_at.desc(), Game.id).limit(LIMIT+1)))
    games, truncated = selected[:LIMIT], len(selected)>LIMIT
    ids = [game.id for game in games]
    moves = defaultdict(list)
    if ids:
        for move in s.scalars(select(Move).where(Move.game_id.in_(ids)).order_by(Move.game_id, Move.ply)):
            moves[move.game_id].append(move)
    runs = {}
    hashes = {game.id: source_hash(game) for game in games}
    if ids:
        for run in s.scalars(select(AnalysisRun).where(AnalysisRun.game_id.in_(ids), AnalysisRun.user_id == user_id,
                AnalysisRun.status == 'succeeded').order_by(AnalysisRun.created_at.desc(), AnalysisRun.id.desc())):
            if run.source_hash == hashes[run.game_id] and run.game_id not in runs:
                runs[run.game_id] = run
    grades, events = {}, set()
    run_ids = [run.id for run in runs.values()]
    if run_ids:
        grades = {(g.run_id,g.ply):g for g in s.scalars(select(MoveClassification).where(
            MoveClassification.run_id.in_(run_ids), MoveClassification.status == 'confirmed',
            MoveClassification.classification_policy_version == CLASSIFICATION_POLICY))}
        events = {(e.run_id,e.ply) for e in s.scalars(select(MistakeEvent).where(MistakeEvent.run_id.in_(run_ids)))}
    compiled = version.compiled
    public = {key:path for key,path in compiled['paths'].items() if path['role'] != 'exercise'}
    recognition = {compiled['nodes'][node]['position_key'] for mapping in version.payload['catalog_mappings'] for node in mapping['recognition_nodes']}
    chapter_keys = {ch['id']:{position_key(ctx['fen']) for pid in ch['path_ids'] if pid in public
        for ctx in public[pid]['contexts'][1:] if len(ctx['history']) >= 3
        and position_key(ctx['fen']) not in recognition} for ch in version.payload['chapters']}
    key_chapters = defaultdict(set)
    for chapter, keys in chapter_keys.items():
        for key in keys: key_chapters[key].add(chapter)
    unique = {chapter:{key for key in keys if len(key_chapters[key])==1} for chapter,keys in chapter_keys.items()}
    patterns = defaultdict(list)
    for pattern in compiled['errors'].values():
        patterns[(position_key(pattern['context']['fen']),pattern['move'])].append(pattern)
    public_keys = {position_key(ctx['fen']) for path in public.values() for ctx in path['contexts']}
    matched, analyzed_matched, errors, unmapped, refs = [], [], [], [], []
    chapter_games = defaultdict(list)
    for game in games:
        run = runs.get(game.id)
        refs.append(dict(game_id=game.id, profile_id=game.profile_id, source_hash=hashes[game.id],
            parse_status=game.parse_status, color=game.color, time_class=game.time_class, ended_at=game.ended_at,
            run_id=run.id if run else None, configuration_key=run.configuration_key if run else None,
            analysis_policy=run.policy_version if run else None))
        if game.parse_status != 'ok': continue
        keys = {position_key(move.fen_after) for move in moves[game.id]}
        belongs = bool(keys & recognition)
        if belongs:
            matched.append(game.id)
            if run: analyzed_matched.append(game.id)
            for chapter, nodes in unique.items():
                if keys & nodes: chapter_games[chapter].append(game.id)
        if not run: continue
        for move in moves[game.id]:
            if (move.fen_before.split()[1]=='w') != (game.color=='white'): continue
            grade = grades.get((run.id,move.ply))
            if not grade or grade.expected_loss is None or grade.expected_loss < .10 or (run.id,move.ply) not in events: continue
            key = position_key(move.fen_before)
            candidates = patterns.get((key,move.uci), [])
            if candidates:
                pattern = sorted(candidates, key=lambda p:p['id'])[0]
                errors.append(dict(id=f'{run.id}:{move.ply}', game_id=game.id, run_id=run.id, ply=move.ply,
                    uci=move.uci, node_id=pattern['node_id'], path_id=pattern['path_id'],
                    objective_id=pattern['objective_id'], chapter_id=pattern['chapter_id'],
                    match_type='exact_error' if belongs else 'precursor', relationship=pattern['relationship'],
                    loss=grade.expected_loss, evidence_ids=grade.evidence_ids))
            elif key in public_keys:
                unmapped.append(dict(game_id=game.id, run_id=run.id, ply=move.ply, loss=grade.expected_loss))
    attempts = []
    attempt_query = select(ModuleLearningAttempt, ModuleExercise).join(ModuleLearningSession,
        ModuleLearningSession.id == ModuleLearningAttempt.session_id).join(ModuleExercise,
        ModuleExercise.id == ModuleLearningAttempt.exercise_id).where(
        ModuleLearningSession.user_id == user_id, ModuleLearningSession.version_id == version.id)
    for attempt, exercise in s.execute(attempt_query.order_by(ModuleLearningAttempt.created_at, ModuleLearningAttempt.id)):
        if color and (exercise.data['context']['fen'].split()[1]=='w') != (color=='white'):
            continue
        # Result flags are actual saved assessments, not re-inferred thinking.
        attempts.append(dict(id=attempt.id, exercise_id=exercise.local_id, family=exercise.data['family'],
            chapter_id=exercise.data['chapter_id'], objective_id=exercise.data['objective_id'],
            outcome=attempt.result.get('outcome'), independent=attempt.result.get('independent',False),
            hint_level=attempt.hint_level, created_at=attempt.created_at))
    data = dict(policy=POLICY, classification_policy=CLASSIFICATION_POLICY, module_hash=version.content_hash, day=int(now//86400),
        filters=dict(color=color, time_class=time_class, window_days=90, limit=LIMIT),
        coverage=dict(total_games=len(games), parsed_games=sum(g.parse_status=='ok' for g in games),
            analyzed_games=len(runs), opening_games=len(matched), opening_analyzed_games=len(analyzed_matched),
            truncated=truncated, analysis_status='unknown' if not games or not any(g.parse_status=='ok' for g in games)
                or len(runs)<sum(g.parse_status=='ok' for g in games) else 'covered'),
        game_refs=refs, matched_game_ids=sorted(matched),
        chapter_games={key:sorted(set(value)) for key,value in chapter_games.items()},
        errors=errors, unmapped_errors=unmapped, attempts=attempts)
    if strategic:
        data['policy'] = personal_strategy.POLICY
        data['strategy'] = personal_strategy.collect(
            s, user_id, version, preview, games, moves, runs, grades, recognition)
    data['digest'] = digest(data)
    data.update(captured_at=now, since=now-90*86400, until=now)
    return data


def build(version, evidence):
    chapters = {ch['id']:ch for ch in version.payload['chapters']}
    objectives = {obj['id']:obj for obj in version.payload['objectives']}
    public = {key:path for key,path in version.compiled['paths'].items() if path['role']!='exercise'}
    eligible = {key for key,ch in chapters.items() if any(pid in public and public[pid]['steps'] for pid in ch['path_ids'])}
    order = {ch['id']:i for i,ch in enumerate(version.payload['chapters'])}
    reasons, priorities = {}, {}
    for key in eligible:
        own = [e for e in evidence['errors'] if e['chapter_id']==key]
        distinct = {e['game_id'] for e in own}
        objective_games = defaultdict(set)
        for error in own: objective_games[error['objective_id']].add(error['game_id'])
        recurrence = max((len(value) for value in objective_games.values()), default=0)
        peak = max((e['loss'] for e in own),default=0)
        practice = [a for a in evidence['attempts'] if a['chapter_id']==key and
            (a['outcome']=='rejected' or a['outcome']=='accepted' and not a['independent'])]
        repertoire = evidence['chapter_games'].get(key, [])
        if recurrence>=3: rank, code = 1, 'recurring_error'
        elif peak>=.20: rank, code = 2, 'severe_error'
        elif own: rank, code = 3, 'confirmed_error'
        elif practice: rank, code = 4, 'practice_review'
        elif repertoire: rank, code = 5, 'repertoire_branch'
        else: rank, code = 6, 'foundation'
        priorities[key]=(rank,-len(distinct),-peak,-len(repertoire),order[key])
        reasons[key]=dict(code=code, error_games=len(distinct), recurring_objective_games=recurrence, max_loss=peak if own else None,
            repertoire_games=len(repertoire), review_attempts=len(practice),
            evidence_ids=[e['id'] for e in own], attempt_ids=[a['id'] for a in practice],
            precursor=any(e['match_type']=='precursor' for e in own))
    # Chapters sharing a broad objective are not silently prerequisites of one
    # another. Only declared chapter dependencies and objective prerequisites count.
    objective_chapter = {obj:next((key for key in chapters if key in eligible and obj in chapters[key]['objective_ids']),None)
        for obj in objectives}
    result, visiting, included = [], set(), set()
    def add(key, dependency=False):
        if key in included: return
        if key not in eligible or key in visiting:
            raise KnowledgeError('Lernzielvoraussetzung besitzt keinen verfügbaren öffentlichen Lernpfad.',409)
        visiting.add(key)
        ch=chapters[key]
        dependencies=list(ch['prerequisite_ids'])
        def objective_dependencies(obj, seen):
            if obj in seen: return
            for target in objectives[obj]['prerequisites']:
                target_chapter=objective_chapter[target]
                if not target_chapter:
                    raise KnowledgeError('Für eine Lernzielvoraussetzung fehlt ein öffentliches Kapitel.',409)
                if target_chapter!=key: dependencies.append(target_chapter)
                objective_dependencies(target,seen|{obj})
        for obj in ch['objective_ids']: objective_dependencies(obj,set())
        for target in dict.fromkeys(dependencies): add(target,True)
        visiting.remove(key); included.add(key)
        reason=dict(reasons[key])
        if dependency and reason['code']=='foundation': reason=dict(reason, code='prerequisite')
        result.append(dict(chapter_id=key, title=ch['title'], path_ids=[pid for pid in ch['path_ids'] if pid in public],
            objective_ids=ch['objective_ids'], reason=reason))
    focused=sorted((key for key in eligible if priorities[key][0]<6),key=lambda key:priorities[key])[:3]
    if not focused:
        if not eligible: raise KnowledgeError('Kein öffentliches Kapitel für einen Lernfokus verfügbar.',409)
        focused=[min(eligible,key=lambda key:order[key])]
    for key in focused: add(key)
    return dict(schema_version='personal-opening-focus-v1', kind='chapter_focus', items=result,
        fallback=all(reasons[key]['code']=='foundation' for key in focused),
        unresolved_events=len(evidence['unmapped_errors']),
        scope='Kapitelplan zum Lernen. Übungen und Kursfortschritt behalten ihren bisherigen Umfang; kein persönlicher Abschlussnachweis.')


def create(s, user_id, version_id, color=None, time_class=None, now=None, *, strategic=False, preview=False):
    version = personal_strategy.available(s, user_id, version_id, preview) if strategic else available(s, version_id)
    policy = personal_strategy.POLICY if strategic else POLICY
    evidence = capture(s, user_id, version, color, time_class, now, strategic=strategic, preview=preview)
    snapshot=s.scalar(select(LearningEvidenceSnapshot).where(LearningEvidenceSnapshot.user_id==user_id,
        LearningEvidenceSnapshot.version_id==version_id, LearningEvidenceSnapshot.digest==evidence['digest']))
    if snapshot is None:
        snapshot=LearningEvidenceSnapshot(user_id=user_id,version_id=version_id,digest=evidence['digest'],data=evidence)
        s.add(snapshot); s.flush()
    plan=s.scalar(select(PersonalLessonPlan).where(PersonalLessonPlan.user_id==user_id,
        PersonalLessonPlan.snapshot_id==snapshot.id, PersonalLessonPlan.policy==policy))
    if plan is None:
        payload=build(version,snapshot.data)
        if strategic:
            payload = dict(payload, schema_version=policy, strategy_items=personal_strategy.build(version, snapshot.data['strategy']))
        plan=PersonalLessonPlan(user_id=user_id,version_id=version_id,snapshot_id=snapshot.id,
            policy=policy,content_hash=digest(payload),data=payload)
        s.add(plan); s.flush()
    return dict(id=plan.id)


def owned(s,user_id,plan_id):
    plan=s.scalar(select(PersonalLessonPlan).where(PersonalLessonPlan.id==plan_id,PersonalLessonPlan.user_id==user_id))
    if not plan: raise KnowledgeError('Persönlicher Lernplan nicht gefunden.',404)
    return plan


def detail(s,user_id,plan_id,now=None):
    plan=owned(s,user_id,plan_id)
    version=s.get(OpeningModuleVersion,plan.version_id)
    snapshot=s.get(LearningEvidenceSnapshot,plan.snapshot_id)
    before=snapshot.data
    strategy = before.get('strategy')
    preview = bool(strategy and strategy['preview'])
    if preview and not s.get(KnowledgeEditor, user_id):
        raise KnowledgeError('Redaktionsberechtigung erforderlich.', 403)
    result=dict(id=plan.id,created_at=plan.created_at,module=version_json(version),policy=plan.policy,
        content_hash=plan.content_hash,snapshot_id=snapshot.id,status='proposed',can_open=False)
    if version.status == 'withdrawn' or not preview and version.status != 'published':
        return dict(result,evidence_status='unavailable',items=[],notice='Die Inhaltsversion wurde zurückgezogen oder ist nicht veröffentlicht.')
    current=capture(s,user_id,version,**{key:before['filters'][key] for key in ('color','time_class')},now=now,
                    strategic=strategy is not None, preview=preview)
    refs={row['game_id']:row for row in current['game_refs']}
    invalid=any(row['game_id'] not in refs or refs[row['game_id']]!=row for row in before['game_refs'])
    attempts={row['id']:row for row in current['attempts']}
    invalid=invalid or any(attempts.get(row['id'])!=row for row in before['attempts'])
    errors={row['id']:row for row in current['errors']}
    invalid=invalid or any(errors.get(row['id'])!=row for row in before['errors'])
    unmapped={(row['run_id'],row['ply']):row for row in current['unmapped_errors']}
    invalid=invalid or any(unmapped.get((row['run_id'],row['ply']))!=row for row in before['unmapped_errors'])
    if strategy:
        updated = current['strategy']
        new_findings = {(row['game_id'], row['mechanism_id']): row for row in updated['findings']}
        invalid = (invalid or strategy['rules_sha'] != updated['rules_sha']
                   or any(new_findings.get((row['game_id'], row['mechanism_id'])) != row for row in strategy['findings']))
    if invalid:
        return dict(result,evidence_status='invalidated',items=[],notice='Quellbelege sind geändert, gelöscht oder nicht mehr im Datenfenster. Bitte neu berechnen.')
    # A new calendar day alone is not new personal evidence. The day remains
    # part of creation idempotency, but not of the freshness claim shown to users.
    def content_basis(data):
        return {key:value for key,value in data.items() if key not in ('day','digest','captured_at','since','until')}
    changed = content_basis(current) != content_basis(before)
    content = {key:value for key,value in plan.data.items() if key!='schema_version'}
    if strategy:
        content['strategy_items'] = personal_strategy.remeasure(content['strategy_items'], strategy, current['strategy'])
    return dict(result,**content,
        can_open=True,evidence_status='updates_available' if changed else 'current',
        evidence=dict(captured_at=before['captured_at'],since=before['since'],until=before['until'],
            filters=before['filters'],coverage=before['coverage'],errors=before['errors'],
            unmapped_errors=before['unmapped_errors'],attempts=before['attempts']))


def list_plans(s,user_id,version_id, *, strategic=False, preview=False):
    policy = personal_strategy.POLICY if strategic else POLICY
    query = select(PersonalLessonPlan).where(PersonalLessonPlan.user_id == user_id,
        PersonalLessonPlan.version_id == version_id, PersonalLessonPlan.policy == policy)
    if strategic:
        personal_strategy.available(s, user_id, version_id, preview)
        query = query.join(LearningEvidenceSnapshot).where(LearningEvidenceSnapshot.data['strategy']['preview'].as_boolean() == preview)
    rows = s.scalars(query.order_by(PersonalLessonPlan.created_at.desc(), PersonalLessonPlan.id.desc()).limit(20))
    return dict(items=[dict(id=row.id,created_at=row.created_at,version_id=row.version_id,policy=row.policy) for row in rows])


def purge_profile(s,user_id,profile_id):
    # No raw PGN is stored here. Still delete the affected private snapshots and
    # their plans when the owning profile is deleted, rather than keep dangling evidence.
    rows=list(s.scalars(select(LearningEvidenceSnapshot).where(LearningEvidenceSnapshot.user_id==user_id)))
    for row in rows:
        if any(ref['profile_id']==profile_id for ref in row.data['game_refs']): s.delete(row)
