"""Resolve learning citations against a single immutable, published release."""
import chess
from pydantic import Field
from sqlalchemy import select

from .aot import LearningError, position_for_observation
from .analysis import digest
from .db import AotKnowledgeLink, OpeningModuleVersion
from .knowledge_types import Identifier, Record
from .openings import position_key


class TheoryReference(Record):
    chapter_id: Identifier
    path_id: Identifier
    ply: int = Field(ge=0)
    objective_id: Identifier
    claim_id: Identifier
    error_pattern_id: Identifier | None = None
    variant_id: Identifier | None = None
    mechanism_id: Identifier | None = None
    structure_id: Identifier | None = None
    reference_position_id: Identifier | None = None


def published_release(s, version_id):
    # A shared lock orders binding and review writes against editorial withdrawal.
    version = s.scalar(select(OpeningModuleVersion).where(OpeningModuleVersion.id == version_id)
        .with_for_update(read=True).execution_options(populate_existing=True))
    if version is None or version.status != 'published':
        raise LearningError('Die Wissensfassung ist nicht freigegeben.', 409)
    return version


def find(rows, local_id):
    return next((row for row in rows if row['id'] == local_id), None)


def resolve(version, ref, position):
    payload = version.payload
    path = version.compiled['paths'].get(ref.path_id)
    chapter = find(payload['chapters'], ref.chapter_id)
    claim = find(payload['claims'], ref.claim_id)
    if (not path or path['role'] == 'exercise' or not chapter or ref.path_id not in chapter['path_ids']
            or ref.objective_id not in chapter['objective_ids'] or not claim or claim['status'] != 'supported'
            or ref.ply >= len(path['contexts'])):
        raise LearningError('Der Theorieabschnitt ist in dieser Fassung nicht belegt.')
    context = path['contexts'][ref.ply]
    if position_key(context['fen']) != position.position_key:
        raise LearningError('Der Theorieabschnitt bezieht sich auf eine andere Stellung.')
    nearby_steps = path['steps'][max(0, ref.ply - 1):ref.ply + 1]
    related_claims = {claim_id for edge in nearby_steps for claim_id in edge['claim_ids']}
    if ref.error_pattern_id:
        error = version.compiled['errors'].get(ref.error_pattern_id)
        if (not error or error['chapter_id'] != ref.chapter_id or error['path_id'] != ref.path_id
                or error['ply'] != ref.ply or error['objective_id'] != ref.objective_id
                or error['move'] != position.played_uci):
            raise LearningError('Das Fehlerbeispiel passt nicht zur konkreten Entscheidung.')
        related_claims.update(error['claim_ids'])
    source_ids = claim['source_ids']
    sources = {row['id']: row for row in payload['sources']}
    if ref.claim_id not in related_claims or not source_ids or any(
            sources.get(key, {}).get('usage') != 'cleared' for key in source_ids):
        raise LearningError('Für den Abschnitt fehlt eine freigegebene Quellenreferenz.')

    strategy = payload.get('strategy') or {}
    reference = find(strategy.get('references', []), ref.reference_position_id)
    if ref.reference_position_id and (not reference or position_key(reference['fen']) != position.position_key):
        raise LearningError('Die Referenzstellung passt nicht zur Entscheidung.')
    passages = set(reference['passage_ids'] if reference else [])
    if ref.variant_id:
        variant = find(strategy.get('variants', []), ref.variant_id)
        if (not variant or variant['perspective'] not in (position.color, 'both')
                or (reference['variant_id'] != ref.variant_id if reference else ref.path_id not in variant['existing_path_ids'])):
            raise LearningError('Die Variante passt nicht zum Theorieabschnitt.')
    if ref.mechanism_id:
        mechanism = find(strategy.get('mechanisms', []), ref.mechanism_id)
        if (not mechanism or not reference or ref.mechanism_id not in reference['mechanism_ids']
                or mechanism['executing_side'] not in (position.color, 'both')):
            raise LearningError('Der Mechanismus ist für diese Referenzstellung nicht belegt.')
        passages.update(mechanism['passage_ids'])
    if ref.structure_id:
        structure = find(strategy.get('structures', []), ref.structure_id)
        if not structure or not reference or reference['id'] not in structure['reference_position_ids']:
            raise LearningError('Die Bauernstruktur ist für diese Referenzstellung nicht belegt.')
        passages.update(structure['passage_ids'])
    return dict(ref.model_dump(exclude_none=True), node_id=context['node_id'], source_ids=sorted(source_ids),
        passage_ids=sorted(passages))


def link_theory(s, user_id, observation_id, version_id, reference: TheoryReference):
    _, position = position_for_observation(s, user_id, observation_id)
    key = digest(reference.model_dump(exclude_none=True))
    row = s.scalar(select(AotKnowledgeLink).where(AotKnowledgeLink.observation_id == observation_id,
        AotKnowledgeLink.version_id == version_id, AotKnowledgeLink.reference_key == key))
    if row:
        return row
    version = published_release(s, version_id)
    refs = resolve(version, reference, position)
    row = AotKnowledgeLink(observation_id=observation_id, version_id=version.id, reference_key=key,
        release=dict(id=version.id, module_id=version.module_id, content_version=version.content_version,
            content_hash=version.content_hash), references=refs)
    s.add(row)
    s.flush()
    return row


def checked_annotation(mark):
    if (not isinstance(mark, dict) or set(mark) - {'from_square', 'to_square', 'label'}
            or mark.get('to_square') not in chess.SQUARE_NAMES
            or ('from_square' in mark and mark['from_square'] not in chess.SQUARE_NAMES)
            or not isinstance(mark.get('label', ''), str) or len(mark.get('label', '')) > 240):
        raise LearningError('Ungültige Brettannotation.')
    return dict(mark)
