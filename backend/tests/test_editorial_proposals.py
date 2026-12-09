"""AP12 editorial isolation, audited approvals, restoration and evidence boundaries."""
from datetime import datetime
import json

import httpx
import pytest
from sqlalchemy import select

from app import editorial_model, editorial_signals
from app.analysis import source_hash
from app.db import (AnalysisRun, EditorialProposal, Game, LearningEvidenceSnapshot, OpeningModuleVersion,
                    Profile, StrategyPracticeAttempt, User)
from app.knowledge_competencies import exercise_dimensions
from app.personal_strategy import decision_rules
from scripts.prepare_damengambit_ap09 import build_ap09_draft
from tests.test_knowledge import grant

TARGET = dict(chapter_id='CH06', topic='counterplay', mechanism_id='M16')
PASSAGE = 'passage-e4468810fbf8c079b8017084'
SOURCE = dict(title='Zusätzlicher Testkommentar', author='Redaktion', locator='Ausgabe A',
              anchor='S. 18', observation='Das Bauernschach auf f2 ist ein Zwischenzug.')


def change(**updates):
    return dict(dict(rationale='Das gegnerische Zwischenschach als Entscheidungsmerkmal herausarbeiten.',
        text='Prüfe zuerst den Bauern e3. Nach Bxb4 droht …exf2+; fxe3 entfernt den Bauern.',
        passage_ids=[PASSAGE], exercises=[], source_comparison=None), **updates)


def move_exercise(uci='f2e3'):
    return dict(reference_id='R021', objective_id='O07', kind='prophylaxis', prompt='Entferne den Bauern e3.',
                hint='Prüfe zuerst das drohende Schach.', explanation='fxe3 beseitigt das Bauernschach.',
                answer=dict(format='move', moves=[dict(uci=uci, feedback='Der Bauer e3 wird entfernt.')]))


@pytest.fixture(scope='module')
def draft():
    return build_ap09_draft()


@pytest.fixture
def imported(client, db, draft):
    grant(client, db)
    response = client.post('/v1/admin/opening-module-imports', json=draft.model_dump(mode='json'))
    assert response.status_code == 200, response.text
    return response.json()['id']


def path(version):
    return f'/v1/admin/opening-module-imports/{version}/editorial-proposals'


def submit(client, version, proposal=None, **target):
    response = client.post(path(version), json={**TARGET, **target, 'change': proposal or change()})
    assert response.status_code == 200, response.text
    return response.json()


def decide(client, version, row, action='approve', attest=True):
    return client.post(path(version) + '/' + row['id'] + '/decision',
                       json=dict(revision=row['revision'], note='Fachlich dokumentierte Entscheidung.',
                                 attest=attest, action=action))


def test_ai_edits_require_approval_and_rollback_preserves_every_version(client, db, imported, monkeypatch):
    captured = []
    output = change(passage_ids=[PASSAGE, 'ADDITIONAL'], source_comparison='Die zusätzliche Fundstelle bestätigt das Zwischenschach.')

    def fake_ai(brief):
        captured.append(brief)
        return json.dumps(output), {'provider': 'openai', 'model': 'fixture-model'}

    monkeypatch.setattr(editorial_model, 'propose', fake_ai)
    response = client.post(path(imported) + '/generate', json={**TARGET, 'source_note': SOURCE})
    assert response.status_code == 200, response.text
    proposal = response.json()
    assert proposal['status'] == 'pending' and proposal['revision'] == 1
    assert captured[0]['sources'][-1]['note'] == SOURCE
    with db.transaction() as s:
        old = s.get(OpeningModuleVersion, imported)
        assert old.status == 'draft'
        assert len(list(s.scalars(select(OpeningModuleVersion)))) == 1
        assert 'Zusätzlicher Testkommentar' not in json.dumps(old.payload)

    edited = dict(output, text=output['text'] + ' Anschließend kannst du den Läuferzug neu beurteilen.')
    response = client.put(path(imported) + '/' + proposal['id'], json=dict(
        revision=proposal['revision'], note='Eigene redaktionelle Präzisierung.', change=edited))
    assert response.status_code == 200, response.text
    current = response.json()
    assert current['revision'] == 2
    assert current['history'][0]['change'] == output
    assert decide(client, imported, proposal).status_code == 409
    assert decide(client, imported, current, attest=False).status_code == 409

    response = decide(client, imported, current)
    assert response.status_code == 200, response.text
    accepted = response.json()
    newer_id = accepted['result']['id']
    assert accepted['result']['status'] == 'draft'
    assert accepted['status'] == 'approved'
    assert accepted['history'][-1]['result_content_hash'] == accepted['result']['content_hash']
    overview = client.get(path(newer_id)).json()
    assert overview['previous']['id'] == imported and overview['can_restore']
    assert client.get('/v1/opening-modules/' + newer_id + '/chapters').status_code == 404

    restored = client.post(path(newer_id) + '/restore', json={'note': 'Vorgängerfassung wieder aufnehmen.'})
    assert restored.status_code == 200, restored.text
    with db.transaction() as s:
        original = s.get(OpeningModuleVersion, imported)
        improved = s.get(OpeningModuleVersion, newer_id)
        reverted = s.get(OpeningModuleVersion, restored.json()['id'])
        assert original.status == improved.status == reverted.status == 'draft'
        lesson = next(row for row in improved.compiled['chapter_guides']['CH06']['sections']
                      if row['topic'] == 'counterplay')
        assert lesson['text'] == edited['text']
        assert any(source['title'] == SOURCE['title'] for source in lesson['sources'])
        assert reverted.compiled['chapter_guides'] == original.compiled['chapter_guides']
        assert reverted.compiled['practice_exercises'] == original.compiled['practice_exercises']
        assert exercise_dimensions(reverted, reverted.compiled['practice_exercises']['SE21']) == ('counterplay', 'threat_recognition')
        assert reverted.audit[-1]['base_version_id'] == improved.id
    assert client.post(path(newer_id) + '/restore', json={'note': 'Doppelte Wiederherstellung'}).status_code == 409


