// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/sklep/tests/sklep.spec.mjs
import { test, expect } from '@playwright/test';

test.describe('zamówienie w sklepie', () => {
  test('lista produktów ładuje się z API', async ({ page }) => {
    await page.goto('/');
    // web-first: czeka aż 2 elementy listy się pojawią (API ma 300 ms opóźnienia)
    await expect(page.getByRole('list', { name: 'Produkty' }).getByRole('listitem')).toHaveCount(2);
    await expect(page.getByText('Kubek Danaco – 39,00 zł')).toBeVisible();
  });

  test('szczęśliwa ścieżka: wybór, e-mail, numer zamówienia', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('button', { name: 'Wybierz Notes A5' }).click();
    await page.getByLabel('Adres e-mail').fill('jan@example.pl');
    await page.getByRole('button', { name: 'Zamów' }).click();
    await expect(page.getByRole('status')).toHaveText('Przyjęto zamówienie ZAM-1002');
  });

  test('walidacja po stronie serwera pokazuje błąd', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('button', { name: 'Wybierz Kubek Danaco' }).click();
    await page.getByLabel('Adres e-mail').fill('to-nie-email');
    await page.getByRole('button', { name: 'Zamów' }).click();
    await expect(page.getByRole('alert')).toHaveText('Niepoprawny adres e-mail');
  });

  test('awaria API: komunikat zamiast pustej strony (mock sieci)', async ({ page }) => {
    await page.route('**/api/produkty', (route) => route.fulfill({ status: 503, body: 'awaria' }));
    await page.goto('/');
    await expect(page.getByRole('alert')).toContainText('Nie udało się pobrać produktów');
  });

  test('brak błędów konsoli i nieudanych żądań', async ({ page }) => {
    const bledy = [];
    page.on('console', (m) => m.type() === 'error' && bledy.push(m.text()));
    page.on('pageerror', (e) => bledy.push(String(e)));
    page.on('requestfailed', (r) => bledy.push('requestfailed ' + r.url()));
    await page.goto('/');
    await expect(page.getByRole('listitem')).toHaveCount(2);
    expect(bledy).toEqual([]);
  });
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/sklep/tests/sklep.spec.mjs`
