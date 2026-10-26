---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/konfiguracja-i-ci.md
temat: "Konfiguracja playwright.config, projekty przeglądarek, logowanie storageState, fixtures, sharding i CI"
---

# Konfiguracja, projekty, logowanie, CI

## Kiedy czytać ten plik

Gdy zakładasz lub zmieniasz playwright.config, dodajesz przeglądarki lub profile telefonów, logowanie storageState, dane testowe przez fixtures albo wpinasz testy w CI.

Sprawdzone 01.10.2026 (Playwright 1.63.0): konfiguracja z `assets/sklep/playwright.config.mjs`
(15/15 w 5,7 s), wzorzec logowania `storageState` (2/2 w 0,9 s).

## 1. Konfiguracja wzorcowa – co i dlaczego

```js
import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
  testDir: './tests',
  timeout: 15_000,              // cały test; domyślne 30 s ukrywa wolne strony
  expect: { timeout: 5_000 },   // jedna asercja web-first
  fullyParallel: true,          // równolegle także testy w jednym pliku – wymusza niezależność testów
  forbidOnly: !!process.env.CI, // zapomniany test.only w CI = błąd, nie cichy brak 99 % testów
  retries: process.env.CI ? 1 : 0,
  workers: Number(process.env.PW_WORKERS || 2), // Nexus jest współdzielony (8 agentów, 32 rdzenie)
  reporter: [['list'], ['json', { outputFile: 'wyniki/wynik.json' }],
             ['html', { outputFolder: 'wyniki/raport-html', open: 'never' }]],
  outputDir: 'wyniki/artefakty',
  use: {
    baseURL: 'http://127.0.0.1:19001',
    trace: 'retain-on-failure',   // ślad tylko przy porażce; 'on' zapycha dysk
    screenshot: 'only-on-failure',
    video: 'off',                 // wideo tylko przy diagnozie: 'retain-on-failure'
    locale: 'pl-PL', timezoneId: 'Europe/Warsaw',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'webkit',   use: { ...devices['Desktop Safari'] } },
    { name: 'telefon',  use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'PORT=19001 node app/serwer.mjs',  // albo: 'npm run preview -- --port 19001 --strictPort'
    url: 'http://127.0.0.1:19001',
    reuseExistingServer: !process.env.CI,
    timeout: 20_000,
  },
});
```
- `html` z `open: 'never'` – inaczej po porażce reporter próbuje otworzyć przeglądarkę i serwer HTTP
  (na serwerze bez ekranu wisi). Raport obejrzysz: `playwright show-report wyniki/raport-html --host 127.0.0.1 --port 19010`
  + tunel `ssh -L 19010:127.0.0.1:19010 danaco-nexus`.
- `webServer` startuje i zatrzymuje serwer sam – nie zostają procesy-widma. Testuj zbudowaną
  paczkę (`vite preview`, `next start`), nie serwer deweloperski (HMR, inne zachowanie, wolniejszy).
- Profile `devices[...]` ustawiają viewport, user-agent, `deviceScaleFactor`, `isMobile`, `hasTouch`
  i silnik (`defaultBrowserType`): `Pixel 7` – chromium, 412×839, ×2,625; `iPhone 13` – webkit, 390×664, ×3;
  `Desktop Safari` – webkit 1280×720 ×2 (sprawdzone 01.10.2026).

## 2. Dobór projektów (przeglądarek)

| Sytuacja | Projekty |
|---|---|
| Szybka pętla dewelopera | tylko `chromium` (`--project=chromium`) |
| Strona/aplikacja klienta przed oddaniem | `chromium` + `webkit` + profil telefonu |
| Wymóg „wszystkie przeglądarki” w umowie | + `firefox` |
| Aplikacja Electron/Tauri | tylko Chromium (Electron) – skill `tauri-driver`/`wdio` dla Tauri |

WebKit najczęściej ujawnia różnice (daty, `position: sticky`, `gap` w starszych układach, formaty
obrazów, autoodtwarzanie). Na Nexusie startuje dopiero po naprawie z 01.10.2026 (biblioteki
w `webkit-2359/minibrowser-wpe/sys/lib` + `NO_AT_BRIDGE=1` w `pw_run.sh`).

## 3. Logowanie raz – `storageState` i projekt `setup`

