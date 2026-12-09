"""Private, revision-bound learning records. Mutations use learning_write()."""
import re
import time
from contextlib import contextmanager

import chess
from sqlalchemy import delete, func, select, update

from . import training
from .analysis import digest, source_hash
from .classification import is_exact
from .db import (AnalysisRun, AotAttemptLink, AotKnowledgeLink, CriticalPosition, Game, GameOpening, MistakeDiagnosis,
                 MistakeObservation, MistakePattern, MistakePatternMember, Move, MoveClassification,
                 OpeningModuleVersion, PersonalExercise, PositionEvaluation, ReviewState, StudyItem,
                 StudySession, TrainingAttempt, TrainingTask, User, UserMistake)
from .engine import EngineError, legal_pv
from .openings import get_catalog, position_key


ERROR_CLASSES = ('mistake', 'blunder')


class LearningError(Exception):
    def __init__(self, message, status=422):
        self.message, self.status = message, status
        super().__init__(message)


@contextmanager
def learning_write(db, user_id):
    """Serialize private upserts with the same owner lock as the study queue."""
    with db.transaction(immediate=True) as s:
        if s.scalar(select(User.id).where(User.id == user_id).with_for_update()) is None:
            raise LearningError('Konto nicht gefunden.', 404)
        yield s


def owned_game(s, user_id, game_id, *, lock=False):
    query = select(Game).where(Game.id == game_id, Game.user_id == user_id)
    game = s.scalar(query.with_for_update() if lock else query)
    if game is None:
        raise LearningError('Partie nicht gefunden.', 404)
    return game


def save_position(s, user_id, game_id, source, ply):
    game = owned_game(s, user_id, game_id, lock=True)
    row = s.scalar(select(CriticalPosition).where(CriticalPosition.game_id == game.id,
        CriticalPosition.source_hash == source, CriticalPosition.ply == ply))
    if row:
        return row
    if source_hash(game) != source or game.parse_status != 'ok' or not game.initial_fen:
        raise LearningError('Die referenzierte Partierevision ist nicht rekonstruierbar.', 409)
    move = s.scalar(select(Move).where(Move.game_id == game.id, Move.ply == ply))
    if move is None:
        raise LearningError('Halbzug nicht gefunden.', 404)
    board = training.board_at(s, game, ply)
    history = [step.uci() for step in board.move_stack]
    if len(history) != ply - 1 or board.fen() != move.fen_before:
        raise LearningError('Die Zugfolge stimmt nicht mit der gespeicherten Stellung überein.', 409)
    side = 'white' if board.turn else 'black'
    if side != game.color:
        raise LearningError('Die Entscheidung stammt von der Gegenseite.')
    try:
        board.push_uci(move.uci)
    except ValueError:
        raise LearningError('Der gespeicherte Zug ist an dieser Stellung nicht legal.', 409) from None
    if board.fen() != move.fen_after:
        raise LearningError('Die Folgestellung stimmt nicht mit der Partie überein.', 409)
    opening = s.get(GameOpening, (game.id, get_catalog().version))
    row = CriticalPosition(game_id=game.id, source_hash=source, ply=ply, color=side,
        initial_fen=game.initial_fen, history=history, fen_before=move.fen_before,
        fen_after=move.fen_after, played_uci=move.uci, position_key=position_key(move.fen_before),
        opening_context=dict(catalog_version=opening.catalog_version, opening_id=opening.opening_id,
            matched_ply=opening.matched_ply, status=opening.status) if opening else None)
    s.add(row)
    s.flush()
    return row


def position_for_observation(s, user_id, observation_id):
    result = s.execute(select(MistakeObservation, CriticalPosition).join(
        UserMistake, UserMistake.id == MistakeObservation.mistake_id).join(
        CriticalPosition, CriticalPosition.id == UserMistake.position_id).join(Game).where(
        MistakeObservation.id == observation_id, Game.user_id == user_id)).one_or_none()
    if result is None:
        raise LearningError('Fehlerbeleg nicht gefunden.', 404)
    return result


