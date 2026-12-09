import { expect, test } from 'playwright/test';

test('Import → Analyse → eigene Aufgabe → gespeicherte Rückmeldung', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('lesson_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByLabel('Import von').fill('2026-11-01');
  await page.getByLabel('Import bis').fill('2026-11-30');
  await page.getByLabel('Chess.com-Nutzername').fill('repertoire');
  await page.getByRole('button', { name: 'Profil importieren' }).click();
  await expect(page.locator('.job-status')).toContainText('7 neu importiert');
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Meine Partien' }).click();
  await page.locator('.game-row').filter({ hasText: '1.11.2026' }).filter({ hasText: '1-0' }).click();
  await expect(page.locator('.analysis-progress')).toContainText('5 / 5');
  await page.route('**/v1/training/tasks', async route => {
    const response = await route.fetch(); const data = await response.json();
    const initial = data.items.find((task: { fen: string; color: string }) => task.color === 'white' && task.fen.startsWith('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR'));
    await route.fulfill({ json: { items: [initial, ...data.items.filter((task: { id: string }) => task.id !== initial.id)] } });
  });
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Training', exact: true }).click();
  await expect(page.getByLabel('Aufgabenbrett')).toBeVisible();
  await expect(page.locator('.training-section').getByRole('textbox')).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Richtigen Zug zeigen' })).toHaveCount(0);
  const board = page.getByLabel('Aufgabenbrett');
  async function drag(from: string, to: string) {
    const start = await board.getByRole('button', { name: from, exact: true }).boundingBox();
    const end = await board.getByRole('button', { name: to, exact: true }).boundingBox();
    expect(start && end).toBeTruthy();
    await page.mouse.move(start!.x + start!.width / 2, start!.y + start!.height / 2);
    await page.mouse.down();
    await page.mouse.move(end!.x + end!.width / 2, end!.y + end!.height / 2, { steps: 8 });
    await page.mouse.up();
  }
  await board.getByRole('button', { name: 'g1', exact: true }).click();
  await expect(board.getByRole('button', { name: 'g1', exact: true })).toHaveAttribute('aria-pressed', 'false');
  await board.getByRole('button', { name: 'h3', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Richtigen Zug zeigen', exact: true })).toHaveCount(0);
  await expect(board.getByRole('button', { name: 'g1', exact: true }).locator('.piece')).toHaveCount(1);
  await drag('g1', 'g4'); // illegal drop leaves the source position intact
  await expect(board.getByRole('button', { name: 'g1', exact: true }).locator('.piece')).toHaveCount(1);
  await expect(page.getByRole('button', { name: 'Richtigen Zug zeigen', exact: true })).toHaveCount(0);
  const attempted = page.waitForRequest(request => request.url().endsWith('/attempts') && request.method() === 'POST');
  await drag('g1', 'h3');
  expect((await attempted).postDataJSON()).not.toHaveProperty('reflection');
  await expect(board.getByRole('button', { name: 'g1', exact: true }).locator('.piece')).toHaveCount(0);
  await expect(board.getByRole('button', { name: 'h3', exact: true }).locator('.piece')).toHaveCount(1);
  await expect(page.getByRole('status').filter({ hasText: 'Selbstständig gelöst' })).toBeVisible();
  await page.getByRole('button', { name: 'Richtigen Zug zeigen' }).click();
  await page.getByRole('button', { name: 'Variante weiter' }).click();
  await expect(page.locator('.training-section')).toContainText('Versuch gespeichert');
  await expect(page.locator('.exercise-move-mark.correct')).toHaveCount(0); // variation advanced beyond the first move
  const popup = page.waitForEvent('popup');
  await page.getByRole('link', { name: 'Mit Stockfish analysieren' }).click();
  const analysisTab = await popup;
  await expect(analysisTab).toHaveURL(/#analyse\?game=.+&ply=0&moves=g1h3/);
  await expect(analysisTab.getByLabel('Analysebrett', { exact: true })).toBeVisible();
  await expect(analysisTab.locator('.live-engine-line')).toHaveCount(3);
  await page.getByRole('button', { name: 'Nächste Übung', exact: false }).click();
  await expect(page.locator('.exercise-progress')).toContainText('Übung 2');
  await expect(page.getByRole('button', { name: 'Richtigen Zug zeigen' })).toHaveCount(0);
});

test('Tagesrunde behält Hinweise und Sitzung nach Neuladen', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('daily_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByLabel('Import von').fill('2026-11-01');
  await page.getByLabel('Import bis').fill('2026-11-30');
  await page.getByLabel('Chess.com-Nutzername').fill('repertoire');
  await page.getByRole('button', { name: 'Profil importieren' }).click();
  await expect(page.locator('.job-status')).toContainText('7 neu importiert');
  const nav = page.getByRole('navigation', { name: 'Hauptnavigation' });
  await nav.getByRole('button', { name: 'Meine Partien' }).click();
  await page.locator('.game-row').filter({ hasText: '1.11.2026' }).filter({ hasText: '1-0' }).click();
  await expect(page.locator('.analysis-progress')).toContainText('5 / 5');
  await nav.getByRole('button', { name: 'Tagestraining', exact: false }).click();
  await page.getByRole('combobox', { name: 'Zeitbudget', exact: true }).selectOption('5');
  await page.getByRole('button', { name: 'Tagesrunde starten' }).click();
  await expect(page.getByLabel('Aufgabenbrett')).toBeVisible();
  await expect(page.locator('.training-section').getByRole('textbox')).toHaveCount(0);
  const before = (await (await page.request.get('/v1/study/current')).json()).session;
  await page.getByRole('button', { name: 'Nächster Hinweis', exact: true }).click();
  await expect(page.locator('.training-feedback')).toContainText('Hinweis 1/3');
  await page.reload();
  await expect(page.getByLabel('Aufgabenbrett')).toBeVisible();
  await expect(page.locator('.training-section').getByRole('textbox')).toHaveCount(0);
  await expect(page.locator('.training-feedback')).toContainText('Bereits verwendete Hinweisstufe: 1/3');
  const after = (await (await page.request.get('/v1/study/current')).json()).session;
  expect(after.id).toBe(before.id);
  expect(after.completed).toBe(0);
});
