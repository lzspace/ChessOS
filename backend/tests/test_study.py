import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import select, func
from app import study
from app.db import ReviewState, StudySession, StudyItem, TrainingTask, TrainingAttempt, Game
from tests.test_training import ready


def user_id(client):
    return client.get('/v1/auth/session').json()['id']


def start(client, minutes=10, zone='Europe/Berlin'):
    response = client.post('/v1/study/sessions', json=dict(minutes=minutes, timezone=zone))
    assert response.status_code == 200, response.text
    return response.json()


def answer(client, db, item, key='one', correct=True):
    with db.transaction() as s:
        task = s.get(TrainingTask, item['task']['id'])
        move = task.evidence['solution' if correct else 'original']
    return client.post('/v1/training/tasks/' + item['task']['id'] + '/attempts', json=dict(
        request_id=key, move=move, session_item_id=item['id']))


def test_planning_budget_resume_and_family_deduplication(client, db):
    ready(client, db)
    data = start(client, 2)
    assert data['total'] == 1 and data['budget_seconds'] == 120
    assert start(client, 30)['id'] == data['id']  # concurrent tab resumes same active round
    assert client.get('/v1/study/current').json()['session']['id'] == data['id']
    item = data['items'][0]
    assert client.post('/v1/study/items/' + item['id'] + '/begin').status_code == 200
    result = answer(client, db, item).json()
    assert result['outcome'] == 'accepted' and result['review']['stage'] == 1
    saved = client.get('/v1/study/sessions/' + data['id']).json()
    assert saved['status'] == 'completed' and saved['completed'] == 1
    assert saved['items'][0]['result'] == result
    # Same family cannot appear in the next round before its due date.
    next_round = start(client)
    assert all(row['task']['id'] != item['task']['id'] for row in next_round['items'])


def test_errors_reset_hints_do_not_promote_and_duplicate_is_replayed(client, db):
    ready(client, db)
    data = start(client)
    first, second = data['items'][:2]
    hinted = client.post('/v1/study/items/' + first['id'] + '/hint', headers={'Idempotency-Key': 'same-hint'}).json()
    assert hinted['level'] == 1
    assert client.post('/v1/study/items/' + first['id'] + '/hint', headers={'Idempotency-Key': 'same-hint'}).json() == hinted
    solved = answer(client, db, first).json()
    assert not solved['independent'] and solved['review']['stage'] == 0
    assert answer(client, db, first).json() == solved
    assert answer(client, db, first, key='another-tab').status_code == 409
    wrong = answer(client, db, second, key='wrong', correct=False).json()
    assert wrong['outcome'] == 'rejected' and wrong['review']['stage'] == 0
    with db.transaction() as s:
        states = list(s.scalars(select(ReviewState)))
        assert sum(row.version for row in states) == 2
        assert s.scalar(select(func.count()).select_from(TrainingAttempt)) == 2


def test_due_reviews_are_first_and_same_family_is_not_repeated(client, db):
    ready(client, db)
    uid = user_id(client)
    now = time.time()
    with db.transaction() as s:
        tasks = list(s.scalars(select(TrainingTask)))
        due = tasks[-1]
        key = study.family(due)
        s.add(ReviewState(user_id=uid, family=key, stage=2, due_at=now - 100, version=1))
        # A second source with the same geometry is a family member, not a new task.
        original = tasks[0]
        clone = TrainingTask(user_id=uid, run_id=original.run_id, game_id=original.game_id, ply=99,
            fen=original.fen.rsplit(' ', 2)[0] + ' 8 9', evidence=original.evidence)
        s.add(clone)
    data = start(client)
    assert data['items'][0]['task']['id'] == due.id
    assert data['total'] == 3
    assert len({study.family(type('T', (), dict(fen=row['task']['fen']))()) for row in data['items']}) == 3