def observe_decision(s, user_id, run_id, ply):
    run = s.scalar(select(AnalysisRun).where(AnalysisRun.id == run_id, AnalysisRun.user_id == user_id))
    if run is None:
        raise LearningError('Analyse nicht gefunden.', 404)
    if run.status != 'succeeded' or not run.engine:
        raise LearningError('Die Analyse ist unvollständig.', 409)
    position = save_position(s, user_id, run.game_id, run.source_hash, ply)
    mistake = s.scalar(select(UserMistake).where(UserMistake.position_id == position.id))
    if mistake:
        prior = s.scalar(select(MistakeObservation).where(
            MistakeObservation.mistake_id == mistake.id, MistakeObservation.run_id == run.id))
        if prior:
            return prior
    grade = s.scalar(select(MoveClassification).where(MoveClassification.run_id == run.id,
        MoveClassification.ply == ply,
        MoveClassification.classification_policy_version == run.policy.get('classification_policy_version')))
    if not grade or grade.status != 'confirmed' or grade.base_class is None:
        raise LearningError('Für diese Entscheidung fehlt eine bestätigte Zugbewertung.', 409)
    if mistake is None and grade.base_class not in ERROR_CLASSES:
        raise LearningError('Die Bewertung belegt keine Fehlentscheidung.', 409)

    def evaluated(role):
        phase = grade.comparisons.get(f'{role}_phase')
        evidence = s.scalar(select(PositionEvaluation).where(PositionEvaluation.run_id == run.id,
            PositionEvaluation.ply == ply, PositionEvaluation.phase == phase,
            PositionEvaluation.id.in_(grade.evidence_ids)))
        if not evidence or not evidence.pv or not is_exact(training.values(evidence)):
            raise LearningError('Die Bewertungsvariante ist nicht verifiziert.', 409)
        return evidence

    best, played = evaluated('best'), evaluated('played')
    board = chess.Board(position.initial_fen)
    for move in position.history:
        board.push_uci(move)
    try:
        for evaluation in (best, played):
            legal_pv(board, [chess.Move.from_uci(step['uci']) for step in evaluation.pv])
    except (ValueError, KeyError, EngineError):
        raise LearningError('Die belegte Fortsetzung ist nicht legal.', 409) from None
    if best.budget != played.budget or played.pv[0]['uci'] != position.played_uci or best.pv[0]['uci'] != grade.best_move_uci:
        raise LearningError('Die Analysevarianten passen nicht zur Entscheidung.', 409)
    if mistake is None:
        mistake = UserMistake(position_id=position.id)
        s.add(mistake)
        s.flush()
    row = MistakeObservation(mistake_id=mistake.id, run_id=run.id, classification_id=grade.id,
        best_evaluation_id=best.id, played_evaluation_id=played.id)
    s.add(row)
    s.flush()
    return row


def diagnose(s, user_id, observation_id, *, version, category, hypothesis, rationale,
             confidence, relevance, knowledge_link_id=None, status='proposed'):
    position_for_observation(s, user_id, observation_id)
    if knowledge_link_id is not None:
        link = s.get(AotKnowledgeLink, knowledge_link_id)
        if not link or link.observation_id != observation_id:
            raise LearningError('Der Wissensbezug gehört nicht zu diesem Beleg.', 404)
    if (not re.fullmatch(r'F(?:0[1-9]|1[0-3])', category) or not 1 <= len(version) <= 80
            or not hypothesis.strip() or len(hypothesis) > 4000 or not rationale.strip() or len(rationale) > 8000
            or not 0 <= confidence <= 1 or relevance not in ('low', 'medium', 'high')
            or status not in ('proposed', 'corroborated', 'discarded')):
        raise LearningError('Ungültige Diagnoseangaben.')
    key = digest(dict(category=category, hypothesis=hypothesis, rationale=rationale,
        knowledge_link_id=knowledge_link_id, confidence=confidence, relevance=relevance, status=status))
    row = s.scalar(select(MistakeDiagnosis).where(MistakeDiagnosis.observation_id == observation_id,
        MistakeDiagnosis.diagnostic_version == version, MistakeDiagnosis.hypothesis_key == key))
    if row is None:
        row = MistakeDiagnosis(observation_id=observation_id, diagnostic_version=version, hypothesis_key=key,
            category=category, hypothesis=hypothesis, rationale=rationale, confidence=confidence,
            relevance=relevance, knowledge_link_id=knowledge_link_id, status=status)
        s.add(row)
        s.flush()
    return row


