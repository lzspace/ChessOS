"""Privileged AP12 proposal, review and restoration routes."""
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import Field, ValidationError
from sqlalchemy import select

from . import editorial_model as model
from . import editorial_proposals as editorial
from .db import EditorialProposal, KnowledgeEditor, OpeningModuleVersion
from .engine import EngineError
from .knowledge import KnowledgeError, version_json
from .knowledge_types import Identifier, Record


class ManualProposal(editorial.Target):
    change: editorial.Change


class RevisionInput(Record):
    revision: int = Field(ge=1)


class NoteInput(Record):
    note: editorial.NONBLANK


class EditInput(RevisionInput, NoteInput):
    change: editorial.Change


class DecisionInput(RevisionInput, NoteInput):
    action: Literal['approve', 'reject']
    attest: bool = False


def router(app, db, editor):
    routes = APIRouter(prefix='/v1/admin/opening-module-imports/{version_id}/editorial-proposals')

    def check_role(s, user):
        if not s.get(KnowledgeEditor, user['id']):
            raise KnowledgeError('Redaktionsberechtigung erforderlich.', 403)

    def find(s, base, proposal_id, *, locked=False):
        query = select(EditorialProposal).where(EditorialProposal.id == proposal_id,
                                               EditorialProposal.base_version_id == base.id)
        proposal = s.scalar(query.with_for_update() if locked else query)
        if proposal is None:
            raise KnowledgeError('Vorschlag nicht gefunden.', 404)
        return proposal

    @routes.get('')
    def overview(version_id: str, user=Depends(editor)):
        with db.transaction() as s:
            base = editorial.version(s, version_id)
            improved = editorial.successor(s, base.id)
            lineage = s.scalar(select(EditorialProposal).where(EditorialProposal.result_version_id == base.id))
            previous = s.get(OpeningModuleVersion, lineage.base_version_id) if lineage else None
            proposals = s.scalars(select(EditorialProposal).where(EditorialProposal.base_version_id == base.id)
                                  .order_by(EditorialProposal.created_at.desc(), EditorialProposal.id).limit(40))
            items = [dict(id=row.id, status=row.status, revision=row.revision,
                          rationale=row.change.get('rationale'), origin=row.context['origin'],
                          result_version_id=row.result_version_id) for row in proposals]
            return dict(chapters=editorial.chapters(base), proposals=items, model_available=bool(model.configured_model()),
                        successor=version_json(s.get(OpeningModuleVersion, improved.result_version_id)) if improved else None,
                        previous=version_json(previous) if previous else None,
                        previous_event=lineage.history[-1] if lineage else None,
                        can_restore=bool(previous and not improved))

    @routes.get('/brief')
    def brief(version_id: str, chapter_id: Identifier, topic: editorial.GuideTopic, mechanism_id: Identifier,
              user=Depends(editor)):
        with db.transaction() as s:
            target = editorial.Target(chapter_id=chapter_id, topic=topic, mechanism_id=mechanism_id)
            return editorial.prepare(s, editorial.writable_version(s, version_id), target)

    @routes.post('')
    def manual(version_id: str, body: ManualProposal, user=Depends(editor)):
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.writable_version(s, version_id)
            target = editorial.Target.model_validate(body.model_dump(exclude={'change'}))
            brief = editorial.prepare(s, base, target)
            return editorial.proposal_json(s, editorial.create(s, base, brief, body.change, user['id'], {'provider': 'manual'}))

    @routes.post('/generate')
    def generate(version_id: str, body: editorial.Target, user=Depends(editor)):
        with db.transaction() as s:
            base = editorial.writable_version(s, version_id)
            brief = editorial.prepare(s, base, body)
        response, origin = model.propose(dict(brief, output_schema=editorial.Change.model_json_schema()))
        try:
            change = editorial.Change.model_validate_json(response)
        except ValidationError:
            raise KnowledgeError('Der KI-Vorschlag entspricht nicht dem redaktionellen Format.', 422) from None
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.writable_version(s, version_id)
            return editorial.proposal_json(s, editorial.create(s, base, brief, change, user['id'], origin))

    @routes.post('/restore')
    def restore(version_id: str, body: NoteInput, user=Depends(editor)):
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.version(s, version_id)
            return version_json(editorial.restore(s, base, user['id'], body.note))

    @routes.get('/{proposal_id}')
    def detail(version_id: str, proposal_id: str, user=Depends(editor)):
        with db.transaction() as s:
            return editorial.proposal_json(s, find(s, editorial.version(s, version_id), proposal_id))

    @routes.put('/{proposal_id}')
    def edit(version_id: str, proposal_id: str, body: EditInput, user=Depends(editor)):
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.writable_version(s, version_id)
            row = find(s, base, proposal_id, locked=True)
            editorial.revise(base, row, body.change, body.revision, user['id'], body.note)
            return editorial.proposal_json(s, row)

    @routes.post('/{proposal_id}/validate')
    def validate(version_id: str, proposal_id: str, body: RevisionInput, user=Depends(editor)):
        with db.transaction() as s:
            base = editorial.writable_version(s, version_id)
            row = find(s, base, proposal_id)
            editorial.pending(row, body.revision)
            _, exercises = editorial.course_package(base, row, editorial.Change.model_validate(row.change))
        try:
            evidence = editorial.engine_checks(exercises, app.state.training_engine_factory)
        except EngineError as error:
            raise KnowledgeError(error.message, 503) from None
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.writable_version(s, version_id)
            row = find(s, base, proposal_id, locked=True)
            editorial.pending(row, body.revision)
            row.validation = dict(evidence, revision=body.revision)
            note = 'Prüfung abgeschlossen.' if evidence['status'] == 'passed' else 'Zugprüfung fehlgeschlagen.'
            editorial.record(row, 'validated', user['id'], note, validation=row.validation)
            return editorial.proposal_json(s, row)

    @routes.post('/{proposal_id}/decision')
    def decision(version_id: str, proposal_id: str, body: DecisionInput, user=Depends(editor)):
        with db.transaction(immediate=True) as s:
            check_role(s, user)
            base = editorial.writable_version(s, version_id)
            row = find(s, base, proposal_id, locked=True)
            if body.action == 'approve':
                editorial.approve(s, base, row, body.revision, user['id'], body.note, body.attest)
            else:
                editorial.pending(row, body.revision)
                row.status = 'rejected'
                editorial.record(row, 'rejected', user['id'], body.note)
            return editorial.proposal_json(s, row)

    return routes
