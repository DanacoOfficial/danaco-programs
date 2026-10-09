---
name: playwright
description: "Pakiet kompetencji: testy end-to-end i automatyzacja przeglądarek Chromium, Firefox i WebKit na serwerze Danaco Nexus (Playwright 1.63, bez okna). Uczy pisać testy odporne na zmiany (lokatory po roli, asercje web-first, mock sieci, logowanie storageState, profile telefonów), diagnozować porażki i testy niestabilne bez GUI (`playwright trace`, --repeat-each), budować bramkę CI z kodami wyjścia, robić przegląd responsywności w trzech silnikach z automatycznym wykrywaniem usterek oraz PDF/zrzuty stron generowanych przez JavaScript. Użyj, gdy trzeba przetestować stronę lub aplikację web klienta jak użytkownik, sprawdzić ją w Safari/WebKit i na telefonie, zeskrobać treść SPA, zrobić zrzut lub PDF strony, albo naprawić błędy „Executable doesn't exist”, „two different versions of @playwright/test”, padający WebKit lub test, który „czasem nie przechodzi”."
---

# Playwright – testy E2E i automatyzacja przeglądarek

Playwright steruje prawdziwymi silnikami przeglądarek (Chromium ≈ Chrome/Edge, Firefox, WebKit ≈
Safari): wykonuje JavaScript strony, klika, wypełnia formularze, przechwytuje sieć, robi zrzuty i PDF.
To najszersza bramka jakości dla stron i aplikacji klientów Danaco: sprawdza zachowanie widziane
przez użytkownika, a nie implementację.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Ścieżki użytkownika (zakup, rejestracja, formularz, panel) w kilku przeglądarkach | **Playwright** (`@playwright/test`) |
| Zrzut/PDF strony generowanej przez JS, skrobanie SPA | **Playwright** (CLI lub `scripts/`) |
| Przegląd responsywności przed oddaniem strony | **Playwright** (`scripts/przeglad-responsywny.mjs`) |
| Logika funkcji/komponentu bez przeglądarki | `vitest` (setki testów na sekundę) |
| Kontrakt API, statusy, czasy odpowiedzi | `hurl` (testy jako pliki tekstowe) |
| Wydajność pod obciążeniem | `k6` |
| Core Web Vitals, budżety wydajności/SEO | `lhci`, `lighthouse` |
| Audyt WCAG całej witryny z raportem | `pa11y` (w teście E2E: `@axe-core/playwright`) |
| Porównanie wyglądu z wzorcem | `regresja-wizualna` (`toHaveScreenshot`, BackstopJS) |
| Statyczny HTML bez JS | `curl` – 100× szybszy |
| Interaktywne „rozejrzenie się” agenta po stronie | `playwright-mcp` |

Nie używaj E2E do sprawdzania wszystkich kombinacji danych (to robota testów jednostkowych) ani do
mierzenia wydajności (czasy w testach E2E są zaszumione).

## 2. Model mentalny specjalisty

1. **Test opisuje zachowanie, nie implementację.** „Klient wybiera Notes A5, podaje e-mail, widzi numer
   zamówienia” – a nie „klik w `div.card:nth-child(2) > button`”. Lokatory po roli i etykiecie
   przeżywają refaktoryzację CSS i przy okazji wymuszają dostępność.
2. **Nie czekaj czasem, czekaj na stan.** Każda akcja i asercja web-first ponawia się do skutku.
   `waitForTimeout` w teście to prawie zawsze błąd (pomiar: 30 % porażek → 0 %).
3. **Każdy test niezależny.** Własny kontekst przeglądarki (domyślnie), własne dane (przez API
   w fixture), żadnej zależności od kolejności. Dzięki temu testy idą równolegle i dają się ponawiać.
4. **Piramida, nie lodowy rożek.** Kilka–kilkadziesiąt testów E2E na ścieżki krytyczne biznesowo +
   stany brzegowe (błąd API, pusta lista, walidacja) przez mock sieci; reszta niżej (vitest, hurl).
