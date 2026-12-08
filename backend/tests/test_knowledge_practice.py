import chess
import pytest
from sqlalchemy import select

from app.db import ModuleLearningAttempt, ModuleLearningProgress, ModuleLearningSession, OpeningModuleVersion
from app.knowledge import KnowledgeError, board_from_context, compile_package, validation_passed
from app.knowledge_practice import FORMATS, answer_exercise, practice_engine_cases
from scripts.prepare_damengambit_ap08 import build_ap08_draft
from scripts.prepare_damengambit_ap09 import build_ap09_draft
from tests.test_knowledge import grant


@pytest.fixture(scope='module')
def draft():
    return build_ap09_draft()


@pytest.fixture(scope='module')
def tasks(draft):
    return compile_package(draft)['practice_exercises']


@pytest.fixture
def version(client, db, draft):
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    assert response.json()['has_strategy_practice']
    return response.json()['id']


def test_practice_keeps_the_existing_course_and_covers_all_types(draft, tasks):
    before = compile_package(build_ap08_draft())
    after = compile_package(draft)
    assert {key: after[key] for key in before if key != 'strategy'} == {
        key: value for key, value in before.items() if key != 'strategy'}
    assert after['strategy']['reference_facts'] == before['strategy']['reference_facts']
    assert len(tasks) == 24
    assert {task['kind'] for task in tasks.values()} == set(FORMATS)
    assert all(task['sources'] and task['mechanisms'] for task in tasks.values())


def test_legacy_or_incomplete_validation_does_not_clear_strategy_review(tasks):
    row = OpeningModuleVersion(payload={'strategy': {}}, compiled={'practice_exercises': tasks},
                               content_hash='current', validation={'passed': True})
    assert not validation_passed(row)
    cases = {key for key, _, _ in practice_engine_cases(tasks)}
    assert {'SE08:0:f8e7', 'SE08:0:b8d7', 'SE15:2:a3h3', 'SE23:0:c7c5', 'SE24:0:e3e4'} <= cases
    checks = {key: {'budgets': [100_000, 500_000], 'cp_losses': [0, 0]} for key in cases}
    row.validation.update(content_hash='current', strategy_policy='strategy-practice-v1',
                          strategy_checks=checks)
    assert validation_passed(row)
    assert not validation_passed(OpeningModuleVersion(payload=row.payload, compiled=row.compiled,
        content_hash='different', validation=row.validation))
    checks.pop('SE15:2:a3h3')
    assert not validation_passed(row)


def test_transfer_positions_and_held_content_are_enforced(draft):
    modified = draft.model_copy(deep=True)
    by_id = {exercise.id: exercise for exercise in modified.strategy.practice_exercises}
    # The same continuation cannot be counted twice, even if the task ID changes.
    duplicate = by_id['SE10'].model_copy(update={'id': 'SE90'})
    modified.strategy.practice_exercises.append(duplicate)
    with pytest.raises(KnowledgeError, match='bereits im Kursmaterial'):
        compile_package(modified)
    modified.strategy.practice_exercises.pop()
    by_id['SE10'].continuation_uci = ['a7a6', 'a7a5']
    with pytest.raises(KnowledgeError, match='Strategieentwurf'):
        compile_package(modified)

    modified = draft.model_copy(deep=True)
    candidate = next(item for item in modified.strategy.candidates if item.id == 'UE038')
    candidate.editorial_hold = 'Fachprüfung ausstehend'
    with pytest.raises(KnowledgeError, match='Kandidat UE038'):
        compile_package(modified)


