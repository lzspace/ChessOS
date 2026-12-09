"""Upgrade an empty database or recoverable 0013 data without rewriting attempts."""
import os
from pathlib import Path

import chess
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, select

from app.db import (AnalysisRun, AotAttemptLink, Database, Game, Idempotency, ModuleLearningProgress,
                    OpeningKnowledgeModule, OpeningModuleVersion, Profile, ReviewState,
                    StudyItem, StudySession, TrainingAttempt, TrainingTask, User)


DATABASES = ['sqlite'] + (['postgresql'] if os.getenv('AOT_MIGRATION_TEST_DATABASE_URL') else [])


def legacy_rows(db):
    with db.transaction() as s:
        s.add(User(id='user', username='migration-test', password_hash='test'))
        s.flush()
        s.add(Profile(id='profile', user_id='user', username='fixture'))
        s.add(OpeningKnowledgeModule(id='migration-test'))
        s.flush()
        s.add(Game(id='game', user_id='user', profile_id='profile', provider_game_id='one',
            identity_source='provider_id', pgn='fixture', white='fixture', black='other', color='white',
            result='1-0', ended_at=0, time_class='rapid', time_control='600',
            parse_status='ok', initial_fen=chess.STARTING_FEN))
        s.add(OpeningModuleVersion(id='release', module_id='migration-test', content_version='0.1.0',
            content_hash='h' * 64, status='published', payload={}, source_package={}, compiled={}))
        s.flush()
        s.add(AnalysisRun(id='run', game_id='game', user_id='user', source_hash='s' * 64,
            configuration_key='c' * 64, policy_version='old', policy={}, total_positions=1))
        s.add(ModuleLearningProgress(user_id='user', version_id='release', state={'path': 'legacy'}))
        s.add(Idempotency(user_id='user', scope='POST /old', key='retry', fingerprint='r' * 64, response={'ok': True}))
        s.add(StudySession(id='session', user_id='user', timezone='UTC', local_date='2026-12-01',
            budget_seconds=120, status='completed'))
        s.add(ReviewState(user_id='user', family='legacy', due_at=1234))
        s.flush()
        s.add(TrainingTask(id='task', user_id='user', run_id='run', game_id='game', ply=1,
            fen=chess.STARTING_FEN, evidence={}))
        s.flush()
        s.add(TrainingAttempt(id='attempt', task_id='task', request_id='request',
            move='e2e4', hint_level=1, reflection='', created_at=12, result={'outcome': 'accepted'}))
        s.flush()
        s.add(StudyItem(id='item', session_id='session', task_id='task', family='legacy',
            ordinal=0, review_version=0, status='completed', attempt_id='attempt'))


@pytest.mark.parametrize('engine', DATABASES)
@pytest.mark.parametrize('populated', [False, True])
def test_migration_0014_on_empty_and_populated_database(engine, populated, tmp_path, monkeypatch):
    url = (os.environ['AOT_MIGRATION_TEST_DATABASE_URL'] if engine == 'postgresql'
        else 'sqlite:///' + str(tmp_path / 'aot-migration.db'))
    monkeypatch.setenv('DATABASE_URL', url)
    config = Config(str(Path(__file__).resolve().parents[1] / 'alembic.ini'))
    db = Database(url)
    if engine == 'postgresql':
        assert set(inspect(db.engine).get_table_names()) <= {'alembic_version'}, 'Use a dedicated empty migration DB.'
    try:
        if populated:
            command.upgrade(config, '0013')
            legacy_rows(db)
            db.engine.dispose()
        command.upgrade(config, 'head')
        command.check(config)
        schema = inspect(db.engine)
        assert {fk['referred_table'] for fk in schema.get_foreign_keys('aot_attempt_links')} == {'aot_exercises', 'training_attempts'}
        if populated:
            with db.transaction() as s:
                attempt = s.get(TrainingAttempt, 'attempt')
                assert s.get(AotAttemptLink, attempt.id) is None and attempt.result == {'outcome': 'accepted'}
                assert s.get(StudyItem, 'item').attempt_id == 'attempt'
                assert s.get(ReviewState, ('user', 'legacy')).due_at == 1234
                assert s.get(ModuleLearningProgress, ('user', 'release')).state == {'path': 'legacy'}
                assert s.scalar(select(Idempotency)).response == {'ok': True}
            db.engine.dispose()
            command.downgrade(config, '0013')
            assert 'aot_attempt_links' not in inspect(db.engine).get_table_names()
            with db.transaction() as s:
                assert s.get(StudyItem, 'item').attempt_id == 'attempt'
            command.upgrade(config, 'head')
            command.check(config)
    finally:
        db.engine.dispose()
        if engine == 'postgresql':
            command.downgrade(config, 'base')
