import { expect, test } from 'playwright/test';

test('Persönlichen Grundlagenplan erstellen, wieder öffnen und Kapitel nutzen', async ({ page }) => {
  await page.goto('/tests/ui-preview.html#wissen');
  await page.getByRole('button', { name: 'Lernpfad öffnen', exact: true }).click();
  const focus = page.getByRole('region', { name: 'Dein persönlicher Lernfokus' });
  await expect(focus.getByRole('button', { name: 'Lernplan erstellen' })).toBeEnabled();
  await focus.getByRole('button', { name: 'Lernplan erstellen' }).click();
  await expect(focus).toContainText('Noch kein belastbarer individueller Schwerpunkt');
  await expect(focus).toContainText('0 von 0 Partien');
  await focus.getByRole('button', { name: 'Kapitel öffnen' }).click();
  await expect(page.getByLabel('Zug-für-Zug-Erklärung')).toBeVisible();
  await page.getByRole('button', { name: '← Kapitelübersicht' }).click();
  await expect(focus.getByRole('button', { name: 'Neu berechnen' })).toBeVisible();
  await expect(focus.locator('.focus-items li')).toHaveCount(1);
  await focus.getByRole('combobox', { name: 'Zeitformat', exact: true }).selectOption('blitz');
  await focus.getByRole('button', { name: 'Neu berechnen' }).click();
  await expect(focus.locator('.focus-basis')).toContainText('blitz');
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
});
