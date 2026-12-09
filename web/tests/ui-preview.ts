// Dev-only visual fixture for course, source-task and daily-training layouts.
// Source/daily tasks are UI doubles using a course position, never private games.
// All API requests are answered here, never forwarded.
// Generate .preview-data.json with scripts/prepare_ui_preview.py first.
import type { StrategyAssessment } from '../src/StrategyCompetencies';

const nativeFetch = window.fetch.bind(window);
const fixture = await (await nativeFetch('/tests/.preview-data.json')).json();
const guided = new URLSearchParams(location.search).has('guided');
const results = new Map<string, unknown>();
let pinEvidence: (StrategyAssessment & { attempt_id: string; exercise_id: string; prompt: string }) | undefined;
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
  else if ((path === '/personal-lesson-plans' || path === '/personal-strategy-plans') && init?.method === 'POST') {
    const request = JSON.parse(String(init.body));
    savedFocus = { ...fixture.focus, evidence: { ...fixture.focus.evidence, filters: { ...fixture.focus.evidence.filters, color: request.color, time_class: request.time_class } } };
    if (path === '/personal-strategy-plans') {
      savedFocus.strategy_items = [{ mechanism_id: 'M13', title: 'Fesselung am Brett erkennen', goal: 'Läufer und Springer vergleichen.',
        chapter: { id: 'CH01', title: 'Zentrum und Varianten unterscheiden', path_id: 'P15', ply: 2 },
        dimension: { id: 'threat_recognition', label: 'Bedrohungserkennung', level: 0 },
        games: 1, gap_games: 1, alternatives: [], sources: [], examples: [],
        exercises: ['SE09', 'SE08'].map(id => ({ id, prompt: fixture.guided_answers[id].prompt })),
        remeasurement: { previous_level: 0, current_level: 0, completed: 0, independent: 0 } }];
    }
    body = { id: fixture.focus.id };
  }
  else if (path === '/personal-lesson-plans' || path === '/personal-strategy-plans') body = { items: savedFocus ? [{ id: savedFocus.id }] : [] };
  else if (path === '/personal-lesson-plans/preview-focus' && savedFocus) {
    body = pinEvidence ? { ...savedFocus, strategy_items: savedFocus.strategy_items?.map((lesson: { remeasurement: object }) => ({
      ...lesson, remeasurement: { ...lesson.remeasurement, current_level: pinEvidence!.level, completed: 1, independent: 1 },
    })) } : savedFocus;
  }
  else if (path === '/training/tasks') body = { items: [sourceTask] };
  else if (path === '/study/current') body = { session: daily() };
  else if (path === '/study/sessions/preview-daily') body = daily();
  else if (path === '/study/items/preview-daily-item/begin') body = { task: sourceTask };
  else if (path === '/learning-progress') body = { items: [] };
  else if (path.endsWith('/progress')) body = { percent: 0 };
  else if (path.endsWith('/retry')) body = { session_id: 'preview-session' };
  else if (path === '/profiles') body = [];
  else if (path === '/opening-modules') body = { items: [guided ? fixture.guided_course.module : fixture.module] };
  else if (path === '/opening-modules/editor-access') body = { editor: false };
  else if (path === '/learning-recommendations') body = { items: [], research_needs: [] };
  else if (path.endsWith('/chapters')) body = guided ? fixture.guided_course : fixture.course;
  else if (path.endsWith('/strategy-practice')) body = { items: fixture.guided_tasks };
  else if (path.endsWith('/strategy-practice/competencies')) {
    const profile = fixture.guided_competencies;
    body = { ...profile, dimensions: profile.dimensions.map((skill: { id: string }) =>
      pinEvidence && skill.id === 'threat_recognition' ? { ...skill, level: pinEvidence.level,
        level_label: 'In bekannten Stellungen angewendet', exercises: 1, evidence: [pinEvidence] } : skill) };
  }
  else if (path.includes('/strategy-practice/') && path.endsWith('/answer')) {
    const exerciseId = path.split('/').at(-2)!;
    const task = fixture.guided_answers[exerciseId];
    const answer = task.answer;
    const { selection, attempt_id } = JSON.parse(String(init?.body));
    if (!/^[\da-f]{8}-[\da-f]{4}-4[\da-f]{3}-[89ab][\da-f]{3}-[\da-f]{12}$/i.test(attempt_id)) {
      return Response.json({ message: 'Der Versuch muss für das Kompetenzprofil erfasst werden.' }, { status: 422 });
    }
    const correct: string[] = answer.correct_option_ids ?? answer.regions ?? answer.accepted_squares ??
      answer.correct_reference_ids ?? answer.moves?.map((row: { uci: string }) => row.uci) ??
      answer.accepted_arrows?.map((arrow: { from_square: string; to_square: string }) => arrow.from_square + arrow.to_square) ?? [];
    const accepted = correct.includes(selection);
    const assessment: StrategyAssessment = { outcome: accepted ? 'accepted' : 'rejected', assistance: [],
      independent: accepted, level: accepted ? 3 : 1, prior_exposure: false, practical: false, goal_reached: null };
    if (exerciseId === 'SE09' && accepted) {
      pinEvidence = { ...assessment, attempt_id, exercise_id: exerciseId, prompt: task.prompt };
    }
    body = { outcome: accepted ? 'accepted' : 'rejected', explanation: task.explanation,
      assessment,
      solutions: correct.map(value => ({ value, label: answer.options?.find((option: { id: string }) => option.id === value)?.text ?? value })),
      sources: task.sources, mechanisms: task.mechanisms };
  } else if (path.includes('/comparisons/') && path.endsWith('/answer')) {
    const { option_id } = JSON.parse(String(init?.body));
    body = fixture.comparison_answers[path.split('/').at(-2)!][option_id];
  }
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
