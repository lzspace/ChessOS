"""Versioned, family-level daily review. Timing policy is a start heuristic."""
import hashlib
import time
from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from sqlalchemy import select, delete, update, case, func
from . import aot, training
from .analysis import source_hash
from .openings import position_key
from .db import User, Game, TrainingTask, TrainingAttempt, AotAttemptLink, PersonalExercise, ReviewState, StudySession, StudyItem

VERSION = 'spaced-review-v1'
INTERVALS = (1, 3, 7, 14, 30)


class StudyError(Exception):
    def __init__(self, message, status=409):
        self.message, self.status = message, status
        super().__init__(message)


def family(task):
    return hashlib.sha256(position_key(task.fen).encode()).hexdigest()


def next_due(now, days, zone):
    # Preserve local wall-clock time across DST; due_at itself remains UTC.
    return (datetime.fromtimestamp(now, ZoneInfo(zone)) + timedelta(days=days)).timestamp()


def review_family(s, task):
    return aot.exercise_family(task.id) if s.get(PersonalExercise, task.id) else family(task)


def valid_tasks(s, user_id):
    tasks = []
    for task in s.scalars(select(TrainingTask).where(TrainingTask.user_id == user_id).order_by(TrainingTask.id)):
        game = s.get(Game, task.game_id)
        exercise = s.get(PersonalExercise, task.id)
        if (game is not None and task.evidence['source_hash'] == source_hash(game)
                and (exercise is None or aot.exercise_available(s, exercise))):
            tasks.append(task)
    return tasks


def prune(s, user_id):
    families = {review_family(s, task) for task in valid_tasks(s, user_id)}
    # Retain paused and historical AOT schedules while the source task exists.
    linked = s.scalars(select(TrainingTask).join(PersonalExercise).where(TrainingTask.user_id == user_id))
    for task in linked:
        families.add(review_family(s, task))
        game = s.get(Game, task.game_id)
        if game and task.evidence['source_hash'] == source_hash(game):
            families.add(family(task))
    s.execute(delete(ReviewState).where(ReviewState.user_id == user_id, ReviewState.family.not_in(families)))


def locked_user(s, user_id):
    s.scalar(select(User).where(User.id == user_id).with_for_update())


def item_owned(s, item_id, user_id, *, lock_game=False):
    item = s.get(StudyItem, item_id)
    session = s.get(StudySession, item.session_id) if item else None
    if session is None or session.user_id != user_id:
        raise StudyError('Übung nicht gefunden.', 404)
    task = s.get(TrainingTask, item.task_id)
    game = s.get(Game, task.game_id, with_for_update=lock_game) if task else None
    if game is None or task.evidence['source_hash'] != source_hash(game):
        raise StudyError('Die Quellstellung wurde verändert. Bitte die Tagesrunde neu laden.')
    exercise = s.get(PersonalExercise, task.id)
    if (item.status == 'pending' and exercise and item.family == review_family(s, task)
            and not aot.exercise_available(s, exercise)):
        raise StudyError('Die Wissensfassung dieser Aufgabe ist nicht verfügbar.')
    return session, item, task


def snapshot(task, hint_level):
    return SimpleNamespace(id=task.id, game_id=task.game_id, ply=task.ply, fen=task.fen, evidence=task.evidence, hint_level=hint_level)


def session_json(s, session):
    items = []
    for item in s.scalars(select(StudyItem).where(StudyItem.session_id == session.id).order_by(StudyItem.ordinal)):
        task = s.get(TrainingTask, item.task_id)
        game = s.get(Game, task.game_id) if task else None
        if game is None or task.evidence['source_hash'] != source_hash(game):
            item.status = 'skipped'
        exercise = s.get(PersonalExercise, task.id) if task else None
        if (item.status == 'pending' and exercise and item.family == review_family(s, task)
                and not aot.exercise_available(s, exercise)):
            item.status = 'skipped'
        attempt = s.get(TrainingAttempt, item.attempt_id) if item.attempt_id else None
        data = training.public_task(task) if task and item.status != 'skipped' else None
        if data:
            data['hint_level'] = item.hint_level
        state = s.get(ReviewState, (session.user_id, item.family))
        items.append(dict(id=item.id, ordinal=item.ordinal, status=item.status, task=data,
            result=attempt.result if attempt else None, due_at=state.due_at if state else None))
    if session.status == 'active' and not any(item['status'] == 'pending' for item in items):
        session.status = 'completed'
    return dict(id=session.id, timezone=session.timezone, local_date=session.local_date,
        budget_seconds=session.budget_seconds, spent_seconds=session.spent_seconds, status=session.status,
        policy_version=VERSION, items=items, completed=sum(item['status'] == 'completed' for item in items),
        skipped=sum(item['status'] == 'skipped' for item in items), total=len(items))


