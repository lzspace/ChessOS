"""Independent, versioned move quality classifications."""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("move_classifications",
                    sa.Column("id", sa.String(36), primary_key=True),
                    sa.Column("run_id", sa.String(36), sa.ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False),
                    sa.Column("ply", sa.Integer(), nullable=False),
                    sa.Column("classification_policy_version", sa.String(50), nullable=False),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("base_class", sa.String(20), nullable=True),
                    sa.Column("display_class", sa.String(20), nullable=True),
                    sa.Column("features", sa.JSON(), nullable=False),
                    *[sa.Column(name, sa.Float(), nullable=True) for name in ("expected_best", "expected_played", "expected_loss_raw", "expected_loss")],
                    sa.Column("cp_loss", sa.Integer(), nullable=True),
                    sa.Column("best_move_uci", sa.String(5), nullable=True),
                    sa.Column("reason_codes", sa.JSON(), nullable=False),
                    sa.Column("evidence_ids", sa.JSON(), nullable=False),
                    sa.Column("model_version", sa.String(80), nullable=False),
                    sa.Column("catalog_version", sa.String(64), nullable=True),
                    sa.Column("detector_version", sa.String(50), nullable=True),
                    sa.Column("comparisons", sa.JSON(), nullable=False),
                    sa.UniqueConstraint("run_id", "ply", "classification_policy_version"))


def downgrade():
    op.drop_table("move_classifications")
