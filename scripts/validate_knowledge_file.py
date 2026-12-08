"""Run the real release worker in an isolated resumable content database.

No production users, editor privileges or publication states are changed.
Only fresh worker-generated evidence is exported; imported search logs confer
no trust. Human review remains a separate release step.
"""
import argparse
import json
import sys
from pathlib import Path
from sqlalchemy import select

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT/'backend'))
from app.db import Database, User, KnowledgeEditor, OpeningModuleVersion, ModuleValidationJob
from app.knowledge import ingest, transition
from app.knowledge_worker import work_once


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    args.state.parent.mkdir(parents=True,exist_ok=True)
    db=Database('sqlite:///'+str(args.state.resolve()))
    db.create_schema_for_tests()
    with db.transaction(immediate=True) as s:
        actor=s.scalar(select(User).where(User.username=='content-validation'))
        if not actor:
            actor=User(username='content-validation',password_hash='isolated-non-login-actor')
            s.add(actor); s.flush(); s.add(KnowledgeEditor(user_id=actor.id))
        row=ingest(s,json.loads(args.package.read_text()),actor.id)
        if not row.validation.get('engine'):
            previous=s.scalar(select(OpeningModuleVersion).where(OpeningModuleVersion.module_id==row.module_id,
                OpeningModuleVersion.id!=row.id,OpeningModuleVersion.status=='validated').order_by(OpeningModuleVersion.created_at.desc()))
            if previous and previous.validation.get('passed'):
                # Locally executed server checkpoints, never package-supplied
                # validations. Only searches are reused; every gate runs again.
                row.validation=dict(row.validation,engine=previous.validation['engine'],
                    search_cache=previous.validation.get('search_cache',{}),
                    reused_searches_from=dict(version_id=previous.id,content_hash=previous.content_hash))
        if row.status=='draft':
            transition(s,row,'researched',actor.id,'Recherche und Transkriptabgleich ausgeführt; unabhängiges menschliches Review bleibt ausstehend.',attest=True)
        if row.status in ('researched','needs_revision'):
            transition(s,row,'validate',actor.id,'Tatsächliche gepinnte Stockfish-Prüfung in isolierter Inhaltsdatenbank.')
        version_id=row.id
    work_once(db)
    with db.transaction() as s:
        row=s.get(OpeningModuleVersion,version_id)
        job=s.scalar(select(ModuleValidationJob).where(ModuleValidationJob.version_id==version_id))
        report=dict(module_id=row.module_id,version=row.content_version,content_hash=row.content_hash,status=row.status,
            job=dict(status=job.status,message=job.message),validation=row.validation,audit=row.audit,
            human_review='pending',published=False,scope='Real worker evidence in isolated content database; no production import or human attestation.')
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(dict(status=row.status,job=report['job'],searches=len(row.validation.get('search_cache',{})),checks=len(row.validation.get('checks',{}))),ensure_ascii=False))
        success=row.status=='validated'
    db.engine.dispose()
    if not success: raise SystemExit(1)


if __name__=='__main__':
    main()
