"""S1 schema. This migration is deliberately independent of the evolving ORM."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def pk():
    return sa.Column("id", sa.String(36), primary_key=True)


def fk(name, target, nullable=False, ondelete="CASCADE"):
    return sa.Column(name, sa.String(36), sa.ForeignKey(target, ondelete=ondelete), nullable=nullable)


def col(name, kind, nullable=False):
    return sa.Column(name, kind, nullable=nullable)


def upgrade():
    op.create_table("users", pk(), col("username", sa.String(32)), col("password_hash", sa.Text()), col("created_at", sa.Float()), sa.UniqueConstraint("username"))
    op.create_table("sessions", sa.Column("token_hash", sa.String(64), primary_key=True), fk("user_id", "users.id"), col("expires_at", sa.Float()))
    op.create_table("profiles", pk(), fk("user_id", "users.id"), col("provider", sa.String(20)), col("username", sa.String(25)), col("last_sync_at", sa.Float(), True), sa.UniqueConstraint("user_id", "provider", "username"))
    op.create_index("ix_profiles_user_id", "profiles", ["user_id"])
    op.create_table("jobs", pk(), fk("user_id", "users.id"), fk("profile_id", "profiles.id", True, "SET NULL"),
                    col("state", sa.String(20)), col("start_date", sa.String(10)), col("end_date", sa.String(10)),
                    col("created_at", sa.Float()), col("finished_at", sa.Float(), True), col("available_at", sa.Float()),
                    col("lease_until", sa.Float()), col("lease_token", sa.String(36), True), col("attempts", sa.Integer()),
                    col("processed", sa.Integer()), col("imported", sa.Integer()), col("parse_errors", sa.Integer()),
                    col("error_code", sa.String(40), True), col("message", sa.Text(), True))
    op.create_index("ix_jobs_user_id", "jobs", ["user_id"])
    op.create_index("ix_jobs_state", "jobs", ["state"])
    op.create_table("provider_leases", sa.Column("name", sa.String(40), primary_key=True), col("token", sa.String(36), True), col("expires_at", sa.Float()))
    op.bulk_insert(sa.table("provider_leases", sa.column("name", sa.String()), sa.column("expires_at", sa.Float())), [{"name": "chess.com", "expires_at": 0}])
    op.create_table("archives", pk(), fk("profile_id", "profiles.id"), col("url", sa.Text()), col("etag", sa.Text(), True),
                    col("last_modified", sa.Text(), True), col("cache_control", sa.Text(), True), col("expires_at", sa.Float()),
                    col("fetched_at", sa.Float()), col("raw_hash", sa.String(64)), col("payload", sa.JSON()), sa.UniqueConstraint("profile_id", "url"))
    op.create_table("games", pk(), fk("user_id", "users.id"), fk("profile_id", "profiles.id"), col("provider", sa.String(20)),
                    col("provider_game_id", sa.String(160)), col("identity_source", sa.String(20)), col("url", sa.Text(), True),
                    col("pgn", sa.Text()), col("white", sa.String(100)), col("black", sa.String(100)), col("color", sa.String(5)),
                    col("result", sa.String(10)), col("ended_at", sa.Integer()), col("time_class", sa.String(10)),
                    col("time_control", sa.String(50)), col("rating", sa.Integer(), True), col("variant", sa.String(20)),
                    col("parse_status", sa.String(10)), col("parse_error", sa.Text(), True), col("initial_fen", sa.Text(), True),
                    col("analysis_status", sa.String(20)), sa.UniqueConstraint("user_id", "provider", "provider_game_id"))
    op.create_index("games_cursor", "games", ["user_id", "ended_at", "id"])
    op.create_table("moves", pk(), fk("game_id", "games.id"), col("ply", sa.Integer()), col("uci", sa.String(5)),
                    col("san", sa.String(20)), col("fen_before", sa.Text()), col("fen_after", sa.Text()), col("clock", sa.Float(), True), sa.UniqueConstraint("game_id", "ply"))
    op.create_table("idempotency", pk(), fk("user_id", "users.id"), col("scope", sa.String(100)), col("key", sa.String(80)),
                    col("fingerprint", sa.String(64)), col("response", sa.JSON()), sa.UniqueConstraint("user_id", "scope", "key"))


def downgrade():
    for table in ("idempotency", "moves", "games", "archives", "provider_leases", "jobs", "profiles", "sessions", "users"):
        op.drop_table(table)
