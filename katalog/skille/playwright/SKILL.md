---
name: playwright
description: "Testuje strony i aplikacje web end-to-end w Chromium, Firefoksie i WebKicie (Playwright 1.63, bez okna): lokatory po roli, asercje web-first, mock sieci, logowanie storageState, profile telefonów, kontrola w CI z kodami wyjścia, diagnoza testów niestabilnych przez playwright trace w wierszu poleceń, maszynowa ocena wyniku wizualnego (zrzuty w 3 szerokościach, kontrast, przepełnienia, nawigacja klawiaturą, porównanie z wzorcem) w pętli „zbuduj, zrzut, oceń, popraw”, przegląd responsywności w trzech silnikach oraz zrzuty i PDF stron generowanych przez JavaScript. Używaj zawsze, gdy zbudowałeś lub zmieniłeś stronę, ekran albo komponent i trzeba sprawdzić, jak wygląda i działa na telefonie i komputerze, a także gdy trzeba przetestować stronę jak użytkownik, sprawdzić ją w Safari/WebKit albo na telefonie, zrobić zrzut lub PDF strony, zeskrobać SPA, naprawić test, który czasem nie przechodzi, albo błąd Executable doesn't exist, także gdy użytkownik nie wymienia Playwrighta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1046
  program: playwright
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "1.63.0"
---

# Playwright

Playwright steruje prawdziwymi silnikami (Chromium ≈ Chrome i Edge, Firefox, WebKit ≈ Safari):
wykonuje JavaScript strony, klika, wypełnia formularze, przechwytuje sieć, robi zrzuty i PDF. To
najszersza kontrola jakości stron klientów, bo sprawdza zachowanie widziane przez użytkownika, a nie
implementację.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `playwright` → `/danaco-nexus/danaco-programs/bin/playwright` → `kod/node/bin/playwright` (globalny pakiet `playwright` i `@playwright/test` 1.63.0) |
| silniki | `/danaco-nexus/danaco-programs/web/playwright`: `chromium-1243`, `chromium_headless_shell-1243`, `firefox-1543`, `webkit-2359`, `ffmpeg-1011` |
| `PLAYWRIGHT_BROWSERS_PATH` | z pam_env `/danaco-nexus/danaco-cache/browsers/playwright` (tylko Chromium); nakładka przestawia ją na pełny zestaw, lokalne `node_modules/.bin/playwright` — nie |
| moduł w testach | globalny przez `NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules` (CommonJS) albo lokalny `@playwright/test@1.63.0` (`scripts/przygotuj-projekt.sh`) |
| bez ekranu | `codegen`, `--headed`, `--ui`, `show-trace` nie mają sensu; ślad czytaj `playwright trace …` |

Nie uruchamiaj `playwright install`: „Executable doesn't exist” na Nexusie oznacza złą ścieżkę
przeglądarek albo inną wersję lokalnego `@playwright/test`, nie brak silnika. Serwer jest
współdzielony: `workers: 2`, porty tylko na 127.0.0.1, `trace: 'retain-on-failure'`.

Kiedy co innego: logika funkcji bez przeglądarki — `vitest`; kontrakt API — `hurl`; obciążenie —
`k6`; Core Web Vitals — `lhci`, `lighthouse`; audyt WCAG witryny — `pa11y` (w teście
`@axe-core/playwright`); porównanie z wzorcem obrazu — `odiff`, `backstop`; agent oglądający
stronę interaktywnie — `playwright-mcp`; aplikacja Tauri — `tauri-driver` z `wdio`; statyczny
HTML bez JS — `curl`.

## Przepisy

### Zrzut i PDF strony w trzech silnikach

