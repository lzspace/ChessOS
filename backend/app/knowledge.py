"""Immutable content packages, graph compilation and editorial release gates."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import chess
from sqlalchemy import select
from .db import (Database, User, KnowledgeEditor, OpeningKnowledgeModule, OpeningModuleVersion,
                 OpeningModulePosition, ModuleExercise, ModuleValidationJob)
from .knowledge_schema import DraftPackage
from .openings import position_key, get_catalog

POLICY = 'opening-publication-v2'


class KnowledgeError(Exception):
    def __init__(self, message, status=422):
        self.message, self.status = message, status
        super().__init__(message)


def board_from_context(context):
    board = chess.Board(context['initial_fen'])
    for uci in context['history']:
        if board.is_game_over(claim_draw=False):
            raise KnowledgeError('Zugfolge wird nach beendeter Stellung fortgesetzt.')
        board.push_uci(uci)
    return board


def compile_package(package):
    categories = ('sources', 'claims', 'objectives', 'chapters', 'roots', 'positions', 'moves', 'paths', 'error_patterns', 'exercises')
    collections = {name: {row.id: row for row in getattr(package, name)} for name in categories}
    ids = [row.id for name in categories for row in getattr(package, name)]
    if len(set(ids)) != len(ids):
        raise KnowledgeError('Kennungen müssen im Paket eindeutig sein.')
    def refs(kind, values):
        if any(value not in collections[kind] for value in values):
            raise KnowledgeError(f'Unaufgelöster Verweis: {kind}.')
    for claim in package.claims:
        refs('sources', claim.source_ids)
    for objective in package.objectives:
        refs('objectives', objective.prerequisites)
    for chapter in package.chapters:
        refs('objectives', chapter.objective_ids)
        refs('paths', chapter.path_ids)
        refs('chapters', chapter.prerequisite_ids)
    # Prerequisite cycles cannot form a learnable sequence.
    def visit(kind, node, stack):
        if node in stack:
            raise KnowledgeError('Zyklische Voraussetzungen.')
        row = collections[kind][node]
        if node in checked[kind]:
            return
        for dependency in row.prerequisites if kind == 'objectives' else row.prerequisite_ids:
            visit(kind, dependency, stack | {node})
        checked[kind].add(node)
    checked = {'objectives': set(), 'chapters': set()}
    for kind in ('objectives', 'chapters'):
        for node in collections[kind]:
            visit(kind, node, set())
    nodes, paths, used_moves = {}, {}, set()
    def bind(node_id, board):
        refs('positions', [node_id])
        key = position_key(board.fen())
        declared = collections['positions'][node_id]
        if declared.fen is not None and position_key(declared.fen) != key or declared.position_key is not None and declared.position_key != key:
            raise KnowledgeError('Gelieferte Stellung widerspricht legalem Zugpfad.')
        if node_id in nodes and nodes[node_id]['position_key'] != key:
            raise KnowledgeError('Knoten wird für unterschiedliche Stellungen verwendet.')
        nodes.setdefault(node_id, dict(id=node_id, fen=board.fen(), position_key=key))
    for path in package.paths:
        refs('roots', [path.root_id])
        root = collections['roots'][path.root_id]
        context = dict(initial_fen=root.initial_fen or chess.STARTING_FEN, history=list(root.history))
        try:
            board = board_from_context(context)
            if not board.is_valid() or board.chess960:
                raise KnowledgeError('Ungültige Wurzelstellung.')
            bind(path.start_node, board)
            node = path.start_node
            steps, contexts = [], [dict(initial_fen=context['initial_fen'], history=list(context['history']), node_id=node, fen=board.fen())]
            for move_id in path.move_ids:
                refs('moves', [move_id])
                edge = collections['moves'][move_id]
                refs('objectives', [edge.objective_id])
                refs('claims', edge.claim_ids)
                if edge.from_node != node or board.is_game_over(claim_draw=False):
                    raise KnowledgeError('Unterbrochener oder beendeter Lernpfad.')
                move = chess.Move.from_uci(edge.uci)
                if move not in board.legal_moves:
                    raise KnowledgeError(f'Illegaler Zug {edge.id}.')
                san = board.san(move)
                if edge.san is not None and edge.san != san:
                    raise KnowledgeError(f'SAN widerspricht UCI: {edge.id}.')
                board.push(move)
                context['history'].append(edge.uci)
                bind(edge.to_node, board)
                steps.append(dict(edge.model_dump(), san=san, fen_after=board.fen()))
                node = edge.to_node
                contexts.append(dict(initial_fen=context['initial_fen'], history=list(context['history']), node_id=node, fen=board.fen()))
                used_moves.add(move_id)
            paths[path.id] = dict(id=path.id, role=path.role, selection_reason=path.selection_reason,
                                 end_condition=path.end_condition, steps=steps, contexts=contexts)
        except (ValueError, KeyError) as error:
            raise KnowledgeError(f'Ungültiger Zugpfad {path.id}: {error}') from None
    if used_moves != set(collections['moves']) or set(nodes) != set(collections['positions']):
        raise KnowledgeError('Jeder Zug und jede Stellung muss in einem begrenzten Pfad liegen.')
    def context_for(row):
        refs('paths', [row.path_id])
        refs('positions', [row.node_id])
        refs('objectives', [row.objective_id])
        refs('chapters', [row.chapter_id])
        refs('claims', row.claim_ids)
        path = paths[row.path_id]
        if row.ply >= len(path['contexts']) or path['contexts'][row.ply]['node_id'] != row.node_id:
            raise KnowledgeError(f'Aufgaben-/Fehlerkontext {row.id} passt nicht zum Knoten {row.node_id} an Halbzug {row.ply}.')
        return path['contexts'][row.ply]
    exercises, errors = {}, {}
    for exercise in package.exercises:
        context = context_for(exercise)
        board = board_from_context(context)
        if any(chess.Move.from_uci(move) not in board.legal_moves for move in exercise.solutions):
            raise KnowledgeError('Illegale Aufgabenlösung.')
        if package.module.perspective != 'both' and (board.turn == chess.WHITE) != (package.module.perspective == 'white'):
            raise KnowledgeError('Aufgabe widerspricht der Trainingsperspektive.')
        exercises[exercise.id] = dict(exercise.model_dump(), context=context)
    matched_objectives = {}
    for error in package.error_patterns:
        context = context_for(error)
        board = board_from_context(context)
        if chess.Move.from_uci(error.move) not in board.legal_moves or any(chess.Move.from_uci(move) not in board.legal_moves for move in error.better_moves):
            raise KnowledgeError('Illegaler Fehler- oder Korrekturzug.')
        for uci in [error.move] + error.refutation:
            if chess.Move.from_uci(uci) not in board.legal_moves:
                raise KnowledgeError('Illegale Widerlegungsvariante.')
            if board.is_game_over(claim_draw=False):
                raise KnowledgeError('Widerlegung nach beendetem Spiel.')
            board.push_uci(uci)
        identity = (position_key(context['fen']), error.move)
        if identity in matched_objectives and matched_objectives[identity] != error.objective_id:
            raise KnowledgeError('Mehrdeutige Lernzielzuordnung für denselben Fehler.')
        matched_objectives[identity] = error.objective_id
        errors[error.id] = dict(error.model_dump(), context=context)
    catalog = get_catalog()
    entries = {entry['id']: entry for entry in catalog.entries}
    for mapping in package.catalog_mappings:
        refs('positions', mapping.recognition_nodes)
        entry = entries.get(mapping.opening_id)
        if not mapping.recognition_nodes:
            raise KnowledgeError('Katalogmapping benötigt einen belegten Erkennungsknoten.')
        if mapping.catalog_version != catalog.version or not entry:
            raise KnowledgeError('Unbekannte Katalogversion oder Opening-ID.')
        if any(nodes[node]['position_key'] != entry['position_key'] for node in mapping.recognition_nodes):
            raise KnowledgeError('Erkennungsknoten muss die referenzierte Katalogstellung belegen.')
    compiled = dict(nodes=nodes, paths=paths, exercises=exercises, errors=errors, policy=POLICY)
    if package.strategy is not None:
        from .knowledge_strategy import compile_strategy
        try:
            compiled['strategy'] = compile_strategy(package.strategy, package, paths)
            if package.strategy.chapter_guides is not None:
                from .knowledge_chapter_guides import compile_chapter_guides
                compiled['chapter_guides'] = compile_chapter_guides(package.strategy, package, paths, exercises)
            if package.strategy.transfer_cases is not None:
                from .knowledge_transfer import compile_transfer
                compiled['variant_study'], compiled['transfer_answers'] = compile_transfer(package.strategy, paths, exercises)
            if package.strategy.chapter_guides is not None:
                from .knowledge_study_boards import compile_study_boards
                compiled['study_boards'] = compile_study_boards(package.strategy, compiled)
            if package.strategy.model_game_studies is not None:
                from .knowledge_model_games import compile_model_game_studies
                compiled['model_game_studies'] = compile_model_game_studies(package.strategy, compiled)
            if package.strategy.practice_exercises is not None:
                from .knowledge_practice import compile_practice
                compiled['practice_exercises'] = compile_practice(package.strategy, package, paths, exercises)
        except (ValueError, KeyError) as error:
            raise KnowledgeError(f'Strategieentwurf: {error}') from None
    return compiled


def editorial_gaps(payload, compiled):
    gaps = []
    coverage = payload['coverage']
    if payload.get('strategy') is not None and (
            coverage.get('content_version') != payload['module']['version']
            or coverage.get('review_kind') not in ('human_editorial', 'ai_assisted_editorial_pilot')):
        gaps.append('Strategiefassung benötigt eine ausgewiesene Prüfart für diese Inhaltsversion.')
    if payload['open_questions']:
        gaps.append('Offene Forschungsfragen müssen für eine vollständige Freigabe aufgelöst oder in eine neue Teilversion ausgegliedert werden.')
    sources = payload['sources']
    if len(sources) < 3 or len({row['role'] for row in sources}) < 2 or not any(row['role'] == 'analysis' for row in sources):
        gaps.append('Mindestens drei eingesehene Quellen aus zwei Rollen, darunter eine Plan-/Ideenanalyse.')
    if any(row['access'] == 'unavailable' or not row['accessed_at'] or row['usage'] != 'cleared' or not row['locator'] or not row['usage_note'] or not row['title'] for row in sources):
        gaps.append('Quellenzugriff, Fundstelle und Nutzungsrechte sind nicht vollständig dokumentiert.')
    if any(row['status'] != 'supported' or not row['text'].strip() or not row['context'].strip() or not row['source_ids'] for row in payload['claims']):
        gaps.append('Aussagen sind nicht vollständig belegt.')
    fields = ('purpose', 'change', 'attention', 'counterplay', 'alternatives', 'why_now', 'typical_error', 'rule')
    if any(not all(row.get(field) for field in fields) or not row['claim_ids'] for row in payload['moves']):
        gaps.append('Jeder aufgenommene Halbzug benötigt alle Erklärungsfelder und Belege.')
    theory = [path for path in payload['paths'] if path['role'] != 'exercise']
    if not any(path['role'] == 'mainline' for path in theory) or sum(path['role'] == 'branch' for path in theory) < 3:
        gaps.append('Kernlinie und mindestens drei Abzweigungen fehlen.')
    if len(payload['error_patterns']) < 2 or len(payload['exercises']) < 6:
        gaps.append('Mindestens zwei Fehlermuster und sechs Aufgaben erforderlich.')
    transfers = {row['transfer'] for row in payload['exercises']}
    if not {'near_transfer', 'counterexample'} <= transfers:
        gaps.append('Vergleichsstellung und Gegenbeispiel fehlen.')
    public_keys = {position_key(context['fen']) for path in compiled['paths'].values() if path['role'] != 'exercise' for context in path['contexts']}
    if any(row['transfer'] == 'near_transfer' and position_key(row['context']['fen']) in public_keys for row in compiled['exercises'].values()):
        gaps.append('Eine bereits erklärte Stellung darf nicht als unbekannte Transferstellung bezeichnet werden.')
    if any(row['type'] not in ('move_choice', 'opponent_response', 'single_choice', 'multiple_choice')
           or row['type'] in ('move_choice', 'opponent_response') and not row['solutions'] for row in payload['exercises']):
        gaps.append('Für diesen Aufgabentyp fehlt ein geeigneter Prüfer oder eine Lösung.')
    if any(not row['claim_ids'] for row in payload['exercises'] + payload['error_patterns']):
        gaps.append('Aufgaben und Fehlermuster benötigen belegte Aussagen.')
    if (not payload['chapters'] or not payload['objectives'] or not payload['coverage']
            or any(not chapter['introduction'].strip() for chapter in payload['chapters'])
            or any(not objective['text'].strip() for objective in payload['objectives'])
            or any(not exercise['prompt'].strip() or any(not hint.strip() for hint in exercise['hints']) for exercise in payload['exercises'])):
        gaps.append('Lernziele, Kapitel oder Abdeckungsprotokoll fehlen.')
    return gaps


def import_package(s, package, editor_id, source_package=None):
    if package.validations:
        raise KnowledgeError('Importierte Prüfwerte werden nicht als Engineprüfung übernommen. validations muss für Rechercheentwürfe leer sein.')
    raw = package.model_dump()
    if package.strategy is None:
        raw.pop('strategy')
    source = source_package if source_package is not None else raw
    canonical = json.dumps(source, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    if len(canonical.encode()) > 2_000_000:
        raise KnowledgeError('Paket überschreitet 2 MB.')
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    previous = s.scalar(select(OpeningModuleVersion).where(OpeningModuleVersion.module_id == package.module.id, OpeningModuleVersion.content_version == package.module.version))
    if previous:
        if previous.content_hash != digest:
            raise KnowledgeError('Diese Inhaltsversion existiert mit anderem Inhalt. Bitte neue Version verwenden.', 409)
        return previous
    compiled = compile_package(package)
    module = s.get(OpeningKnowledgeModule, package.module.id)
    if not module:
        s.add(OpeningKnowledgeModule(id=package.module.id))
        s.flush()
    row = OpeningModuleVersion(module_id=package.module.id, content_version=package.module.version, content_hash=digest,
        payload=raw, source_package=source, compiled=compiled, audit=[dict(action='import', editor_id=editor_id, at=time.time(), hash=digest)],
        validation=dict(editorial_gaps=editorial_gaps(raw, compiled), evaluations={}))
    s.add(row)
    s.flush()
    for node in compiled['nodes'].values():
        s.add(OpeningModulePosition(version_id=row.id, node_id=node['id'], position_key=node['position_key'], fen=node['fen']))
    for local_id, data in compiled['exercises'].items():
        s.add(ModuleExercise(version_id=row.id, local_id=local_id, data=data))
    return row


def ingest(s, raw, editor_id):
    if raw.get('module', {}).get('status', 'draft') != 'draft':
        raise KnowledgeError('Rechercheimporte dürfen ausschließlich Entwürfe erzeugen.')
    if raw.get('moves') and 'from_position_id' in raw['moves'][0]:
        from .knowledge_adapter import adapt
        package = adapt(raw)
    else:
        package = DraftPackage.model_validate(raw)
    return import_package(s, package, editor_id, source_package=raw)


def validation_passed(row):
    if not row.validation.get('passed'):
        return False
    if row.payload.get('strategy') is None:
        return True
    from .knowledge_practice import practice_engine_cases

    required = {key for key, _, _ in practice_engine_cases(row.compiled.get('practice_exercises', {}))}
    return (row.validation.get('strategy_policy') == 'strategy-practice-v1'
            and row.validation.get('content_hash') == row.content_hash
            and required == row.validation.get('strategy_checks', {}).keys())


def transition(s, row, action, editor_id, note, attest=False):
    if not note.strip():
        raise KnowledgeError('Ein nachvollziehbarer Review-/Änderungsvermerk ist erforderlich.')
    gaps = editorial_gaps(row.payload, row.compiled)
    if action == 'researched':
        if row.status != 'draft' or gaps or not attest:
            raise KnowledgeError('Recherchefreigabe gesperrt: ' + '; '.join(gaps or ['Status oder Recherchebestätigung fehlt.']), 409)
        row.status = 'researched'
    elif action == 'validate':
        if row.status not in ('researched', 'needs_revision'):
            raise KnowledgeError('Zuerst die Recherche prüfen.', 409)
        job = s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.version_id == row.id))
        if not job:
            s.add(ModuleValidationJob(version_id=row.id))
        elif job.status != 'running':
            job.status, job.attempts, job.message = 'queued', 0, None
    elif action == 'reviewed':
        if row.status != 'validated' or not validation_passed(row) or not attest:
            raise KnowledgeError('Fachliches/didaktisches Review erfordert bestandene Engineprüfung und Bestätigung.', 409)
        row.status = 'reviewed'
    elif action == 'published':
        if row.status != 'reviewed' or gaps or not validation_passed(row):
            raise KnowledgeError('Veröffentlichungsvoraussetzungen fehlen.', 409)
        row.status = 'published'
    elif action == 'withdrawn':
        row.status = 'withdrawn'
    else:
        raise KnowledgeError('Unbekannter Statusübergang.')
    row.audit = row.audit + [dict(action=action, editor_id=editor_id, note=note, attest=attest, at=time.time())]
    return row


def version_json(row, editor=False):
    result = dict(id=row.id, module_id=row.module_id, version=row.content_version, title=row.payload['module']['title'],
        perspective=row.payload['module']['perspective'], locale=row.payload['module']['locale'], status=row.status,
        scope=row.payload['module']['scope'], exclusions=row.payload['module']['exclusions'], content_hash=row.content_hash)
    result['review_kind'] = row.payload.get('coverage', {}).get('review_kind', 'editorial')
    if row.compiled.get('practice_exercises'):
        result['has_strategy_practice'] = True
    if editor:
        result.update(gaps=editorial_gaps(row.payload, row.compiled), validation=row.validation, audit=row.audit)
        if row.payload.get('strategy') is not None:
            result['has_strategy'] = True
        if row.compiled.get('chapter_guides'):
            result['has_chapter_guides'] = True
    return result


def available(s, version_id):
    row = s.get(OpeningModuleVersion, version_id)
    if not row or row.status != 'published':
        raise KnowledgeError('Modulversion ist nicht veröffentlicht oder wurde zurückgenommen.', 404)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['schema', 'grant-editor', 'import', 'check'])
    parser.add_argument('value', nargs='?')
    parser.add_argument('--editor')
    args = parser.parse_args()
    if args.action == 'schema':
        print(json.dumps(DraftPackage.model_json_schema(), indent=2, ensure_ascii=False))
        return
    if args.action == 'check':
        raw = json.loads(Path(args.value).read_text())
        from .knowledge_adapter import adapt
        package = adapt(raw) if raw.get('moves') and 'from_position_id' in raw['moves'][0] else DraftPackage.model_validate(raw)
        compiled = compile_package(package)
        report = dict(nodes=len(compiled['nodes']), paths=len(compiled['paths']), exercises=len(compiled['exercises']),
                      gaps=editorial_gaps(package.model_dump(), compiled), published=False)
        if 'practice_exercises' in compiled:
            report['strategy_exercises'] = len(compiled['practice_exercises'])
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    db = Database()
    with db.transaction(immediate=True) as s:
        if args.action == 'grant-editor':
            user = s.scalar(select(User).where(User.username == args.value))
            if not user:
                raise KnowledgeError('Benutzer nicht gefunden.')
            if not s.get(KnowledgeEditor, user.id):
                s.add(KnowledgeEditor(user_id=user.id))
        else:
            user = s.scalar(select(User).where(User.username == args.editor))
            if not user or not s.get(KnowledgeEditor, user.id):
                raise KnowledgeError('Redaktionsberechtigung fehlt.', 403)
            raw = json.loads(Path(args.value).read_text())
            print(json.dumps(version_json(ingest(s, raw, user.id), editor=True), ensure_ascii=False))


if __name__ == '__main__':
    main()
