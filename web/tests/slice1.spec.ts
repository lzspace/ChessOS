import { expect, test } from 'playwright/test';

test('Konto → Profilimport → Partie → Nachspielen → erneuter Import → Abmelden', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('test_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await expect(page.getByRole('heading', { name: 'Mein Dashboard.' })).toBeVisible();
  await page.getByLabel('Import von').fill('2026-11-01');
  await page.getByLabel('Import bis').fill('2026-11-30');
  await page.getByLabel('Chess.com-Nutzername').fill('referenz');
  await page.getByRole('button', { name: 'Profil importieren' }).click();
  await expect(page.locator('.job-status')).toContainText('Import abgeschlossen');
  await expect(page.locator('.job-status')).toContainText('3 neu importiert');
  await expect(page.locator('.job-status')).toContainText('1 Partie(n) mit PGN-Fehler');
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Meine Partien' }).click();
  await expect(page.locator('.game-row')).toHaveCount(3);
  await page.locator('.game-row').filter({ hasText: '0-1' }).click();
  await expect(page.getByRole('img', { name: /Schachbrett, Halbzug 0/ })).toBeVisible();
  await page.getByRole('button', { name: 'Schritt-für-Schritt-Analyse starten' }).click();
  await page.getByRole('button', { name: 'Nächster Halbzug' }).click();
  await expect(page.getByRole('img', { name: /Schachbrett, Halbzug 1/ })).toBeVisible();
  await page.getByRole('button', { name: 'Halbzug 4: Qh4#', exact: true }).click();
  await expect(page.getByRole('img', { name: /Schachbrett, Halbzug 4/ })).toBeVisible();
  await page.getByRole('button', { name: 'Zur Anfangsstellung' }).click();
  await page.getByRole('button', { name: 'Brett drehen' }).click();
  await page.reload();
  await expect(page.locator('.game-row')).toHaveCount(3);
  await page.getByRole('button', { name: 'Dashboard', exact: false }).click();
  await expect(page.getByLabel('Import von')).toHaveValue('2026-11-01');
  await expect(page.getByLabel('Import bis')).toHaveValue('2026-11-30');
  await page.getByRole('button', { name: 'Synchronisieren', exact: false }).click();
  await expect(page.locator('.job-status')).toContainText('0 neu importiert');
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Meine Partien' }).click();
  await expect(page.locator('.game-row')).toHaveCount(3);
  await page.getByLabel('Eigene Farbe', { exact: true }).selectOption('black');
  await expect(page.locator('.game-row')).toHaveCount(1);
  await expect(page.locator('.game-row')).toContainText('Remis');
  await page.getByRole('button', { name: 'Abmelden' }).click();
  await expect(page.getByRole('heading', { name: 'Willkommen zurück' })).toBeVisible();
});

test('mobile Einrichtung zeigt einen verständlichen 404-Fehler', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('mobile_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  await page.getByLabel('Chess.com-Nutzername').fill('missing');
  await page.getByRole('button', { name: 'Profil importieren' }).click();
  await expect(page.locator('.job-status')).toContainText('404');
  await expect(page.locator('.job-status')).toContainText('Import fehlgeschlagen');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
});

test('Import bleibt auf dem Dashboard, Unterseiten behalten ihren Fokus', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Noch kein Konto? Registrieren' }).click();
  await page.getByLabel('Nutzername', { exact: true }).fill('dashboard_' + Date.now());
  await page.getByLabel('Passwort', { exact: true }).fill('sicheres-test-passwort');
  await page.getByRole('button', { name: 'Konto erstellen' }).click();
  const nav = page.getByRole('navigation', { name: 'Hauptnavigation' });
  await expect(page.getByRole('region', { name: 'Profilimport' })).toBeVisible();
  for (const name of [/^Meine Partien(?: ↗)?$/, /^Eröffnungen(?: ↗)?$/, /^Training$/]) {
    await nav.getByRole('button', { name }).click();
    await expect(page.getByRole('region', { name: 'Profilimport' })).toHaveCount(0);
    await expect(page.getByRole('region', { name: 'Partiefilter' })).toHaveCount(name.test('Training') ? 0 : 1);
  }
  await nav.getByRole('button', { name: 'Dashboard' }).click();
  await expect(page.getByRole('region', { name: 'Profilimport' })).toBeVisible();
  await page.reload();
  await expect(page.getByRole('heading', { name: 'Mein Dashboard.' })).toBeVisible();
});
