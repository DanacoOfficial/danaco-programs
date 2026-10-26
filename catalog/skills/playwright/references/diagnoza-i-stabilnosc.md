---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/diagnoza-i-stabilnosc.md
temat: "Diagnoza czerwonych i niestabilnych testów, analiza śladu bez GUI, silnik, który nie startuje"
---

# Diagnoza porażek i stabilność testów

## Kiedy czytać ten plik

Gdy test jest czerwony albo „czasem nie przechodzi”, gdy silnik przeglądarki nie startuje, albo gdy trzeba przeczytać ślad trace.zip w wierszu poleceń.

Sprawdzone 01.10.2026 na danaco-nexus (Playwright 1.63.0).

## 1. Procedura przy czerwonym teście

1. **Przeczytaj pierwszy błąd, nie ostatni.** Raport `list`/`line` pokazuje oczekiwane i otrzymane;
   `Error Context: …/error-context.md` zawiera snapshot ARIA strony w chwili porażki – często
   wystarczy, żeby zobaczyć, że strona pokazuje komunikat błędu albo inną podstronę.
2. **Rozstrzygnij: błąd aplikacji czy testu?** Uruchom test 20 razy:
   `node_modules/.bin/playwright test plik.spec.mjs -g "tytuł" --repeat-each=20`.
   0/20 porażek → nie odtwarza się (zależność od kolejności/danych – patrz §3); 20/20 → deterministyczny
   (najpewniej błąd aplikacji albo nieaktualny test); kilka/20 → test niestabilny (§2).
3. **Ślad bez GUI – `playwright trace`** (sprawdzone na śladzie z `assets/niestabilny`):
   ```bash
   node_modules/.bin/playwright trace open test-results/<test>/trace.zip
   node_modules/.bin/playwright trace actions        # oś czasu kroków z czasami i (porażka) przy porażce
   node_modules/.bin/playwright trace errors         # błąd ze stosem, oczekiwane/otrzymane
   node_modules/.bin/playwright trace requests       # sieć: statusy, czasy
   node_modules/.bin/playwright trace console        # konsola przeglądarki
   node_modules/.bin/playwright trace screenshot <id-akcji>   # zrzut z danego kroku
   node_modules/.bin/playwright trace close
   ```
   Przykład z oś czasu: `Click 39ms` → `Wait for timeout 303ms` → `Get text content 3ms` →
   `Expect "toBe" (porażka)` (Expected "1", Received "0") – od razu widać sen zamiast asercji web-first.
   Pełny podgląd GUI: `playwright show-trace --host 127.0.0.1 --port 19011 trace.zip` + tunel SSH.
4. **Napraw przyczynę, potem potwierdź** tym samym `--repeat-each=20`. Zmiana `timeout` na większy
   to naprawa tylko wtedy, gdy operacja naprawdę trwa długo (raport z przetwarzania, eksport PDF).

## 2. Niestabilność – przyczyny i naprawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Pada co kilka uruchomień, „Received: 0” | odczyt stanu bez czekania (`textContent()`, `isVisible()`, `count()`) | asercja web-first `await expect(lok).toHaveText()` (30 % → 0 % w przykładzie 02) |
| Pada tylko w CI / przy `--workers>1` | wspólne dane (to samo konto, ten sam rekord) | dane per test/worker (fixture tworzący dane przez API), `test.describe.configure({ mode: 'serial' })` tylko wyjątkowo |
| Pada po północy / 1. dnia miesiąca | zależność od bieżącej daty | `page.clock.setFixedTime(...)`, `timezoneId` w configu |
| Klik „nie działa”, element przykryty | animacja, baner cookies, toast | zamknij baner w fixture; `await expect(el).toBeEnabled()`; nie `force: true` (ukrywa realny błąd UX) |
| `strict mode violation: … resolved to 2 elements` | lokator zbyt ogólny | zawęź (`filter`, kontener, `exact: true`) |
| `Target page, context or browser has been closed` | test nie czeka na `await`, albo silnik się wywrócił | brakujący `await`; przy starcie – §4 |
| Przechodzi lokalnie, pada w WebKit | różnica silnika (daty `new Date('2026-10-01 10:00')`, `structuredClone`, CSS) | odtwórz `--project=webkit`, napraw kod aplikacji, nie test |
| Losowe `net::ERR_CONNECTION_REFUSED` na starcie | testy ruszyły przed serwerem | `webServer.url` (Playwright czeka na 2xx/3xx) zamiast `sleep` |
| Zrzuty różnią się o kilka pikseli | fonty, antyaliasing, animacje, kursor | `references/regresja-wizualna.md` (maski, `animations: 'disabled'`, progi) i skill `reg-cli` |

