---
skill: puppeteer-node
danaco-id: danaco-id-1098
program: puppeteer-node
plik: references/wzorce-skryptow.md
temat: "Wzorce skryptów puppeteer-core: logowanie i ciasteczka, przechwytywanie żądań, osobne konteksty, przejście po wielu stronach, zapis danych"
---

# Wzorce skryptów puppeteer-core

Kiedy czytać ten plik: gdy skrypt `puppeteer-node` ma zalogować się do serwisu, zachować sesję,
blokować albo podmieniać żądania sieci, odwiedzić wiele adresów jedną przeglądarką albo zapisać
zebrane dane. Wszystkie fragmenty są CommonJS (`require`) — tak jak wymaga nakładka.

## Szkielet każdego skryptu

```js
const puppeteer = require('puppeteer-core');
(async () => {
  const przegladarka = await puppeteer.launch({
    executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  try {
    const strona = await przegladarka.newPage();
    // kroki
  } catch (blad) {
    console.error(`błąd: ${blad.message}`);
    process.exitCode = 1;
  } finally {
    await przegladarka.close();
  }
})();
```

`process.exitCode = 1` zamiast `process.exit(1)` pozwala wykonać `finally` i zamknąć Chrome.

## Logowanie i sesja

```js
await strona.goto('https://panel.example.com/login');
await strona.type('#email', process.env.PANEL_LOGIN);
await strona.type('#haslo', process.env.PANEL_HASLO);
await Promise.all([strona.waitForNavigation(), strona.click('button[type=submit]')]);
const ciasteczka = await strona.cookies();
require('fs').writeFileSync('sesja.json', JSON.stringify(ciasteczka), { mode: 0o600 });
```

Kolejne uruchomienie: `await strona.setCookie(...JSON.parse(fs.readFileSync('sesja.json')))` przed
`goto`. Dane logowania tylko ze zmiennych środowiskowych, plik sesji z prawami 600 i usunięty po
pracy. Odizolowana sesja w tej samej przeglądarce: `await przegladarka.createBrowserContext()`
i `kontekst.newPage()` — ciasteczka kontekstów się nie mieszają.

## Przechwytywanie żądań

```js
await strona.setRequestInterception(true);
strona.on('request', (zadanie) => {
  if (['image', 'font', 'media'].includes(zadanie.resourceType())) zadanie.abort();
  else zadanie.continue();
});
```

Sprawdzone 2026-10-10: obraz z nieosiągalnego adresu został zablokowany, strona załadowała się bez
czekania. Każde żądanie musi dostać `continue`, `abort` albo `respond` — pominięte zawiesza stronę.
Podmiana odpowiedzi API do testu stanu błędu:
`zadanie.respond({ status: 500, contentType: 'application/json', body: '{"blad":"awaria"}' })`.
Nasłuch odpowiedzi bez przechwytywania: `strona.on('response', (o) => …)` albo
`await strona.waitForResponse((o) => o.url().includes('/api/'))`.

## Wiele stron jedną przeglądarką

```js
const adresy = require('fs').readFileSync('adresy.txt', 'utf8').split('\n').filter(Boolean);
const wyniki = [];
for (const adres of adresy) {
  const odpowiedz = await strona.goto(adres, { waitUntil: 'domcontentloaded', timeout: 30000 });
  wyniki.push({ adres, status: odpowiedz?.status(), tytul: await strona.title(),
    h1: await strona.$$eval('h1', (h) => h.map((e) => e.textContent.trim())) });
}
require('fs').writeFileSync('wyniki.json', JSON.stringify(wyniki, null, 2));
```

Jedna przeglądarka i jedna karta są wielokrotnie szybsze niż start Chrome dla każdego adresu.
Przy cudzych serwisach dodaj przerwę między adresami i respektuj `robots.txt`; do dużego skrobania
lepsze są `scrapy` albo `crwl`.

## Urządzenia mobilne i język

```js
await strona.emulate(puppeteer.KnownDevices['iPhone 13']);
await strona.setExtraHTTPHeaders({ 'Accept-Language': 'pl-PL' });
await strona.emulateTimezone('Europe/Warsaw');
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `puppeteer-node` · danaco-id-1098 · plik `references/wzorce-skryptow.md`
