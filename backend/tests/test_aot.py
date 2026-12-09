"""Private learning-chain integration with isolated fixtures and the existing worker."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import chess
import pytest
from sqlalchemy import func, select

from app import aot, aot_knowledge, knowledge
from app.analysis import enqueue, review_policy, source_hash
from app.analysis_worker import work_once
from app.db import (AotAttemptLink, AotKnowledgeLink, CriticalPosition, Game, MistakeDiagnosis, MistakeObservation,
                    MistakePattern, MistakePatternMember, OpeningModuleVersion, PersonalExercise,
                    ReviewState, TrainingAttempt, TrainingTask, UserMistake)
from app.engine import legal_pv
from tests.test_knowledge import grant, published
from tests.test_slice2 import seed_game
from tests.test_training import LessonEngine


PILOT_PACKAGE = Path(__file__).resolve().parents[1] / 'data/knowledge/damengambit-0.2.2.json'
PILOT_LINE = '1. d4 d5 2. c4 dxc4 3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Nf3 e6'
REFERENCE = aot_knowledge.TheoryReference(chapter_id='CH05', path_id='P05', ply=10,
    objective_id='O06', claim_id='C05', error_pattern_id='E01')


class PilotEngine(LessonEngine):
    """Fixed legal evidence to exercise the worker and S4, never a chess assessment."""
    def evaluate(self, board, nodes, seconds, root_move=None, **kwargs):
        grade = super().evaluate(board, nodes, seconds, root_move, **kwargs)
        if len(board.move_stack) != REFERENCE.ply:
            return grade
        move = root_move or chess.Move.from_uci('d1f3')
        return dict(grade, pv=legal_pv(board, [move, chess.Move.from_uci('e7e6')]))


def game_run(client, db, line=PILOT_LINE, *, generation=1):
    owner = client.get('/v1/auth/session').json()['id']
    game_id, profile_id = seed_game(client, db, line=line)
    with db.transaction() as s:
        game = s.get(Game, game_id)
        run_id = enqueue(s, game, policy=replace(review_policy(), scan_nodes=100_000 + generation - 1)).id
    analyze(db, game_id)
    return owner, game_id, profile_id, run_id


def analyze(db, game_id):
    from app.db import Move
    with db.transaction() as s:
        moves = list(s.scalars(select(Move.uci).where(Move.game_id == game_id).order_by(Move.ply)))
    assert work_once(db, lambda: PilotEngine(moves))


def pilot_release(client, db):
    import json
    owner = grant(client, db)
    with db.transaction() as s:
        # Seed the historically documented pilot release only inside this test DB.
        row = knowledge.ingest(s, json.loads(PILOT_PACKAGE.read_text()), owner)
        assert not row.validation['editorial_gaps']
        row.status = 'published'
        return row.id


def state(client, game_id):
    response = client.get(f'/v1/games/{game_id}/learning-history')
    assert response.status_code == 200, response.text
    return response.json()['items'][0]


def test_damengambit_technical_chain_in_existing_queue(client, db):
    owner, game_id, profile_id, run_id = game_run(client, db)
    version_id = pilot_release(client, db)
    result = client.post('/v1/training/tasks')
    task = next(item for item in result.json()['items'] if item['ply'] == REFERENCE.ply + 1)
    with aot.learning_write(db, owner) as s:
        observation = aot.observe_decision(s, owner, run_id, task['ply'])
        duplicate = aot.observe_decision(s, owner, run_id, task['ply'])
        assert duplicate.id == observation.id
        link = aot_knowledge.link_theory(s, owner, observation.id, version_id, REFERENCE)
        assert link.references['source_ids']
        assert aot_knowledge.link_theory(s, owner, observation.id, version_id, REFERENCE).id == link.id
        proposed = aot.diagnose(s, owner, observation.id, version='engineering-fixture', category='F01',
            hypothesis='Möglicher Theoriebedarf', rationale='Beleg C05', confidence=.5, relevance='medium',
            knowledge_link_id=link.id)
        aot.diagnose(s, owner, observation.id, version='engineering-fixture', category='F13',
            hypothesis='Mögliche Zugreihenfolge', rationale='Separat zu prüfen', confidence=.3, relevance='low')
        aot.diagnosis_feedback(s, owner, proposed.id, 'unsure')
        aot.save_pattern(s, owner, context={'goal': 'diagonal-access'}, category='F01',
            mistake_ids=[observation.mistake_id], opportunity_count=2)
        aot.bind_exercise(s, owner, task['id'], link.id, explanation='Technischer Testfall',
            annotations=[dict(from_square='f3', to_square='a8')])
    draft = client.post('/v1/study/sessions', json=dict(minutes=60, timezone='Europe/Berlin')).json()
    assert all(item['task']['id'] != task['id'] for item in draft['items'])
    with aot.learning_write(db, owner) as s:
        session = s.get(aot.StudySession, draft['id'])
        session.status = 'completed'
        aot.bind_exercise(s, owner, task['id'], link.id, explanation='Technischer Testfall',
            annotations=[dict(from_square='f3', to_square='a8')], verified=True)
    daily = client.post('/v1/study/sessions', json=dict(minutes=60, timezone='Europe/Berlin')).json()
    item = next(item for item in daily['items'] if item['task']['id'] == task['id'])
    assert 'solution' not in item['task'] and 'annotations' not in item['task']
    path = f'/v1/training/tasks/{task["id"]}/attempts'
    body = dict(request_id='pilot-review', move='d1f3', session_item_id=item['id'])
    attempt = client.post(path, json=body)
    assert attempt.status_code == 200, attempt.text
    assert attempt.json()['outcome'] == 'accepted'
    assert client.post(path, json=body).json() == attempt.json()
    position = state(client, game_id)
    assert position['state'] == 'confirmed'
    assert position['move_number'] == 6 and position['played_uci'] == 'g1f3'
    assert len(position['history']) == 10 and position['opening_context']['opening_id']
    evidence, = position['observations']
    assert evidence['run_id'] == run_id and evidence['loss_cp'] > 0
    assert evidence['decision_evaluations']['played']['pv'][1]['uci'] == 'e7e6'
    assert {d['category'] for d in evidence['diagnoses']} == {'F01', 'F13'}
    summary, = evidence['exercises']
    assert summary['attempts'][0]['id'] == attempt.json()['attempt_id']
    assert summary['review']['accepted'] == 1 and summary['review']['due_at'] == attempt.json()['review']['due_at']
    from app import study
    due_at = summary['review']['due_at']
    with aot.learning_write(db, owner) as s:
        s.get(aot.StudySession, daily['id']).status = 'completed'
    with aot.learning_write(db, owner) as s:
        early = study.start(s, owner, 60, 'Europe/Berlin', now=due_at - 1)
        assert all(item['task']['id'] != task['id'] for item in early['items'])
        s.get(aot.StudySession, early['id']).status = 'completed'
    with aot.learning_write(db, owner) as s:
        repeat = study.start(s, owner, 60, 'Europe/Berlin', now=due_at)
        assert next(item for item in repeat['items'] if item['task']['id'] == task['id'])['due_at'] == due_at
    with db.transaction() as s:
        assert s.get(AotAttemptLink, attempt.json()['attempt_id']).exercise_id == task['id']
        s.get(OpeningModuleVersion, version_id).status = 'withdrawn'
    after = state(client, game_id)['observations'][0]
    assert after['knowledge'][0]['status'] == 'withdrawn'
    assert after['knowledge'][0]['release']['content_version'] == '0.2.2'
    assert not after['exercises'][0]['available'] and len(after['exercises'][0]['attempts']) == 1
    assert client.delete('/v1/profiles/' + profile_id).status_code == 200
    assert client.get(f'/v1/games/{game_id}/learning-history').status_code == 404
    with db.transaction() as s:
        for model in (CriticalPosition, UserMistake, MistakeObservation, MistakeDiagnosis, AotKnowledgeLink,
                      PersonalExercise, TrainingAttempt, AotAttemptLink, MistakePattern, MistakePatternMember, ReviewState):
            assert s.scalar(select(func.count()).select_from(model)) == 0
        assert s.get(OpeningModuleVersion, version_id) is not None


def test_reanalysis_deduplicates_concurrent_records_and_keeps_source_revision(client, db):
    owner, game_id, _, first_run_id = game_run(client, db)

    def write():
        with aot.learning_write(db, owner) as s:
            return aot.observe_decision(s, owner, first_run_id, 11).id

    with ThreadPoolExecutor(max_workers=2) as pool:
        first_id, retry_id = pool.map(lambda _: write(), range(2))
    assert first_id == retry_id
    with db.transaction() as s:
        game = s.get(Game, game_id)
        second_run_id = enqueue(s, game, policy=replace(review_policy(), scan_nodes=100_001)).id
        old_source = source_hash(game)
    analyze(db, game_id)
    with aot.learning_write(db, owner) as s:
        second = aot.observe_decision(s, owner, second_run_id, 11)
        assert second.id != first_id
        assert second.mistake_id == s.get(MistakeObservation, first_id).mistake_id
        assert s.scalar(select(func.count()).select_from(CriticalPosition)) == 1
        assert s.scalar(select(func.count()).select_from(UserMistake)) == 1
    before = state(client, game_id)
    with db.transaction() as s:
        s.get(Game, game_id).pgn += '\n{Provider correction}'
    after = state(client, game_id)
    assert after['state'] == 'source_changed'
    assert after['history'] == before['history'] and after['source_hash'] == old_source
    assert {r['run_id'] for r in after['observations']} == {first_run_id, second_run_id}
    with pytest.raises(aot.LearningError, match='nicht rekonstruierbar'), aot.learning_write(db, owner) as s:
        aot.save_position(s, owner, game_id, old_source, 1)


def test_wrong_owner_and_unpublished_or_wrong_theory_are_rejected(client, db):
    owner, game_id, _, run_id = game_run(client, db)
    version_id = pilot_release(client, db)
    with aot.learning_write(db, owner) as s:
        observation = aot.observe_decision(s, owner, run_id, 11)
        diagnosis = aot.diagnose(s, owner, observation.id, version='fixture', category='F01',
            hypothesis='Test', rationale='Test', confidence=.2, relevance='low')
        observation_id, diagnosis_id, mistake_id = observation.id, diagnosis.id, observation.mistake_id
        s.get(OpeningModuleVersion, version_id).status = 'draft'
    with pytest.raises(aot.LearningError, match='nicht freigegeben'), aot.learning_write(db, owner) as s:
        aot_knowledge.link_theory(s, owner, observation_id, version_id, REFERENCE)
    with db.transaction() as s:
        s.get(OpeningModuleVersion, version_id).status = 'published'
    with pytest.raises(aot.LearningError, match='andere Stellung'), aot.learning_write(db, owner) as s:
        aot_knowledge.link_theory(s, owner, observation_id, version_id, REFERENCE.model_copy(update={'ply': 9}))
    client.post('/v1/auth/logout')
    foreign = client.post('/v1/auth/register', json=dict(username='fremd_aot', password='ein-langes-passwort')).json()['id']
    assert foreign != owner
    assert client.get(f'/v1/games/{game_id}/learning-history').status_code == 404
    assert client.put(f'/v1/learning-diagnoses/{diagnosis_id}/feedback', json={'response': 'unsure'}).status_code == 404
    for attempt in (lambda s: aot.observe_decision(s, foreign, run_id, 11),
                    lambda s: aot.diagnosis_feedback(s, foreign, diagnosis_id, 'unsure'),
                    lambda s: aot_knowledge.link_theory(s, foreign, observation_id, version_id, REFERENCE),
                    lambda s: aot.save_pattern(s, foreign, context={'goal': 'fremd'}, category='F01',
                        mistake_ids=[mistake_id])):
        with pytest.raises(aot.LearningError) as error, aot.learning_write(db, foreign) as s:
            attempt(s)
        assert error.value.status == 404


def test_same_position_in_two_games_remains_two_decisions(client, db):
    owner = client.get('/v1/auth/session').json()['id']
    first, _ = seed_game(client, db, line='1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 e6 5. e3')
    second, _ = seed_game(client, db, line='1. d4 Nf6 2. c4 e6 3. Nf3 d5 4. Nc3 c6 5. e3')
    with aot.learning_write(db, owner) as s:
        def snapshot(game_id):
            return aot.save_position(s, owner, game_id, source_hash(s.get(Game, game_id)), 9)
        left, right = snapshot(first), snapshot(second)
        assert left.position_key == right.position_key and left.id != right.id
        assert left.history != right.history


def test_long_idempotency_scope_with_maximum_key_and_distinct_resources(client, db):
    version_id = published(client, db)
    session = client.post('/v1/learning-sessions', json=dict(version_id=version_id, mode='test')).json()
    head = f'/v1/learning-sessions/{session["id"]}/exercises/'
    key = 'x' * 80
    for item in session['items'][:2]:
        path = head + item['task']['id'] + '/hint'
        assert len('POST ' + path) > 100
        first = client.post(path, headers={'Idempotency-Key': key})
        assert first.status_code == 200 and first.json()['level'] == 1, first.text
        assert client.post(path, headers={'Idempotency-Key': key}).json() == first.json()
    from app.db import Idempotency
    with db.transaction() as s:
        scopes = list(s.scalars(select(Idempotency.scope).where(Idempotency.key == key)))
        assert len(set(scopes)) == 2 and all(len(scope) == 71 for scope in scopes)
    if db.engine.dialect.name == 'sqlite':
        import hashlib

        # A previous SQLite deployment could store the original oversize path.
        path = head + session['items'][0]['task']['id'] + '/hint'
        owner = client.get('/v1/auth/session').json()['id']
        result = {'level': 1, 'text': 'Bereits gespeicherte Antwort'}
        with db.transaction() as s:
            s.add(Idempotency(user_id=owner, scope='POST ' + path, key='legacy',
                fingerprint=hashlib.sha256(b'{}').hexdigest(), response=result))
        assert client.post(path, headers={'Idempotency-Key': 'legacy'}).json() == result
        assert client.post(path).json()['level'] == 2



def test_reimport_keeps_private_history_and_position_identity(client, db, provider):
    from app.analysis import latest_run, prioritize
    from app.worker import work_once as import_once
    from tests.test_slice1 import schedule

    _profile, job_id = schedule(client)
    assert import_once(db, provider[0])
    assert client.get('/v1/jobs/' + job_id).json()['imported'] == 3
    game = next(game for game in client.get('/v1/games').json()['items'] if game['result'] == '0-1')
    with db.transaction() as s:
        game_row = s.get(Game, game['id'])
        owner = game_row.user_id
        run = latest_run(s, game_row)
        run_id = run.id
        prioritize(run, game_row)
    analyze(db, game['id'])
    with aot.learning_write(db, owner) as s:
        observed = aot.observe_decision(s, owner, run_id, 1)
        mistake_id = observed.mistake_id
    before = state(client, game['id'])
    _profile, again = schedule(client)
    assert import_once(db, provider[0])
    assert client.get('/v1/jobs/' + again).json()['imported'] == 0
    assert state(client, game['id']) == before
    with aot.learning_write(db, owner) as s:
        assert aot.observe_decision(s, owner, run_id, 1).mistake_id == mistake_id


def test_board_annotation_contract():
    mark = {'from_square': 'f3', 'to_square': 'a8', 'label': 'Offene Diagonale'}
    assert aot_knowledge.checked_annotation(mark) == mark
    assert aot_knowledge.checked_annotation({'to_square': 'a8'}) == {'to_square': 'a8'}
    with pytest.raises(aot.LearningError, match='Brettannotation'):
        aot_knowledge.checked_annotation(dict(mark, to_square='a9'))
    with pytest.raises(aot.LearningError, match='Brettannotation'):
        aot_knowledge.checked_annotation(dict(mark, solution='d1f3'))
