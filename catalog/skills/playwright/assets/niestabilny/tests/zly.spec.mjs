// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/niestabilny/tests/zly.spec.mjs
import { test, expect } from '@playwright/test';
// ANTYWZORZEC: stały sen + jednorazowy odczyt. Przechodzi „zwykle”, pada losowo.
test('licznik rośnie (zły)', async ({ page }) => {
  await page.goto('strona.html');
  await page.click('#dodaj');
  await page.waitForTimeout(300);
  const tekst = await page.locator('#licznik').textContent(); // odczyt bez czekania
  expect(tekst).toBe('1');                                     // zwykła asercja – nie ponawia
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/niestabilny/tests/zly.spec.mjs`