def diagnosis_feedback(s, user_id, diagnosis_id, response):
    row = s.get(MistakeDiagnosis, diagnosis_id)
    if row is None:
        raise LearningError('Diagnose nicht gefunden.', 404)
    position_for_observation(s, user_id, row.observation_id)
    if response not in ('recognized', 'new_to_me', 'different_reason', 'unsure'):
        raise LearningError('Ungültige Rückmeldung.')
    if not row.feedback or row.feedback['response'] != response:
        row.feedback = dict(response=response, recorded_at=time.time())
    return row


def save_pattern(s, user_id, *, context, category, mistake_ids, opportunity_count=None, training_need='open'):
    ids = set(mistake_ids)
    members = list(s.scalars(select(UserMistake.id).join(CriticalPosition).join(Game).where(
        UserMistake.id.in_(ids), Game.user_id == user_id)))
    if set(members) != ids:
        raise LearningError('Fehlerbeleg nicht gefunden.', 404)
    if (not ids or not isinstance(context, dict) or not context or not re.fullmatch(r'F(?:0[1-9]|1[0-3])', category)
            or training_need not in ('open', 'practicing', 'archived')
            or opportunity_count is not None and opportunity_count < len(ids)):
        raise LearningError('Ungültiges Fehlermuster.')
    key = digest(dict(category=category, context=context))
    row = s.scalar(select(MistakePattern).where(MistakePattern.user_id == user_id, MistakePattern.context_key == key))
    if not row:
        row = MistakePattern(user_id=user_id, context_key=key, context=context, category=category,
            opportunity_count=opportunity_count, training_need=training_need)
        s.add(row)
        s.flush()
    existing = set(s.scalars(select(MistakePatternMember.mistake_id).where(MistakePatternMember.pattern_id == row.id)))
    if opportunity_count is not None and opportunity_count < len(existing | ids):
        raise LearningError('Der Nenner unterschreitet die beobachteten Entscheidungen.')
    s.add_all(MistakePatternMember(pattern_id=row.id, mistake_id=mistake_id) for mistake_id in ids - existing)
    row.opportunity_count = opportunity_count
    row.training_need = training_need
    return row


def forget_pattern_counts(s, user_id, profile_id):
    affected = select(MistakePatternMember.pattern_id).join(UserMistake).join(CriticalPosition).join(Game).where(
        Game.profile_id == profile_id, Game.user_id == user_id)
    s.execute(update(MistakePattern).where(
        MistakePattern.user_id == user_id, MistakePattern.id.in_(affected)).values(opportunity_count=None))


def prune_empty_patterns(s, user_id):
    s.execute(delete(MistakePattern).where(MistakePattern.user_id == user_id,
        ~select(MistakePatternMember.pattern_id).where(MistakePatternMember.pattern_id == MistakePattern.id).exists()))


def exercise_available(s, exercise, *, lock=False):
    if exercise.status != 'verified':
        return False
    link = s.get(AotKnowledgeLink, exercise.knowledge_link_id)
    if link is None or link.version_id is None:
        return False
    query = select(OpeningModuleVersion.status).where(OpeningModuleVersion.id == link.version_id)
    if s.scalar(query.with_for_update(read=True) if lock else query) != 'published':
        return False
    observation = s.get(MistakeObservation, link.observation_id)
    return s.scalar(observation_runs(observation.mistake_id).limit(1)).id == observation.id


