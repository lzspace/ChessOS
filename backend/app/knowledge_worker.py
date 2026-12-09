"""Leased Stockfish validation of immutable module packages."""
import time
import hashlib
import json
import chess
from sqlalchemy import select, or_, and_
from .db import Database, ModuleValidationJob, OpeningModuleVersion, identifier
from .engine import Stockfish, EngineError
from .classification import classify_pair, stable_classification, is_exact
from .knowledge import KnowledgeError, board_from_context, editorial_gaps
from .knowledge_practice import PRACTICE_ENGINE_BUDGETS, practice_engine_cases, practice_move_loss

NODES = (100000, 1000000)
EXTENDED_NODES = (3000000, 8000000)
POLICY = 'module-engine-v3'


def supported_error(grades):
    """A newly allowed forced mate is distinct from saturated WDL loss.

    Call only after both exact searches and the mate outcome/distance stability
    check. Already losing by forced mate does not set ``allows_mate``.
    """
    return (all(grade['expected_loss'] >= .10 for grade in grades)
            or all(grade.get('features', {}).get('allows_mate') for grade in grades))


def claim(db):
    now = time.time()
    with db.transaction(immediate=True) as s:
        job = s.scalar(select(ModuleValidationJob).join(OpeningModuleVersion, OpeningModuleVersion.id == ModuleValidationJob.version_id).where(OpeningModuleVersion.status.in_(('researched', 'needs_revision')), or_(ModuleValidationJob.status == 'queued',
            and_(ModuleValidationJob.status == 'running', ModuleValidationJob.lease_until <= now))).with_for_update(skip_locked=True).limit(1))
        if job is None:
            return None
        job.status, job.lease_token, job.lease_until, job.attempts = 'running', identifier(), now + 90, job.attempts + 1
        return job.id, job.lease_token


def owned(s, job_id, token):
    job = s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.id == job_id).with_for_update())
    version = s.get(OpeningModuleVersion, job.version_id) if job else None
    if not job or job.lease_token != token or job.status != 'running' or job.lease_until <= time.time() or not version or version.status not in ('researched', 'needs_revision'):
        raise KnowledgeError('Prüfauftrag abgelaufen oder Modul zurückgenommen.', 409)
    job.lease_until = time.time() + 90
    return job, version


