"""Persist revision-bound adaptive opening learning data."""
from alembic import op
import sqlalchemy as sa

revision = '0014'
down_revision = '0013'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'aot_patterns',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('context_key', sa.String(64), nullable=False),
        sa.Column('context', sa.JSON(), nullable=False),
        sa.Column('category', sa.String(40), nullable=False),
        sa.Column('opportunity_count', sa.Integer()),
        sa.Column('training_need', sa.String(20), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('user_id', 'context_key'),
    )
    op.create_table(
        'aot_positions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('game_id', sa.String(36), sa.ForeignKey('games.id', ondelete='CASCADE'), nullable=False),
        sa.Column('source_hash', sa.String(64), nullable=False),
        sa.Column('ply', sa.Integer(), nullable=False),
        sa.Column('color', sa.String(5), nullable=False),
        sa.Column('initial_fen', sa.Text(), nullable=False),
        sa.Column('history', sa.JSON(), nullable=False),
        sa.Column('fen_before', sa.Text(), nullable=False),
        sa.Column('fen_after', sa.Text(), nullable=False),
        sa.Column('played_uci', sa.String(5), nullable=False),
        sa.Column('position_key', sa.String(150), nullable=False),
        sa.Column('opening_context', sa.JSON()),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('game_id', 'source_hash', 'ply'),
    )
    op.create_index('ix_aot_positions_position_key', 'aot_positions', ['position_key'])
    op.create_table(
        'aot_mistakes',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('position_id', sa.String(36), sa.ForeignKey('aot_positions.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('created_at', sa.Float(), nullable=False),
    )
    op.create_table(
        'aot_observations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('mistake_id', sa.String(36), sa.ForeignKey('aot_mistakes.id', ondelete='CASCADE'), nullable=False),
        sa.Column('run_id', sa.String(36), sa.ForeignKey('analysis_runs.id', ondelete='CASCADE'), nullable=False),
        sa.Column('classification_id', sa.String(36), sa.ForeignKey('move_classifications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('best_evaluation_id', sa.String(36), sa.ForeignKey('position_evaluations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('played_evaluation_id', sa.String(36), sa.ForeignKey('position_evaluations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('mistake_id', 'run_id'),
    )
    op.create_index('ix_aot_observations_run_id', 'aot_observations', ['run_id'])
    op.create_table(
        'aot_pattern_members',
        sa.Column('pattern_id', sa.String(36), sa.ForeignKey('aot_patterns.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('mistake_id', sa.String(36), sa.ForeignKey('aot_mistakes.id', ondelete='CASCADE'), primary_key=True),
    )
    op.create_index('ix_aot_pattern_members_mistake_id', 'aot_pattern_members', ['mistake_id'])
    op.create_table(
        'aot_knowledge_links',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('observation_id', sa.String(36), sa.ForeignKey('aot_observations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='SET NULL')),
        sa.Column('reference_key', sa.String(64), nullable=False),
        sa.Column('release', sa.JSON(), nullable=False),
        sa.Column('references', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('observation_id', 'version_id', 'reference_key'),
    )
    op.create_index('ix_aot_knowledge_links_version_id', 'aot_knowledge_links', ['version_id'])
    op.create_table(
        'aot_diagnoses',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('observation_id', sa.String(36), sa.ForeignKey('aot_observations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('knowledge_link_id', sa.String(36), sa.ForeignKey('aot_knowledge_links.id', ondelete='SET NULL')),
        sa.Column('diagnostic_version', sa.String(80), nullable=False),
        sa.Column('hypothesis_key', sa.String(64), nullable=False),
        sa.Column('category', sa.String(40), nullable=False),
        sa.Column('hypothesis', sa.Text(), nullable=False),
        sa.Column('rationale', sa.Text(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('relevance', sa.String(20), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('feedback', sa.JSON()),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('observation_id', 'diagnostic_version', 'hypothesis_key'),
    )
    op.create_table(
        'aot_exercises',
        sa.Column('task_id', sa.String(36), sa.ForeignKey('training_tasks.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('knowledge_link_id', sa.String(36), sa.ForeignKey('aot_knowledge_links.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.Column('annotations', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False),
    )
    op.create_index('ix_aot_exercises_knowledge_link_id', 'aot_exercises', ['knowledge_link_id'])
    op.create_table(
        'aot_attempt_links',
        sa.Column('attempt_id', sa.String(36), sa.ForeignKey('training_attempts.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('exercise_id', sa.String(36), sa.ForeignKey('aot_exercises.task_id', ondelete='CASCADE'), nullable=False),
    )
    op.create_index('ix_aot_attempt_links_exercise_id', 'aot_attempt_links', ['exercise_id'])


def downgrade():
    op.drop_table('aot_attempt_links')
    op.drop_table('aot_exercises')
    op.drop_table('aot_diagnoses')
    op.drop_table('aot_knowledge_links')
    op.drop_table('aot_pattern_members')
    op.drop_table('aot_observations')
    op.drop_table('aot_mistakes')
    op.drop_table('aot_positions')
    op.drop_table('aot_patterns')
