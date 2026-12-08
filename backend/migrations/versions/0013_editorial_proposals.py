"""Editorial proposal revisions linked to immutable opening versions."""
from alembic import op
import sqlalchemy as sa

revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'editorial_proposals',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('base_version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('result_version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='SET NULL')),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('revision', sa.Integer(), nullable=False),
        sa.Column('context', sa.JSON(), nullable=False),
        sa.Column('change', sa.JSON(), nullable=False),
        sa.Column('validation', sa.JSON(), nullable=False),
        sa.Column('history', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.Float(), nullable=False),
        sa.UniqueConstraint('result_version_id'),
    )
    op.create_index('ix_editorial_proposals_base', 'editorial_proposals', ['base_version_id', 'created_at'])


def downgrade():
    op.drop_table('editorial_proposals')
