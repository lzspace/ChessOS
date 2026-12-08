"""Read-only mechanism catalogue for a single immutable strategy revision."""
from collections import defaultdict

POSITIVE_RELATIONSHIPS = frozenset({'characteristic', 'regularly_occurring', 'situational'})


def build_library(strategy):
    def index(rows):
        return {row['id']: row for row in rows}

    variants = index(strategy['variants'])
    references = index(strategy['references'])
    works = index(strategy['works'])
    files = index(strategy['files'])
    coverage = defaultdict(list)
    for row in strategy['coverage']:
        coverage[row['mechanism_id']].append(row)

    reference_ids = defaultdict(set)
    for row in references.values():
        for mechanism_id in row['mechanism_ids']:
            reference_ids[mechanism_id].add(row['id'])

    comparison_ids = defaultdict(list)
    for row in strategy['comparisons']:
        for mechanism_id in row['mechanisms']:
            comparison_ids[mechanism_id].append(row['id'])

    game_ids = defaultdict(list)
    for row in strategy['model_games']:
        for mechanism_id in row['mechanism_ids']:
            game_ids[mechanism_id].append(row['id'])

    profiles = []
    for definition in strategy['mechanisms']:
        key = definition['id']
        assignments = sorted(coverage[key], key=lambda row: row['variant_id'])
        supported = [row for row in assignments if row['relationship'] in POSITIVE_RELATIONSHIPS]
        examples = sorted(reference_ids[key] | {
            reference_id for row in assignments for reference_id in row['reference_position_ids']
        } | {
            reference_id for row in strategy['comparisons'] if key in row['mechanisms']
            for reference_id in row['references']
        })
        gaps = []
        if not (definition['description'].strip() and definition['passage_ids']):
            gaps.append('Quellenbasierte Beschreibung fehlt.')
        if not any(condition.strip() for condition in definition['application_prerequisites']):
            gaps.append('Konkrete Anwendungsvoraussetzung fehlt.')
        if not examples:
            gaps.append('Referenzstellung fehlt.')
        if not supported:
            gaps.append('Belegte Variantenanwendung fehlt.')
        profiles.append(dict(definition, coverage=assignments, reference_ids=examples,
                             comparison_ids=comparison_ids[key], model_game_ids=game_ids[key],
                             supported_variants=len(supported), editorial_gaps=gaps))

    citations = {}
    for passage in strategy['passages']:
        file = files[passage['file_id']]
        work = works[file['work_id']]
        citations[passage['id']] = dict(passage, work=work, file={
            field: file[field] for field in ('id', 'locator', 'available_content', 'analysis_scope', 'sha256')
        })

    games = {
        row['id']: {field: row[field] for field in ('id', 'white', 'black', 'event', 'year', 'complete', 'passage_ids')}
        for row in strategy['model_games']
    }
    return dict(schema_version='opening-mechanism-library-v1',
                baseline_version=strategy['base_version'], artifacts=strategy['artifacts'],
                profiles=sorted(profiles, key=lambda row: row['id']), variants=variants,
                references=references, comparisons=index(strategy['comparisons']), model_games=games,
                citations=citations)