```bash przepis
printf '<!doctype html><html lang="pl"><meta charset="utf-8"><h1>Zażółć gęślą jaźń</h1>' > s.html
playwright screenshot --full-page file://$PWD/s.html chromium.png
playwright screenshot -b firefox file://$PWD/s.html firefox.png
playwright screenshot -b webkit --viewport-size=390,844 file://$PWD/s.html webkit.png
playwright pdf file://$PWD/s.html strona.pdf
file chromium.png webkit.png strona.pdf
# oczekiwane: chromium.png: PNG image data, 1280 x 720
# oczekiwane: PNG image data, 390 x 844
# oczekiwane: PDF document, version 1.4
```

Zrzut strony z danymi ładowanymi przez JS: `--wait-for-selector='#wykres canvas'`. Profil
telefonu: `--device="iPhone 13"` (wybiera silnik z profilu). PDF z marginesami, stopką i
oczekiwaniem na treść robi `scripts/pdf-z-strony.mjs` (tylko Chromium).

### Test e2e bez instalacji w projekcie (moduł globalny)

```bash przepis
printf '<!doctype html><meta charset="utf-8"><button onclick="document.querySelector(%s).textContent=%s">Zamów</button><p></p>' "'p'" "'Zamówiono'" > s.html
mkdir t
cat > t/zamow.spec.js <<'JS'
const { test, expect } = require('@playwright/test');
test('zamówienie', async ({ page }) => {
  await page.goto('file://' + __dirname + '/../s.html');
  await page.getByRole('button', { name: 'Zamów' }).click();
  await expect(page.getByText('Zamówiono')).toBeVisible();
});
JS
printf '%s\n' "const { defineConfig, devices } = require('@playwright/test');" "module.exports = defineConfig({ testDir: './t', workers: 2, reporter: 'list', projects: [{ name: 'chromium', use: devices['Desktop Chrome'] }, { name: 'webkit', use: devices['Desktop Safari'] }] });" > playwright.config.js
NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules playwright test
# oczekiwane: [webkit] › t/zamow.spec.js
# oczekiwane: 2 passed
```

Do jednorazowej kontroli wystarczy moduł globalny i CommonJS (`require`). W ESM (`import`) albo
w projekcie klienta zainstaluj lokalny `@playwright/test` skryptem paczki i uruchamiaj lokalną
binarką — globalna binarka z lokalnym modułem daje „two different versions of @playwright/test”.

### Kontrola w CI na wzorcowym sklepie (trzy profile, mock sieci)

```bash przepis
# limit: 300
cp -a $SKILL_DIR/assets/sklep/. .
$SKILL_DIR/scripts/przygotuj-projekt.sh . --bez-szablonu >/dev/null
PORT=$((20000 + RANDOM % 20000)) $SKILL_DIR/scripts/kontrola-e2e.sh .
# oczekiwane: 15 passed
# oczekiwane: KONTROLA: zaliczone=15 nieudane=0 niestabilne=0
```

`assets/sklep` to kompletny wzorzec: `app/serwer.mjs` (strona i API z walidacją), konfiguracja
z `webServer`, trzema projektami (Chromium, WebKit, Pixel 7) i `locale: pl-PL`, pięć testów
(ścieżka szczęśliwa, walidacja, awaria API przez `page.route`, czysta konsola). Kontrola zwraca
0 zielono, 1 testy nieudane, 2 niestabilne (z `--flaky-blokuje`), 3 brak testów lub konfiguracji.
Sprawdź też „zęby” testów: wyłącz celowo jedną regułę aplikacji — co najmniej jeden test musi
się zaczerwienić.

### Ślad porażki bez GUI

```bash przepis
# limit: 300
cp -a $SKILL_DIR/assets/niestabilny/. .
$SKILL_DIR/scripts/przygotuj-projekt.sh . --bez-szablonu >/dev/null
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
node_modules/.bin/playwright test tests/zly.spec.mjs --repeat-each=20 --trace=retain-on-failure --reporter=line >/dev/null || true
playwright trace open "$(find test-results -name trace.zip | head -n 1)" >/dev/null
playwright trace actions | grep -o 'Wait for timeout'
FORCE_COLOR=0 playwright trace errors | sed 's/\x1b\[[0-9;]*m//g' | grep -o 'Received: "0"'
playwright trace close
# oczekiwane: Wait for timeout
# oczekiwane: Received: "0"
```

