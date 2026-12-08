"""S6: source-linked early-error lessons, grouped by position and decision."""
import hashlib
import json
from sqlalchemy import select
from .analysis import source_hash
from .db import AnalysisRun, Game, Move, MoveClassification, MistakeEvent, TrainingTask
from .openings import position_key, classify, get_catalog
from .training import prepare as prepare_training

VERSION = 'opening-lessons-v1'
EARLY_FULLMOVE = 12
RECURRING_GAMES = 3


def group_key(fen, uci):
    return hashlib.sha256(json.dumps([VERSION, position_key(fen), uci], separators=(',', ':')).encode()).hexdigest()


def overview(s, user_id, conditions=(), prepare=False):
    if prepare:
        prepare_training(s, user_id)
        s.flush()
    runs = s.scalars(select(AnalysisRun).join(Game, Game.id == AnalysisRun.game_id).where(
        AnalysisRun.user_id == user_id, AnalysisRun.status == 'succeeded', *conditions).order_by(
            Game.ended_at.desc(), AnalysisRun.created_at.desc(), AnalysisRun.id.desc()).limit(400))
    groups, seen, games, inspected, covered, errors = {}, set(), 0, 0, 0, 0
    catalog = get_catalog()
    entries = {entry['id']: entry for entry in catalog.entries}
    for run in runs:
        game = s.get(Game, run.game_id)
        if game.id in seen or run.source_hash != source_hash(game) or not run.policy.get('classify_moves'):
            continue
        seen.add(game.id)
        games += 1
        moves = list(s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply)))
        grades = {row.ply: row for row in s.scalars(select(MoveClassification).where(MoveClassification.run_id == run.id))}
        mistakes = {row.ply: row for row in s.scalars(select(MistakeEvent).where(MistakeEvent.run_id == run.id))}
        tasks = {row.ply: row for row in s.scalars(select(TrainingTask).where(TrainingTask.run_id == run.id, TrainingTask.user_id == user_id))}
        for index, move in enumerate(moves):
            parts = move.fen_before.split()
            if int(parts[5]) > EARLY_FULLMOVE or (parts[1] == 'w') != (game.color == 'white'):
                continue
            inspected += 1
            grade = grades.get(move.ply)
            if not grade or grade.status != 'confirmed':
                continue
            covered += 1
            # A book departure alone never creates a lesson. Both the training
            # event and a confirmed non-trivial expected-points loss are needed.
            if move.ply not in mistakes or grade.expected_loss is None or grade.expected_loss < .10:
                continue
            errors += 1
            key = group_key(move.fen_before, move.uci)
            group = groups.setdefault(key, dict(id=key, fen=move.fen_before, color=game.color, sources=[], task_ids=[],
                position_key=position_key(move.fen_before), max_loss=0, policy_version=VERSION))
            group['max_loss'] = max(group['max_loss'], grade.expected_loss)
            prefix = [dict(ply=row.ply, fen_after=row.fen_after) for row in moves[:index]]
            assignment = classify(game.initial_fen, prefix, catalog=catalog)
            entry = entries.get(assignment['opening_id'])
            task = tasks.get(move.ply)
            if task and task.evidence['source_hash'] == run.source_hash:
                group['task_ids'].append(task.id)
            group['sources'].append(dict(game_id=game.id, ply=move.ply, white=game.white, black=game.black,
                ended_at=game.ended_at, time_class=game.time_class, expected_loss=grade.expected_loss,
                evaluation_ids=grade.evidence_ids, run_id=run.id, task_id=task.id if task else None,
                prefix=[row.san for row in moves[:index]], opening=dict(name=entry['name'] if entry else 'Noch nicht zugeordnet',
                    family=entry['family_name'] if entry else 'Noch nicht zugeordnet', eco=entry['eco'] if entry else None)))
    items = []
    for group in groups.values():
        group['games'] = len({row['game_id'] for row in group['sources']})
        group['occurrences'] = len(group['sources'])
        group['recurring'] = group['games'] >= RECURRING_GAMES
        group['task_ids'] = list(dict.fromkeys(group['task_ids']))
        # Frequency first, severity second; this is a transparent priority rule,
        # not a measured learning benefit or a universal difficulty estimate.
        group['priority'] = 'high' if group['recurring'] else 'normal'
        items.append(group)
    items.sort(key=lambda row: (-row['games'], -row['max_loss'], row['id']))
    return dict(items=items, games=games, inspected=inspected, covered=covered, confirmed_errors=errors,
        error_rate=errors/covered if covered else None, policy_version=VERSION, catalog_version=catalog.version,
        early_fullmove=EARLY_FULLMOVE, recurrence_games=RECURRING_GAMES,
        scope='Bis zum eigenen 12. Zug; nur bestätigte eigene Entscheidungen. Spätere Fehler zählen hier nicht.')
