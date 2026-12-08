import { expect, test } from 'playwright/test';

test('Import → Analyse → bestätigter Kandidat → Variante am Brett', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('analysis_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByLabel('Import von').fill('2026-11-01');
  await page.getByLabel('Import bis').fill('2026-11-30');
  await page.getByLabel('Chess.com-Nutzername').fill('repertoire');
  await page.getByRole('button', { name: 'Profil importieren' }).click();
  await expect(page.locator('.job-status')).toContainText('7 neu importiert');
  // The November 1 French game is a white win with three own decisions.
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Meine Partien' }).click();
  await page.locator('.game-row').filter({ hasText: '1.11.2026' }).filter({ hasText: '1-0' }).click();
  const analysis = page.getByRole('region', { name: 'Partieanalyse' });
  await expect(analysis.locator('.analysis-progress')).toContainText('Analyse abgeschlossen');
  await expect(analysis.locator('.analysis-progress')).toContainText('5 / 5');
  await analysis.getByText('Kritische Entscheidungen und Stellungsdetails', { exact: true }).click();
  await expect(analysis.locator('.mistake')).toHaveCount(3);
  await analysis.locator('.mistake').first().getByRole('button', { name: 'Bessere Fortsetzung' }).click();
  await expect(page.locator('.variation-banner')).toContainText('Enginevariante');
  await page.getByRole('button', { name: 'Nächster Halbzug' }).click();
  await expect(page.getByRole('img', { name: /Schachbrett, Variante, Halbzug 1/ })).toBeVisible();
  await page.getByRole('button', { name: 'Zur Partie zurück' }).click();
  await expect(page.locator('.variation-banner')).toHaveCount(0);
  await expect(page.getByRole('img', { name: /Schachbrett, Halbzug 0/ })).toBeVisible();
  await analysis.getByText('Analysedetails', { exact: false }).click();
  await expect(analysis).toContainText('100.000 Knoten');
  await expect(analysis).toContainText('1.000.000 Knoten');
});