def exercise_family(task_id):
    return digest(dict(origin='aot', task_id=task_id))


def bind_exercise(s, user_id, task_id, link_id, *, explanation, annotations=(), verified=False):
    from .aot_knowledge import checked_annotation, published_release

    link = s.get(AotKnowledgeLink, link_id)
    if link is None:
        raise LearningError('Wissensbezug nicht gefunden.', 404)
    observation, position = position_for_observation(s, user_id, link.observation_id)
    task = s.scalar(select(TrainingTask).where(TrainingTask.id == task_id, TrainingTask.user_id == user_id))
    if not task:
        raise LearningError('Aufgabe nicht gefunden.', 404)
    if (task.game_id != position.game_id or task.run_id != observation.run_id or task.ply != position.ply
            or task.evidence['source_hash'] != position.source_hash or task.fen != position.fen_before
            or source_hash(owned_game(s, user_id, position.game_id, lock=True)) != position.source_hash):
        raise LearningError('Aufgabe und Partierevision stimmen nicht überein.', 409)
    if s.get(MoveClassification, observation.classification_id).base_class not in ERROR_CLASSES:
        raise LearningError('Die Übung benötigt einen bestätigten Fehlerbeleg.', 409)
    if not explanation.strip() or len(explanation) > 8000 or len(annotations) > 32:
        raise LearningError('Ungültige Übungserklärung oder Brettannotation.')
    marks = [checked_annotation(mark) for mark in annotations]
    prior = s.get(PersonalExercise, task.id)
    if prior and (prior.knowledge_link_id, prior.explanation, prior.annotations) != (link.id, explanation, marks):
        raise LearningError('Diese Aufgabenrevision hat bereits einen anderen Wissensbezug.', 409)
    if verified:
        published_release(s, link.version_id)
    row = prior or PersonalExercise(task_id=task.id, knowledge_link_id=link.id, explanation=explanation,
        annotations=marks, status='draft')
    if verified:
        row.status = 'verified'
    s.add(row)
    s.flush()
    return row


def observation_runs(mistake_id):
    return select(MistakeObservation, AnalysisRun).join(
        AnalysisRun, AnalysisRun.id == MistakeObservation.run_id).where(MistakeObservation.mistake_id == mistake_id
        ).order_by(AnalysisRun.created_at.desc(), AnalysisRun.generation.desc(), AnalysisRun.id.desc())


def patterns_for(s, mistake_id):
    rows = s.scalars(select(MistakePattern).join(MistakePatternMember).where(
        MistakePatternMember.mistake_id == mistake_id).order_by(MistakePattern.id))
    for row in rows:
        count, first, last = s.execute(select(
            func.count(), func.min(UserMistake.created_at), func.max(UserMistake.created_at))
            .select_from(MistakePatternMember).join(UserMistake).where(
                MistakePatternMember.pattern_id == row.id)).one()
        yield dict(id=row.id, category=row.category, context=row.context, mistakes=count,
            first_observed_at=first, last_observed_at=last, opportunities=row.opportunity_count,
            training_need=row.training_need)


def game_history(s, user_id, game_id, *, after=None, limit=50):
    game = owned_game(s, user_id, game_id)
    source = source_hash(game)
    query = select(CriticalPosition).where(CriticalPosition.game_id == game.id)
    if after is not None:
        query = query.where(CriticalPosition.id > after)
    positions = list(s.scalars(query.order_by(CriticalPosition.id).limit(limit + 1)))
    items = []
    for pos in positions[:limit]:
        mistake = s.scalar(select(UserMistake).where(UserMistake.position_id == pos.id))
        observations = []
        if mistake:
            runs = s.execute(observation_runs(mistake.id))
            observations = [observation_json(s, observation, run) for observation, run in runs]
        state = ('source_changed' if pos.source_hash != source else
            'confirmed' if observations and observations[0]['classification'] in ERROR_CLASSES else
            'superseded' if observations else 'position_only')
        items.append(dict(id=pos.id, game_id=game.id, source_hash=pos.source_hash, ply=pos.ply,
            move_number=chess.Board(pos.fen_before).fullmove_number, color=pos.color,
            initial_fen=pos.initial_fen, history=pos.history, fen_before=pos.fen_before, fen_after=pos.fen_after,
            played_uci=pos.played_uci, position_key=pos.position_key, opening_context=pos.opening_context,
            mistake_id=mistake.id if mistake else None, state=state, observations=observations,
            patterns=list(patterns_for(s, mistake.id)) if mistake else [], created_at=pos.created_at))
    return dict(items=items, next_cursor=items[-1]['id'] if len(positions) > limit else None)


