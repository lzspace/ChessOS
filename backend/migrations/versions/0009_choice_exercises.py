"""Choice answers retain their own payload; existing move attempts stay intact."""
from alembic import op
import sqlalchemy as sa

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('module_learning_attempts') as batch:
        batch.alter_column('move', existing_type=sa.String(5), nullable=True)
        batch.add_column(sa.Column('selected_options', sa.JSON(), nullable=False, server_default='[]'))


def downgrade():
    # Choice attempts cannot be represented by the old required move column.
    bind = op.get_bind()
    if bind.execute(sa.text('SELECT COUNT(*) FROM module_learning_attempts WHERE move IS NULL')).scalar():
        raise RuntimeError('Auswahlversuche vorhanden; Downgrade würde Antworten verlieren.')
    with op.batch_alter_table('module_learning_attempts') as batch:
        batch.drop_column('selected_options')
        batch.alter_column('move', existing_type=sa.String(5), nullable=False)
