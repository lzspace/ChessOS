"""Generate chess-content fixtures for the isolated Vite UI preview (no DB access)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'backend'))
from app.knowledge import compile_package
from app.knowledge_competencies import aggregate as competency_profile
from app.knowledge_schema import DraftPackage
from app.knowledge_learning import public_exercise
from app.knowledge_practice import public_exercise as public_strategy_exercise
from app.personal_lessons import build as build_personal_focus
import time

raw = json.loads((PROJECT / 'backend/data/knowledge/damengambit-0.2.2.json').read_text())
package = DraftPackage.model_validate(raw)
compiled = compile_package(package)
module = dict(id='ui-preview-course', module_id=package.module.id, version=package.module.version,
    title=package.module.title, perspective=package.module.perspective, status='published',
    scope=package.module.scope, exclusions=package.module.exclusions,
    review_kind='ai_assisted_editorial_pilot', content_hash='isolated-preview')
paths = {key: path for key, path in compiled['paths'].items() if path['role'] != 'exercise'}
course = dict(module=module, paths=list(paths.values()), sources=raw['sources'], chapters=[
    dict(chapter, path_ids=[key for key in chapter['path_ids'] if key in paths]) for chapter in raw['chapters']])
tasks = [public_exercise(SimpleNamespace(id='preview-' + key, local_id=key, version_id=module['id'], data=ex))
    for key, ex in compiled['exercises'].items()]
focus = build_personal_focus(SimpleNamespace(payload=raw, compiled=compiled), dict(errors=[], attempts=[], chapter_games={}, unmapped_errors=[]))
focus.update(id='preview-focus', created_at=time.time(), can_open=True, status='proposed', evidence_status='current',
    policy='personal-opening-focus-v1', evidence=dict(captured_at=time.time(), filters=dict(color=None, time_class=None, window_days=90, limit=1000),
    coverage=dict(total_games=0, parsed_games=0, analyzed_games=0, opening_games=0, opening_analyzed_games=0, truncated=False, analysis_status='unknown')))
guided = DraftPackage.model_validate_json((PROJECT / 'backend/data/knowledge/damengambit-0.3.0.json').read_text())
guided_compiled = compile_package(guided)
guided_paths = {key: path for key, path in guided_compiled['paths'].items() if path['role'] != 'exercise'}
guided_module = dict(module, id='ui-guided-course', version=guided.module.version,
    scope=guided.module.scope, has_strategy_practice=True)
guided_course = dict(module=guided_module, paths=list(guided_paths.values()),
    sources=[source.model_dump() for source in guided.sources], chapters=[dict(chapter.model_dump(),
        path_ids=[key for key in chapter.path_ids if key in guided_paths]) for chapter in guided.chapters],
    **{key: guided_compiled[key] for key in ('chapter_guides', 'variant_study', 'study_boards', 'model_game_studies')})
strategy = guided_compiled['practice_exercises']
guided_competencies = competency_profile(
    SimpleNamespace(id=guided_module['id'], content_version=guided.module.version,
                    payload=guided.model_dump(), compiled=guided_compiled), [], False)
out = PROJECT / 'web/tests/.preview-data.json'
out.write_text(json.dumps(dict(module=module, course=course, tasks=tasks,
    answers=compiled['exercises'], focus=focus, guided_course=guided_course,
    guided_tasks=[public_strategy_exercise(task) for task in strategy.values()], guided_competencies=guided_competencies,
    guided_answers=strategy, comparison_answers=guided_compiled['transfer_answers']), ensure_ascii=False) + '\n')
print(f'UI-only preview fixture generated: {len(tasks)} tasks, {len(paths)} public paths. No DB access.')
