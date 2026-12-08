"""Auditable, release-gated tactical opportunities."""
from alembic import op
import sqlalchemy as sa
revision = '0006'
down_revision = '0005'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('motif_scans',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('run_id', sa.String(36), sa.ForeignKey('analysis_runs.id', ondelete='CASCADE'), nullable=False),
        sa.Column('detector_version', sa.String(50), nullable=False),
        sa.Column('inspected', sa.Integer(), nullable=False), sa.Column('covered', sa.Integer(), nullable=False),
        sa.UniqueConstraint('run_id', 'detector_version'))
    op.create_table('motif_opportunities',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('run_id', sa.String(36), sa.ForeignKey('analysis_runs.id', ondelete='CASCADE'), nullable=False),
        sa.Column('ply', sa.Integer(), nullable=False), sa.Column('motif', sa.String(30), nullable=False),
        sa.Column('direction', sa.String(20), nullable=False), sa.Column('detector_version', sa.String(50), nullable=False),
        sa.Column('missed', sa.Boolean(), nullable=False), sa.Column('evidence', sa.JSON(), nullable=False),
        sa.UniqueConstraint('run_id', 'ply', 'motif', 'direction', 'detector_version'))


def downgrade():
    op.drop_table('motif_opportunities')
    op.drop_table('motif_scans')
