"""Only for browser acceptance tests. It cannot reach the real Chess.com API."""
import os
import threading
from tempfile import TemporaryDirectory
from contextlib import asynccontextmanager

from app.db import Database
from app.main import create_app
from app.worker import work_once
from app.analysis_worker import work_once as analyze_once
from tests.test_training import LessonEngine
from app.db import AnalysisRun, Game, Move
from sqlalchemy import select
from tests.fakes import fixture_provider

database_url = os.getenv("E2E_DATABASE_URL")
temporary_db = TemporaryDirectory(prefix="chess-e2e-") if database_url is None else None
db = Database(database_url or f"sqlite:///{temporary_db.name}/fixture.db")
db.create_schema_for_tests()
provider, _ = fixture_provider()


@asynccontextmanager
async def lifespan(app):
    stop = threading.Event()
    def run():
        while not stop.is_set():
            work_once(db, provider)
            # Browser acceptance uses a deterministic fixture adapter. Stockfish
            # strength and the real build are checked separately, never faked.
            with db.transaction() as session:
                queued = session.scalar(select(AnalysisRun).where(AnalysisRun.status == "queued").order_by(AnalysisRun.created_at).limit(1))
                if queued:
                    game = session.get(Game, queued.game_id)
                    moves = list(session.scalars(select(Move.uci).where(Move.game_id == game.id).order_by(Move.ply)))
                    own_color = game.color == "white"
                else:
                    moves, own_color = [], True
            if queued:
                analyze_once(db, lambda: LessonEngine(moves, own_color))
            stop.wait(0.1)
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    yield
    stop.set()
    thread.join(timeout=20)
    provider.close()
    db.engine.dispose()
    if temporary_db:
        temporary_db.cleanup()


app = create_app(db)
app.state.training_engine_factory = lambda: LessonEngine(['e2e4', 'e7e6', 'd2d4', 'd7d5', 'e4e5'])
app.router.lifespan_context = lifespan
