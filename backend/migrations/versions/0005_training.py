"""Source-position exercises and idempotent attempts."""
from alembic import op
import sqlalchemy as sa
revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("training_tasks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("game_id", sa.String(36), sa.ForeignKey("games.id", ondelete="CASCADE"), nullable=False),
        sa.Column("ply", sa.Integer(), nullable=False), sa.Column("fen", sa.Text(), nullable=False),
        sa.Column("evidence", sa.JSON(), nullable=False), sa.Column("hint_level", sa.Integer(), nullable=False),
        sa.UniqueConstraint("run_id", "ply"))
    op.create_table("training_attempts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("training_tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("request_id", sa.String(80), nullable=False), sa.Column("move", sa.String(5), nullable=False),
        sa.Column("hint_level", sa.Integer(), nullable=False), sa.Column("reflection", sa.Text(), nullable=False),
        sa.Column("created_at", sa.Float(), nullable=False), sa.Column("result", sa.JSON(), nullable=False),
        sa.UniqueConstraint("task_id", "request_id"))


def downgrade():
    op.drop_table("training_attempts")
    op.drop_table("training_tasks")