`tests/zly.spec.mjs` czeka stałym `waitForTimeout(300)` na licznik, który zmienia się po
50–450 ms, i pada w ok. 30% przebiegów; `tests/dobry.spec.mjs` z `await expect(lokator).toHaveText('1')`
nie pada nigdy. Oś czasu `trace actions` pokazuje przyczynę wprost: odczyt przed zmianą stanu.
Ponowienia (`retries`) tylko maskują niestabilność. Wyjście `trace` zawiera kody kolorów ANSI
(środowisko ustawia `FORCE_COLOR`) — przed `grep` usuń je `sed`.

### Przegląd responsywności przed oddaniem strony

```bash przepis
cp $SKILL_DIR/assets/responsywna/*.html .
PORT=$((20000 + RANDOM % 20000))
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap "kill $SRV" EXIT; sleep 1
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
node $SKILL_DIR/scripts/przeglad-responsywny.mjs http://127.0.0.1:$PORT/strona.html --katalog przed --przegladarki chromium | grep -m1 'poziomy overflow' || true
node $SKILL_DIR/scripts/przeglad-responsywny.mjs http://127.0.0.1:$PORT/strona-poprawiona.html --katalog po --przegladarki chromium,webkit | tail -n 1
# oczekiwane: poziomy overflow: 91
# oczekiwane: razem usterek: 0
```

Skrypt robi zrzuty `<silnik>-<szerokość>.png` i `raport.json`, a kod 1 zwraca przy usterkach:
poziome przewijanie z nazwą winnego elementu, błędy JS i konsoli, HTTP ≥ 400, obrazy bez
wymiarów, cele dotyku mniejsze niż 24 px. Zrzuty obejrzyj (Read na PNG) — automat nie oceni
estetyki ani uciętych tekstów. Firefox nie loguje 404 obrazka w konsoli, dlatego skrypt patrzy na
odpowiedzi HTTP.

## Pętla wzroku: ocena wyniku wizualnego

Każdą zbudowaną stronę, ekran lub komponent przepuszczasz przez pętlę „zbuduj → zrzut → oceń → popraw”,
zanim ją oddasz. Maszyna mierzy to, co mierzalne (kontrast, przepełnienie, fokus, cele dotyku), a Ty oglądasz
zrzuty (Read na PNG) i odpowiadasz na osiem pytań o hierarchię, rytm i charakter. Samo „zero błędów” nie
oznacza dobrej strony: potrafi przejść pomiary i być goła (przykład w `references/przyklad-petla-na-stronie.md`).
Cały obrót to jedno polecenie (`scripts/petla-wzroku.sh`); budowę stylu i komponentów prowadzą `tailwindcss`
i `shadcn` (mają własne skrypty zrzutów — nie dubluj ich, odsyłaj), regresję dużych zestawów `backstop`,
wydajność `lighthouse`, kod `danaco-quality-check`.

```bash przepis
cp $SKILL_DIR/assets/responsywna/*.html .
$SKILL_DIR/scripts/petla-wzroku.sh . strona.html przed > przed.log || true
$SKILL_DIR/scripts/petla-wzroku.sh . strona-poprawiona.html po > po.log
grep -m1 'poziomy overflow' przed.log
grep -m1 'razem błędów' po.log
ls po/chromium-375.png po/chromium-768.png po/chromium-1280.png
# oczekiwane: poziomy overflow: 916 px > 375 px
# oczekiwane: razem błędów: 0
# oczekiwane: po/chromium-1280.png
```

Kod wyjścia oceny: 0 czysto, 1 są błędy (wypisane z nazwą winnego elementu). Obejrzyj `po/*.png` — raport
nie ocenia estetyki. Pełna tabela progów: `references/progi-oceny.md`.