def test_timezone_and_dst_calendar_intervals():
    before = datetime.fromisoformat('2026-03-28T12:00:00+01:00').timestamp()
    due = study.next_due(before, 1, 'Europe/Berlin')
    assert due - before == 23 * 3600
    fall = datetime.fromisoformat('2026-10-24T12:00:00+02:00').timestamp()
    assert study.next_due(fall, 1, 'Europe/Berlin') - fall == 25 * 3600
    assert study.next_due(before, 1, 'UTC') - before == 24 * 3600


def test_time_driven_stages_and_uncertain_outcomes():
    state = type('State', (), dict(stage=0, version=0, due_at=0, reviewed_at=None))()
    now = datetime.fromisoformat('2026-12-01T10:00:00+00:00').timestamp()
    for days in (1, 3, 7, 14, 30, 30):
        assert study.advance(state, 'accepted', 0, now, 'UTC')
        assert state.due_at == now + days*86400
    stage, version = state.stage, state.version
    assert not study.advance(state, 'uncertain', 0, now, 'UTC')
    assert (state.stage, state.version) == (stage, version)
    study.advance(state, 'accepted', 1, now, 'UTC')
    assert state.stage == stage and state.due_at == now + 86400
    study.advance(state, 'rejected', 0, now, 'UTC')
    assert state.stage == 0 and state.due_at == now + 86400


def test_source_change_skips_old_item_and_privacy(client, db):
    ready(client, db)
    data = start(client)
    item = data['items'][0]
    with db.transaction() as s:
        s.get(Game, item['task']['game_id']).pgn += '\n{corrected}'
    saved = client.get('/v1/study/sessions/' + data['id']).json()
    assert saved['status'] == 'completed' and saved['skipped'] == data['total']
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register', json=dict(username='privater', password='ein-langes-passwort'))
    assert client.get('/v1/study/sessions/' + data['id']).status_code == 404
    assert client.post('/v1/study/items/' + item['id'] + '/hint').status_code == 404


def test_budget_stops_after_current_item(client, db):
    ready(client, db)
    data = start(client)
    item = data['items'][0]
    with db.transaction() as s:
        s.get(StudySession, data['id']).budget_seconds = 120
        s.get(StudyItem, item['id']).started_at = time.time() - 150
    assert answer(client, db, item).status_code == 200
    saved = client.get('/v1/study/sessions/' + data['id']).json()
    assert saved['status'] == 'completed' and saved['completed'] == 1 and saved['skipped'] == data['total'] - 1


def test_new_attempt_next_day_can_be_independent(client, db):
    ready(client, db)
    data = start(client, 2)
    item = data['items'][0]
    first = answer(client, db, item).json()
    assert first['independent']
    uid = user_id(client)
    with db.transaction() as s:
        state = s.get(ReviewState, (uid, study.family(s.get(TrainingTask, item['task']['id']))))
        state.due_at = time.time() - 1
    second_session = start(client, 2)
    second = second_session['items'][0]
    result = answer(client, db, second, key='next-day').json()
    assert result['independent'] and result['review']['stage'] == 2


def test_invalid_zone_and_request_binding(client, db):
    ready(client, db)
    assert client.post('/v1/study/sessions', json=dict(minutes=0)).status_code == 422
    assert client.post('/v1/study/sessions', json=dict(minutes=10, timezone='Not/AZone')).status_code == 422
    data = start(client)
    a, b = data['items'][:2]
    response = client.post('/v1/training/tasks/' + b['task']['id'] + '/attempts', json=dict(request_id='x', move='e2e4', session_item_id=a['id']))
    assert response.status_code == 404


