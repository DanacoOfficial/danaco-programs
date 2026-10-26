---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/e2e-sciezki-krytyczne.md
temat: "E2E ścieżek krytycznych ze stanami i zrzutami w trzech szerokościach"
---

# E2E kluczowych ścieżek z oceną wizualną

## Kiedy czytać ten plik

Gdy wybierasz ścieżki do testu e2e aplikacji i chcesz sprawdzić także stany pusty, ładowania i błędu.


Test e2e mówi, że ścieżka działa. Ocena wizualna mówi, że wygląda dobrze w każdym stanie. Razem są
kontrolą oddania aplikacji: jedno bez drugiego przepuszcza strony działające i brzydkie albo ładne i martwe.

## Które ścieżki

Wybierz 3–7 ścieżek, bez których produkt nie ma sensu: logowanie, główna akcja (zamówienie, zapis
formularza, wysłanie dokumentu), wyszukiwanie, ścieżka błędu głównej akcji. Kombinacje danych idą niżej
(vitest, hurl). Każda ścieżka przechodzi przez stany, które agent pomija:

| Stan | Jak wywołać | Co oglądasz na zrzucie |
|---|---|---|
| pusty | mock API z pustą listą | komunikat z następnym krokiem, nie biała dziura |
| ładowanie | `page.route` z opóźnieniem 1,5 s | szkielet o wymiarach docelowych (bez skoku układu) |
| błąd | `route.fulfill({ status: 500 })` | komunikat po ludzku, przycisk ponowienia |
| pełny | lista 50 pozycji | przewijanie, dłuższe nazwy, zawijanie |
| walidacja | zły e-mail | komunikat przy polu, fokus na polu z błędem |

Wzorzec pełnej ścieżki z mockiem awarii: `assets/sklep/tests/sklep.spec.mjs`.

## Szablon: ścieżka plus zrzuty w trzech szerokościach

```js
import { test, expect } from '@playwright/test';
const SZEROKOSCI = [375, 768, 1280];

for (const w of SZEROKOSCI) {
  test(`zamówienie i stany, ${w} px`, async ({ page }) => {
    await page.setViewportSize({ width: w, height: 800 });
    await page.route('**/api/produkty', (r) => r.fulfill({ status: 500, body: '{}' }));
    await page.goto('/');
    await expect(page.getByRole('alert')).toContainText(/nie udało się/i);
    await expect(page).toHaveScreenshot(`blad-${w}.png`, { animations: 'disabled', fullPage: true });
    await page.unroute('**/api/produkty');
    await page.reload();
    await page.getByRole('button', { name: 'Zamów' }).first().click();
    await expect(page.getByText(/zamówiono/i)).toBeVisible();
    const poziomo = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(poziomo, 'poziomy overflow').toBeLessThanOrEqual(0);
  });
}
```

Test odrzuca przepełnienie poziome przy każdej szerokości, a zrzut stanu błędu staje się wzorcem po
obejrzeniu. Konfiguracja z trzema profilami (Chromium, WebKit, Pixel 7) i `locale: 'pl-PL'`: `assets/sklep/playwright.config.mjs`.

## Kolejność pracy

1. Ścieżka szczęśliwa po rolach (`lokatory-i-asercje.md`), zielona w Chromium.
2. Stany: błąd, pusty, ładowanie.
3. `scripts/petla-wzroku.sh` na każdym stanie: pomiar plus oko.
4. Trzy profile i `--repeat-each=10` (stabilność).
5. Zęby: celowo zepsuj regułę aplikacji lub styl; co najmniej jeden test lub pomiar musi zaczerwienić się.
6. Wzorce zatwierdzone po obejrzeniu, kontrola (`scripts/kontrola-e2e.sh`) w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/e2e-sciezki-krytyczne.md`