5. **Czerwony test to informacja, niestabilny – dług.** `flaky` naprawiasz w tym samym cyklu; ponowienia
   (`retries`) tylko go ujawniają.
6. **Testuj to, co trafi na produkcję:** zbudowaną paczkę (`vite preview`, `next start`) w silnikach,
   których używają klienci (Chromium + WebKit + telefon).

## 3. Środowisko Nexusa (sprawdzone 01.10.2026)

- Wersja: **1.63.0** (`playwright --version`); silniki w `/danaco-nexus/danaco-programs/web/playwright`:
  `chromium-1243`, `chromium_headless_shell-1243`, `firefox-1543`, `webkit-2359`, `ffmpeg-1011`.
- `PLAYWRIGHT_BROWSERS_PATH` z pam_env = `/danaco-nexus/danaco-cache/playwright` (tylko Chromium). Nakładka
  `playwright` przestawia ją sama; **lokalne `node_modules/.bin/playwright` – nie**, więc przed testami
  w Firefox/WebKit: `export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright`
  (robi to `scripts/bramka-e2e.sh`).
- Projekt z lokalnym `@playwright/test` uruchamiaj **lokalną binarką** (`node_modules/.bin/playwright
  test`); globalna daje „two different versions of @playwright/test”. Wersja lokalna = 1.63.0, inaczej
  szuka innych numerów przeglądarek (`scripts/przygotuj-projekt.sh` przypina ją sam).
- **WebKit naprawiony 01.10.2026:** nie startował (brak `libgstcodecparsers-1.0`, `libmanette-0.2`,
  `libhidapi-hidraw` w systemie; potem SIGSEGV w `libatk-bridge`). Biblioteki dodane przenośnie do
  `webkit-2359/minibrowser-wpe/sys/lib`, w `pw_run.sh` dopisane `NO_AT_BRIDGE=1`. Teraz 15/15 testów
  przykładu 01 przechodzi w Chromium, WebKit i profilu Pixel 7.
- Bez ekranu: `codegen`, `--headed`, `--debug`, `--ui` nie mają sensu; zamiast GUI śladu –
  `playwright trace actions|errors|requests|console` (wiersz poleceń).
- Współdzielony serwer: `--workers=2` (domyślnie tyle, ile rdzeni = 32), porty tylko 127.0.0.1,
  `trace/video: 'retain-on-failure'`, po pracy `rm -r test-results wyniki`.
- `playwright install` **nie uruchamiaj** – „brak przeglądarki” to na Nexusie zła ścieżka lub wersja.

## 4. Przepisy

### A. Nowy zestaw testów E2E dla projektu klienta
1. `scripts/przygotuj-projekt.sh KATALOG` – `package.json`, lokalny `@playwright/test@1.63.0`,
   `playwright.config.mjs` (timeouty, `forbidOnly`, `retries` w CI, `workers: 2`, raport JSON,
   `trace: retain-on-failure`, `locale: pl-PL`) i test dymny.
2. Ustaw `webServer` na zbudowaną paczkę (`npm run build && npm run preview -- --port 19000 --strictPort`).
   Jeśli projekt ma tylko serwer dev – użyj go, ale zapisz to w raporcie jako ograniczenie.
3. Wypisz 3–7 ścieżek krytycznych z perspektywy biznesu (zakup, kontakt, logowanie, wyszukiwanie)
   i dla każdej: ścieżka szczęśliwa + najważniejszy stan błędu (walidacja, awaria API przez
   `page.route`, pusta lista). Wzorzec: `examples/01-e2e-sklep/tests/sklep.spec.mjs`.
4. Lokatory: rola → etykieta → tekst → `data-testid` → CSS (`references/lokatory-i-asercje.md`).
   Jeśli elementu nie da się znaleźć po roli/etykiecie – zgłoś to jako usterkę dostępności.
