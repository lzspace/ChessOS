"""Local editorial release with explicit review provenance and real worker gates."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from sqlalchemy import select

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'backend'))
from app.db import Database, User, KnowledgeEditor, OpeningModuleVersion, ModuleValidationJob, identifier
from app.engine import Stockfish
from app.knowledge import KnowledgeError, ingest, transition, validation_passed, version_json
from app.knowledge_worker import validate_run


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('--editor',required=True)
    parser.add_argument('--review',type=Path,required=True)
    parser.add_argument('--review-kind',choices=['human_editorial','ai_assisted_editorial_pilot'],required=True)
    parser.add_argument('--cache-state',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    raw=json.loads(args.package.read_text())
    source_db=Database('sqlite:///'+str(args.cache_state.resolve()))
    with source_db.transaction() as s:
        source=s.scalar(select(OpeningModuleVersion).where(OpeningModuleVersion.module_id==raw['module']['id'],
            OpeningModuleVersion.content_version==raw['module']['version'],OpeningModuleVersion.status=='validated'))
        if not source or not validation_passed(source):
            raise KnowledgeError('Keine tatsächlich validierte Inhaltsversion in der lokalen Worker-Datenbank.')
        validation, source_hash=source.validation, source.content_hash
    source_db.engine.dispose()
    review=args.review.read_text()
    if not review.strip(): raise KnowledgeError('Ein tatsächlicher Reviewvermerk ist erforderlich.')
    review_hash=hashlib.sha256(args.review.read_bytes()).hexdigest()
    if raw.get('strategy') and raw['strategy']['artifacts'].get(args.review.name)!=review_hash:
        raise KnowledgeError('Reviewvermerk stimmt nicht mit der geprüften Strategieversion überein.')
    if raw.get('coverage',{}).get('review_kind') != args.review_kind:
        raise KnowledgeError('Prüfart muss mit der sichtbaren Inhaltsfassung übereinstimmen.')
    db=Database()
    reservation=None
    with db.transaction(immediate=True) as s:
        editor=s.scalar(select(User).where(User.username==args.editor))
        if not editor or not s.get(KnowledgeEditor,editor.id):
            raise KnowledgeError('Lokale Redaktionsberechtigung fehlt.',403)
        row=ingest(s,raw,editor.id)
        if row.content_hash!=source_hash: raise KnowledgeError('Inhalt stimmt nicht mit der geprüften Version überein.')
        if row.status=='withdrawn':
            raise KnowledgeError('Zurückgezogene Version benötigt eine neue Inhaltsversion.')
        if row.status=='draft':
            transition(s,row,'researched',editor.id,'Quellen-/Transkriptabgleich und Importfassung vollständig dokumentiert.',attest=True)
        if row.status in ('researched','needs_revision'):
            row.validation=dict(row.validation,engine=validation['engine'],search_cache=validation.get('search_cache',{}),
                reused_searches_from=dict(content_hash=source_hash,origin='locally_executed_worker_database'))
            transition(s,row,'validate',editor.id,'Freigabekriterien mit passenden lokalen Engine-Suchnachweisen erneut berechnen.')
            s.flush()
            job=s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.version_id==row.id))
            if job.status=='running' and job.lease_until>time.time():
                raise KnowledgeError('Für diese Version läuft bereits ein Prüfauftrag.')
            # Reserve atomically so a previously started development worker cannot
            # take this job with older application code during the local rollout.
            job.status,job.lease_token,job.lease_until,job.attempts='running',identifier(),time.time()+90,job.attempts+1
            reservation=(job.id,job.lease_token)
        version_id,editor_id=row.id,editor.id
    if reservation:
        job_id,token=reservation
        engine=Stockfish()
        try:
            validate_run(db,engine,job_id,token)
        except Exception as error:
            with db.transaction(immediate=True) as s:
                job=s.get(ModuleValidationJob,job_id)
                if job.lease_token==token and job.status=='running':
                    job.status,job.message='failed',str(error)
                    row=s.get(OpeningModuleVersion,version_id)
                    if row.status!='withdrawn': row.status='needs_revision'
            raise
        finally:
            engine.close()
    with db.transaction(immediate=True) as s:
        row=s.get(OpeningModuleVersion,version_id)
        note=f"Prüfart: {args.review_kind}; Vermerk: {args.review.name}; SHA-256 {review_hash}. Kein unabhängiges menschliches Review behauptet." if args.review_kind=='ai_assisted_editorial_pilot' else f'Menschliches Redaktionsreview: {args.review.name}.'
        if row.status=='validated':
            transition(s,row,'reviewed',editor_id,note,attest=True)
        if row.status=='reviewed':
            transition(s,row,'published',editor_id,'Begrenzte Pilotfassung gemäß Finalisierungsauftrag; Umfangsgrenzen und Prüfart ausgewiesen.')
        if row.status!='published': raise KnowledgeError('Freigabe konnte nicht abgeschlossen werden.')
        report=dict(version_json(row),independent_human_review=False if args.review_kind=='ai_assisted_editorial_pilot' else None,
            audit=row.audit,validation=row.validation,review_record=args.review.name)
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(version_json(row),ensure_ascii=False))
    db.engine.dispose()


if __name__=='__main__':
    main()
