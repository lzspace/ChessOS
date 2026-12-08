"""Private immutable evidence snapshots and chapter focus plans (AL1)."""
from alembic import op
import sqlalchemy as sa
revision = '0011'
down_revision = '0010'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('learning_evidence_snapshots',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('digest', sa.String(64), nullable=False), sa.Column('data', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False), sa.UniqueConstraint('user_id', 'version_id', 'digest'))
    op.create_index('ix_learning_evidence_snapshots_user_id', 'learning_evidence_snapshots', ['user_id'])
    op.create_table('personal_lesson_plans',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('snapshot_id', sa.String(36), sa.ForeignKey('learning_evidence_snapshots.id', ondelete='CASCADE'), nullable=False),
        sa.Column('policy', sa.String(60), nullable=False), sa.Column('content_hash', sa.String(64), nullable=False),
        sa.Column('data', sa.JSON(), nullable=False), sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('user_id', 'snapshot_id', 'policy'))
    op.create_index('ix_personal_lesson_plans_user_id', 'personal_lesson_plans', ['user_id'])


def downgrade():
    op.drop_table('personal_lesson_plans')
    op.drop_table('learning_evidence_snapshots')