5. Dodaj test „czysta konsola”: `pageerror`, `console.error`, `requestfailed` = porażka.
6. Projekty: chromium + webkit + telefon (`devices['Pixel 7']` lub `['iPhone 13']`).
7. Uruchom `scripts/bramka-e2e.sh KATALOG`, potem **sprawdź zęby testów**: zepsuj celowo jedną regułę
   aplikacji (np. walidację) – co najmniej jeden test musi się zaczerwienić (przykład 01: 15/15 → 1 nieudany).
8. `--repeat-each=10` na nowych testach przed oddaniem – 0 porażek.

### B. Test „czasem nie przechodzi”
1. Zmierz: `node_modules/.bin/playwright test plik -g "tytuł" --repeat-each=20 --workers=4`.
2. Ślad: `--trace=retain-on-failure`, potem `playwright trace open …/trace.zip` → `trace actions`
   (oś czasu z ✗) → `trace errors` (oczekiwane/otrzymane) → `trace requests`.
3. Dopasuj przyczynę z tabeli w `references/diagnoza-i-stabilnosc.md` §2 (odczyt bez czekania,
   wspólne dane, data, animacja/baner, zbyt ogólny lokator, start przed serwerem).
4. Napraw, potwierdź tym samym pomiarem (0/20). Wzorzec: `examples/02-flaky-diagnoza`.

### C. Przegląd responsywności strony przed oddaniem
`node scripts/przeglad-responsywny.mjs URL --przegladarki chromium,firefox,webkit` → zrzuty
`<silnik>-<szerokość>.png` i `raport.json`; kod 1, gdy są usterki (overflow z nazwą elementu,
błędy JS/konsoli, HTTP ≥ 400, obrazy bez wymiarów, cele dotyku < 24 px). Obejrzyj też zrzuty
(Read na PNG) – automat nie oceni estetyki, kolejności treści ani ucięć tekstu. Wzorzec: `examples/03-zrzuty-responsywne`.

### D. Zrzut lub PDF jednej strony
- Zrzut: `playwright screenshot [--full-page] [--device="iPhone 13"] URL plik.png` i `test -s plik.png`.
- PDF do druku/klienta: `node scripts/pdf-z-strony.mjs URL wynik.pdf --stopka --czekaj-na '#tresc'`,
  kontrola `pdfinfo`, `pdffonts`, `pdftotext` (`references/cli-i-skrypty.md` §4).

### E. Logowanie, role, dane testowe
Projekt `setup` zapisuje `storageState`, projekty zależne go wczytują; dane testowe przez fixture
z `request` (szybko, sprzątanie po teście). Hasła tylko ze zmiennych/sekretów CI.
`references/konfiguracja-i-ci.md` §3–4.

### F. Bramka w CI
`scripts/bramka-e2e.sh KATALOG [--flaky-blokuje]`: 0 zielono, 1 nieudane, 2 niestabilne (z flagą),
3 brak testów/konfiguracji. W zewnętrznym CI: `npx playwright install --with-deps`, reporter
`github,html`, artefakt z raportem przy porażce (`references/konfiguracja-i-ci.md` §6).

## 5. Kryteria jakości efektu

Dobry zestaw testów E2E:
- pokrywa ścieżki krytyczne biznesowo i ich najważniejsze stany błędu, a nie „wszystkie przyciski”;
- 0 `waitForTimeout`, 0 selektorów po klasach generowanych; lokatory po roli/etykiecie ≥ 80 %;
- przechodzi `--repeat-each=10` bez porażek i z `--workers` > 1 (niezależność);
- łapie celowo wprowadzony błąd (sprawdzone, nie założone);
- działa w Chromium i WebKit oraz w profilu telefonu, jeśli strona jest publiczna;
- trwa minuty, nie dziesiątki minut (przykład 01: 15 testów × 3 profile = 5,7 s przy 2 workerach);
- przy porażce zostawia ślad (`trace`) i czytelny komunikat – ktoś inny zdiagnozuje go bez autora.