@pytest.mark.parametrize('same_key', [True, False])
def test_simultaneous_tabs_only_update_review_once(client, db, same_key):
    from tests.test_training import LessonEngine
    ready(client, db)
    data = start(client)
    item = data['items'][0]
    uid = user_id(client)
    barrier = Barrier(2)
    with db.transaction() as s:
        move = s.get(TrainingTask, item['task']['id']).evidence['solution']
    # Hold both calculations before commit, then race the final write.
    original_assess = study.training.assess
    def synchronized(s, task, move, factory):
        value = original_assess(s, task, move, factory)
        barrier.wait(timeout=10)
        return value
    from unittest.mock import patch
    def submit(index):
        try:
            return study.attempt(db, uid, item['id'], 'duplicate' if same_key else f'tab-{index}', move, '', lambda: LessonEngine([]))
        except study.StudyError as error:
            return error
    with patch.object(study.training, 'assess', synchronized), ThreadPoolExecutor(2) as pool:
        results = list(pool.map(submit, range(2)))
    if same_key:
        assert results[0] == results[1]
    else:
        assert sum(isinstance(result, study.StudyError) for result in results) == 1
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(TrainingAttempt)) == 1
        assert sum(row.version for row in s.scalars(select(ReviewState))) == 1


def test_frozen_clock_due_boundary_and_local_day(client, db):
    ready(client, db)
    uid = user_id(client)
    now = datetime.fromisoformat('2026-12-01T23:30:00+00:00').timestamp()
    with db.transaction() as s:
        tasks = list(s.scalars(select(TrainingTask)))
        for task in tasks:
            s.add(ReviewState(user_id=uid, family=study.family(task), due_at=now + 1))
        s.flush()
        before = study.start(s, uid, 10, 'Europe/Berlin', now=now)
        assert before['total'] == 0 and before['local_date'] == '2026-12-02'
        due = study.start(s, uid, 10, 'America/Los_Angeles', now=now + 1)
        assert due['total'] == 3 and due['local_date'] == '2026-12-01'


def test_resume_preserves_hint_and_remaining_progress(client, db):
    ready(client, db)
    data = start(client)
    a, b = data['items'][:2]
    assert answer(client, db, a).status_code == 200
    path = '/v1/study/items/' + b['id']
    assert client.post(path + '/hint').json()['level'] == 1
    assert client.post(path + '/begin').json()['task']['hint_level'] == 1
    current = client.get('/v1/study/current').json()['session']
    assert current['id'] == data['id'] and current['completed'] == 1
    result = answer(client, db, b, key='resume').json()
    assert not result['independent'] and result['review']['stage'] == 0
    assert client.post(path + '/threats').status_code == 200
    with db.transaction() as s:
        assert sum(row.version for row in s.scalars(select(ReviewState))) == 2


def test_help_from_free_practice_tab_applies_to_active_family(client, db):
    ready(client, db)
    data = start(client)
    item = data['items'][0]
    path = '/v1/training/tasks/' + item['task']['id']
    assert client.post(path + '/hint').status_code == 200
    result = answer(client, db, item).json()
    assert not result['independent'] and result['review']['stage'] == 0


def test_profile_deletion_removes_orphan_review_and_session_items(client, db):
    tasks = ready(client, db)
    start(client)
    with db.transaction() as s:
        profile_id = s.get(Game, tasks[0]['game_id']).profile_id
    assert client.delete('/v1/profiles/' + profile_id).status_code == 200
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(ReviewState)) == 0
        assert s.scalar(select(func.count()).select_from(StudyItem)) == 0
    assert client.get('/v1/study/current').json()['session']['status'] == 'completed'


def test_day_budget_is_shared_between_rounds(client, db):
    ready(client, db)
    data = start(client, 2)
    item = data['items'][0]
    with db.transaction() as s:
        s.get(StudyItem, item['id']).started_at = time.time() - 150
    assert answer(client, db, item).status_code == 200
    next_round = start(client, 2)
    assert next_round['status'] == 'completed' and next_round['total'] == 0 and next_round['budget_seconds'] == 0


def test_concurrent_starts_return_same_active_round(client, db):
    ready(client, db)
    uid = user_id(client)
    barrier = Barrier(2)
    def create():
        barrier.wait(timeout=10)
        with db.transaction(immediate=True) as s:
            return study.start(s, uid, 10, 'Europe/Berlin')['id']
    with ThreadPoolExecutor(2) as pool:
        sessions = list(pool.map(lambda _: create(), range(2)))
    assert sessions[0] == sessions[1]
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(StudySession)) == 1
