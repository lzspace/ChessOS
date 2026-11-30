"""Versioned opening catalog and one assignment per game/catalog."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("opening_catalogs",
                    sa.Column("version", sa.String(64), primary_key=True),
                    sa.Column("title", sa.String(150), nullable=False),
                    sa.Column("source", sa.Text(), nullable=False),
                    sa.Column("license", sa.String(30), nullable=False),
                    sa.Column("checksum", sa.String(64), nullable=False),
                    sa.Column("entry_count", sa.Integer(), nullable=False))
    op.create_table("openings",
                    sa.Column("id", sa.String(128), primary_key=True),
                    sa.Column("catalog_version", sa.String(64), sa.ForeignKey("opening_catalogs.version", ondelete="CASCADE"), nullable=False),
                    sa.Column("slug", sa.String(64), nullable=False),
                    sa.Column("eco", sa.String(3), nullable=False),
                    sa.Column("name", sa.String(150), nullable=False),
                    sa.Column("family_id", sa.String(64), nullable=False),
                    sa.Column("family_name", sa.String(150), nullable=False),
                    sa.Column("pgn", sa.Text(), nullable=False),
                    sa.Column("position_key", sa.Text(), nullable=False),
                    sa.Column("depth", sa.Integer(), nullable=False),
                    sa.UniqueConstraint("catalog_version", "slug"))
    op.create_table("game_openings",
                    sa.Column("game_id", sa.String(36), sa.ForeignKey("games.id", ondelete="CASCADE"), primary_key=True),
                    sa.Column("catalog_version", sa.String(64), sa.ForeignKey("opening_catalogs.version", ondelete="CASCADE"), primary_key=True),
                    sa.Column("opening_id", sa.String(128), sa.ForeignKey("openings.id", ondelete="CASCADE"), nullable=True),
                    sa.Column("matched_ply", sa.Integer(), nullable=True),
                    sa.Column("position_key", sa.Text(), nullable=True),
                    sa.Column("status", sa.String(20), nullable=False))


def downgrade():
    for table in ("game_openings", "openings", "opening_catalogs"):
        op.drop_table(table)
