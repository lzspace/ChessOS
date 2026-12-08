// Dev-only visual fixture for course, source-task and daily-training layouts.
// Source/daily tasks are UI doubles using a course position, never private games.
// All API requests are answered here, never forwarded.
// Generate .preview-data.json with scripts/prepare_ui_preview.py first.
const nativeFetch = window.fetch.bind(window);
const fixture = await (await nativeFetch('/tests/.preview-data.json')).json();
const results = new Map<string, unknown>();
let savedFocus: typeof fixture.focus | null = null;
const sourceTask = { ...fixture.tasks.find((row: { local_id: string }) => row.local_id === 'X02'),
  id: 'preview-source', origin: 'game_task', game_id: 'ui-only-game' };
const daily = () => ({ id: 'preview-daily', local_date: '2026-12-01', timezone: 'Europe/Berlin',
  budget_seconds: 120, spent_seconds: 0, status: 'active', completed: results.has(sourceTask.id) ? 1 : 0,
  skipped: 0, total: 1, items: [{ id: 'preview-daily-item', status: results.has(sourceTask.id) ? 'completed' : 'pending', task: sourceTask }] });
const session = () => ({ id: 'preview-session', version_id: fixture.module.id,
  content_status: 'published', completed: fixture.tasks.filter((task: { id: string }) => results.has(task.id)).length, total: fixture.tasks.length,
  items: fixture.tasks.map((task: { id: string }) => results.has(task.id)
    ? { exercise_id: task.id, status: 'completed', result: results.get(task.id) }
    : { exercise_id: task.id, status: 'pending', task }) });
window.fetch = async (input, init) => {
  const url = new URL(typeof input === 'string' ? input : input instanceof URL ? input.href : input.url, location.href);
  if (!url.pathname.startsWith('/v1/')) return nativeFetch(input, init);
  const path = url.pathname.slice(3);
  let body: unknown;
  if (path === '/auth/session') body = { id: 'ui-only', username: 'Vorschau' };
  else if (path === '/personal-lesson-plans' && init?.method === 'POST') {
    const request = JSON.parse(String(init.body));
    savedFocus = { ...fixture.focus, evidence: { ...fixture.focus.evidence, filters: { ...fixture.focus.evidence.filters, color: request.color, time_class: request.time_class } } };
    body = { id: fixture.focus.id };
  }
  else if (path === '/personal-lesson-plans') body = { items: savedFocus ? [{ id: savedFocus.id }] : [] };
  else if (path === '/personal-lesson-plans/preview-focus' && savedFocus) body = savedFocus;
  else if (path === '/training/tasks') body = { items: [sourceTask] };
  else if (path === '/study/current') body = { session: daily() };
  else if (path === '/study/sessions/preview-daily') body = daily();
  else if (path === '/study/items/preview-daily-item/begin') body = { task: sourceTask };
  else if (path === '/learning-progress') body = { items: [] };
  else if (path.endsWith('/progress')) body = { percent: 0 };
  else if (path.endsWith('/retry')) body = { session_id: 'preview-session' };
  else if (path === '/profiles') body = [];
  else if (path === '/opening-modules') body = { items: [fixture.module] };
  else if (path === '/opening-modules/editor-access') body = { editor: false };
  else if (path === '/learning-recommendations') body = { items: [], research_needs: [] };
  else if (path.endsWith('/chapters')) body = fixture.course;
  else if (path === '/learning-sessions' || path === '/learning-sessions/preview-session') body = session();
  else if (path.endsWith('/attempts')) {
    const request = JSON.parse(String(init?.body));
    const task = request.exercise_id ? fixture.tasks.find((row: { id: string }) => row.id === request.exercise_id) : sourceTask;
    const answer = fixture.answers[task.local_id];
    const accepted = request.selected_options
      ? [...request.selected_options].sort().join(',') === [...answer.correct_option_ids].sort().join(',')
      : answer.solutions.includes(request.move);
    body = { outcome: accepted ? 'accepted' : 'rejected', independent: false,
      correct_option_ids: answer.correct_option_ids, explanation: { idea: answer.explanation },
      solution: [], attempted_line: [], transfer: 'not_measured' };
    results.set(task.id, body);
  } else if (path.endsWith('/hint')) body = { level: 1, text: 'Betrachte zuerst die Zentralspannung.' };
  else if (path === '/games') body = { items: [], next_cursor: null };
  else return new Response(JSON.stringify({ message: 'In dieser isolierten UI-Vorschau nicht verfügbar.' }), { status: 404 });
  return new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json' } });
};
document.title = 'Chess · UI-Vorschau (keine echten Nutzerdaten)';
await import('../src/main');
export {};