Dobry zrzut/PDF: plik niepusty, właściwy wymiar (A4 = 594.96 × 841.92 pt), fonty osadzone, treść
dynamiczna załadowana (asercja na elemencie przed zrzutem), brak elementów ekranowych w druku.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Testy uruchomione lokalną binarką, wersja `@playwright/test` = 1.63.0.
- [ ] Wynik bramki wklejony (zaliczone/nieudane/niestabilne, czas) – z tego przebiegu, nie z pamięci.
- [ ] `--repeat-each=10` na nowych/zmienionych testach: 0 porażek.
- [ ] Celowa usterka w aplikacji wykryta przez testy (opisz, jaka).
- [ ] Chromium + WebKit (+ telefon) – albo jawnie napisane, dlaczego nie.
- [ ] Brak `test.only`, `waitForTimeout`, `force: true`, haseł w kodzie; `wyniki/.auth/` w `.gitignore`.
- [ ] Serwery pomocnicze zatrzymane (`webServer` lub `kill` po PID), porty 127.0.0.1.
- [ ] `test-results/`, `wyniki/`, `node_modules/` prób usunięte (`rm -r`), zrzuty obejrzane.

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web Danaco:** `eslint` → `vitest` → build (`vite`) → **playwright** → `lhci` / `pa11y` →
  `regresja-wizualna` – od najtańszej do najdroższej.
- **Dane testowe:** `faker` (realistyczne dane PL), `hurl` (przygotowanie stanu przez API).
- **Dostępność:** `@axe-core/playwright` w teście (references/lokatory-i-asercje.md §7) + `pa11y` dla całej witryny.
- **Obrazy:** zrzuty → `magick compare`/`regresja-wizualna-obrazow` (różnice), `oxipng` (rozmiar).
- **PDF:** `pdf-z-strony.mjs` → `qpdf`/`pdfcpu` (łączenie, metadane) → `verapdf` (PDF/A).
- **Jakość testów:** `testy-mutacyjne-i-pokrycie` (Stryker mierzy, czy testy jednostkowe łapią
  błędy; dla E2E – ręczna kontrola mutacją z przepisu A.7).
- **Interaktywnie:** `playwright-mcp` (agent ogląda stronę), potem utrwal ustalenia jako test.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Piszesz testy: który lokator, która asercja, mock sieci, API, zegar, ARIA snapshot, axe | `references/lokatory-i-asercje.md` |
| Konfiguracja, projekty/przeglądarki, logowanie `storageState`, fixtures, sharding, CI | `references/konfiguracja-i-ci.md` |
| Test czerwony lub niestabilny, błąd startu silnika, analiza śladu bez GUI | `references/diagnoza-i-stabilnosc.md` |
| Zrzut/PDF z CLI, skrypt Node z biblioteką, skrobanie SPA, kontrola PDF | `references/cli-i-skrypty.md` |
| Nowy projekt testów | `scripts/przygotuj-projekt.sh KATALOG [--bez-szablonu]` |
| Uruchomienie z werdyktem dla CI | `scripts/bramka-e2e.sh KATALOG [--flaky-blokuje] [args playwright test]` |
| Przegląd responsywności | `node scripts/przeglad-responsywny.mjs URL [--katalog D] [--szerokosci …] [--przegladarki …] [--pelna]` |
| PDF do druku | `node scripts/pdf-z-strony.mjs URL wynik.pdf [--format A4] [--margines 15mm] [--poziomo] [--czekaj-na SEL] [--stopka] [--tlo]` |
| Wzorzec kompletnych testów sklepu (3 profile, mock, walidacja, konsola) | `examples/01-e2e-sklep/` |
| Wzorzec diagnozy i naprawy testu niestabilnego | `examples/02-flaky-diagnoza/` |
| Wzorzec przeglądu responsywności przed/po | `examples/03-zrzuty-responsywne/` |

Licencja: Playwright – Apache 2.0; silniki – licencje open source (BSD/MPL/LGPL), użycie do testów
i renderowania bez ograniczeń komercyjnych.
