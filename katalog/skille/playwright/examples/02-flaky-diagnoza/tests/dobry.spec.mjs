import { test, expect } from '@playwright/test';
// WZORZEC: lokator po roli + asercja web-first, która ponawia aż do expect.timeout.
test('licznik rośnie (dobry)', async ({ page }) => {
  await page.goto('strona.html');
  await page.getByRole('button', { name: 'Dodaj do koszyka' }).click();
  await expect(page.locator('#licznik')).toHaveText('1');
});