def current(s, user_id):
    session = s.scalar(select(StudySession).where(StudySession.user_id == user_id, StudySession.status == 'active'))
    return session_json(s, session) if session else None


def day_spent(s, user_id, now, zone):
    local = datetime.fromtimestamp(now, ZoneInfo(zone))
    start = local.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    return s.scalar(select(func.coalesce(func.sum(StudyItem.elapsed_seconds), 0)).join(
        TrainingAttempt, TrainingAttempt.id == StudyItem.attempt_id).join(StudySession, StudySession.id == StudyItem.session_id).where(
            StudySession.user_id == user_id, TrainingAttempt.created_at >= start.timestamp(), TrainingAttempt.created_at < end.timestamp()))


def start(s, user_id, minutes, zone, now=None):
    now = time.time() if now is None else now
    ZoneInfo(zone)  # Reject unknown IANA zones before writes.
    locked_user(s, user_id)
    active = current(s, user_id)
    if active and active['status'] == 'active':
        return active
    training.prepare(s, user_id)
    s.flush()
    prune(s, user_id)
    tasks = valid_tasks(s, user_id)
    groups = {}
    for task in tasks:
        groups.setdefault(review_family(s, task), []).append(task)
    candidates = []
    for key, group in groups.items():
        state = s.get(ReviewState, (user_id, key))
        if state and state.due_at > now:
            continue
        # All tasks pass S4's independent quality gate. Choose the most severe
        # supported example, then evidence budget; do not infer S5 motifs.
        def severity(task):
            b, p = task.evidence['pairs'][-1]
            color = task.fen.split()[1] == 'w'
            return max(0, (training.expected_q(b, color) or 0) - (training.expected_q(p, color) or 0))
        representative = max(group, key=lambda task: (severity(task), task.evidence['pairs'][-1][0]['budget'], task.id))
        distinct_games = len({task.game_id for task in group})
        candidates.append(((0 if state else 1, state.due_at if state else 0, -distinct_games, -severity(representative)), representative, key, state))
    candidates.sort(key=lambda row: row[0])
    remaining = max(0, minutes*60 - day_spent(s, user_id, now, zone))
    session = StudySession(user_id=user_id, timezone=zone, local_date=datetime.fromtimestamp(now, ZoneInfo(zone)).date().isoformat(),
        budget_seconds=remaining, created_at=now)
    s.add(session)
    s.flush()
    for ordinal, (_, task, key, state) in enumerate(candidates[:max(1, remaining//120) if remaining else 0]):
        if state is None:
            state = ReviewState(user_id=user_id, family=key, due_at=now)
            s.add(state)
            s.flush()
        s.add(StudyItem(session_id=session.id, task_id=task.id, family=key, ordinal=ordinal, review_version=state.version,
            hint_level=task.hint_level if state.reviewed_at is None else 0))
    s.flush()
    return session_json(s, session)


def begin(s, item_id, user_id, now=None):
    now = time.time() if now is None else now
    locked_user(s, user_id)
    session, item, task = item_owned(s, item_id, user_id)
    if session.status != 'active' or item.status != 'pending':
        raise StudyError('Diese Übung wurde bereits bearbeitet. Bitte die Tagesrunde neu laden.')
    # Reload/resume resets the active time anchor, never the hint or review state.
    item.started_at = now
    return dict(task=training.public_task(snapshot(task, item.hint_level)))


def inherit_help(s, user_id, task, level):
    active = select(StudySession.id).where(StudySession.user_id == user_id, StudySession.status == 'active')
    s.execute(update(StudyItem).where(StudyItem.session_id.in_(active), StudyItem.family.in_((family(task), review_family(s, task))),
        StudyItem.status == 'pending').values(hint_level=case((StudyItem.hint_level < level, level), else_=StudyItem.hint_level)))


def help_item(s, item_id, user_id, kind):
    locked_user(s, user_id)
    session, item, task = item_owned(s, item_id, user_id)
    if item.status == 'completed' and kind == 'threats':
        return training.threats(snapshot(task, item.hint_level))
    if item.status == 'completed' and kind == 'exposure':
        return dict(solution_exposed=True)
    if session.status != 'active' or item.status != 'pending':
        raise StudyError('Diese Übung wurde bereits bearbeitet.')
    proxy = snapshot(task, item.hint_level)
    if kind == 'hint':
        data = training.hint(proxy)
    elif kind == 'threats':
        data = training.threats(proxy)
    else:
        proxy.hint_level = 3
        data = dict(solution_exposed=True)
    item.hint_level = proxy.hint_level
    return data


def advance(state, outcome, hints, now, zone):
    if outcome == 'uncertain':
        return False
    if outcome == 'accepted' and hints == 0:
        state.stage = min(5, state.stage + 1)
        days = INTERVALS[state.stage - 1]
    else:
        if outcome != 'accepted':
            state.stage = 0
        days = 1
    state.due_at = next_due(now, days, zone)
    state.reviewed_at, state.version, state.policy_version = now, state.version + 1, VERSION
    return True


def attempt(db, user_id, item_id, request_id, move, reflection, factory, now=None, expected_task_id=None):
    now = time.time() if now is None else now
    # Engine work runs outside write locks. The item/version is checked again
    # under a short serialized transaction before any attempt or review is saved.
    with db.transaction() as s:
        session, item, task = item_owned(s, item_id, user_id)
        if expected_task_id is not None and task.id != expected_task_id:
            raise StudyError('Übung nicht gefunden.', 404)
        prior = s.scalar(select(TrainingAttempt).where(TrainingAttempt.task_id == task.id, TrainingAttempt.request_id == request_id))
        if prior:
            if prior.id != item.attempt_id or prior.move != move or prior.reflection != reflection:
                raise StudyError('Dieser Versuchsschlüssel gehört zu anderen Eingaben.')
            return prior.result
        if session.status != 'active' or item.status != 'pending':
            raise StudyError('Die Übung wurde bereits in einem anderen Tab bearbeitet.')
        result = training.assess(s, snapshot(task, item.hint_level), move, factory)
        expected_source = task.evidence['source_hash']
    with db.transaction(immediate=True) as s:
        locked_user(s, user_id)
        session, item, task = item_owned(s, item_id, user_id, lock_game=True)
        if item.status == 'completed' and item.attempt_id:
            prior = s.get(TrainingAttempt, item.attempt_id)
            if prior.request_id == request_id and prior.move == move and prior.reflection == reflection:
                return prior.result
        if session.status != 'active' or item.status != 'pending' or expected_source != task.evidence['source_hash']:
            raise StudyError('Die Übung wurde inzwischen bearbeitet oder verändert.')
        state = s.get(ReviewState, (user_id, item.family))
        if state.version != item.review_version:
            raise StudyError('Der Lernstand hat sich geändert. Bitte die Tagesrunde neu laden.')
        # Help may have been requested in another tab during engine calculation.
        result = dict(result, independent=result['outcome'] == 'accepted' and item.hint_level == 0, hint_level=item.hint_level)
        exercise = s.get(PersonalExercise, task.id)
        assignment = exercise if exercise and item.family == review_family(s, task) else None
        if assignment and not aot.exercise_available(s, assignment, lock=True):
            raise StudyError('Die Wissensfassung dieser Aufgabe ist nicht verfügbar.')
        row = TrainingAttempt(task_id=task.id, request_id=request_id, move=move, reflection=reflection,
            hint_level=item.hint_level, result=result, created_at=now)
        s.add(row)
        s.flush()
        if assignment:
            s.add(AotAttemptLink(attempt_id=row.id, exercise_id=assignment.task_id))
        item.status, item.attempt_id = 'completed', row.id
        changed = advance(state, result['outcome'], item.hint_level, now, session.timezone)
        item.elapsed_seconds = min(900, max(0, int(now - (item.started_at if item.started_at is not None else now))))
        session.spent_seconds += item.elapsed_seconds
        if session.spent_seconds >= session.budget_seconds:
            for pending in s.scalars(select(StudyItem).where(StudyItem.session_id == session.id, StudyItem.status == 'pending')):
                pending.status = 'skipped'
        result = dict(result, attempt_id=row.id, review=dict(stage=state.stage, due_at=state.due_at, updated=changed, policy_version=VERSION))
        row.result = result
        session_json(s, session)
        return result
