"""Durable, versioned analysis runs and their checked evidence."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def col(name, kind, nullable=False):
    return sa.Column(name, kind, nullable=nullable)


def pk():
    return sa.Column("id", sa.String(36), primary_key=True)


def run_fk():
    return sa.Column("run_id", sa.String(36), sa.ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False)


def upgrade():
    op.create_table("analysis_runs", pk(),
                    sa.Column("game_id", sa.String(36), sa.ForeignKey("games.id", ondelete="CASCADE"), nullable=False),
                    sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
                    col("source_hash", sa.String(64)), col("configuration_key", sa.String(64)), col("generation", sa.Integer()),
                    col("policy_version", sa.String(50)), col("policy", sa.JSON()), col("engine", sa.JSON(), True),
                    col("status", sa.String(20)), col("created_at", sa.Float()), col("finished_at", sa.Float(), True),
                    col("available_at", sa.Float()), col("lease_until", sa.Float()), col("lease_token", sa.String(36), True),
                    col("attempts", sa.Integer()), col("total_positions", sa.Integer()), col("processed_positions", sa.Integer()),
                    col("cpu_seconds", sa.Float()), col("wall_seconds", sa.Float()), col("error_code", sa.String(50), True), col("message", sa.Text(), True),
                    sa.UniqueConstraint("game_id", "source_hash", "configuration_key", "generation"))
    for column in ("game_id", "user_id", "status"):
        op.create_index("ix_analysis_runs_" + column, "analysis_runs", [column])
    op.create_table("position_evaluations", pk(), run_fk(), col("ply", sa.Integer()), col("phase", sa.String(20)),
                    col("context_key", sa.String(64)), col("score_white", sa.JSON(), True), col("bound", sa.String(10)),
                    col("depth", sa.Integer()), col("nodes", sa.Integer()), col("budget", sa.Integer()), col("pv", sa.JSON()),
                    col("wdl_white", sa.JSON(), True), col("complete", sa.Boolean()), sa.UniqueConstraint("run_id", "ply", "phase"))
    op.create_table("analysis_decisions", pk(), run_fk(), col("ply", sa.Integer()), col("state", sa.String(20)),
                    col("reason", sa.String(50)), col("loss_cp", sa.Integer(), True), sa.UniqueConstraint("run_id", "ply"))
    op.create_table("mistake_events", pk(), run_fk(), col("ply", sa.Integer()), col("category", sa.String(30)),
                    col("priority", sa.String(10)), col("loss_cp", sa.Integer(), True), col("evidence", sa.JSON()), sa.UniqueConstraint("run_id", "ply"))


def downgrade():
    for table in ("mistake_events", "analysis_decisions", "position_evaluations", "analysis_runs"):
        op.drop_table(table)