`retries` w CI wykrywają niestabilność (status `flaky`), ale jej nie naprawiają. Polityka Danaco:
`flaky` w raporcie = zadanie naprawy w tym samym cyklu; `scripts/kontrola-e2e.sh --flaky-blokuje`
zwraca wtedy kod 2.

## 3. Test zależny od kolejności

Objaw: przechodzi pojedynczo, pada w pełnym przebiegu (lub odwrotnie). Sprawdź:
`--workers=1` vs domyślnie, `fullyParallel: true`, kolejność plików. Przyczyna to prawie zawsze stan
współdzielony: baza, localStorage z `storageState` modyfikowany przez inny test, zmienna modułu
w pliku testu. Każdy test ma zaczynać od świeżego kontekstu (domyślnie tak jest) i własnych danych.

## 4. Środowisko Nexusa – błędy startu

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `Executable doesn't exist at /danaco-nexus/danaco-cache/browsers/playwright/firefox-…` / `webkit-…` | `PLAYWRIGHT_BROWSERS_PATH` z pam_env wskazuje katalog z samym Chromium | `export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright` (nakładka `playwright` robi to sama; lokalne `node_modules/.bin/playwright` – nie) |
| `Executable doesn't exist … chromium-12xx` (inny numer) | w projekcie inna wersja `@playwright/test` niż 1.63.0 | przypnij `@playwright/test@1.63.0` (`scripts/przygotuj-projekt.sh` robi to sam) |
| `You have two different versions of @playwright/test` | globalna binarka + lokalny moduł (nawet tej samej wersji) | uruchamiaj `node_modules/.bin/playwright test` |
| WebKit: `libgstcodecparsers-1.0.so.0: cannot open shared object file` | brak bibliotek systemowych (Ubuntu resolute) | naprawione 01.10.2026: biblioteki w `webkit-2359/minibrowser-wpe/sys/lib`; jeśli wróci (nowa wersja WebKita) – ta sama procedura, opis w `weryfikacja-2026-10-01/kopie-programow/playwright-webkit-sys-lib.opis.txt` |
| WebKit: kod 139, `Naruszenie ochrony pamięci`, w gdb `spi_register_object_to_path` (libatk-bridge) | mostek dostępności AT-SPI bez magistrali D-Bus | `NO_AT_BRIDGE=1` (dopisane na stałe w `pw_run.sh`) |
| `playwright screenshot` kończy się kodem 0, ale pliku brak | silnik padł po nawigacji (jak wyżej) | zawsze sprawdzaj `test -s plik.png`; diagnoza: `DEBUG=pw:browser playwright screenshot …` |
| Raport HTML „wisi” po testach | reporter `html` próbuje otworzyć przeglądarkę | `open: 'never'` |
| Brak miejsca na dysku po kilku dniach | `trace: 'on'`/`video: 'on'`, `test-results/` nieczyszczone | `retain-on-failure`; `rm -r test-results wyniki` po pracy |

## 5. Diagnoza w przeglądarce bez testu

```bash
DEBUG=pw:browser,pw:api playwright screenshot -b webkit URL plik.png   # log startu silnika i wywołań API
PWDEBUG=console node_modules/.bin/playwright test -g "tytuł"           # obiekt playwright w konsoli strony
```
`--debug`, `--ui`, `codegen` wymagają ekranu – na serwerze nie działają (UI mode da się wystawić:
`--ui-host 127.0.0.1 --ui-port 19012` + tunel SSH, ale to rzadko potrzebne, skoro jest `playwright trace`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/diagnoza-i-stabilnosc.md`