def test_rejection_and_sibling_conflict_leave_only_one_new_version(client, db, imported):
    first, second, third = [submit(client, imported) for _ in range(3)]
    result = decide(client, imported, third, 'reject')
    assert result.status_code == 200 and result.json()['status'] == 'rejected'
    assert decide(client, imported, third).status_code == 409
    assert decide(client, imported, first).status_code == 200
    assert decide(client, imported, second).status_code == 409
    with db.transaction() as s:
        assert len(list(s.scalars(select(OpeningModuleVersion)))) == 2


def test_move_validation_bound_to_review_revision(client, db, imported):
    class Engine:
        identity = {'name': 'Stockfish fixture'}

        def evaluate(self, board, budget, _, root=None):
            from app.engine import legal_pv
            import chess
            return dict(score_white={'type': 'cp', 'value': 0}, wdl_white=[20, 960, 20],
                        bound='exact', complete=True, pv=legal_pv(board, [root or chess.Move.from_uci('f2e3')]))

        def close(self):
            pass

    client.app.state.training_engine_factory = Engine
    row = submit(client, imported, change(exercises=[move_exercise()]))
    route = path(imported) + '/' + row['id']
    assert row['validation']['status'] == 'engine_required'
    assert decide(client, imported, row).status_code == 409
    first_report = client.post(route + '/validate', json={'revision': 1}).json()['validation']
    assert first_report['status'] == 'passed'
    with db.transaction() as s:
        saved = s.get(EditorialProposal, row['id'])
        saved.validation = {key: value for key, value in saved.validation.items() if key != 'policy'}
    assert not client.get(route).json()['review_ready']
    assert decide(client, imported, row).status_code == 409
    edited = client.put(route, json=dict(revision=1, note='Hinweis präzisiert.',
        change=change(exercises=[dict(move_exercise(), hint='Suche einen Bauernschlag auf e3.')]))).json()
    assert edited['validation']['status'] == 'engine_required'
    assert decide(client, imported, edited).status_code == 409
    validated = client.post(route + '/validate', json={'revision': 2}).json()
    assert validated['review_ready']
    report = validated['validation']
    assert report['engine']['name'] == 'Stockfish fixture'
    assert all(check['san'] == 'fxe3' and check['passed'] for check in report['checks'])
    approved = decide(client, imported, edited).json()
    assert next(event['validation'] for event in approved['history']
                if event['action'] == 'validated' and event['revision'] == 1) == first_report
    confirmation = approved['history'][-1]
    assert confirmation['attested'] and confirmation['revision'] == 2 and confirmation['validation'] == report
    with db.transaction() as s:
        updated = s.get(OpeningModuleVersion, approved['result']['id'])
        assert len(updated.compiled['practice_exercises']) == 25
        assert any(task['prompt'] == 'Entferne den Bauern e3.' for task in updated.compiled['practice_exercises'].values())


def test_saturated_wdl_does_not_clear_a_missed_mate(client, imported):
    class Engine:
        identity = {'name': 'Stockfish fixture'}

        def evaluate(self, board, budget, _, root=None):
            import chess
            from app.engine import legal_pv

            score = {'type': 'cp', 'value': 950} if root else {'type': 'mate', 'value': 3, 'winner': 'white'}
            return dict(score_white=score, wdl_white=[1000, 0, 0], bound='exact', complete=True,
                        pv=legal_pv(board, [root or chess.Move.from_uci('f2e3')]))

        def close(self):
            pass

    client.app.state.training_engine_factory = Engine
    proposal = submit(client, imported, change(exercises=[move_exercise('d2b4')]))
    response = client.post(path(imported) + '/' + proposal['id'] + '/validate', json={'revision': 1})
    assert response.status_code == 200, response.text
    report = response.json()['validation']
    assert report['status'] == 'failed'
    assert {check['budget'] for check in report['checks']} == {100_000, 500_000}
    for check in report['checks']:
        assert check['expected_loss'] == 0
        assert 'missed_mate' in check['reason_codes'] and not check['passed']
    assert decide(client, imported, proposal).status_code == 409


