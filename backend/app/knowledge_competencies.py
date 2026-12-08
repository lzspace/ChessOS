"""Version-scoped evidence for strategic skills, separate from course completion."""
from collections import defaultdict

from sqlalchemy import and_, or_, select

from .db import OpeningModuleVersion, StrategyPracticeAttempt

POLICY = 'strategy-competencies-v1'
LEVELS = (
    'Noch nicht gelernt',
    'Konzept kennengelernt',
    'Konzept verstanden',
    'In bekannten Stellungen angewendet',
    'Auf eine zurückgehaltene Stellung übertragen',
    'Wiederholt praktisch angewendet',
)
DIMENSIONS = {
    'opening_theory': 'Eröffnungstheorie',
    'pawn_structures': 'Bauernstrukturen',
    'strategic_plans': 'Strategische Spielpläne',
    'piece_maneuvers': 'Figurenmanöver',
    'pawn_breaks': 'Bauernhebel',
    'threat_recognition': 'Bedrohungserkennung',
    'counterplay': 'Gegnerisches Gegenspiel',
    'transfer': 'Variantenübergreifender Transfer',
}
KIND_DIMENSIONS = {
    'threat': ('threat_recognition',),
    'direction': ('strategic_plans',),
    'key_square': ('strategic_plans',),
    'development': ('opening_theory', 'piece_maneuvers'),
    'maneuver': ('piece_maneuvers',),
    'pawn_break': ('pawn_breaks',),
    'prophylaxis': ('counterplay', 'threat_recognition'),
    'plan': ('strategic_plans',),
    'comparison': ('pawn_structures', 'transfer'),
    'mistake': ('threat_recognition',),
    'transfer': ('transfer',),
    'sparring': ('strategic_plans', 'pawn_breaks'),
}
AP09_DIMENSIONS = {
    'SE01': ('strategic_plans',),
    'SE02': ('strategic_plans', 'counterplay'),
    'SE03': ('pawn_structures',),
    'SE04': ('piece_maneuvers', 'strategic_plans'),
    'SE05': ('pawn_breaks',),
    'SE06': ('pawn_structures', 'transfer'),
    'SE07': ('pawn_structures', 'counterplay'),
    'SE08': ('opening_theory', 'piece_maneuvers'),
    'SE09': ('threat_recognition',),
    'SE10': ('strategic_plans', 'transfer'),
    'SE11': ('pawn_structures', 'strategic_plans'),
    'SE12': ('threat_recognition', 'counterplay'),
    'SE13': ('pawn_structures',),
    'SE14': ('opening_theory', 'pawn_breaks'),
    'SE15': ('piece_maneuvers',),
    'SE16': ('piece_maneuvers',),
    'SE17': ('pawn_breaks',),
    'SE18': ('pawn_structures', 'strategic_plans'),
    'SE19': ('pawn_structures', 'transfer'),
    'SE20': ('opening_theory', 'threat_recognition'),
    'SE21': ('counterplay', 'threat_recognition'),
    'SE22': ('opening_theory', 'transfer'),
    'SE23': ('strategic_plans', 'pawn_breaks'),
    'SE24': ('strategic_plans', 'pawn_breaks'),
}


def exercise_dimensions(version, task):
    dimensions = KIND_DIMENSIONS[task['kind']]
    strategy = version.payload.get('strategy') or {}
    ap09_catalog = strategy.get('artifacts', {}).get('damengambit-ap09-practice.json')
    if (version.module_id == 'damengambit-basis-both'
            and ap09_catalog == '3610b7b3190dd6c14b9886e890f895f5c03a6d35e8a7269256ba54e241a7946f'):
        return AP09_DIMENSIONS.get(task['id'], dimensions)
    return dimensions


def assess(version, task, assistance, previous, response=None):
    kind = task['kind']
    dimensions = exercise_dimensions(version, task)
    outcome = response['outcome'] if response else 'introduced'
    independent = not assistance and not previous
    practical = False
    level = 1
    if independent and outcome == 'accepted':
        level = 4 if kind == 'transfer' else 2 if kind in ('plan', 'comparison') else 3
    if independent and outcome == 'completed' and response['goal_reached']:
        level = 3
        practical = len(response['line'][::2]) == task['answer']['turns']
    return dict(policy=POLICY, dimensions=list(dimensions), level=level,
                independent=independent, prior_exposure=previous, assistance=sorted(assistance),
                outcome=outcome, practical=practical, goal_reached=response.get('goal_reached') if response else None)


def evidence_rows(user_id):
    attempt = StrategyPracticeAttempt
    return select(attempt.id, attempt.version_id, attempt.exercise_id, attempt.position_key, attempt.preview,
                  attempt.assessment, attempt.created_at, attempt.completed_at).where(
        attempt.user_id == user_id, attempt.assessment.is_not(None))


def aggregate(version, rows, preview):
    dimensions = defaultdict(list)
    for row in rows:
        for dimension in row.assessment['dimensions']:
            dimensions[dimension].append(row)

    skills = []
    bank = version.compiled['practice_exercises']
    for key, label in DIMENSIONS.items():
        evidence = dimensions[key]
        practical_positions = {row.position_key for row in evidence if row.assessment['practical']}
        level = 5 if len(practical_positions) >= 2 else max((row.assessment['level'] for row in evidence), default=0)

        ranked = sorted(evidence, key=lambda row: (
            row.assessment['practical'] if level == 5 else False,
            row.assessment['level'], row.completed_at or row.created_at, row.id), reverse=True)
        examples = {}
        for row in ranked:
            assessment = row.assessment
            if row.exercise_id in examples:
                continue
            examples[row.exercise_id] = dict(
                attempt_id=row.id, exercise_id=row.exercise_id, prompt=bank[row.exercise_id]['prompt'],
                recorded_at=row.completed_at or row.created_at, **assessment)
            if len(examples) == 5:
                break

        skills.append(dict(id=key, label=label, level=level, level_label=LEVELS[level],
                           exercises=len({row.exercise_id for row in evidence if row.completed_at is not None}),
                           practical_positions=len(practical_positions), evidence=list(examples.values())))
    return dict(module=dict(id=version.id, title=version.payload['module']['title'], version=version.content_version),
                preview=preview, policy=POLICY, dimensions=skills)


def version_profile(s, user_id, version, preview):
    rows = s.execute(evidence_rows(user_id).where(
        StrategyPracticeAttempt.version_id == version.id, StrategyPracticeAttempt.preview == preview))
    return aggregate(version, rows, preview)


def dashboard_profiles(s, user_id, editor):
    attempt = StrategyPracticeAttempt
    scope = and_(attempt.preview.is_(False), OpeningModuleVersion.status == 'published')
    if editor:
        scope = or_(scope, and_(attempt.preview.is_(True), OpeningModuleVersion.status != 'withdrawn'))
    rows = s.execute(evidence_rows(user_id).join(OpeningModuleVersion).where(scope).order_by(
        attempt.created_at.desc(), attempt.id))
    groups = defaultdict(list)
    for row in rows:
        groups[(row.version_id, row.preview)].append(row)
    return [aggregate(s.get(OpeningModuleVersion, version_id), evidence, preview)
            for (version_id, preview), evidence in groups.items()]
