"""Conservative bridge for the research-template output. Never invent completion."""
from .knowledge_schema import DraftPackage
from .openings import get_catalog


def adapt(raw):
    m = raw['module']
    data = dict(schema_version=raw['schema_version'], module={key: m[key] for key in ('id', 'version', 'title', 'locale', 'perspective', 'status', 'target_group', 'scope', 'exclusions') if key in m},
        sources=[], claims=[], objectives=[], chapters=[], roots=[], positions=[], moves=[], paths=[], error_patterns=[], exercises=[], catalog_mappings=[],
        coverage=raw.get('coverage', {}), open_questions=[row if isinstance(row, str) else row.get('text', str(row)) for row in raw.get('open_questions', [])], review_checklist=[],
        structures=raw.get('structures', []), statistics=raw.get('statistics', []), matching_rules=raw.get('matching_rules', []))
    data['open_questions'].append('Importadapter research-template-v1: fehlende Erklärungsfelder, Kapitelzuordnungen und Aufgabentypen fachlich vervollständigen; Originalprotokolle sind nicht als Freigabe übernommen.')
    if 'strategy' in raw:
        data['strategy'] = raw['strategy']
    roles = {'catalog': 'catalog', 'authored_analysis': 'analysis', 'executed_validation': 'engine', 'catalog_reference': 'catalog', 'opening_reference': 'analysis', 'structure_reference': 'analysis', 'publisher_excerpt': 'analysis'}
    for row in raw.get('sources', []):
        data['sources'].append(dict(id=row['id'], uri=row['uri'], title=row['title'], author=row.get('author'), locator=row.get('locator', ''),
            accessed_at=row.get('accessed_at', row.get('accessed_on')), access='unavailable' if row.get('access') == 'unavailable' else 'excerpt',
            role=roles.get(row.get('role'), 'analysis'), usage='open', usage_note=row.get('rights_status', 'Nutzungsprüfung offen')))
    for row in raw.get('claims', []):
        kind = row.get('type', row.get('kind', 'editorial_judgment'))
        data['claims'].append(dict(id=row['id'], text=row['text'], context=row.get('context', row.get('scope', '')), source_ids=row.get('source_ids', []),
            kind=kind if kind in ('source_fact', 'engine_supported', 'editorial_judgment') else 'editorial_judgment', status=row.get('status') if row.get('status') in ('pending', 'supported', 'disputed') else 'pending'))
    data['objectives'] = [dict(id=row['id'], text=row.get('description', row.get('text', '')), prerequisites=[]) for row in raw.get('objectives', [])]
    data['chapters'] = [dict(id=row['id'], title=row['title'], objective_ids=row.get('objective_ids', []), path_ids=row.get('path_ids', []),
        prerequisite_ids=[value for value in row.get('prerequisites', []) if value in {chapter['id'] for chapter in raw.get('chapters', [])}], introduction=row.get('introduction', '')) for row in raw.get('chapters', [])]
    data['roots'] = [dict(id=row['id'], initial_fen=row.get('initial_fen'), history=row.get('history_uci', [])) for row in raw.get('roots', [])]
    data['positions'] = [dict(id=row['id'], fen=row.get('fen'), position_key=row.get('position_key')) for row in raw.get('positions', [])]
    for row in raw.get('moves', []):
        change = row.get('change')
        if not change and row.get('board_change'):
            fact = row['board_change']
            change = f"{fact.get('piece', 'Figur')}: {fact.get('from_square', '?')} → {fact.get('to_square', '?')}."
            if fact.get('captured_piece'):
                change += f" Geschlagen: {fact['captured_piece']}."
            if fact.get('promotion'):
                change += f" Umwandlung: {fact['promotion']}."
            if fact.get('castling'):
                change += ' Rochade mit König und Turm.'
            if fact.get('check_after'):
                change += ' Die erreichte Stellung ist Schach.'
        replies = row.get('opponent_plan_by_path', row.get('reply_examples', []))
        counterplay = row.get('counterplay') or '; '.join(
            f"{value.get('path_id', '')}: {value.get('example_reply_san', value.get('san', ''))}" for value in replies) or None
        alternatives = row.get('alternatives')
        if isinstance(alternatives, list):
            alternatives = '; '.join(f"{value['uci']}: {value.get('status', 'Kandidatenprüfung dokumentiert')}" for value in alternatives) or None
        data['moves'].append(dict(id=row['id'], from_node=row['from_position_id'], to_node=row['to_position_id'], uci=row['uci'], san=row.get('san'),
            purpose=row.get('purpose'), change=change, attention=row.get('watch_for'), counterplay=counterplay,
            alternatives=alternatives, why_now=row.get('why_now', row.get('timing')),
            typical_error=row.get('typical_error'), rule=row.get('decision_rule'), objective_id=row['objective_id'],
            claim_ids=row.get('claim_ids', []), role=row.get('role', 'repertoire')))
    nodes = {row['id']: row for row in raw.get('positions', [])}
    edges = {row['id']: row for row in data['moves']}
    raw_paths = {row['id']: row for row in raw.get('paths', [])}
    for index, row in enumerate(raw_paths.values()):
        start = edges[row['move_ids'][0]]['from_node'] if row.get('move_ids') else next(node['id'] for node in nodes.values() if node.get('root_id') == row['root_id'])
        data['paths'].append(dict(id=row['id'], root_id=row['root_id'], start_node=start, move_ids=row.get('move_ids', []),
            role='exercise' if row.get('visibility') == 'exercise_only' else 'mainline' if index == 0 else 'branch',
            selection_reason=row.get('selection_reason', row.get('title', '')), end_condition=row.get('end_reason', '')))
    def chapter_for(objective):
        return next((row['id'] for row in data['chapters'] if objective in row['objective_ids']), data['chapters'][0]['id'])
    for row in raw.get('error_patterns', []):
        ref = raw_paths.get(row.get('refutation_path_id'), {})
        sequence = [edges[key]['uci'] for key in ref.get('move_ids', [])]
        ply = row.get('ply_before', 0)
        refutation = sequence[ply+1:] if len(sequence) > ply and sequence[ply] == row['played_uci'] else []
        data['error_patterns'].append(dict(id=row['id'], node_id=row['position_id'], path_id=row['path_id'], ply=ply, move=row['played_uci'],
            better_moves=row.get('preferred_uci', []), refutation=refutation, objective_id=row['objective_id'], chapter_id=row.get('chapter_id', chapter_for(row['objective_id'])),
            relationship=row.get('kind') if row.get('kind') in ('general_skill', 'opening_specific', 'unresolved') else 'unresolved', claim_ids=row.get('claim_ids', []), explanation=row.get('feedback', '')))
        for edge in data['moves']:
            if edge['from_node'] == row['position_id'] and edge['uci'] == row['played_uci']:
                edge['role'] = 'example_error'
    for row in raw.get('exercises', []):
        solutions = row.get('solution', {})
        kind = {'move': 'move_choice', 'single_choice': 'single_choice', 'multi_choice': 'multiple_choice'}.get(row.get('type'), 'plan')
        data['exercises'].append(dict(id=row['id'], objective_id=row['objective_id'], chapter_id=row.get('chapter_id', chapter_for(row['objective_id'])),
            node_id=row['position_id'], path_id=row['path_id'], ply=row['ply'], type=kind,
            prompt=row['prompt'], solutions=solutions.get('known_accepted_uci', []), hints=row['hints'], explanation=solutions.get('feedback', ''),
            options=solutions.get('options', []), correct_option_ids=solutions.get('accepted_option_ids', []),
            claim_ids=row.get('claim_ids', []), transfer='near_transfer' if row.get('transfer_status') == 'near_transfer_candidate' else row.get('transfer_status', 'original'), family=row.get('task_family_id', row['id'])))
    catalog = {entry['id']: entry for entry in get_catalog().entries}
    for mapping in raw.get('catalog_mappings', []):
        entry = catalog.get(mapping['opening_id'])
        recognition = [row['id'] for row in data['positions'] if entry and row.get('position_key') == entry['position_key']]
        data['catalog_mappings'].append(dict(catalog_version=mapping['catalog_version'], opening_id=mapping['opening_id'], relation='includes', recognition_nodes=recognition))
    return DraftPackage.model_validate(data)
