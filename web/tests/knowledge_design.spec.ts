import { expect, test } from 'playwright/test';

test('Kurskatalog, Suche, Kapitel und Übungsstart bleiben bedienbar', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto('/tests/ui-preview.html#wissen');
  await expect(page.getByRole('heading', { name: 'Eröffnungen lernen.' })).toBeVisible();
  await expect(page.getByText('1 Kurs verfügbar')).toBeVisible();
  await expect(page.locator('.course-card')).toHaveCount(1);
  await page.screenshot({ path: testInfo.outputPath('catalog-desktop.png'), fullPage: true });
  await page.getByRole('searchbox', { name: 'Kurse durchsuchen' }).fill('Nicht vorhandener Kurs');
  await expect(page.getByRole('heading', { name: 'Keine passenden Kurse gefunden.' })).toBeVisible();
  await page.getByRole('button', { name: 'Suche zurücksetzen' }).click();
  await page.getByRole('button', { name: 'Für Schwarz', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Für Schwarz', exact: true })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.course-card')).toHaveCount(1); // The course covers both sides.
  await page.getByRole('button', { name: 'Lernpfad öffnen', exact: true }).click();
  await expect(page.locator('.chapter-row')).toHaveCount(6);
  await expect(page.getByText('Ein unabhängiges menschliches Fachreview steht aus.', { exact: false })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('chapters-desktop.png'), fullPage: true });
  await page.locator('.chapter-trigger').first().click();
  await expect(page.getByLabel('Zug-für-Zug-Erklärung')).toBeVisible();
  await expect(page.locator('.chapter-list')).toHaveCount(0);
  await expect(page.getByRole('navigation', { name: 'Kapitelnavigation' })).toBeVisible();
  await expect(page.locator('.chapter-step[aria-current=step]')).toHaveText('1');
  await page.getByRole('button', { name: 'Ersten Zug ansehen' }).click();
  await expect(page.locator('.move-explanation h3')).toHaveText('d4');
  await expect(page.locator('.move-purpose')).not.toBeEmpty();
  await page.getByText('Was plant die Gegenseite?', { exact: true }).click();
  await expect(page.getByRole('link', { name: 'Mit Stockfish analysieren' })).toHaveAttribute('target', '_blank');
  await page.screenshot({ path: testInfo.outputPath('reader-desktop.png'), fullPage: true });
  await page.getByRole('button', { name: 'Modulübungen starten' }).click();
  await expect(page.getByLabel('Auswahlfrage').locator('fieldset')).toContainText('Welche Aussage beschreibt den Zweck von 2.c4');
  await expect(page.getByLabel('Auswahlfrage').getByRole('textbox')).toHaveCount(0);
  await page.getByRole('radio', { name: /Mit c4 vor allem die Diagonale/ }).check();
  await page.getByRole('button', { name: 'Antwort prüfen' }).click();
  await expect(page.getByRole('status')).toContainText('Diese Auswahl trifft noch nicht zu');
  await expect(page.locator('.option-incorrect')).toHaveCount(1);
  await expect(page.locator('.option-correct')).toHaveCount(1);
  await expect(page.locator('.option-incorrect')).toHaveCSS('background-color', 'rgb(66, 46, 41)');
  await expect(page.getByRole('status')).toHaveCSS('background-color', 'rgb(66, 46, 41)');
  await page.getByRole('button', { name: 'Nächste Übung →' }).click();
  await expect(page.locator('.training-board')).toBeVisible();
  await expect(page.locator('.exercise-workspace').getByRole('textbox')).toHaveCount(0);
  await page.getByRole('button', { name: 'Nächster Hinweis', exact: true }).click();
  await expect(page.locator('.exercise-hint')).toContainText('Hinweis 1/3');
  await page.screenshot({ path: testInfo.outputPath('move-exercise-desktop.png'), fullPage: true });
});

test('Mobile Kursansichten passen ohne horizontalen Seitenüberlauf', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/tests/ui-preview.html#wissen');
  await expect(page.locator('.course-card')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.screenshot({ path: testInfo.outputPath('catalog-mobile.png'), fullPage: true });
  await page.getByRole('button', { name: 'Lernpfad öffnen', exact: true }).click();
  await expect(page.locator('.chapter-row')).toHaveCount(6);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.screenshot({ path: testInfo.outputPath('chapters-mobile.png'), fullPage: true });
  await page.locator('.chapter-trigger').first().click();
  await page.getByRole('button', { name: 'Ersten Zug ansehen' }).click();
  await expect(page.locator('.move-purpose')).not.toBeEmpty();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.getByRole('button', { name: 'Modulübungen starten' }).click();
  await expect(page.getByRole('button', { name: 'Antwort prüfen' })).toBeDisabled();
  await page.screenshot({ path: testInfo.outputPath('exercise-mobile.png'), fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
});


for (const [hash, heading] of [['training', 'Übungsmodus'], ['tagestraining', 'Deine Tagesrunde']]) {
  test(`${heading}: Brettaufgabe ohne Freitext`, async ({ page }) => {
    await page.goto('/tests/ui-preview.html#' + hash);
    await expect(page.getByRole('heading', { name: heading, exact: true })).toBeVisible();
    const exercise = page.getByLabel('Eigene Fehler trainieren');
    await expect(exercise.getByLabel('Aufgabenbrett')).toBeVisible();
    await expect(exercise.getByRole('textbox')).toHaveCount(0);
    await expect(exercise.getByRole('heading', { name: /Wähle einen Zug/ })).toBeVisible();
    await exercise.getByRole('button', { name: 'Nächster Hinweis', exact: true }).click();
    await expect(exercise.locator('.exercise-hint')).toContainText('Hinweis 1/3');
  });
}
