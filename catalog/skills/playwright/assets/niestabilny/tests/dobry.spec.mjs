// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/niestabilny/tests/dobry.spec.mjs
import { test, expect } from '@playwright/test';
// WZORZEC: lokator po roli + asercja web-first, która ponawia aż do expect.timeout.
test('licznik rośnie (dobry)', async ({ page }) => {
  await page.goto('strona.html');
  await page.getByRole('button', { name: 'Dodaj do koszyka' }).click();
  await expect(page.locator('#licznik')).toHaveText('1');
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/niestabilny/tests/dobry.spec.mjs`
