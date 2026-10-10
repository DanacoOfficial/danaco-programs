---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/lokatory-i-asercje.md
temat: "Lokatory, asercje web-first, mock sieci, API, zegar, ARIA snapshot i axe w testach"
---

# Lokatory i asercje – jak pisać testy odporne na zmiany

## Kiedy czytać ten plik

Gdy piszesz lub poprawiasz test: wybór lokatora, asercji, mock sieci przez page.route, testy API, sterowanie zegarem, snapshot ARIA albo audyt axe w teście.

Sprawdzone 01.10.2026 na danaco-nexus (Playwright 1.63.0, `assets/sklep`,
`tests/zaawansowane.spec.mjs` w kopii roboczej: 5/5 zielonych).

## 1. Hierarchia lokatorów (od najlepszego)

| Kolejność | Lokator | Kiedy | Uwaga |
|---|---|---|---|
| 1 | `getByRole('button', { name: 'Zamów' })` | prawie zawsze | testuje też dostępność: jeśli nie da się znaleźć po roli, czytnik ekranu też ma problem |
| 2 | `getByLabel('Adres e-mail')` | pola formularzy | wymusza poprawne `<label>` |
| 3 | `getByText('Przyjęto zamówienie')`, `getByPlaceholder`, `getByAltText`, `getByTitle` | treść niebędąca kontrolką | tekst się zmienia → test pęka; przy i18n testuj z ustalonym `locale` |
| 4 | `getByTestId('koszyk-licznik')` | brak sensownej roli/tekstu (np. wykresy, kafle) | atrybut `data-testid` uzgodnij z zespołem frontu; nazwę atrybutu zmienia `use.testIdAttribute` |
| 5 | `locator('#id')`, CSS, XPath | ostateczność | pęka przy każdej zmianie struktury; nigdy klasy generowane (CSS Modules, Tailwind JIT, hash) |

Zawężanie zamiast długich selektorów:
```js
const lista = page.getByRole('list', { name: 'Produkty' });
await lista.getByRole('listitem').filter({ hasText: 'Notes A5' }).getByRole('button').click();
page.getByRole('row').filter({ has: page.getByRole('cell', { name: 'Faktura 12/2026' }) });
```
`exact: true` w `name` wyłącza dopasowanie podciągu (domyślnie „Zamów” pasuje też do „Zamów teraz”).
Lokator jest leniwy – wyszukuje element w chwili akcji, więc można go zdefiniować raz na górze testu.

**Ścisłość (strict mode):** akcja na lokatorze pasującym do >1 elementu kończy się błędem
`strict mode violation`. To zaleta – nie „klikasz pierwszego z brzegu”. Napraw zawężeniem,
nie `.first()` (`.first()`/`.nth()` tylko gdy kolejność jest częścią wymagania).

## 2. Asercje web-first (ponawiane) vs zwykłe

Asercje na lokatorze/stronie (`await expect(lokator).toHaveText(...)`) **ponawiają** sprawdzenie aż
do `expect.timeout` (domyślnie 5 s). Zwykłe `expect(wartosc).toBe(...)` sprawdza raz.

| Zamiast (kruche) | Pisz (stabilne) |
|---|---|
| `expect(await el.textContent()).toBe('1')` | `await expect(el).toHaveText('1')` |
| `expect(await el.isVisible()).toBe(true)` | `await expect(el).toBeVisible()` |
| `expect(await page.title()).toBe('X')` | `await expect(page).toHaveTitle('X')` |
| `expect(page.url()).toContain('/koszyk')` | `await expect(page).toHaveURL(/\/koszyk/)` |
| `expect(await list.count()).toBe(2)` | `await expect(list).toHaveCount(2)` |
| `await page.waitForTimeout(500)` | asercja na stanie, na który czekasz |

Pomiar w `assets/niestabilny`: wzorzec z lewej kolumny – 12/40 porażek (30 %), z prawej – 0/40.

Najczęściej używane: `toBeVisible`, `toBeHidden`, `toBeEnabled/Disabled`, `toBeChecked`,
`toHaveText` (dokładny/regex), `toContainText`, `toHaveValue`, `toHaveAttribute`, `toHaveClass`,
`toHaveCount`, `toHaveURL`, `toHaveTitle`, `toHaveScreenshot` (regresja wizualna –
`references/regresja-wizualna.md`), `toMatchAriaSnapshot`.

