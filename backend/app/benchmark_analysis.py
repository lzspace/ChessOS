"""Measure the real worker on 100–200 imported games, without changing user data."""
import argparse
import json
import os
import platform
import statistics
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select

from .analysis import enqueue, source_hash
from .analysis_worker import work_once
from .db import AnalysisRun, Database, Game, Move, MoveClassification, Profile, User
from .engine import EngineError


def benchmark(source, user_id, size, description):
    if not 100 <= size <= 200:
        raise ValueError("Für die S3-Abnahme sind 100 bis 200 unterschiedliche Partien erforderlich.")
    with source.transaction() as s:
        games = list(s.scalars(select(Game).where(Game.user_id == user_id, Game.parse_status == "ok", Game.variant == "chess",
                                                Game.time_class.in_(("blitz", "rapid"))).order_by(Game.ended_at.desc(), Game.id.desc()).limit(size)))
        if len(games) < size:
            raise ValueError(f"Nur {len(games)} geeignete Partien vorhanden; benötigt werden {size}. Keine Hochrechnung aus synthetischen Partien.")
        data = []
        for game in games:
            fields = {column.name: getattr(game, column.name) for column in Game.__table__.columns}
            moves = [{column.name: getattr(move, column.name) for column in Move.__table__.columns} for move in s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply))]
            data.append((fields, moves))
    with tempfile.TemporaryDirectory(prefix="chess-analysis-benchmark-") as temporary:
        db = Database("sqlite:///" + str(Path(temporary) / "benchmark.db"))
        db.create_schema_for_tests()
        try:
            with db.transaction() as s:
                user = User(username="benchmark", password_hash="no-login")
                s.add(user)
                s.flush()
                profile = Profile(user_id=user.id, username="benchmark")
                s.add(profile)
                s.flush()
                for fields, moves in data:
                    game = Game(**{**fields, "user_id": user.id, "profile_id": profile.id, "analysis_status": "not_analyzed"})
                    s.add(game)
                    s.flush()
                    s.add_all(Move(**move) for move in moves)
                    s.flush()
                    enqueue(s, game)
            for _ in range(size):
                work_once(db)
            with db.transaction() as s:
                runs = list(s.scalars(select(AnalysisRun).order_by(AnalysisRun.created_at)))
                classifications = list(s.scalars(select(MoveClassification)))
                samples = [dict(source_hash=source_hash(s.get(Game, run.game_id)), status=run.status,
                                decisions=run.total_positions, coverage_unit="halfmoves" if run.policy.get("review_both") else "own_decisions",
                                classification_counts={status: sum(row.run_id == run.id and row.status == status for row in classifications)
                                                       for status in ("pending", "provisional", "confirmed", "uncertain")},
                                processed=run.processed_positions, cpu_seconds=run.cpu_seconds,
                                wall_seconds=run.wall_seconds, error_code=run.error_code) for run in runs]
                completed = all(run.status == "succeeded" for run in runs) and len(runs) == size
                cpu = [run.cpu_seconds for run in runs if run.status == "succeeded"]
                return dict(timestamp=datetime.now(timezone.utc).isoformat(), complete=completed, game_count=size,
                            corpus_description=description, corpus_representativeness="Must be reviewed by the operator; no automatic representativeness claim.",
                            source_database_unchanged=True, storage="isolated SQLite benchmark database", policy=runs[0].policy,
                            engine=runs[0].engine, hardware=dict(platform=platform.platform(), processor=platform.processor(), machine=platform.machine(), logical_cpus=os.cpu_count()),
                            time_classes={kind: sum(fields["time_class"] == kind for fields, _ in data) for kind in ("blitz", "rapid")},
                            colors={color: sum(fields["color"] == color for fields, _ in data) for color in ("white", "black")},
                            cpu_seconds_total=sum(row["cpu_seconds"] for row in samples),
                            cpu_seconds_mean=statistics.mean(cpu) if cpu else None,
                            cpu_seconds_p95=sorted(cpu)[min(len(cpu) - 1, int(len(cpu) * .95))] if cpu else None,
                            samples=samples)
        finally:
            db.engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--corpus-description", required=True, help="Zeitraum, Spielstärken, Eröffnungen und Auswahlbegründung")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = benchmark(Database(), args.user_id, args.games, args.corpus_description)
    except (ValueError, EngineError) as error:
        parser.exit(1, str(error) + "\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Benchmarkbericht: {args.output}; vollständig: {report['complete']}")
    if not report["complete"]:
        parser.exit(1, "Benchmark unvollständig; Fehler und Abdeckung stehen im Bericht.\n")


if __name__ == "__main__":
    main()
