"""AL1 acceptance: real private inputs, deterministic plans, no invented diagnosis."""
from datetime import datetime
from types import SimpleNamespace
import pytest
from sqlalchemy import select, func
from app import personal_lessons as personal
from app.db import (Game, OpeningModuleVersion, LearningEvidenceSnapshot, PersonalLessonPlan,
                    ModuleLearningAttempt, ModuleLearningSession, ModuleExercise, ModuleLearningProgress)
from app.analysis import enqueue
from app.analysis_worker import work_once as analyze_once
from app.knowledge_worker import work_once
from tests.test_knowledge import package, grant, action, ModuleEngine
from tests.test_slice2 import seed_game

NOW=datetime.fromisoformat('2026-12-08T12:00:00+00:00').timestamp()


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr(personal, 'time', SimpleNamespace(time=lambda: NOW))


def publish(client,db):
    grant(client,db)
    data=package()
    data['objectives'].insert(0,dict(id='O0',text='Prerequisite',prerequisites=[]))
    data['objectives'][1]['prerequisites']=['O0']
    data['chapters'][0]['path_ids']=['P0','P2','P3']
    data['chapters'].insert(0,dict(id='CH0',title='Foundation',objective_ids=['O0'],path_ids=['P1'],prerequisite_ids=[],introduction='Test prerequisite'))
    version=client.post('/v1/admin/opening-module-imports',json=data).json()['id']
    for step in ('researched','validate'): assert action(client,version,step).status_code==200
    work_once(db,ModuleEngine)
    for step in ('reviewed','published'): assert action(client,version,step).status_code==200
    client.app.state.training_engine_factory=ModuleEngine
    return version


def plan(client,version,**filters):
    result=client.post('/v1/personal-lesson-plans',json=dict(version_id=version,**filters))
    assert result.status_code==200,result.text
    result=client.get('/v1/personal-lesson-plans/'+result.json()['id'])
    assert result.status_code==200,result.text
    return result.json()


def analyze(client,db,**kwargs):
    game_id,profile=seed_game(client,db,**kwargs)
    with db.transaction() as s: enqueue(s,s.get(Game,game_id))
    assert analyze_once(db,ModuleEngine)
    return game_id,profile


def test_fallback_is_stored_private_and_idempotent(client,db):
    version=publish(client,db)
    first=plan(client,version)
    second=plan(client,version)
    assert first['id']==second['id'] and first['content_hash']==second['content_hash']
    assert first['fallback'] and first['items'][0]['reason']['code']=='foundation'
    assert first['evidence']['coverage']['total_games']==0
    assert 'solutions' not in str(first) and 'correct_option_ids' not in str(first)
    assert client.get('/v1/personal-lesson-plans',params=dict(version_id=version)).json()['items'][0]['id']==first['id']
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(PersonalLessonPlan))==1
        assert s.scalar(select(func.count()).select_from(LearningEvidenceSnapshot))==1
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register',json=dict(username='someone_else',password='ein-langes-passwort'))
    assert client.get('/v1/personal-lesson-plans/'+first['id']).status_code==404
    assert client.get('/v1/personal-lesson-plans',params=dict(version_id=version)).json()['items']==[]


def test_repertoire_without_analysis_is_unknown_not_weakness(client,db):
    version=publish(client,db)
    for _ in range(8): seed_game(client,db,outcome='loss')
    data=plan(client,version,color='white',time_class='rapid')
    coverage=data['evidence']['coverage']
    assert coverage['opening_games']==coverage['total_games']==8
    assert coverage['analyzed_games']==0 and coverage['analysis_status']=='unknown'
    assert [item['chapter_id'] for item in data['items']]==['CH0','CH1']
    assert data['items'][0]['reason']['code']=='prerequisite'
    assert data['items'][1]['reason']['code']=='repertoire_branch'
    assert data['evidence']['errors']==[]


def test_recurring_precursor_gets_exact_goal_and_prerequisite(client,db):
    version=publish(client,db)
    for _ in range(3): analyze(client,db,line='1. e3 e5 2. d4')
    data=plan(client,version)
    assert [item['chapter_id'] for item in data['items']]==['CH0','CH1']
    reason=data['items'][1]['reason']
    assert reason['code']=='recurring_error' and reason['error_games']==3 and reason['precursor']
    assert data['evidence']['coverage']['opening_games']==0
    assert all(e['match_type']=='precursor' for e in data['evidence']['errors'])
    assert all(e['run_id'] and e['evidence_ids'] for e in data['evidence']['errors'])


