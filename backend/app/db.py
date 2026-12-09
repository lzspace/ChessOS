"""Shared schema; personal records are always reached through an authenticated user."""
import os
import time
import uuid
from contextlib import contextmanager

from sqlalchemy import (JSON, Float, ForeignKey, Index, Integer, String,
                        Text, UniqueConstraint, create_engine, event, text)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


def identifier():
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    username: Mapped[str] = mapped_column(String(32), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class LoginSession(Base):
    __tablename__ = "sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    expires_at: Mapped[float] = mapped_column(Float)


class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (UniqueConstraint("user_id", "provider", "username"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(20), default="chess.com")
    username: Mapped[str] = mapped_column(String(25))
    last_sync_at: Mapped[float | None] = mapped_column(Float)


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[str | None] = mapped_column(ForeignKey("profiles.id", ondelete="SET NULL"))
    state: Mapped[str] = mapped_column(String(20), default="queued", index=True)
    start_date: Mapped[str] = mapped_column(String(10))
    end_date: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[float] = mapped_column(Float, default=time.time)
    finished_at: Mapped[float | None] = mapped_column(Float)
    available_at: Mapped[float] = mapped_column(Float, default=0)
    lease_until: Mapped[float] = mapped_column(Float, default=0)
    lease_token: Mapped[str | None] = mapped_column(String(36))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    processed: Mapped[int] = mapped_column(Integer, default=0)
    imported: Mapped[int] = mapped_column(Integer, default=0)
    parse_errors: Mapped[int] = mapped_column(Integer, default=0)
    error_code: Mapped[str | None] = mapped_column(String(40))
    message: Mapped[str | None] = mapped_column(Text)


class ProviderLease(Base):
    """One shared lease serializes requests even with multiple worker processes."""
    __tablename__ = "provider_leases"
    name: Mapped[str] = mapped_column(String(40), primary_key=True)
    token: Mapped[str | None] = mapped_column(String(36))
    expires_at: Mapped[float] = mapped_column(Float, default=0)


class Archive(Base):
    __tablename__ = "archives"
    __table_args__ = (UniqueConstraint("profile_id", "url"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"))
    url: Mapped[str] = mapped_column(Text)
    etag: Mapped[str | None] = mapped_column(Text)
    last_modified: Mapped[str | None] = mapped_column(Text)
    cache_control: Mapped[str | None] = mapped_column(Text)
    expires_at: Mapped[float] = mapped_column(Float, default=0)
    fetched_at: Mapped[float] = mapped_column(Float)
    raw_hash: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)


class Game(Base):
    __tablename__ = "games"
    __table_args__ = (
        UniqueConstraint("user_id", "provider", "provider_game_id"),
        Index("games_cursor", "user_id", "ended_at", "id"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"))
    provider: Mapped[str] = mapped_column(String(20), default="chess.com")
    provider_game_id: Mapped[str] = mapped_column(String(160))
    identity_source: Mapped[str] = mapped_column(String(20))
    url: Mapped[str | None] = mapped_column(Text)
    pgn: Mapped[str] = mapped_column(Text)
    white: Mapped[str] = mapped_column(String(100))
    black: Mapped[str] = mapped_column(String(100))
    color: Mapped[str] = mapped_column(String(5))
    result: Mapped[str] = mapped_column(String(10))
    ended_at: Mapped[int] = mapped_column(Integer)
    time_class: Mapped[str] = mapped_column(String(10))
    time_control: Mapped[str] = mapped_column(String(50))
    rating: Mapped[int | None] = mapped_column(Integer)
    variant: Mapped[str] = mapped_column(String(20), default="chess")
    parse_status: Mapped[str] = mapped_column(String(10))
    parse_error: Mapped[str | None] = mapped_column(Text)
    initial_fen: Mapped[str | None] = mapped_column(Text)
    analysis_status: Mapped[str] = mapped_column(String(20), default="not_analyzed")


class Move(Base):
    __tablename__ = "moves"
    __table_args__ = (UniqueConstraint("game_id", "ply"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    uci: Mapped[str] = mapped_column(String(5))
    san: Mapped[str] = mapped_column(String(20))
    fen_before: Mapped[str] = mapped_column(Text)
    fen_after: Mapped[str] = mapped_column(Text)
    clock: Mapped[float | None] = mapped_column(Float)


class OpeningCatalog(Base):
    __tablename__ = "opening_catalogs"
    version: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    source: Mapped[str] = mapped_column(Text)
    license: Mapped[str] = mapped_column(String(30))
    checksum: Mapped[str] = mapped_column(String(64))
    entry_count: Mapped[int] = mapped_column(Integer)


class Opening(Base):
    __tablename__ = "openings"
    __table_args__ = (UniqueConstraint("catalog_version", "slug"),)
    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    catalog_version: Mapped[str] = mapped_column(ForeignKey("opening_catalogs.version", ondelete="CASCADE"))
    slug: Mapped[str] = mapped_column(String(64))
    eco: Mapped[str] = mapped_column(String(3))
    name: Mapped[str] = mapped_column(String(150))
    family_id: Mapped[str] = mapped_column(String(64))
    family_name: Mapped[str] = mapped_column(String(150))
    pgn: Mapped[str] = mapped_column(Text)
    position_key: Mapped[str] = mapped_column(Text)
    depth: Mapped[int] = mapped_column(Integer)


class GameOpening(Base):
    __tablename__ = "game_openings"
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), primary_key=True)
    catalog_version: Mapped[str] = mapped_column(ForeignKey("opening_catalogs.version", ondelete="CASCADE"), primary_key=True)
    opening_id: Mapped[str | None] = mapped_column(ForeignKey("openings.id", ondelete="CASCADE"))
    matched_ply: Mapped[int | None] = mapped_column(Integer)
    position_key: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20))


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    __table_args__ = (UniqueConstraint("game_id", "source_hash", "configuration_key", "generation"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    source_hash: Mapped[str] = mapped_column(String(64))
    configuration_key: Mapped[str] = mapped_column(String(64))
    generation: Mapped[int] = mapped_column(Integer, default=1)
    policy_version: Mapped[str] = mapped_column(String(50))
    policy: Mapped[dict] = mapped_column(JSON)
    engine: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)
    finished_at: Mapped[float | None] = mapped_column(Float)
    available_at: Mapped[float] = mapped_column(Float, default=0)
    lease_until: Mapped[float] = mapped_column(Float, default=0)
    lease_token: Mapped[str | None] = mapped_column(String(36))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    total_positions: Mapped[int] = mapped_column(Integer)
    processed_positions: Mapped[int] = mapped_column(Integer, default=0)
    cpu_seconds: Mapped[float] = mapped_column(Float, default=0)
    wall_seconds: Mapped[float] = mapped_column(Float, default=0)
    error_code: Mapped[str | None] = mapped_column(String(50))
    message: Mapped[str | None] = mapped_column(Text)


class PositionEvaluation(Base):
    __tablename__ = "position_evaluations"
    __table_args__ = (UniqueConstraint("run_id", "ply", "phase"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    phase: Mapped[str] = mapped_column(String(20))
    context_key: Mapped[str] = mapped_column(String(64))
    score_white: Mapped[dict | None] = mapped_column(JSON)
    bound: Mapped[str] = mapped_column(String(10))
    depth: Mapped[int] = mapped_column(Integer)
    nodes: Mapped[int] = mapped_column(Integer)
    budget: Mapped[int] = mapped_column(Integer)
    pv: Mapped[list] = mapped_column(JSON)
    wdl_white: Mapped[list | None] = mapped_column(JSON)
    complete: Mapped[bool] = mapped_column()


class AnalysisDecision(Base):
    __tablename__ = "analysis_decisions"
    __table_args__ = (UniqueConstraint("run_id", "ply"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    state: Mapped[str] = mapped_column(String(20))
    reason: Mapped[str] = mapped_column(String(50))
    loss_cp: Mapped[int | None] = mapped_column(Integer)


class MistakeEvent(Base):
    __tablename__ = "mistake_events"
    __table_args__ = (UniqueConstraint("run_id", "ply"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    category: Mapped[str] = mapped_column(String(30))
    priority: Mapped[str] = mapped_column(String(10))
    loss_cp: Mapped[int | None] = mapped_column(Integer)
    evidence: Mapped[list] = mapped_column(JSON)


class MoveClassification(Base):
    __tablename__ = "move_classifications"
    __table_args__ = (UniqueConstraint("run_id", "ply", "classification_policy_version"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    classification_policy_version: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20))
    base_class: Mapped[str | None] = mapped_column(String(20))
    display_class: Mapped[str | None] = mapped_column(String(20))
    features: Mapped[dict] = mapped_column(JSON)
    expected_best: Mapped[float | None] = mapped_column(Float)
    expected_played: Mapped[float | None] = mapped_column(Float)
    expected_loss_raw: Mapped[float | None] = mapped_column(Float)
    expected_loss: Mapped[float | None] = mapped_column(Float)
    cp_loss: Mapped[int | None] = mapped_column(Integer)
    best_move_uci: Mapped[str | None] = mapped_column(String(5))
    reason_codes: Mapped[list] = mapped_column(JSON)
    evidence_ids: Mapped[list] = mapped_column(JSON)
    model_version: Mapped[str] = mapped_column(String(80))
    catalog_version: Mapped[str | None] = mapped_column(String(64))
    detector_version: Mapped[str | None] = mapped_column(String(50))
    comparisons: Mapped[dict] = mapped_column(JSON)


class Idempotency(Base):
    __tablename__ = "idempotency"
    __table_args__ = (UniqueConstraint("user_id", "scope", "key"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    scope: Mapped[str] = mapped_column(String(100))
    key: Mapped[str] = mapped_column(String(80))
    fingerprint: Mapped[str] = mapped_column(String(64))
    response: Mapped[dict] = mapped_column(JSON)


class Database:
    def __init__(self, url=None):
        self.engine = create_engine(
            url or os.getenv("DATABASE_URL", "sqlite:///./chess.db"),
            connect_args={"check_same_thread": False, "timeout": 15} if (url or os.getenv("DATABASE_URL", "sqlite:")).startswith("sqlite") else {},
            pool_pre_ping=True,
        )
        if self.engine.dialect.name == "sqlite":
            @event.listens_for(self.engine, "connect")
            def sqlite_settings(connection, _):
                connection.execute("PRAGMA foreign_keys=ON")
                connection.execute("PRAGMA journal_mode=WAL")
        self.sessions = sessionmaker(self.engine, expire_on_commit=False)

    @contextmanager
    def transaction(self, immediate=False):
        with self.sessions.begin() as session:
            if immediate and self.engine.dialect.name == "sqlite":
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            yield session

    def create_schema_for_tests(self):
        Base.metadata.create_all(self.engine)
        with self.transaction() as s:
            if not s.get(ProviderLease, "chess.com"):
                s.add(ProviderLease(name="chess.com"))


class TrainingTask(Base):
    __tablename__ = "training_tasks"
    __table_args__ = (UniqueConstraint("run_id", "ply"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    run_id: Mapped[str] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"))
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"))
    ply: Mapped[int] = mapped_column(Integer)
    fen: Mapped[str] = mapped_column(Text)
    evidence: Mapped[dict] = mapped_column(JSON)
    hint_level: Mapped[int] = mapped_column(Integer, default=0)


class TrainingAttempt(Base):
    __tablename__ = "training_attempts"
    __table_args__ = (UniqueConstraint("task_id", "request_id"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    task_id: Mapped[str] = mapped_column(ForeignKey("training_tasks.id", ondelete="CASCADE"))
    request_id: Mapped[str] = mapped_column(String(80))
    move: Mapped[str] = mapped_column(String(5))
    hint_level: Mapped[int] = mapped_column(Integer)
    reflection: Mapped[str] = mapped_column(Text)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)
    result: Mapped[dict] = mapped_column(JSON)


class MotifScan(Base):
    __tablename__ = 'motif_scans'
    __table_args__ = (UniqueConstraint('run_id', 'detector_version'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey('analysis_runs.id', ondelete='CASCADE'))
    detector_version: Mapped[str] = mapped_column(String(50))
    inspected: Mapped[int] = mapped_column(Integer)
    covered: Mapped[int] = mapped_column(Integer)


class MotifOpportunity(Base):
    __tablename__ = 'motif_opportunities'
    __table_args__ = (UniqueConstraint('run_id', 'ply', 'motif', 'direction', 'detector_version'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    run_id: Mapped[str] = mapped_column(ForeignKey('analysis_runs.id', ondelete='CASCADE'))
    ply: Mapped[int] = mapped_column(Integer)
    motif: Mapped[str] = mapped_column(String(30))
    direction: Mapped[str] = mapped_column(String(20))
    detector_version: Mapped[str] = mapped_column(String(50))
    missed: Mapped[bool] = mapped_column()
    evidence: Mapped[dict] = mapped_column(JSON)


class ReviewState(Base):
    __tablename__ = 'review_states'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    family: Mapped[str] = mapped_column(String(64), primary_key=True)
    stage: Mapped[int] = mapped_column(Integer, default=0)
    due_at: Mapped[float] = mapped_column(Float)
    version: Mapped[int] = mapped_column(Integer, default=0)
    reviewed_at: Mapped[float | None] = mapped_column(Float)
    policy_version: Mapped[str] = mapped_column(String(40), default='spaced-review-v1')


class StudySession(Base):
    __tablename__ = 'study_sessions'
    __table_args__ = (Index('one_active_study_session', 'user_id', unique=True,
        sqlite_where=text("status = 'active'"),
        postgresql_where=text("status = 'active'")),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    timezone: Mapped[str] = mapped_column(String(80))
    local_date: Mapped[str] = mapped_column(String(10))
    budget_seconds: Mapped[int] = mapped_column(Integer)
    spent_seconds: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default='active')
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class StudyItem(Base):
    __tablename__ = 'study_items'
    __table_args__ = (UniqueConstraint('session_id', 'family'), UniqueConstraint('session_id', 'ordinal'))
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    session_id: Mapped[str] = mapped_column(ForeignKey('study_sessions.id', ondelete='CASCADE'))
    task_id: Mapped[str] = mapped_column(ForeignKey('training_tasks.id', ondelete='CASCADE'))
    family: Mapped[str] = mapped_column(String(64))
    ordinal: Mapped[int] = mapped_column(Integer)
    review_version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default='pending')
    hint_level: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[float | None] = mapped_column(Float)
    elapsed_seconds: Mapped[int] = mapped_column(Integer, default=0)
    attempt_id: Mapped[str | None] = mapped_column(ForeignKey('training_attempts.id', ondelete='SET NULL'))


class KnowledgeEditor(Base):
    __tablename__ = 'knowledge_editors'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)


class OpeningKnowledgeModule(Base):
    __tablename__ = 'opening_knowledge_modules'
    id: Mapped[str] = mapped_column(String(100), primary_key=True)


class OpeningModuleVersion(Base):
    __tablename__ = 'opening_module_versions'
    __table_args__ = (UniqueConstraint('module_id', 'content_version'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    module_id: Mapped[str] = mapped_column(ForeignKey('opening_knowledge_modules.id', ondelete='CASCADE'))
    content_version: Mapped[str] = mapped_column(String(30))
    content_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(20), default='draft')
    payload: Mapped[dict] = mapped_column(JSON)
    source_package: Mapped[dict] = mapped_column(JSON)
    compiled: Mapped[dict] = mapped_column(JSON)
    validation: Mapped[dict] = mapped_column(JSON, default=dict)
    audit: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class OpeningModulePosition(Base):
    __tablename__ = 'opening_module_positions'
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'), primary_key=True)
    node_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    position_key: Mapped[str] = mapped_column(String(150), index=True)
    fen: Mapped[str] = mapped_column(Text)


class EditorialProposal(Base):
    __tablename__ = 'editorial_proposals'
    __table_args__ = (
        Index('ix_editorial_proposals_base', 'base_version_id', 'created_at'),
        UniqueConstraint('result_version_id'),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    base_version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    result_version_id: Mapped[str | None] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='SET NULL'))
    status: Mapped[str] = mapped_column(String(20), default='pending')
    revision: Mapped[int] = mapped_column(Integer, default=1)
    context: Mapped[dict] = mapped_column(JSON)
    change: Mapped[dict] = mapped_column(JSON)
    validation: Mapped[dict] = mapped_column(JSON, default=dict)
    history: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class ModuleExercise(Base):
    __tablename__ = 'module_exercises'
    __table_args__ = (UniqueConstraint('version_id', 'local_id'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    local_id: Mapped[str] = mapped_column(String(80))
    data: Mapped[dict] = mapped_column(JSON)


class ModuleValidationJob(Base):
    __tablename__ = 'module_validation_jobs'
    __table_args__ = (UniqueConstraint('version_id'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    status: Mapped[str] = mapped_column(String(20), default='queued')
    lease_token: Mapped[str | None] = mapped_column(String(36))
    lease_until: Mapped[float] = mapped_column(Float, default=0)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    message: Mapped[str | None] = mapped_column(Text)


class ModuleLearningSession(Base):
    __tablename__ = 'module_learning_sessions'
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    hints: Mapped[dict] = mapped_column(JSON, default=dict)
    exposed: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class ModuleLearningAttempt(Base):
    __tablename__ = 'module_learning_attempts'
    __table_args__ = (UniqueConstraint('session_id', 'request_id'), UniqueConstraint('session_id', 'exercise_id'))
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    session_id: Mapped[str] = mapped_column(ForeignKey('module_learning_sessions.id', ondelete='CASCADE'))
    exercise_id: Mapped[str] = mapped_column(ForeignKey('module_exercises.id', ondelete='CASCADE'))
    request_id: Mapped[str] = mapped_column(String(80))
    move: Mapped[str | None] = mapped_column(String(5))
    selected_options: Mapped[list] = mapped_column(JSON, default=list)
    hint_level: Mapped[int] = mapped_column(Integer)
    result: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class LearningRecommendationPause(Base):
    __tablename__ = 'learning_recommendation_pauses'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    module_id: Mapped[str] = mapped_column(ForeignKey('opening_knowledge_modules.id', ondelete='CASCADE'), primary_key=True)
    until: Mapped[float] = mapped_column(Float)
    severe_games: Mapped[list] = mapped_column(JSON, default=list)


class PersonalOpeningMatch(Base):
    __tablename__ = 'personal_opening_matches'
    __table_args__ = (UniqueConstraint('user_id', 'version_id', 'run_id', 'ply'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    game_id: Mapped[str] = mapped_column(ForeignKey('games.id', ondelete='CASCADE'))
    run_id: Mapped[str] = mapped_column(ForeignKey('analysis_runs.id', ondelete='CASCADE'))
    ply: Mapped[int] = mapped_column(Integer)
    evidence: Mapped[dict] = mapped_column(JSON)


class LearningRecommendationRecord(Base):
    __tablename__ = 'learning_recommendation_records'
    __table_args__ = (UniqueConstraint('user_id', 'digest'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    digest: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class ModuleLearningProgress(Base):
    __tablename__ = 'module_learning_progress'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'), primary_key=True)
    state: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[float] = mapped_column(Float, default=time.time)


class StrategyPracticeAttempt(Base):
    __tablename__ = 'strategy_practice_attempts'
    __table_args__ = (
        Index('ix_strategy_attempts_version', 'user_id', 'version_id', 'preview'),
        Index('ix_strategy_attempts_position', 'user_id', 'position_key'),
    )
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    exercise_id: Mapped[str] = mapped_column(String(80))
    position_key: Mapped[str] = mapped_column(String(150))
    preview: Mapped[bool] = mapped_column()
    tracked: Mapped[bool] = mapped_column()
    state: Mapped[dict] = mapped_column(JSON, default=dict)
    assessment: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    created_at: Mapped[float] = mapped_column(Float, default=time.time)
    completed_at: Mapped[float | None] = mapped_column(Float)


class LearningEvidenceSnapshot(Base):
    __tablename__ = 'learning_evidence_snapshots'
    __table_args__ = (UniqueConstraint('user_id', 'version_id', 'digest'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    digest: Mapped[str] = mapped_column(String(64))
    data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class PersonalLessonPlan(Base):
    __tablename__ = 'personal_lesson_plans'
    __table_args__ = (UniqueConstraint('user_id', 'snapshot_id', 'policy'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    version_id: Mapped[str] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='CASCADE'))
    snapshot_id: Mapped[str] = mapped_column(ForeignKey('learning_evidence_snapshots.id', ondelete='CASCADE'))
    policy: Mapped[str] = mapped_column(String(60))
    content_hash: Mapped[str] = mapped_column(String(64))
    data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class CriticalPosition(Base):
    __tablename__ = 'aot_positions'
    __table_args__ = (UniqueConstraint('game_id', 'source_hash', 'ply'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    game_id: Mapped[str] = mapped_column(ForeignKey('games.id', ondelete='CASCADE'))
    source_hash: Mapped[str] = mapped_column(String(64))
    ply: Mapped[int] = mapped_column(Integer)
    color: Mapped[str] = mapped_column(String(5))
    initial_fen: Mapped[str] = mapped_column(Text)
    history: Mapped[list] = mapped_column(JSON)
    fen_before: Mapped[str] = mapped_column(Text)
    fen_after: Mapped[str] = mapped_column(Text)
    played_uci: Mapped[str] = mapped_column(String(5))
    position_key: Mapped[str] = mapped_column(String(150), index=True)
    opening_context: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class UserMistake(Base):
    __tablename__ = 'aot_mistakes'
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    position_id: Mapped[str] = mapped_column(ForeignKey('aot_positions.id', ondelete='CASCADE'), unique=True)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class MistakeObservation(Base):
    __tablename__ = 'aot_observations'
    __table_args__ = (UniqueConstraint('mistake_id', 'run_id'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    mistake_id: Mapped[str] = mapped_column(ForeignKey('aot_mistakes.id', ondelete='CASCADE'))
    run_id: Mapped[str] = mapped_column(ForeignKey('analysis_runs.id', ondelete='CASCADE'), index=True)
    classification_id: Mapped[str] = mapped_column(ForeignKey('move_classifications.id', ondelete='CASCADE'))
    best_evaluation_id: Mapped[str] = mapped_column(ForeignKey('position_evaluations.id', ondelete='CASCADE'))
    played_evaluation_id: Mapped[str] = mapped_column(ForeignKey('position_evaluations.id', ondelete='CASCADE'))
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class AotKnowledgeLink(Base):
    __tablename__ = 'aot_knowledge_links'
    __table_args__ = (UniqueConstraint('observation_id', 'version_id', 'reference_key'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    observation_id: Mapped[str] = mapped_column(ForeignKey('aot_observations.id', ondelete='CASCADE'))
    version_id: Mapped[str | None] = mapped_column(ForeignKey('opening_module_versions.id', ondelete='SET NULL'), index=True)
    reference_key: Mapped[str] = mapped_column(String(64))
    release: Mapped[dict] = mapped_column(JSON)
    references: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class MistakeDiagnosis(Base):
    __tablename__ = 'aot_diagnoses'
    __table_args__ = (UniqueConstraint('observation_id', 'diagnostic_version', 'hypothesis_key'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    observation_id: Mapped[str] = mapped_column(ForeignKey('aot_observations.id', ondelete='CASCADE'))
    knowledge_link_id: Mapped[str | None] = mapped_column(ForeignKey('aot_knowledge_links.id', ondelete='SET NULL'))
    diagnostic_version: Mapped[str] = mapped_column(String(80))
    hypothesis_key: Mapped[str] = mapped_column(String(64))
    category: Mapped[str] = mapped_column(String(40))
    hypothesis: Mapped[str] = mapped_column(Text)
    rationale: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    relevance: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20))
    feedback: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class MistakePattern(Base):
    __tablename__ = 'aot_patterns'
    __table_args__ = (UniqueConstraint('user_id', 'context_key'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=identifier)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    context_key: Mapped[str] = mapped_column(String(64))
    context: Mapped[dict] = mapped_column(JSON)
    category: Mapped[str] = mapped_column(String(40))
    opportunity_count: Mapped[int | None] = mapped_column(Integer)
    training_need: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class MistakePatternMember(Base):
    __tablename__ = 'aot_pattern_members'
    pattern_id: Mapped[str] = mapped_column(ForeignKey('aot_patterns.id', ondelete='CASCADE'), primary_key=True)
    mistake_id: Mapped[str] = mapped_column(ForeignKey('aot_mistakes.id', ondelete='CASCADE'), primary_key=True, index=True)


class PersonalExercise(Base):
    __tablename__ = 'aot_exercises'
    task_id: Mapped[str] = mapped_column(ForeignKey('training_tasks.id', ondelete='CASCADE'), primary_key=True)
    knowledge_link_id: Mapped[str] = mapped_column(ForeignKey('aot_knowledge_links.id', ondelete='CASCADE'), index=True)
    status: Mapped[str] = mapped_column(String(20))
    explanation: Mapped[str] = mapped_column(Text)
    annotations: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[float] = mapped_column(Float, default=time.time)


class AotAttemptLink(Base):
    __tablename__ = 'aot_attempt_links'
    attempt_id: Mapped[str] = mapped_column(ForeignKey('training_attempts.id', ondelete='CASCADE'), primary_key=True)
    exercise_id: Mapped[str] = mapped_column(ForeignKey('aot_exercises.task_id', ondelete='CASCADE'), index=True)