```js
// auth/logowanie.setup.mjs
import { test as setup } from '@playwright/test';
setup('zaloguj', async ({ page }) => {
  await page.goto('/logowanie');
  await page.getByLabel('Login').fill(process.env.TEST_LOGIN);
  await page.getByLabel('Hasło').fill(process.env.TEST_HASLO);   // z sekretu CI, nigdy w kodzie
  await page.getByRole('button', { name: 'Zaloguj' }).click();
  await page.waitForURL('**/panel');
  await page.context().storageState({ path: 'wyniki/.auth/uzytkownik.json' });
});
// playwright.config: projects
{ name: 'setup', testMatch: /.*\.setup\.mjs/ },
{ name: 'zalogowany', dependencies: ['setup'],
  use: { ...devices['Desktop Chrome'], storageState: 'wyniki/.auth/uzytkownik.json' } },
```
Plik stanu zawiera ciasteczka i localStorage – to sekret: katalog `wyniki/.auth/` dodaj do
`.gitignore`. Kilka ról (admin, klient) = kilka plików stanu i projektów. Gdy testy zmieniają dane
konta (koszyk), każdy worker potrzebuje własnego konta – inaczej testy równoległe wchodzą sobie w drogę.

## 4. Fixtures – wspólne przygotowanie bez `beforeEach`-spaghetti

```js
// tests/fixtures.mjs
import { test as base, expect } from '@playwright/test';
export const test = base.extend({
  koszyk: async ({ page, request }, use) => {
    const r = await request.post('/api/koszyk');           // przygotowanie przez API – szybkie
    const { id } = await r.json();
    await page.goto(`/koszyk/${id}`);
    await use({ id, page });
    await request.delete(`/api/koszyk/${id}`);             // sprzątanie także po porażce
  },
});
export { expect };
```
Zasada: dane testowe twórz przez API, a przez UI testuj tylko to, co jest celem testu.

## 5. Uruchomienia selektywne

| Cel | Polecenie |
|---|---|
| Tylko testy oznaczone | `--grep @krytyczne` (tag w tytule albo `test('…', { tag: '@krytyczne' }, …)`) |
| Ponów tylko nieudane | `--last-failed` |
| Tylko pliki zmienione względem gałęzi | `--only-changed=origin/main` |
| Pomiar niestabilności | `--repeat-each=20 --workers=4` |
| Zatrzymaj po N porażkach | `--max-failures=5` |
| Lista testów bez uruchamiania | `--list` |
| Flaky = porażka | `--fail-on-flaky-tests` (albo `scripts/kontrola-e2e.sh --flaky-blokuje`) |
| Podział na maszyny CI | `--shard=1/4` … `--shard=4/4`, raporty `blob` + `playwright merge-reports` |

## 6. Kontrola w CI (GitHub Actions / Forgejo / skrypt Nexusa)

Na Nexusie: `scripts/kontrola-e2e.sh KATALOG` (kody wyjścia 0/1/2/3). W zewnętrznym CI:
```yaml
- run: npm ci
- run: npx playwright install --with-deps chromium webkit   # w obrazie CI, nie na Nexusie
- run: npx playwright test --reporter=github,html
- uses: actions/upload-artifact@v4
  if: ${{ !cancelled() }}
  with: { name: raport-playwright, path: playwright-report/, retention-days: 14 }
```
Kolejność w kontroli web Danaco: lint (`eslint`) → testy jednostkowe (`vitest`) → build →
`playwright test` na zbudowanej paczce → `lhci`/`pa11y` na tym samym adresie → regresja wizualna.
Najtańsze kontrole pierwsze – zła składnia nie powinna czekać na start przeglądarek.

## 7. Wersje i aktualizacje

Lokalny `@playwright/test` musi mieć tę samą wersję co przeglądarki w
`/danaco-nexus/danaco-programs/web/playwright` (1.63.0 ↔ chromium-1243, firefox-1543, webkit-2359). Inna wersja
pakietu w projekcie klienta = inne numery przeglądarek = `Executable doesn't exist`. Wtedy: przypnij
`@playwright/test@1.63.0` w projekcie na czas pracy na Nexusie albo zgłoś właścicielowi pobranie
przeglądarek dla nowej wersji (setki MB) – nie uruchamiaj `playwright install` na własną rękę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/konfiguracja-i-ci.md`