def test_single_game_is_not_recurring_and_no_false_loss_diagnosis(client,db):
    version=publish(client,db)
    analyze(client,db,line='1. e3 e5 2. d4')
    first=plan(client,version)
    assert first['items'][-1]['reason']['code']=='severe_error'
    # Losing a different game does not add a confirmed error or recurrence.
    seed_game(client,db,line='1. a3 a6',outcome='loss')
    second=plan(client,version)
    assert second['id']!=first['id']
    assert second['items'][-1]['reason']['error_games']==1
    prior=client.get('/v1/personal-lesson-plans/'+first['id']).json()
    assert prior['evidence_status']=='updates_available'
    assert prior['content_hash']==first['content_hash'] and prior['items']==first['items']


def test_filters_and_parse_coverage_are_explicit(client,db):
    version=publish(client,db)
    seed_game(client,db,color='white',time_class='rapid')
    seed_game(client,db,color='black',time_class='blitz')
    seed_game(client,db,color='white',time_class='blitz',parse_status='error')
    white=plan(client,version,color='white',time_class='rapid')
    black=plan(client,version,color='black',time_class='blitz')
    broken=plan(client,version,color='white',time_class='blitz')
    assert len({white['id'],black['id'],broken['id']})==3
    assert white['evidence']['coverage']['total_games']==black['evidence']['coverage']['total_games']==1
    assert broken['evidence']['coverage']['total_games']==1 and broken['evidence']['coverage']['parsed_games']==0
    assert broken['fallback']


@pytest.mark.parametrize('change',['source','deleted','analysis'])
def test_invalid_evidence_is_redacted(client,db,change):
    version=publish(client,db)
    game_id,_=analyze(client,db,line='1. e3 e5 2. d4')
    first=plan(client,version)
    with db.transaction() as s:
        game=s.get(Game,game_id)
        if change=='source': game.pgn+=' '
        elif change=='deleted': s.delete(game)
        else:
            from app.db import AnalysisRun
            for run in s.scalars(select(AnalysisRun).where(AnalysisRun.game_id==game_id)): run.status='failed'
    prior=client.get('/v1/personal-lesson-plans/'+first['id']).json()
    assert prior['evidence_status']=='invalidated' and not prior['can_open']
    assert prior['items']==[] and 'evidence' not in prior and game_id not in str(prior)


def test_profile_deletion_purges_snapshots_and_withdrawal_blocks_open(client,db):
    version=publish(client,db)
    _,profile=analyze(client,db,line='1. e3 e5 2. d4')
    first=plan(client,version)
    assert client.delete('/v1/profiles/'+profile).status_code==200
    assert client.get('/v1/personal-lesson-plans/'+first['id']).status_code==404
    with db.transaction() as s:
        assert s.scalar(select(func.count()).select_from(LearningEvidenceSnapshot))==0
    fallback=plan(client,version)
    action(client,version,'withdrawn')
    prior=client.get('/v1/personal-lesson-plans/'+fallback['id']).json()
    assert prior['evidence_status']=='unavailable' and prior['items']==[]
    assert client.post('/v1/personal-lesson-plans',json=dict(version_id=version)).status_code==404


def test_learning_attempt_evidence_is_not_mastery(client,db):
    version=publish(client,db)
    session=client.post('/v1/learning-sessions',json=dict(version_id=version,mode='test')).json()
    task=session['items'][0]['task']
    client.post(f'/v1/learning-sessions/{session["id"]}/exercises/{task["id"]}/hint')
    answer=client.post(f'/v1/learning-sessions/{session["id"]}/attempts',json=dict(exercise_id=task['id'],request_id='assisted',move='g1f3'))
    assert answer.status_code==200,answer.text
    data=plan(client,version)
    assert data['items'][-1]['reason']['code']=='practice_review'
    assert data['evidence']['attempts'][0]['independent'] is False
    assert 'mastery' not in str(data)