### Wzorzec i regresja

```bash przepis
cp $SKILL_DIR/assets/responsywna/strona-poprawiona.html .
PORT=$((20000 + RANDOM % 20000))
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap "kill $SRV" EXIT; sleep 1
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
OCENA="node $SKILL_DIR/scripts/ocena-wizualna.mjs http://127.0.0.1:$PORT/strona-poprawiona.html"
$OCENA --katalog a --wzorzec wz --zatwierdz | tail -n 1
$OCENA --katalog b --wzorzec wz --prog-roznicy 0.5 | tail -n 1
ls wz
# oczekiwane: razem błędów: 0
# oczekiwane: chromium-1280.png
```

Wzorzec zatwierdzasz po obejrzeniu zrzutów; przy różnicy ponad próg powstaje `roznica-*.png` do obejrzenia
(`references/regresja-wizualna.md`).

### Wykrywanie usterek kontrastu, fokusu i obcięcia

```bash przepis
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
node $SKILL_DIR/scripts/ocena-wizualna.mjs 'data:text/html;charset=utf-8,<html lang=pl><h1 style="color:%23bbb">Tytuł</h1><p style="color:%23999;font-size:10px">Szary</p><a href="%23" style="outline:none;font-size:16px;padding:10px;display:inline-block">Link</a>' --katalog k --szerokosci 375 | grep -E 'kontrast|fokus' || true
# oczekiwane: kontrast poniżej progu WCAG AA
# oczekiwane: fokus klawiatury niewidoczny
```

## Zasady dobrego testu e2e

1. Test opisuje zachowanie („klient zamawia, widzi numer”), nie implementację. Lokatory: rola →
   etykieta → tekst → `data-testid` → CSS. Element nieosiągalny po roli to usterka dostępności.
2. Nie czekaj czasem, czekaj na stan: asercje web-first ponawiają się same; `waitForTimeout`
   w teście to prawie zawsze błąd.
3. Każdy test niezależny: własny kontekst, własne dane przez API w fixture, brak zależności od
   kolejności — wtedy testy idą równolegle.
4. Kilka–kilkadziesiąt testów na ścieżki krytyczne biznesowo i ich stany błędu; kombinacje danych
   niżej (vitest, hurl). Testuj zbudowaną paczkę (`vite preview`, `next start`) w Chromium,
   WebKit i profilu telefonu.
5. Przed oddaniem: `--repeat-each=10` na nowych testach bez porażek, celowa usterka wykryta,
   brak `test.only`, `force: true`, haseł w kodzie; `test-results/`, `wyniki/` po pracy usunięte.

## Pliki paczki

