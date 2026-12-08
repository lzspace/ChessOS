"""Private strategy practice attempts and their competency evidence."""
from alembic import op
import sqlalchemy as sa

revision = '0012'
down_revision = '0011'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'strategy_practice_attempts',
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('exercise_id', sa.String(80), nullable=False),
        sa.Column('position_key', sa.String(150), nullable=False),
        sa.Column('preview', sa.Boolean(), nullable=False),
        sa.Column('tracked', sa.Boolean(), nullable=False),
        sa.Column('state', sa.JSON(), nullable=False),
        sa.Column('assessment', sa.JSON(none_as_null=True), nullable=True),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.Column('completed_at', sa.Float(), nullable=True),
    )
    op.create_index('ix_strategy_attempts_version', 'strategy_practice_attempts', ['user_id', 'version_id', 'preview'])
    op.create_index('ix_strategy_attempts_position', 'strategy_practice_attempts', ['user_id', 'position_key'])


def downgrade():
    op.drop_table('strategy_practice_attempts')