def test_plan_input_cannot_spoof_content_or_owner(client,db):
    version=publish(client,db)
    for field in ('user_id','items','policy','status'):
        assert client.post('/v1/personal-lesson-plans',json=dict(version_id=version,**{field:'spoof'})).status_code==422
    assert client.post('/v1/personal-lesson-plans',json=dict(version_id=version,time_class='bullet')).status_code==422


def test_changed_classification_invalidates_prior_reason(client,db):
    from app.db import MoveClassification, AnalysisRun
    version=publish(client,db)
    game_id,_=analyze(client,db,line='1. e3 e5 2. d4')
    first=plan(client,version)
    assert first['evidence']['errors']
    with db.transaction() as s:
        run=s.scalar(select(AnalysisRun).where(AnalysisRun.game_id==game_id))
        for grade in s.scalars(select(MoveClassification).where(MoveClassification.run_id==run.id)):
            grade.status='provisional'
    prior=client.get('/v1/personal-lesson-plans/'+first['id']).json()
    assert prior['evidence_status']=='invalidated' and 'evidence' not in prior


def test_transposition_is_recognized_without_false_first_move_branch(client,db):
    version=publish(client,db)
    seed_game(client,db,line='1. d4 e6 2. e4 d5 3. e5')
    data=plan(client,version)
    assert data['evidence']['coverage']['opening_games']==1
    assert data['items'][-1]['reason']['code']=='repertoire_branch'
    assert data['items'][-1]['chapter_id']=='CH1'
    # CH0's d4 d5 path was not reached by this d4 e6 game.
    assert data['items'][0]['reason']['repertoire_games']==0


def test_0011_preserves_existing_course_progress_and_attempts(tmp_path,monkeypatch):
    from alembic import command
    from alembic.config import Config
    from pathlib import Path
    from starlette.testclient import TestClient
    from app.db import Database
    from app.main import create_app
    url='sqlite:///'+str(tmp_path/'migration.db')
    monkeypatch.setenv('DATABASE_URL',url)
    config=Config(str(Path(__file__).resolve().parents[1]/'alembic.ini'))
    command.upgrade(config,'0010')
    db=Database(url)
    with TestClient(create_app(db)) as client:
        client.headers['X-Requested-With']='ChessTrainer'
        client.post('/v1/auth/register',json=dict(username='migration',password='ein-langes-passwort'))
        version=publish(client,db)
        uid=client.get('/v1/auth/session').json()['id']
        session=client.post('/v1/learning-sessions',json=dict(version_id=version)).json()
        task=session['items'][0]['task']
        result=client.post(f'/v1/learning-sessions/{session["id"]}/attempts',json=dict(exercise_id=task['id'],request_id='old',move='g1f3'))
        assert result.status_code==200
        command.upgrade(config,'head')
        with db.transaction() as s:
            assert s.get(OpeningModuleVersion,version).status=='published'
            assert s.get(ModuleLearningAttempt,result.json()['attempt_id']).result==result.json()
            assert s.get(ModuleLearningProgress,(uid,version)) is not None
        assert plan(client,version)['items']
    db.engine.dispose()


def test_recurrence_requires_same_objective_not_just_same_chapter(client,db):
    version_id=publish(client,db)
    with db.transaction() as s:
        version=s.get(OpeningModuleVersion,version_id)
        evidence=dict(errors=[dict(chapter_id='CH1',objective_id=f'goal{i}',game_id=f'game{i}',
            id=f'event{i}',loss=.15,match_type='exact_error') for i in range(3)],
            attempts=[],chapter_games={},unmapped_errors=[])
        data=personal.build(version,evidence)
        assert data['items'][-1]['reason']['code']=='confirmed_error'
        assert data['items'][-1]['reason']['recurring_objective_games']==1
        assert data['items'][-1]['reason']['error_games']==3


def test_day_change_alone_does_not_claim_new_personal_evidence(client,db):
    version=publish(client,db)
    seed_game(client,db)
    first=plan(client,version)
    uid=client.get('/v1/auth/session').json()['id']
    with db.transaction() as s:
        following_day=personal.detail(s,uid,first['id'],now=NOW+86400)
    assert following_day['evidence_status']=='current'
    assert following_day['evidence']['captured_at']==first['evidence']['captured_at']
