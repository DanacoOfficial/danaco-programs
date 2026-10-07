import { test, expect } from '@playwright/test';

test.beforeEach(async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-10-02T10:00:00+02:00'));   // data w nagłówku stała
  await page.goto('/index.html');
  await page.evaluate(() => document.fonts.ready);
});

test('cała strona', async ({ page }) => {
  await expect(page).toHaveScreenshot('strona.png', {
    fullPage: true,
    mask: [page.locator('#licznik')],           // losowa wartość – zamaskowana (różowy prostokąt)
  });
});

test('karty ofert', async ({ page }) => {
  await expect(page.locator('.karty')).toHaveScreenshot('karty.png');
});

test('przycisk: najechanie i fokus', async ({ page }) => {
  const przycisk = page.getByRole('link', { name: 'Wybierz' }).first();
  await przycisk.hover();
  await expect(przycisk).toHaveScreenshot('przycisk-hover.png');
  await przycisk.focus();
  await expect(przycisk).toHaveScreenshot('przycisk-fokus.png');
});
