"""Exercise a released SQLite course through FastAPI on a disposable DB copy.

No source users, sessions or learning records are changed. This checks API
integration, not browser rendering or the correctness of the answer content.
"""
import argparse
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

from sqlalchemy import select, func
from starlette.testclient import TestClient

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'backend'))
from app.db import Database, ModuleLearningAttempt, OpeningModuleVersion
from app.engine import Stockfish
from app.knowledge_practice import ANSWER_FIELDS
from app.main import create_app


def smoke_strategy(client, version_id, tasks):
    path = f'/v1/opening-modules/{version_id}/strategy-practice'
    response = client.get(path)
    assert response.status_code == 200, response.text
    items = response.json()['items']
    assert {item['id'] for item in items} == tasks.keys()
    assert all({'answer', 'sources', 'hint', 'explanation'}.isdisjoint(item) for item in items)
    for key, task in tasks.items():
        answer = task['answer']
        fmt = answer['format']
        history = []

        def submit(selection):
            response = client.post(f'{path}/{key}/answer', json=dict(selection=selection, history=history))
            assert response.status_code == 200, response.text
            return response.json()

        if fmt == 'guided_board_sequence':
            for ply in answer['learner_move_indices']:
                result = submit(answer['accepted_sequence_uci'][ply])
                history = result['history']
            assert result['outcome'] == 'accepted'
        elif fmt == 'sparring':
            move = answer['goal_moves'][0]
            for _ in range(answer['turns']):
                result = submit(move)
                history = result['history']
                if result['outcome'] == 'completed':
                    break
                move = result['legal_moves'][0]
            assert result['outcome'] == 'completed' and result['goal_reached']
        else:
            if fmt == 'move':
                selections = [move['uci'] for move in answer['moves']]
            elif fmt == 'arrow_select':
                selections = [arrow['from_square'] + arrow['to_square'] for arrow in answer['accepted_arrows']]
            else:
                selections = answer[ANSWER_FIELDS[fmt]]
            for selection in selections:
                result = submit(selection)
                assert result['outcome'] == 'accepted'
        assert result['explanation'] and result['sources']
    return len(items)


