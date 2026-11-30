"""Only for browser acceptance tests. It cannot reach the real Chess.com API."""
import os
import threading
from contextlib import asynccontextmanager

from app.db import Database
from app.main import create_app
from app.worker import work_once
from tests.fakes import fixture_provider

db = Database(os.getenv("E2E_DATABASE_URL", "sqlite:////tmp/chess-e2e.db"))
db.create_schema_for_tests()
provider, _ = fixture_provider()


@asynccontextmanager
async def lifespan(app):
    stop = threading.Event()
    def run():
        while not stop.is_set():
            work_once(db, provider)
            stop.wait(0.1)
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    yield
    stop.set()
    thread.join(timeout=20)
    provider.close()


app = create_app(db)
app.router.lifespan_context = lifespan