@pytest.mark.parametrize('bad_change', [change(passage_ids=['invented']), change(exercises=[move_exercise('e2e4')])])
def test_unverifiable_model_content_cannot_be_saved(client, db, imported, monkeypatch, bad_change):
    monkeypatch.setattr(editorial_model, 'propose', lambda _: (json.dumps(bad_change), {'provider': 'openai'}))
    result = client.post(path(imported) + '/generate', json=TARGET)
    assert result.status_code == 422, result.text
    with db.transaction() as s:
        assert s.scalar(select(EditorialProposal)) is None


def test_no_provider_and_non_editor_paths(client, imported, monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    assert client.post(path(imported) + '/generate', json=TARGET).status_code == 503
    row = submit(client, imported)
    client.post('/v1/auth/logout')
    assert client.post('/v1/auth/register', json={'username': 'learner_ap12', 'password': 'ein-langes-passwort'}).status_code == 201
    assert client.get(path(imported)).status_code == 403
    assert decide(client, imported, row).status_code == 403
    assert client.post(path(imported) + '/restore', json={'note': 'Unzulässige Änderung'}).status_code == 403


def test_provider_sends_json_without_storage_and_parses_output(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY', 'dummy-secret')
    monkeypatch.setenv('CHESSOS_EDITORIAL_MODEL', 'fixture-model')
    real_client = httpx.Client

    def serve(request):
        assert str(request.url) == editorial_model.URL
        body = json.loads(request.content)
        assert body['store'] is False
        assert body['model'] == 'fixture-model'
        assert json.loads(body['input']) == {'public_board': 'R021'}
        return httpx.Response(200, json=dict(status='completed', model='fixture-model',
            output=[dict(type='message', content=[dict(type='output_text', text=json.dumps(change()))])]))

    monkeypatch.setattr(editorial_model.httpx, 'Client',
                        lambda **options: real_client(transport=httpx.MockTransport(serve), **options))
    result, origin = editorial_model.propose({'public_board': 'R021'})
    assert json.loads(result) == change()
    assert origin == {'provider': 'openai', 'model': 'fixture-model'}


def test_group_signals_suppress_small_cohorts_and_stale_or_preview_evidence(db, imported):
    now = datetime.fromisoformat('2026-12-08T12:00:00+00:00').timestamp()
    with db.transaction() as s:
        base = s.get(OpeningModuleVersion, imported)
        for index in range(4):
            user = User(username=f'private_{index}', password_hash='unused')
            s.add(user)
            s.flush()
            profile = Profile(user_id=user.id, username=f'hidden_{index}')
            s.add(profile)
            s.flush()
            game = Game(user_id=user.id, profile_id=profile.id, provider_game_id=f'private-game-{index}',
                        identity_source='provider_id', pgn='private-study', white='private player', black='other',
                        color='white', result='0-1', ended_at=int(now)-1, time_class='rapid', time_control='600',
                        parse_status='ok')
            s.add(game)
            s.flush()
            run = AnalysisRun(game_id=game.id, user_id=user.id, source_hash=source_hash(game),
                              configuration_key='current', status='succeeded', policy_version='move-review-v2',
                              policy={}, total_positions=13)
            s.add(run)
            s.flush()
            s.add(StrategyPracticeAttempt(user_id=user.id, version_id=base.id, exercise_id='SE21',
                position_key='marker', preview=index == 3, tracked=True, completed_at=now-2,
                assessment={'outcome': 'rejected', 'assistance': []}, state={}))
            s.add(LearningEvidenceSnapshot(user_id=user.id, version_id=base.id, digest=f'digest-{index}', created_at=now-2,
                data={'strategy': {'preview': index == 3, 'rules_sha': decision_rules()[1], 'findings': [
                    {'game_id': game.id, 'run_id': run.id, 'mechanism_id': 'M16', 'status': 'confirmed_gap'}]},
                    'game_refs': [{'game_id': game.id, 'run_id': run.id, 'source_hash': run.source_hash}]}))
            if index == 0:
                first_game = game
        s.flush()
        result = editorial_signals.summarize(s, base, now)
        assert result['ap10']['M16'] == {'praktiziert': 3, 'fehler_oder_hilfe': 3, 'bis_stufe_2': 3}
        assert result['ap11'] == {'M16': 3}
        assert 'private' not in json.dumps(result) and 'hidden' not in json.dumps(result)

        first_game.pgn = 'corrected-game'
        assert editorial_signals.summarize(s, base, now)['ap11'] == {}
