"""Aggregate completed AP10 attempts and currently supported AP11 findings."""
from collections import defaultdict
import time

from sqlalchemy import select

from .analysis import source_hash
from .db import AnalysisRun, Game, LearningEvidenceSnapshot, StrategyPracticeAttempt
from .personal_strategy import version_decision_rules

MIN_LEARNERS = 3
WINDOW_DAYS = 90


def _coverage(count):
    return count if count >= MIN_LEARNERS else None


def practice_signals(s, version, cutoff, now):
    bank = version.compiled['practice_exercises']
    rows = s.execute(select(StrategyPracticeAttempt.user_id, StrategyPracticeAttempt.exercise_id,
        StrategyPracticeAttempt.assessment).where(
            StrategyPracticeAttempt.version_id == version.id,
            StrategyPracticeAttempt.preview.is_(False),
            StrategyPracticeAttempt.completed_at.between(cutoff, now)))
    practiced, difficulty = defaultdict(set), defaultdict(set)
    levels = defaultdict(dict)
    for user_id, exercise_id, assessment in rows:
        task = bank.get(exercise_id)
        if not task or not assessment:
            continue
        for mechanism in task['mechanisms']:
            key = mechanism['id']
            practiced[key].add(user_id)
            levels[key][user_id] = max(levels[key].get(user_id, 0), assessment.get('level', 0))
            if (assessment['outcome'] == 'rejected' or assessment['assistance']
                    or assessment['outcome'] == 'completed' and not assessment.get('goal_reached')):
                difficulty[key].add(user_id)
    return {key: {'praktiziert': len(users), 'fehler_oder_hilfe': _coverage(len(difficulty[key])),
                  'bis_stufe_2': _coverage(sum(level <= 2 for level in levels[key].values()))}
            for key, users in practiced.items() if _coverage(len(users)) is not None}


def game_signals(s, version, cutoff, now):
    snapshots = s.execute(select(LearningEvidenceSnapshot.user_id, LearningEvidenceSnapshot.data).where(
        LearningEvidenceSnapshot.version_id == version.id,
        LearningEvidenceSnapshot.created_at.between(cutoff, now),
        LearningEvidenceSnapshot.data['strategy']['preview'].as_boolean().is_(False),
    ).order_by(LearningEvidenceSnapshot.created_at.desc(), LearningEvidenceSnapshot.id))
    signaled, seen = [], set()
    rules_sha = version_decision_rules(version)[1]
    for user_id, document in snapshots:
        if user_id in seen:
            continue
        seen.add(user_id)
        strategy = document['strategy']
        if strategy['rules_sha'] != rules_sha:
            continue
        refs = {item['game_id']: item for item in document['game_refs']}
        for item in strategy['findings']:
            reference = refs.get(item['game_id'])
            if item['status'] == 'confirmed_gap' and reference and reference['run_id'] == item['run_id']:
                signaled.append((user_id, item, reference))

    current = {}
    game_ids = sorted({item['game_id'] for _, item, _ in signaled})
    for left in range(0, len(game_ids), 500):
        rows = s.execute(select(Game, AnalysisRun).join(AnalysisRun, AnalysisRun.game_id == Game.id).where(
            Game.id.in_(game_ids[left:left + 500]), Game.ended_at.between(cutoff, now),
            Game.parse_status == 'ok', AnalysisRun.status == 'succeeded',
            AnalysisRun.user_id == Game.user_id,
        ).order_by(AnalysisRun.created_at.desc(), AnalysisRun.id.desc()))
        for game, run in rows:
            if game.id not in current and run.source_hash == source_hash(game):
                current[game.id] = (game.user_id, run.id, run.source_hash)
    errors = defaultdict(set)
    for user_id, item, reference in signaled:
        if current.get(item['game_id']) == (user_id, item['run_id'], reference['source_hash']):
            errors[item['mechanism_id']].add(user_id)
    return {key: len(users) for key, users in errors.items() if _coverage(len(users)) is not None}


def summarize(s, version, now=None):
    now = time.time() if now is None else now
    cutoff = now - WINDOW_DAYS * 86400
    return dict(window_days=WINDOW_DAYS, minimum_learners=MIN_LEARNERS,
                ap10=practice_signals(s, version, cutoff, now), ap11=game_signals(s, version, cutoff, now))