def smoke_personal_plan(client, version_id):
    profile_url = f'/v1/opening-modules/{version_id}/strategy-practice/competencies'
    profile = client.get(profile_url)
    assert profile.status_code == 200, profile.text
    data = profile.json()
    assert not data['preview'] and data['policy'] == 'strategy-competencies-v1'
    assert len(data['dimensions']) == 8 and all(skill['level'] == 0 for skill in data['dimensions'])

    plan = client.post('/v1/personal-strategy-plans', json=dict(version_id=version_id))
    assert plan.status_code == 200, plan.text
    plan_id = plan.json()['id']
    saved = client.get('/v1/personal-strategy-plans', params=dict(version_id=version_id))
    assert saved.status_code == 200, saved.text
    assert plan_id in {item['id'] for item in saved.json()['items']}
    detail_url = f'/v1/personal-lesson-plans/{plan_id}'
    detail = client.get(detail_url)
    assert detail.status_code == 200, detail.text
    data = detail.json()
    assert data['can_open'] and data['policy'] == 'personal-strategy-focus-v1'
    assert not data['strategy_items']  # A new account has no personal games.
    return profile_url, detail_url


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, default=PROJECT / 'chess.db')
    parser.add_argument('--module', default='damengambit-basis-both')
    parser.add_argument('--version', default='0.2.1')
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='chess-course-smoke-') as directory:
        clone = Path(directory) / 'course.db'
        with sqlite3.connect(args.database.resolve().as_uri() + '?mode=ro', uri=True) as source:
            with sqlite3.connect(clone) as target:
                source.backup(target)
        db = Database('sqlite:///' + str(clone))
        with db.transaction() as s:
            version = s.scalar(select(OpeningModuleVersion).where(
                OpeningModuleVersion.module_id == args.module,
                OpeningModuleVersion.content_version == args.version))
            assert version is not None and version.status == 'published'
            version_id, content_hash = version.id, version.content_hash
            answers = version.compiled['exercises']
            strategy_tasks = version.compiled.get('practice_exercises', {})
            baseline = s.scalar(select(func.count()).select_from(ModuleLearningAttempt))
        app = create_app(db)
        def unexpected_engine():
            raise AssertionError('Known course answers must use their real release evidence.')
        app.state.training_engine_factory = unexpected_engine
        outcomes = []
        with TestClient(app) as client:
            client.headers['X-Requested-With'] = 'ChessTrainer'
            response = client.post('/v1/auth/register', json=dict(
                username='smoke_' + Path(directory).name[-8:], password='isolated-course-smoke-passphrase'))
            assert response.status_code == 201, response.text
            catalog = client.get('/v1/opening-modules').json()
            assert any(row['id'] == version_id for row in catalog['items'])
            course = client.get(f'/v1/opening-modules/{version_id}/chapters').json()
            assert course['module']['review_kind'] == 'ai_assisted_editorial_pilot'
            assert not any(path['role'] == 'exercise' for path in course['paths'])
            for path in course['paths']:
                for step in path['steps']:
                    assert all(step[field].strip() for field in ('purpose', 'change', 'attention',
                        'counterplay', 'alternatives', 'why_now', 'typical_error', 'rule'))
            session = client.post('/v1/learning-sessions', json=dict(version_id=version_id, mode='test')).json()
            assert 'correct_option_ids' not in json.dumps(session)
            for item in session['items']:
                task = item['task']
                assert 'solutions' not in task
                answer = answers[task['local_id']]
                body = dict(exercise_id=task['id'], request_id=task['local_id'])
                if answer['type'] in ('single_choice', 'multiple_choice'):
                    body['selected_options'] = answer['correct_option_ids']
                else:
                    body['move'] = answer['solutions'][0]
                result = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=body)
                assert result.status_code == 200, result.text
                data = result.json()
                assert data['outcome'] == 'accepted' and not data['independent']
                assert data['explanation']['idea']
                assert client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=body).json() == data
                outcomes.append(dict(id=task['local_id'], type=answer['type'], outcome=data['outcome']))
            resumed = client.get(f'/v1/learning-sessions/{session["id"]}').json()
            assert resumed['completed'] == resumed['total'] == len(answers)
            strategy_count = 0
            strategy_checks = []
            if strategy_tasks:
                assert course['chapter_guides'] and course['variant_study'] and course['study_boards'] and course['model_game_studies']
                assert all(not source['uri'].lower().endswith('.pdf') for source in course['sources'])
                profile_url, detail_url = smoke_personal_plan(client, version_id)
                app.state.training_engine_factory = Stockfish
                strategy_count = smoke_strategy(client, version_id, strategy_tasks)
                profile = client.get(profile_url)
                assert profile.status_code == 200, profile.text
                assert all(skill['evidence'] and skill['level'] > 0 for skill in profile.json()['dimensions'])
                plan = client.get(detail_url)
                assert plan.status_code == 200 and plan.json()['can_open'], plan.text
                assert client.get(f'/v1/admin/opening-module-imports/{version_id}/editorial-proposals').status_code == 403
                with TestClient(app) as other:
                    other.headers['X-Requested-With'] = 'ChessTrainer'
                    response = other.post('/v1/auth/register', json=dict(
                        username='other_' + Path(directory).name[-8:], password='isolated-course-smoke-passphrase'))
                    assert response.status_code == 201, response.text
                    assert other.get(detail_url).status_code == 404
                    assert all(skill['level'] == 0 for skill in other.get(profile_url).json()['dimensions'])
                strategy_checks = ['eight_competencies_with_evidence', 'private_personal_plan', 'editorial_access_denied']
            with db.transaction() as s:
                assert s.scalar(select(func.count()).select_from(ModuleLearningAttempt)) == baseline + len(answers)
        db.engine.dispose()
    report = dict(module_id=args.module, version=args.version, content_hash=content_hash,
        passed=True, mode='in_process_FastAPI_on_disposable_database_copy',
        source_database_modified=False, browser_test=False,
        public_chapters=len(course['chapters']), public_paths=len(course['paths']),
        completed=len(outcomes), exercises=outcomes, strategic_exercises_completed=strategy_count,
        checks=['published_catalog', 'review_disclosure', 'complete_comment_fields',
            'reserved_exercise_path_hidden', 'answer_keys_hidden_before_submission',
            'all_answer_types', 'exposure_prevents_independent_credit',
            'idempotent_attempts', 'persisted_session_resume', *strategy_checks])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
