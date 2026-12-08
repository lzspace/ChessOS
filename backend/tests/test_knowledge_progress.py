from tests.test_knowledge_choices import setup
from app.db import ModuleLearningProgress, ModuleExercise


def test_progress_resumes_and_completed_course_disappears(client, db):
    session = setup(client, db)
    version = session['version_id']
    progress = client.get('/v1/learning-progress').json()['items']
    assert len(progress) == 1 and progress[0]['percent'] == 0
    assert progress[0]['session_id'] == session['id']
    course = client.get(f'/v1/opening-modules/{version}/chapters').json()
    for path in course['paths']:
        saved = client.put(f'/v1/opening-modules/{version}/progress', json=dict(path_id=path['id'], ply=len(path['steps'])))
        assert saved.status_code == 200, saved.text
    for item in session['items']:
        task = item['task']
        answer = dict(exercise_id=task['id'], request_id=task['local_id'])
        if task['exercise_type']=='single_choice': answer['selected_options']=['A']
        elif task['exercise_type']=='multiple_choice': answer['selected_options']=['A','C']
        else:
            with db.transaction() as s:
                answer['move']=s.get(ModuleExercise,task['id']).data['solutions'][0]
        response = client.post(f'/v1/learning-sessions/{session["id"]}/attempts', json=answer)
        assert response.status_code == 200, response.text
    assert client.get('/v1/learning-progress').json()['items'] == []
    with db.transaction() as s:
        assert s.query(ModuleLearningProgress).count()==1  # History is retained.


def test_progress_is_private_and_rejects_bad_cursor(client, db):
    session = setup(client, db)
    version = session['version_id']
    assert client.put(f'/v1/opening-modules/{version}/progress', json=dict(path_id='missing', ply=0)).status_code==422
    client.post('/v1/auth/logout')
    client.post('/v1/auth/register',json=dict(username='progress_other', password='ein-langes-testpasswort'))
    assert client.get('/v1/learning-progress').json()['items']==[]
    assert client.get('/v1/learning-sessions/'+session['id']).status_code==404
