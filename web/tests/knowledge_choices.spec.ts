import { expect, test } from 'playwright/test';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

test('Auswahlfragen prüfen exakt, erklären Fehler und setzen die Übungsfolge fort', async ({ page }) => {
  if (process.env.CHESS_OFFLINE_UI_TEST === '1') {
    let signedIn = false;
    await page.route('http://chess.test/**', route => {
      const url = new URL(route.request().url());
      if (url.pathname === '/v1/auth/register') { signedIn = true; return route.fulfill({ status: 201, json: { id: 'offline', username: 'offline' } }); }
      if (url.pathname === '/v1/auth/session') return route.fulfill({ status: signedIn ? 200 : 401, json: signedIn ? { id: 'offline', username: 'offline' } : {} });
      if (url.pathname.startsWith('/v1/')) return route.fulfill({ json: { items: [] } });
      const name = url.pathname.startsWith('/assets/') ? url.pathname.slice(1) : 'index.html';
      return route.fulfill({ body: readFileSync(resolve('dist', name)), contentType: name.endsWith('.js') ? 'text/javascript' : name.endsWith('.css') ? 'text/css' : 'text/html' });
    });
  }
  const module = { id: 'choices-version', module_id: 'choices-ui-fixture', version: '0.1.0', title: 'Auswahlfragen UI-Test', status: 'published', scope: 'Nur isolierter UI-Test', perspective: 'both', exclusions: [], content_hash: 'test' };
  const fen = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
  const tasks = ['single_choice', 'multiple_choice'].map((type, i) => ({ id: 'choice-' + i, local_id: 'X' + i, origin: 'module_exercise', version_id: module.id, exercise_type: type, options: [{ id: 'A', text: 'Zentrum kontrollieren' }, { id: 'B', text: 'Immer sofort mattsetzen' }, { id: 'C', text: 'Figuren entwickeln' }], fen, color: 'white', goal: i ? 'Welche Ziele passen zusammen?' : 'Welche Aussage trifft zu?', legal_moves: [], hint_level: 0, context: { path_id: 'P0', ply: 0 } }));
  const completed = new Map<string, unknown>();
  const session = () => ({ id: 'choice-session', version_id: module.id, content_status: 'published', completed: completed.size, total: 2, items: tasks.map(task => completed.has(task.id) ? { exercise_id: task.id, status: 'completed', result: completed.get(task.id) } : { exercise_id: task.id, status: 'pending', task }) });
  await page.route('**/v1/opening-modules', route => route.fulfill({ json: { items: [module] } }));
  await page.route('**/v1/learning-recommendations', route => route.fulfill({ json: { items: [], research_needs: [] } }));
  await page.route('**/v1/opening-modules/editor-access', route => route.fulfill({ json: { editor: false } }));
  await page.route('**/v1/learning-sessions', route => route.fulfill({ json: session() }));
  await page.route('**/v1/learning-sessions/choice-session', route => route.fulfill({ json: session() }));
  await page.route('**/v1/learning-sessions/choice-session/attempts', async route => {
    const body = route.request().postDataJSON();
    const accepted = body.exercise_id === tasks[0].id ? body.selected_options.join(',') === 'A' : [...body.selected_options].sort().join(',') === 'A,C';
    const result = { outcome: accepted ? 'accepted' : 'rejected', independent: accepted, correct_option_ids: body.exercise_id === tasks[0].id ? ['A'] : ['A', 'C'], explanation: { idea: 'Prüfe Zentrum und Entwicklung anhand der Stellung.' } };
    completed.set(body.exercise_id, result);
    await route.fulfill({ json: result });
  });
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('choice_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Eröffnungen lernen', exact: false }).click();
  await page.getByRole('button', { name: 'Direkt zu den Übungen' }).click();
  await expect(page.getByRole('button', { name: 'Antwort prüfen' })).toBeDisabled();
  await expect(page.getByText('Richtige Antworten:', { exact: false })).toHaveCount(0);
  await page.getByRole('radio', { name: 'Immer sofort mattsetzen' }).check();
  await page.getByRole('button', { name: 'Antwort prüfen' }).click();
  await expect(page.getByRole('status')).toContainText('Diese Auswahl trifft noch nicht zu');
  await expect(page.getByText('Prüfe Zentrum und Entwicklung anhand der Stellung.')).toBeVisible();
  await page.getByRole('button', { name: 'Nächste Übung →' }).click();
  await page.getByRole('checkbox', { name: 'Zentrum kontrollieren' }).check();
  await page.getByRole('checkbox', { name: 'Figuren entwickeln' }).check();
  await page.getByRole('button', { name: 'Antwort prüfen' }).click();
  await expect(page.getByRole('status')).toContainText('Selbstständig gelöst');
  await page.reload();
  await expect(page.getByText('Keine weiteren aktiven Aufgaben.', { exact: false })).toBeVisible();
});