def observation_json(s, observation, run):
    grade = s.get(MoveClassification, observation.classification_id)
    best = s.get(PositionEvaluation, observation.best_evaluation_id)
    played = s.get(PositionEvaluation, observation.played_evaluation_id)
    links = list(s.scalars(select(AotKnowledgeLink).where(AotKnowledgeLink.observation_id == observation.id)))
    diagnoses = s.scalars(select(MistakeDiagnosis).where(MistakeDiagnosis.observation_id == observation.id))
    exercises = s.execute(select(PersonalExercise, TrainingTask).join(
        TrainingTask, TrainingTask.id == PersonalExercise.task_id).join(AotKnowledgeLink)
        .where(AotKnowledgeLink.observation_id == observation.id))
    return dict(id=observation.id, run_id=run.id, run_generation=run.generation, engine=run.engine, policy=run.policy,
        configuration_key=run.configuration_key, classification=grade.base_class, classification_id=grade.id,
        expected_loss=grade.expected_loss, loss_cp=grade.cp_loss, created_at=observation.created_at,
        decision_evaluations=dict(best=training.values(best), played=training.values(played)),
        evaluation_ids=dict(best=best.id, played=played.id),
        knowledge=[dict(id=link.id, release=link.release, references=link.references,
            status=s.scalar(select(OpeningModuleVersion.status).where(OpeningModuleVersion.id == link.version_id))
                if link.version_id else 'unavailable') for link in links],
        diagnoses=[dict(id=d.id, version=d.diagnostic_version, category=d.category, hypothesis=d.hypothesis,
            rationale=d.rationale, confidence=d.confidence, relevance=d.relevance, status=d.status,
            feedback=d.feedback, knowledge_link_id=d.knowledge_link_id, created_at=d.created_at) for d in diagnoses],
        exercises=[exercise_json(s, exercise, task, run.user_id) for exercise, task in exercises])


def exercise_json(s, exercise, task, user_id):
    attempts = list(s.scalars(select(TrainingAttempt).join(AotAttemptLink).where(
        AotAttemptLink.exercise_id == exercise.task_id).order_by(TrainingAttempt.created_at)))
    family = exercise_family(task.id)
    review = s.get(ReviewState, (user_id, family))
    review_outcomes = s.scalars(select(TrainingAttempt.result).join(AotAttemptLink).join(
        StudyItem, StudyItem.attempt_id == TrainingAttempt.id).join(StudySession).where(
        StudySession.user_id == user_id, StudyItem.family == family, AotAttemptLink.exercise_id == exercise.task_id))
    outcomes = [result['outcome'] for result in review_outcomes]
    return dict(task_id=task.id, status=exercise.status, available=exercise_available(s, exercise)
        and source_hash(s.get(Game, task.game_id)) == task.evidence['source_hash'], created_at=exercise.created_at,
        review=dict(due_at=review.due_at, reviewed_at=review.reviewed_at, stage=review.stage, version=review.version,
            policy_version=review.policy_version, accepted=outcomes.count('accepted'),
            rejected=outcomes.count('rejected')) if review else None,
        explanation=exercise.explanation if attempts else None, annotations=exercise.annotations if attempts else [],
        attempts=[dict(id=a.id, move=a.move, result=a.result, reflection=a.reflection,
            hint_level=a.hint_level, created_at=a.created_at) for a in attempts])