def validate_run(db, engine, job_id, token):
    started = time.monotonic()
    with db.transaction(immediate=True) as s:
        _, row = owned(s, job_id, token)
        compiled, payload = row.compiled, row.payload
        if editorial_gaps(payload, compiled):
            raise KnowledgeError('Redaktionelle Voraussetzungen sind nicht erfüllt.')
        existing = row.validation
        if existing.get('engine') and existing['engine'] != engine.identity:
            raise KnowledgeError('Engineidentität geändert; neue Inhaltsversion erforderlich.')
        row.validation = dict(existing, engine=engine.identity, content_hash=row.content_hash, policy=POLICY, passed=False)
    def search(board, key, nodes, root=None):
        cache_key = hashlib.sha256(json.dumps(dict(fen=board.root().fen(), history=[move.uci() for move in board.move_stack],
            nodes=nodes, root=root.uci() if root else None), sort_keys=True).encode()).hexdigest()
        with db.transaction(immediate=True) as s:
            _, row = owned(s, job_id, token)
            saved = row.validation.get('evaluations', {}).get(key)
            if saved and is_exact(saved):
                return saved
            cached = row.validation.get('search_cache', {}).get(cache_key)
            if cached and is_exact(cached):
                row.validation = dict(row.validation, evaluations={**row.validation.get('evaluations', {}), key: cached})
                return cached
        if time.monotonic() - started > 1800:
            raise KnowledgeError('Prüfzeitbudget von 30 Minuten überschritten.')
        value = engine.evaluate(board.copy(stack=True), nodes, 30, root)
        with db.transaction(immediate=True) as s:
            _, row = owned(s, job_id, token)
            row.validation = dict(row.validation, evaluations={**row.validation.get('evaluations', {}), key: value},
                search_cache={**row.validation.get('search_cache', {}), cache_key: value})
        return value
    def compare(board, uci, key, allow_error=False, illustration=False, max_loss=.02):
        move = chess.Move.from_uci(uci)
        pairs, grades = [], []
        for nodes in (*NODES, *EXTENDED_NODES):
            best = search(board, f'{key}:{nodes}:best', nodes)
            played_key = f'{key}:{nodes}:played'
            if best.get('pv') and best['pv'][0]['uci'] == uci:
                # This is the identical root decision, not a second candidate.
                # Reuse its observed value and retain an explicit provenance
                # alias; independently searching it adds only search noise.
                played = best
                with db.transaction(immediate=True) as s:
                    _, row = owned(s, job_id, token)
                    row.validation = dict(row.validation, evaluations={**row.validation.get('evaluations', {}), played_key: best},
                        evaluation_aliases={**row.validation.get('evaluation_aliases', {}), played_key:
                            dict(source=f'{key}:{nodes}:best', reason='identical_root_move')})
            else:
                played = search(board, played_key, nodes, move)
            pairs.append((best, played))
            grades.append(classify_pair(best, played, board.turn, uci))
            if len(pairs) < 2:
                continue
            if allow_error and nodes < 3000000:
                continue  # Reconfirm researched error magnitudes at the higher budgets.
            exact = all(is_exact(value) for pair in pairs[-2:] for value in pair)
            drift = abs(grades[-2]['expected_loss'] - grades[-1]['expected_loss']) if all(
                grade['expected_loss'] is not None for grade in grades[-2:]) else None
            # The gate assesses recommendation quality, not an identical best/
            # excellent label; tied root moves can change rank between searches.
            eligible = exact and all(grade['status'] == 'provisional' for grade in grades[-2:])
            theory = max_loss > .02 and not allow_error and not illustration
            if theory:
                # Theory can teach a sound, non-best move. A restricted search
                # evaluating that candidate slightly higher than the global
                # search is not evidence that the candidate is bad. Preserve
                # the raw difference, but test its quality band, not a rank.
                eligible = exact and all(grade['expected_loss'] is not None
                    and (grade['cp_loss'] is None or grade['cp_loss'] >= -50) for grade in grades[-2:])
            if eligible and any(value['score_white']['type'] == 'mate' for pair in pairs[-2:] for value in pair):
                eligible = stable_classification(grades[-2], grades[-1], pairs[-2], pairs[-1])['status'] == 'confirmed'
            quality = (supported_error(grades[-2:]) if allow_error else all(
                grade['expected_loss'] <= max_loss and (grade['cp_loss'] is None or grade['cp_loss'] <= 50)
                for grade in grades[-2:])) if eligible else False
            stable = theory or drift is not None and round(drift * 2000) <= 20
            if (illustration and exact) or eligible and quality and stable:
                budgets = [pair[0]['budget'] for pair in pairs[-2:]]
                with db.transaction(immediate=True) as s:
                    _, row = owned(s, job_id, token)
                    row.validation = dict(row.validation, checks={**row.validation.get('checks', {}), key: dict(
                        budgets=budgets, role='illustration' if illustration else 'error' if allow_error else 'recommendation',
                        expected_loss=grades[-1]['expected_loss'], loss_drift=drift,
                        error_kind=('allows_mate' if all(grade.get('features', {}).get('allows_mate') for grade in grades[-2:])
                                    else 'expected_points_loss') if allow_error else None,
                        max_allowed_loss=None if illustration or allow_error else max_loss,
                        stability_metric='quality_band' if theory else 'loss_drift',
                        optimality_asserted=False)})
                return pairs[-2:]
        raise KnowledgeError(f'Keine ausreichend stabile oder gleichwertige Engineevidenz: {key}.')
    for path in compiled['paths'].values():
        for index, edge in enumerate(path['steps']):
            board = board_from_context(path['contexts'][index])
            compare(board, edge['uci'], f'path:{path["id"]}:{index}', edge['role'] == 'example_error', edge['role'] == 'illustration', max_loss=.05)
    for key, exercise in compiled['exercises'].items():
        if exercise['type'] in ('single_choice', 'multiple_choice'):
            continue  # Answer keys are structural/editorial evidence, not engine claims.
        board = board_from_context(exercise['context'])
        if board.is_game_over(claim_draw=True) or len(list(board.legal_moves)) < 2:
            raise KnowledgeError(f'Keine geeignete Entscheidungsaufgabe: {key}.')
        for uci in exercise['solutions']:
            pairs = compare(board, uci, f'exercise:{key}:{uci}')
            line = pairs[-1][1]['pv']
            continuation = None
            if len(line) < 2:
                branch = board.copy(stack=True)
                branch.push_uci(uci)
                if not branch.is_game_over(claim_draw=False):
                    # A UCI PV can contain only the root move despite a complete
                    # score. Obtain and document an actual child search instead
                    # of inventing or requiring a longer original PV.
                    continuation = f'exercise:{key}:{uci}:reply'
                    reply = search(branch, continuation, pairs[-1][1]['budget'])
                    if not is_exact(reply) or not reply['pv']:
                        raise KnowledgeError('Geprüfte gegnerische Antwort fehlt.')
                    line = line[:1] + reply['pv']
            with db.transaction(immediate=True) as s:
                _, row = owned(s, job_id, token)
                row.validation = dict(row.validation, exercise_lines={**row.validation.get('exercise_lines', {}),
                    f'{key}:{uci}': dict(pv=line, continuation_search=continuation)})
    for key, pattern in compiled['errors'].items():
        board = board_from_context(pattern['context'])
        compare(board, pattern['move'], 'error:' + key, allow_error=True)
        if not pattern['better_moves'] or not pattern['refutation']:
            raise KnowledgeError('Korrektur oder konkrete Widerlegung fehlt.')
        for uci in pattern['better_moves']:
            compare(board, uci, f'correction:{key}:{uci}')
        board.push_uci(pattern['move'])
        for index, uci in enumerate(pattern['refutation']):
            compare(board, uci, f'refutation:{key}:{index}')
            board.push_uci(uci)
    strategy_checks = {}
    for key, board, uci in practice_engine_cases(compiled.get('practice_exercises', {})):
        losses = []
        for nodes in PRACTICE_ENGINE_BUDGETS:
            best = search(board, f'practice:{key}:{nodes}:best', nodes)
            played = search(board, f'practice:{key}:{nodes}:played', nodes, board.parse_uci(uci))
            try:
                losses.append(practice_move_loss(board, best, played))
            except ValueError as error:
                raise KnowledgeError(f'Strategische Aufgabe {key} ({nodes} Knoten): {error}') from error
        strategy_checks[key] = dict(budgets=list(PRACTICE_ENGINE_BUDGETS), cp_losses=losses)
    with db.transaction(immediate=True) as s:
        job, row = owned(s, job_id, token)
        row.validation = dict(row.validation, passed=True, finished_at=time.time())
        if payload.get('strategy') is not None:
            row.validation = dict(row.validation, strategy_policy='strategy-practice-v1',
                                  strategy_checks=strategy_checks)
        row.status, job.status, job.message = 'validated', 'succeeded', 'Engineprüfung bestanden; fachliches Review steht aus.'


def work_once(db, factory=Stockfish):
    reservation = claim(db)
    if not reservation:
        return False
    job_id, token = reservation
    engine = None
    try:
        engine = factory()
        validate_run(db, engine, job_id, token)
    except (KnowledgeError, EngineError) as error:
        with db.transaction(immediate=True) as s:
            job = s.get(ModuleValidationJob, job_id)
            row = s.get(OpeningModuleVersion, job.version_id) if job else None
            if job and job.lease_token == token and job.status == 'running' and job.lease_until > time.time():
                job.status, job.message = 'failed', str(error)
                if row and row.status != 'withdrawn':
                    row.status = 'needs_revision'
    except Exception:
        with db.transaction(immediate=True) as s:
            job = s.get(ModuleValidationJob, job_id)
            if job and job.lease_token == token and job.status == 'running' and job.lease_until > time.time():
                job.status, job.message = 'failed', 'Prüfung unterbrochen; bitte mit gespeichertem Zwischenstand erneut starten.'
    finally:
        if engine:
            engine.close()
    return True


def main():
    db = Database()
    try:
        while True:
            if not work_once(db):
                time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