**Asercje miękkie** – zbierają kilka niezgodności w jednym przebiegu (test i tak kończy się porażką):
```js
await expect.soft(page).toHaveTitle('Sklep Danaco');
await expect.soft(page.getByRole('heading', { level: 1 })).toHaveText('Sklep Danaco');
```
**Własny limit dla jednej asercji:** `await expect(el).toBeVisible({ timeout: 15_000 })` – zamiast
podnosić globalny `timeout`.
**Odpytywanie dowolnej wartości:** `await expect.poll(() => licznikZBazy()).toBe(3)` lub
`await expect(async () => { … }).toPass({ timeout: 10_000 })`.

## 3. ARIA snapshot – struktura dostępności jako asercja

Sprawdzone: test „ARIA snapshot struktury listy” przechodzi w 369 ms.
```js
await expect(page.getByRole('list', { name: 'Produkty' })).toMatchAriaSnapshot(`
  - list "Produkty":
    - listitem:
      - text: Kubek Danaco – 39,00 zł
      - button "Wybierz Kubek Danaco"
`);
```
Lepsze niż porównywanie HTML: odporne na zmianę klas/znaczników, a łapie utratę roli, etykiety lub
kolejności. Wartości zmienne zapisuj wyrażeniem regularnym: `- text: /Kubek Danaco – \d+,\d{2} zł/`.

## 4. Sieć: obserwowanie, mockowanie, sprawdzanie żądań

```js
// mock – testuj stany frontu niezależnie od backendu (błąd 503, pusta lista, wolne API)
await page.route('**/api/produkty', (r) => r.fulfill({ status: 503, body: 'awaria' }));
await page.route('**/api/produkty', async (r) => { const odp = await r.fetch(); const j = await odp.json();
  j.push({ id: 9, nazwa: 'Dodany w teście', cena: 1 }); await r.fulfill({ response: odp, json: j }); });
await page.route('**/*.{png,jpg,webp}', (r) => r.abort());        // przyspiesz test: bez obrazów

// sprawdzenie, CO strona wysłała (treść żądania)
const [req] = await Promise.all([
  page.waitForRequest('**/api/zamowienie'),
  page.getByRole('button', { name: 'Zamów' }).click(),
]);
expect(JSON.parse(req.postData())).toEqual({ email: 'ola@example.pl', produkt: 2 });

// czekanie na odpowiedź (gdy UI nie daje widocznego sygnału)
const odp = page.waitForResponse((r) => r.url().includes('/api/dane') && r.ok());
await page.getByRole('button', { name: 'Odśwież' }).click();
await odp;
```
Zasada: mockuj na granicy systemu (zewnętrzne API, płatności, mapy), a nie własny backend w testach
ścieżek krytycznych – tam test ma przejść przez prawdziwy stos.

## 5. Testy API bez przeglądarki (fixture `request`)

```js
test('API zamówienia', async ({ request }) => {
  const r = await request.post('/api/zamowienie', { data: { email: 'a@b.pl', produkt: 1 } });
  expect(r.status()).toBe(201);
  expect(await r.json()).toEqual({ numer: 'ZAM-1001' });
});
```
17 ms na test (sprawdzone). Używaj do przygotowania danych (utwórz użytkownika przez API, potem
testuj UI) i do szybkich kontroli kontraktu. Pełne testy API jako pliki tekstowe – skill `hurl`.

## 6. Czas, strefa, język

```js
await page.clock.setFixedTime(new Date('2026-12-24T10:00:00+01:00'));  // przed goto
// config: use: { locale: 'pl-PL', timezoneId: 'Europe/Warsaw', colorScheme: 'dark' }
```
Bez ustalonego czasu testy z datami („za 3 dni”, kalendarz, promocje do…) pękają raz w roku albo
o północy UTC. `page.clock.install()` + `page.clock.runFor(60_000)` przesuwa timery (np. wylogowanie
po bezczynności) bez czekania.

## 7. Dostępność w teście funkcjonalnym (axe-core)

`npm i -D @axe-core/playwright` (4.13.0 zainstalowane w 0,6 s z pamięci npm, sprawdzone):
```js
import AxeBuilder from '@axe-core/playwright';
const w = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa']).analyze();
expect(w.violations).toEqual([]);
```
Uruchamiaj PO załadowaniu treści dynamicznej (asercja na liście przed `analyze()`), inaczej axe
sprawdzi pusty szkielet. Audyt całych witryn i raporty WCAG – skill `pa11y`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/lokatory-i-asercje.md`
