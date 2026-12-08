"""Family-level reviews and resumable daily sessions."""
from alembic import op
import sqlalchemy as sa
revision = '0007'
down_revision = '0006'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('review_states',
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('family', sa.String(64), primary_key=True),
        sa.Column('stage', sa.Integer(), nullable=False), sa.Column('due_at', sa.Float(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False), sa.Column('reviewed_at', sa.Float(), nullable=True),
        sa.Column('policy_version', sa.String(40), nullable=False))
    op.create_table('study_sessions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('timezone', sa.String(80), nullable=False), sa.Column('local_date', sa.String(10), nullable=False),
        sa.Column('budget_seconds', sa.Integer(), nullable=False), sa.Column('spent_seconds', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False), sa.Column('created_at', sa.Float(), nullable=False))
    op.create_index('one_active_study_session', 'study_sessions', ['user_id'], unique=True,
        sqlite_where=sa.text("status = 'active'"), postgresql_where=sa.text("status = 'active'"))
    op.create_table('study_items',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('session_id', sa.String(36), sa.ForeignKey('study_sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('task_id', sa.String(36), sa.ForeignKey('training_tasks.id', ondelete='CASCADE'), nullable=False),
        sa.Column('family', sa.String(64), nullable=False), sa.Column('ordinal', sa.Integer(), nullable=False),
        sa.Column('review_version', sa.Integer(), nullable=False), sa.Column('status', sa.String(20), nullable=False),
        sa.Column('hint_level', sa.Integer(), nullable=False), sa.Column('started_at', sa.Float(), nullable=True),
        sa.Column('elapsed_seconds', sa.Integer(), nullable=False),
        sa.Column('attempt_id', sa.String(36), sa.ForeignKey('training_attempts.id', ondelete='SET NULL'), nullable=True),
        sa.UniqueConstraint('session_id', 'family'), sa.UniqueConstraint('session_id', 'ordinal'))


def downgrade():
    op.drop_table('study_items')
    op.drop_index('one_active_study_session', table_name='study_sessions')
    op.drop_table('study_sessions')
    op.drop_table('review_states')
