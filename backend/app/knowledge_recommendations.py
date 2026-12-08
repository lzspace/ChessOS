"""Reproducible, user-private evidence; no weak-name-to-error inference."""
import time
import hashlib
import json
from sqlalchemy import select
from .db import (Game, Move, AnalysisRun, MoveClassification, MistakeEvent, OpeningModuleVersion,
                 LearningRecommendationPause, GameOpening, Opening, PersonalOpeningMatch, LearningRecommendationRecord)
from .analysis import source_hash
from .openings import position_key, get_catalog
from .knowledge import version_json

POLICY = 'opening-need-v1'


def published_versions(s):
    selected = {}
    def key(row):
        core, _, suffix = row.content_version.partition('-')
        return tuple(int(part) for part in core.split('.')), not bool(suffix), suffix
    for row in s.scalars(select(OpeningModuleVersion).where(OpeningModuleVersion.status.in_(('published', 'withdrawn')))):
        if row.module_id not in selected or key(row) > key(selected[row.module_id]):
            selected[row.module_id] = row
    return [row for row in selected.values() if row.status == 'published']


def recommendations(s, user_id, color=None, time_class=None, now=None):
    now = time.time() if now is None else now
    since = now - 90*86400
    query = select(Game).where(Game.user_id == user_id, Game.variant == 'chess', Game.time_class.in_(('blitz', 'rapid')), Game.ended_at >= since, Game.ended_at <= now)
    if color:
        query = query.where(Game.color == color)
    if time_class:
        query = query.where(Game.time_class == time_class)
    games = list(s.scalars(query.order_by(Game.ended_at.desc(), Game.id).limit(1000)))
    denominator = {side: sum(game.color == side for game in games) for side in ('white', 'black')}
    parsed = {side: sum(game.color == side and game.parse_status == 'ok' for game in games) for side in denominator}
    moves = {game.id: list(s.scalars(select(Move).where(Move.game_id == game.id).order_by(Move.ply))) for game in games if game.parse_status == 'ok'}
    rows = []
    versions = published_versions(s)
    covered_games = set()
    for version in versions:
        recognition = {version.compiled['nodes'][node]['position_key'] for mapping in version.payload['catalog_mappings'] for node in mapping['recognition_nodes']}
        public_nodes = {node['position_key'] for path in version.compiled['paths'].values() if path['role'] != 'exercise' for node in (version.compiled['nodes'][context['node_id']] for context in path['contexts'])}
        for side in ('white', 'black'):
            if version.payload['module']['perspective'] not in (side, 'both') or not denominator[side]:
                continue
            matched, errors, analyzed = set(), [], set()
            for game in games:
                if game.color != side or game.id not in moves:
                    continue
                if any(position_key(move.fen_after) in recognition for move in moves[game.id]):
                    matched.add(game.id)
                run = s.scalar(select(AnalysisRun).where(AnalysisRun.game_id == game.id, AnalysisRun.source_hash == source_hash(game),
                    AnalysisRun.status == 'succeeded').order_by(AnalysisRun.created_at.desc(), AnalysisRun.id.desc()).limit(1))
                if not run:
                    continue
                analyzed.add(game.id)
                grades = {row.ply: row for row in s.scalars(select(MoveClassification).where(MoveClassification.run_id == run.id, MoveClassification.status == 'confirmed'))}
                events = set(s.scalars(select(MistakeEvent.ply).where(MistakeEvent.run_id == run.id)))
                for move in moves[game.id]:
                    if (move.fen_before.split()[1] == 'w') != (side == 'white'):
                        continue
                    grade = grades.get(move.ply)
                    if not grade or grade.expected_loss is None or grade.expected_loss < .10 or move.ply not in events:
                        continue
                    key = position_key(move.fen_before)
                    patterns = [row for row in version.compiled['errors'].values() if position_key(row['context']['fen']) == key and row['move'] == move.uci]
                    if patterns:
                        pattern = sorted(patterns, key=lambda row: row['id'])[0]
                        errors.append(dict(game_id=game.id, run_id=run.id, ply=move.ply, loss=grade.expected_loss,
                            objective_id=pattern['objective_id'], chapter_id=pattern['chapter_id'], relationship=pattern['relationship'],
                            match_type='exact_error' if game.id in matched else 'precursor', evidence_ids=grade.evidence_ids))
                    elif key in public_nodes:
                        errors.append(dict(game_id=game.id, run_id=run.id, ply=move.ply, loss=grade.expected_loss,
                            objective_id=None, chapter_id=None, relationship='unresolved', match_type='unmapped_error', evidence_ids=grade.evidence_ids))
            covered_games.update(matched)
            frequent = len(matched) >= 8 and len(matched) / denominator[side] >= .15
            objective_games = {}
            for error in errors:
                if error['objective_id']:
                    objective_games.setdefault(error['objective_id'], set()).add(error['game_id'])
            recurring = any(len(value) >= 3 for value in objective_games.values())
            severe = {row['game_id'] for row in errors if row['loss'] >= .20}
            if not frequent and not errors:
                continue
            pause = s.get(LearningRecommendationPause, (user_id, version.module_id))
            if pause and pause.until > now and severe <= set(pause.severe_games):
                continue
            rank = 2 if recurring else 3 if severe or errors and frequent else 4 if frequent else 5
            rows.append(dict(id=version.module_id + ':' + side, module=version_json(version), color=side, rank=rank,
                reason='recurring_error' if recurring else 'severe_error' if severe else 'repertoire_and_error' if frequent and errors else 'frequent_repertoire' if frequent else 'single_confirmed_error',
                n_opening=len(matched), denominator=denominator[side], share=len(matched)/denominator[side], parsed=parsed[side], analyzed=len(analyzed),
                errors=errors, severe_games=sorted(severe), analysis_status='unknown' if len(analyzed) < parsed[side] else 'covered',
                policy_version=POLICY, since=since, until=now, matched_game_ids=sorted(matched)))
    rows.sort(key=lambda row: (row['rank'], -len({error['game_id'] for error in row['errors']}), -row['n_opening'], row['id']))
    for recommendation in rows[:3]:
        for error in recommendation['errors']:
            record = s.scalar(select(PersonalOpeningMatch).where(PersonalOpeningMatch.user_id == user_id,
                PersonalOpeningMatch.version_id == recommendation['module']['id'], PersonalOpeningMatch.run_id == error['run_id'], PersonalOpeningMatch.ply == error['ply']))
            if record is None:
                s.add(PersonalOpeningMatch(user_id=user_id, version_id=recommendation['module']['id'], game_id=error['game_id'], run_id=error['run_id'], ply=error['ply'], evidence=error))
        # Same evidence within a UTC date reuses its snapshot. The snapshot keeps
        # its original exact window/evaluation time; attempts are never rewritten.
        basis = {key: value for key, value in recommendation.items() if key not in ('since', 'until')}
        digest = hashlib.sha256(json.dumps(dict(basis=basis, day=int(now//86400)), sort_keys=True).encode()).hexdigest()
        record = s.scalar(select(LearningRecommendationRecord).where(LearningRecommendationRecord.user_id == user_id, LearningRecommendationRecord.digest == digest))
        if record is None:
            record = LearningRecommendationRecord(user_id=user_id, version_id=recommendation['module']['id'], digest=digest, payload=recommendation, created_at=now)
            s.add(record)
            s.flush()
        recommendation['snapshot_id'] = record.id

    needs = {}
    for game in games:
        assignment = s.scalar(select(Opening).join(GameOpening, GameOpening.opening_id == Opening.id).where(GameOpening.game_id == game.id, GameOpening.catalog_version == get_catalog().version))
        if assignment and game.id not in covered_games:
            key = assignment.family_id + ':' + game.color
            value = needs.setdefault(key, dict(family=assignment.family_name, color=game.color, games=set()))
            value['games'].add(game.id)
    research = [dict(family=row['family'], color=row['color'], count=len(row['games']), denominator=denominator[row['color']], status='no_published_module')
        for row in needs.values() if len(row['games']) >= 8 and len(row['games'])/denominator[row['color']] >= .15]
    return dict(items=rows[:3], research_needs=research, policy_version=POLICY, window_days=90,
        total_games=len(games), limit=1000, truncated=len(games) == 1000, recurrence_distinct_games=3)
