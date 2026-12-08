"""Private course completion means worked through, not demonstrated mastery."""
import time
from sqlalchemy import select
from .db import ModuleLearningProgress, ModuleLearningSession, ModuleLearningAttempt, ModuleExercise, OpeningModuleVersion
from .knowledge import available, KnowledgeError, version_json


def touch(s, user_id, version_id, path_id=None, ply=None):
    version = available(s, version_id)
    row = s.get(ModuleLearningProgress, (user_id, version_id))
    if row is None:
        row = ModuleLearningProgress(user_id=user_id, version_id=version_id, state={})
        s.add(row)
    if path_id is not None:
        path = version.compiled['paths'].get(path_id)
        if not path or path['role']=='exercise' or ply is None or not 0 <= ply <= len(path['steps']):
            raise KnowledgeError('Unbekannter öffentlicher Lernpfad oder Halbzug.')
        reached = dict(row.state.get('reached', {}))
        reached[path_id] = max(reached.get(path_id, 0), ply)
        row.state = dict(row.state, reached=reached, path_id=path_id, ply=ply)
    row.updated_at = time.time()
    s.flush()
    return row


def summary(s, row):
    version = s.get(OpeningModuleVersion, row.version_id)
    paths = version.compiled['paths']
    chapters = [ch for ch in version.payload['chapters'] if any(paths[pid]['role'] != 'exercise' for pid in ch['path_ids'])]
    reached = row.state.get('reached', {})
    done = [ch['id'] for ch in chapters if any(pid in reached and reached[pid] >= len(paths[pid]['steps'])
        for pid in ch['path_ids'] if paths[pid]['role'] != 'exercise')]
    attempts = set(s.scalars(select(ModuleLearningAttempt.exercise_id).join(ModuleLearningSession).where(
        ModuleLearningSession.user_id == row.user_id, ModuleLearningSession.version_id == row.version_id)))
    total_tasks = len(version.compiled['exercises'])
    total, completed = len(chapters)+total_tasks, len(done)+len(attempts)
    percent = int(100 * completed / total) if total else 0
    session = s.get(ModuleLearningSession, row.state.get('session_id')) if row.state.get('session_id') else None
    session_done = set(s.scalars(select(ModuleLearningAttempt.exercise_id).where(
        ModuleLearningAttempt.session_id == session.id))) if session else set()
    resume_session = session.id if session and len(session_done)<total_tasks else None
    path_id, ply = row.state.get('path_id'), row.state.get('ply', 0)
    if not resume_session and not path_id:
        pending = next((ch for ch in chapters if ch['id'] not in done), chapters[0] if chapters else None)
        path_id = pending['path_ids'][0] if pending else None
    return dict(module=version_json(version), percent=percent, completed=completed, total=total,
        chapters_completed=len(done), chapters_total=len(chapters), exercises_completed=len(attempts), exercises_total=total_tasks,
        path_id=path_id, ply=ply, session_id=resume_session, updated_at=row.updated_at,
        basis='Ein Lernpfad bis zum Ende je Kapitel und alle Übungen bearbeitet; kein Nachweis der Beherrschung.')


def active(s, user_id):
    rows = s.scalars(select(ModuleLearningProgress).join(OpeningModuleVersion).where(
        ModuleLearningProgress.user_id==user_id, OpeningModuleVersion.status=='published').order_by(ModuleLearningProgress.updated_at.desc()))
    items, seen = [], set()
    for row in rows:
        item = summary(s, row)
        module_id = item['module']['module_id']
        if module_id in seen: continue
        seen.add(module_id)
        if item['percent'] < 100: items.append(item)
    return items