| Sytuacja | Plik |
|---|---|
| wybór lokatora i asercji, mock sieci, API, zegar, ARIA snapshot, axe | `references/lokatory-i-asercje.md` |
| konfiguracja, projekty i telefony, `storageState`, fixtures, sharding, CI | `references/konfiguracja-i-ci.md` |
| test czerwony lub niestabilny, silnik nie startuje, ślad bez GUI | `references/diagnoza-i-stabilnosc.md` |
| zrzut i PDF z CLI, skrypt Node z biblioteką, skrobanie SPA, kontrola PDF | `references/cli-i-skrypty.md` |
| pętla „zbuduj → zrzut → oceń → popraw”, osiem pytań do zrzutu, warunki zakończenia | `references/petla-wzroku.md` |
| progi liczbowe pomiarów (kontrast, overflow, cele dotyku, fokus) i naprawy | `references/progi-oceny.md` |
| przejście Tab, fokus, okna modalne, scenariusz samą klawiaturą | `references/klawiatura-i-dostepnosc.md` |
| wzorzec, `odiff`, `toHaveScreenshot`, stabilność zrzutu | `references/regresja-wizualna.md` |
| E2E ścieżek krytycznych ze stanami (pusty, ładowanie, błąd) i zrzutami w 3 szerokościach | `references/e2e-sciezki-krytyczne.md` |
| czego agent zwykle nie robi przy ocenie wizualnej | `references/bledy-typowe-agenta.md` |
| zazębienie z `tailwindcss`, `shadcn`, `danaco-quality-check`, `backstop`, `lighthouse` | `references/integracje.md` |
| jak czytać raport na wzorcowej stronie (artefakty a realne usterki) | `references/kalibracja-na-wzorcu.md` |
| rozpracowany obrót pętli na stronie z usterkami | `references/przyklad-petla-na-stronie.md` |
| jeden obrót pętli (serwer, ocena w 3 szerokościach, lista zrzutów) | `scripts/petla-wzroku.sh KATALOG [PLIK] [WYNIKI] [opcje oceny]` |
| ocena wizualna: zrzuty, kontrast, overflow, klawiatura, wzorzec | `node scripts/ocena-wizualna.mjs URL [--katalog D] [--szerokosci …] [--silnik …] [--ciemny] [--wzorzec D [--zatwierdz]] [--prog-roznicy 0.5]` |
| nowy projekt testów z lokalnym `@playwright/test` 1.63.0 | `scripts/przygotuj-projekt.sh KATALOG [--bez-szablonu]` |
| uruchomienie z werdyktem dla CI | `scripts/kontrola-e2e.sh KATALOG [--flaky-blokuje] [argumenty playwright test]` |
| przegląd responsywności | `node scripts/przeglad-responsywny.mjs URL [--katalog D] [--szerokosci …] [--przegladarki …] [--pelna]` |
| PDF do druku | `node scripts/pdf-z-strony.mjs URL wynik.pdf [--format A4] [--margines 15mm] [--poziomo] [--czekaj-na SEL] [--stopka] [--tlo]` |
| wzorzec konfiguracji projektu klienta (webServer, trzy profile, pl-PL, raporty) | `assets/sklep/playwright.config.mjs` |
| wzorzec testów: ścieżka szczęśliwa, walidacja, mock awarii API, czysta konsola | `assets/sklep/tests/sklep.spec.mjs` |
| aplikacja do wzorca (strona sklepu i API z walidacją e-maila) | `assets/sklep/app/index.html`, `assets/sklep/app/serwer.mjs` |
| antywzorzec testu niestabilnego (sen i odczyt bez czekania) | `assets/niestabilny/tests/zly.spec.mjs` |
| naprawiony test z asercją web-first | `assets/niestabilny/tests/dobry.spec.mjs` |
| strona z losowo opóźnionym licznikiem i jej konfiguracja | `assets/niestabilny/strona.html`, `assets/niestabilny/playwright.config.mjs` |
| strona z typowymi usterkami responsywności (tabela, logo 404, małe cele dotyku) | `assets/responsywna/strona.html` |
| ta sama strona po naprawach, do porównania przed i po | `assets/responsywna/strona-poprawiona.html` |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Executable doesn't exist` | lokalna binarka z `PLAYWRIGHT_BROWSERS_PATH` z pam_env albo inna wersja `@playwright/test` | `export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright`, wersja 1.63.0 |
| `Cannot find module '@playwright/test'` | moduł globalny poza `NODE_PATH` | `NODE_PATH=…/kod/node/lib/node_modules` (CommonJS) albo lokalna instalacja |
| `two different versions of @playwright/test` | globalna binarka i lokalny moduł | `node_modules/.bin/playwright test` |
| test pada co któryś przebieg | sen zamiast asercji web-first, wspólne dane, start przed serwerem | `references/diagnoza-i-stabilnosc.md` |
| 32 procesy przeglądarek | domyślnie tyle workerów, ile rdzeni | `workers: 2` |
| WebKit pada na brak bibliotek | stary wpis sprzed 01.10.2026 | biblioteki są w `webkit-2359/minibrowser-wpe/sys/lib`, nakładka ustawia `NO_AT_BRIDGE=1` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `SKILL.md`
