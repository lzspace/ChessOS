"""Immutable opening knowledge; module exercises have their own origin."""
from alembic import op
import sqlalchemy as sa
revision = '0008'
down_revision = '0007'
branch_labels = None
depends_on = None


def fk(name, target, primary_key=False):
    return sa.Column(name, sa.String(36), sa.ForeignKey(target, ondelete='CASCADE'), nullable=False, primary_key=primary_key)


def upgrade():
    op.create_table('knowledge_editors', fk('user_id', 'users.id', True))
    op.create_table('opening_knowledge_modules', sa.Column('id', sa.String(100), primary_key=True))
    op.create_table('opening_module_versions', sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('module_id', sa.String(100), sa.ForeignKey('opening_knowledge_modules.id', ondelete='CASCADE'), nullable=False),
        sa.Column('content_version', sa.String(30), nullable=False), sa.Column('content_hash', sa.String(64), nullable=False),
        sa.Column('status', sa.String(20), nullable=False), sa.Column('payload', sa.JSON(), nullable=False),
        sa.Column('source_package', sa.JSON(), nullable=False), sa.Column('compiled', sa.JSON(), nullable=False), sa.Column('validation', sa.JSON(), nullable=False),
        sa.Column('audit', sa.JSON(), nullable=False), sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('module_id', 'content_version'))
    op.create_table('opening_module_positions', fk('version_id', 'opening_module_versions.id', True),
        sa.Column('node_id', sa.String(80), primary_key=True), sa.Column('position_key', sa.String(150), nullable=False),
        sa.Column('fen', sa.Text(), nullable=False))
    op.create_index('ix_opening_module_positions_position_key', 'opening_module_positions', ['position_key'])
    op.create_table('module_exercises', sa.Column('id', sa.String(36), primary_key=True), fk('version_id', 'opening_module_versions.id'),
        sa.Column('local_id', sa.String(80), nullable=False), sa.Column('data', sa.JSON(), nullable=False),
        sa.UniqueConstraint('version_id', 'local_id'))
    op.create_table('module_validation_jobs', sa.Column('id', sa.String(36), primary_key=True), fk('version_id', 'opening_module_versions.id'),
        sa.Column('status', sa.String(20), nullable=False), sa.Column('lease_token', sa.String(36), nullable=True),
        sa.Column('lease_until', sa.Float(), nullable=False), sa.Column('attempts', sa.Integer(), nullable=False),
        sa.Column('message', sa.Text(), nullable=True), sa.UniqueConstraint('version_id'))
    op.create_table('module_learning_sessions', sa.Column('id', sa.String(36), primary_key=True), fk('user_id', 'users.id'),
        fk('version_id', 'opening_module_versions.id'), sa.Column('hints', sa.JSON(), nullable=False),
        sa.Column('exposed', sa.Boolean(), nullable=False), sa.Column('created_at', sa.Float(), nullable=False))
    op.create_table('module_learning_attempts', sa.Column('id', sa.String(36), primary_key=True), fk('session_id', 'module_learning_sessions.id'),
        fk('exercise_id', 'module_exercises.id'), sa.Column('request_id', sa.String(80), nullable=False), sa.Column('move', sa.String(5), nullable=False),
        sa.Column('hint_level', sa.Integer(), nullable=False), sa.Column('result', sa.JSON(), nullable=False), sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('session_id', 'request_id'), sa.UniqueConstraint('session_id', 'exercise_id'))
    op.create_table('learning_recommendation_pauses', fk('user_id', 'users.id', True),
        sa.Column('module_id', sa.String(100), sa.ForeignKey('opening_knowledge_modules.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('until', sa.Float(), nullable=False), sa.Column('severe_games', sa.JSON(), nullable=False))

    op.create_table('personal_opening_matches', sa.Column('id', sa.String(36), primary_key=True), fk('user_id', 'users.id'),
        fk('version_id', 'opening_module_versions.id'), fk('game_id', 'games.id'), fk('run_id', 'analysis_runs.id'),
        sa.Column('ply', sa.Integer(), nullable=False), sa.Column('evidence', sa.JSON(), nullable=False),
        sa.UniqueConstraint('user_id', 'version_id', 'run_id', 'ply'))
    op.create_table('learning_recommendation_records', sa.Column('id', sa.String(36), primary_key=True), fk('user_id', 'users.id'),
        fk('version_id', 'opening_module_versions.id'), sa.Column('digest', sa.String(64), nullable=False),
        sa.Column('payload', sa.JSON(), nullable=False), sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('user_id', 'digest'))


def downgrade():
    for table in ('learning_recommendation_records', 'personal_opening_matches', 'learning_recommendation_pauses', 'module_learning_attempts', 'module_learning_sessions', 'module_validation_jobs', 'module_exercises', 'opening_module_positions', 'opening_module_versions', 'opening_knowledge_modules', 'knowledge_editors'):
        op.drop_table(table)
