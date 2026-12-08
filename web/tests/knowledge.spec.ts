import { expect, test } from 'playwright/test';

test('Wissensbereich trennt freigegebene Kurse und geschützte Redaktion', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('knowledge_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Eröffnungen lernen', exact: false }).click();
  await expect(page.getByRole('heading', { name: 'Eröffnungen lernen.' })).toBeVisible();
  await expect(page.getByLabel('Eröffnungswissen')).toContainText('Noch keine Wissensmodule veröffentlicht');
  await expect(page.getByText('Redaktion: Entwürfe, Prüfung und Freigabe', { exact: true })).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Profilimport' })).toHaveCount(0);
  const schema = await page.request.get('/v1/opening-module-schema');
  expect(schema.ok()).toBeTruthy();
  expect((await schema.json()).properties.schema_version.const).toBe('opening-knowledge-draft-v1');
});