@pytest.mark.parametrize('task_id,selection,outcome', [
    ('SE01', 'queenside', 'accepted'), ('SE01', 'center', 'rejected'),
    ('SE03', 'c6', 'accepted'), ('SE09', 'g5f6', 'accepted'), ('SE09', 'g5d8', 'rejected'),
    ('SE06', 'R004', 'accepted'), ('SE06', 'R029', 'rejected'), ('SE07', 'b5', 'accepted'),
    ('SE18', 'A', 'accepted'), ('SE18', 'D', 'accepted'), ('SE18', 'B', 'rejected'),
    ('SE22', 'A', 'accepted'), ('SE08', 'f8e7', 'accepted'), ('SE08', 'b8d7', 'accepted'),
    ('SE14', 'c7c5', 'accepted'), ('SE21', 'f2e3', 'accepted'),
])
def test_practice_assesses_answers_with_feedback(tasks, task_id, selection, outcome):
    result = answer_exercise(tasks[task_id], selection, [], None)
    assert result['outcome'] == outcome
    assert result['solutions'] and result['explanation'] and result['sources']


def test_scripted_replies_are_validated_and_solution_is_delayed(tasks):
    task = tasks['SE15']
    first = answer_exercise(task, 'a1a3', [], None)
    assert first['outcome'] == 'continue'
    assert first['history'] == ['a1a3', 'c8b7']
    assert {'explanation', 'solutions', 'line'}.isdisjoint(first)
    with pytest.raises(KnowledgeError, match='Zugverlauf'):
        answer_exercise(task, 'a3h3', ['a1a3', 'd5f6'], None)
    result = answer_exercise(task, 'a3h3', first['history'], None)
    assert result['outcome'] == 'accepted'
    assert [step['san'] for step in result['line']] == ['Ra3', 'Bb7', 'Rh3', 'Nf6']
    assert result['fen'] == result['line'][-1]['fen_after']


def test_sparring_receives_the_replayed_history_and_plays_reply(tasks):
    boards = []

    class Engine:
        def evaluate(self, board, *_):
            boards.append(board.copy())
            return {'pv': [{'uci': min(board.legal_moves, key=chess.Move.uci).uci()}]}

        def close(self):
            pass

    task = tasks['SE23']
    history = []
    move = 'c7c5'
    for _ in range(3):
        response = answer_exercise(task, move, history, Engine)
        history = response['history']
        move = next(iter(response['legal_moves']))
    assert response['outcome'] == 'completed' and response['goal_reached']
    assert len(response['line']) == 6 and len(boards) == 3
    assert boards[-1].move_stack[:-1] == board_from_context(task['context']).move_stack + [
        chess.Move.from_uci(uci) for uci in history[:-2]]


def test_preview_is_editor_only_and_exercises_do_not_touch_progress(client, db, version):
    path = f'/v1/admin/opening-module-imports/{version}/strategy-practice'
    preview = client.get(path)
    assert preview.status_code == 200
    assert len(preview.json()['items']) == 24
    assert {'answer', 'sources', 'hint', 'explanation', 'context'}.isdisjoint(preview.json()['items'][0])
    assert client.get(path + '/SE01/hint').json()['text']
    assert dict(from_square='c5', to_square='d4', kind='threat') in (
        client.post(path + '/SE12/threats', json={}).json()['arrows'])
    assert client.post(path + '/SE08/answer', json={'selection': 'b8d7'}).json()['outcome'] == 'accepted'
    assert client.post(path + '/SE08/answer', json={'selection': 'g7g4'}).status_code == 422
    assert client.post(path + '/SE01/answer', json={'selection': 'center', 'history': ['h7h6']}).status_code == 422
    with db.transaction() as s:
        for record in (ModuleLearningSession, ModuleLearningProgress, ModuleLearningAttempt):
            assert s.scalar(select(record)) is None
    published = f'/v1/opening-modules/{version}/strategy-practice'
    assert client.get(published).status_code == 404
    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json=dict(username='practice_reader',
        password='ein-langes-testpasswort')).status_code == 201
    assert client.get(path).status_code == 403
    assert client.post(path + '/SE01/position-analysis', json={}).status_code == 403

    # Exercise the public route's published-version gate without approving any draft.
    with db.transaction() as s:
        s.get(OpeningModuleVersion, version).status = 'published'
    assert client.get(published).status_code == 200
    assert client.post(published + '/SE01/answer', json={'selection': 'queenside'}).json()['outcome'] == 'accepted'
