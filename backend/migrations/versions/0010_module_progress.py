"""Private, version-bound course reading progress and resume location."""
from alembic import op
import sqlalchemy as sa
revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('module_learning_progress',
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('version_id', sa.String(36), sa.ForeignKey('opening_module_versions.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('state', sa.JSON(), nullable=False), sa.Column('updated_at', sa.Float(), nullable=False))
    op.execute(sa.text("INSERT INTO module_learning_progress (user_id, version_id, state, updated_at) "
        "SELECT user_id, version_id, '{}', MAX(created_at) FROM module_learning_sessions GROUP BY user_id, version_id"))

def downgrade():
    op.drop_table('module_learning_progress')
