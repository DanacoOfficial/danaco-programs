# Stabilizacja zrzutów, progi, porównanie – jak uniknąć fałszywych alarmów i przeoczeń

## 1. Źródła niestabilności i lekarstwa

| Źródło | Objaw | Lekarstwo (sprawdzone w przykładach) |
|---|---|---|
| data/godzina, liczniki, losowe treści | czerwony test bez zmian w kodzie (przykład 01 bez `hideSelectors`: 0,29 %, inne wymiary) | `page.clock.setFixedTime` (Playwright), `hideSelectors`/`removeSelectors` (Backstop), `mask` (Playwright, różowy prostokąt), `--ukryj`/`--maskuj` (`scripts/zrzuty-stron.mjs`) |
| animacje, karuzele, przejścia | różne klatki | `animations: 'disabled'` (Playwright), wstrzyknięty CSS `animation:none;transition:none` (Backstop `onReady.js`), `reducedMotion: 'reduce'` |
| kursor w polu tekstowym | migający pasek | `caret: 'hide'`, `caret-color: transparent` |
| fonty ładowane asynchronicznie | inny krój/szerokość tekstu | `await document.fonts.ready`; fonty lokalne zamiast CDN |
| obrazy `loading=lazy`, treść doładowywana | puste miejsca | `waitUntil: 'networkidle'`, przewinięcie strony, `readySelector` (Backstop) |
| DPR i skalowanie | obraz 2× większy, inne wygładzanie | `deviceScaleFactor: 1`, `scale: 'css'` |
| inny system/przeglądarka/wersja fontów | różnice w całym tekście | wzorce generowane w TYM SAMYM środowisku co test (ten sam serwer/obraz CI); osobne wzorce per silnik (`snapshotPathTemplate` z `{projectName}`) |
| reklamy, widżety zewnętrzne | losowe treści | blokada żądań (`page.route('**/ads/**', r => r.abort())`), ukrycie selektora |

Zasada: test bez zmian w kodzie musi być zielony **3 razy pod rząd** zanim uznasz konfigurację
za gotową (przykłady 01 i 02: 3/3).

## 2. Progi – dwa różne wymiary

| Parametr | Narzędzie | Znaczenie | Ustawienie |
|---|---|---|---|
| czułość piksela | Playwright `threshold` (0–1, domyślnie 0,2), reg-cli `-M`, odiff `-t` | jak bardzo kolor piksela musi się różnić, by liczył się jako zmieniony | 0,1–0,2 (szum kolorów i kompresji) |
| ile pikseli wolno | Playwright `maxDiffPixels`/`maxDiffPixelRatio`, Backstop `misMatchThreshold` (%), reg-cli `-T`/`-S` | ile zmienionych pikseli toleruje test | komponenty i marka: 0; strony z treścią: 0,1–1 %; nigdy > 5 % bez decyzji |
| wymiary | Backstop `requireSameDimensions`, odiff `--fail-on-layout` | zmiana wysokości/szerokości = błąd | włączone dla stron |

**Wygładzanie krawędzi (antialiasing).** Playwright i reg-cli (pixelmatch) pomijają piksele
wygładzania. Skutek (przykład 02): zmiana promienia 6 → 8 px niewidoczna w zrzucie sekcji i strony,
widoczna (6 px) w zrzucie samego przycisku; `odiff` bez `--antialiasing` – 159 px, z – identyczne;
`magick compare -metric AE` – 216 px. Dlatego: zrzuty elementów dla komponentów marki,
`scripts/porownaj-katalogi.sh --scisle` do wyłapania zmian „tylko w wygładzaniu”.

## 3. Miary podobieństwa (gdy potrzebna liczba, nie tylko pass/fail)

```bash
magick compare -metric AE a.png b.png null:      # liczba różnych pikseli (ostro)
magick compare -metric SSIM a.png b.png null:    # percepcyjne; w IM 7.1.2 wypisuje ODLEGŁOŚĆ: 0 = identyczne
magick compare -metric PHASH a.png b.png null:   # odporne na drobne przesunięcia; 0 = identyczne
odiff a.png b.png roznica.png --parsable-stdout --output-diff-lines   # px;%;wiersze zmiany
```
Sprawdzone 02.10.2026 (karty przed/po zmianie promienia): AE 216 (0,08 %), SSIM 0,000496, PHASH 0,146;
obraz sam ze sobą – 0 we wszystkich. Wartość w nawiasie = znormalizowana. Dla zdjęć/renderów (szum, kompresja) – SSIM/PHASH z progiem; dla UI – piksele z progiem 0 na elementach.
Skill `regresja-wizualna-obrazow` / `jakosc-obrazu-metryki` – pogłębione metryki obrazów.

## 4. Co zrzucać

- **Komponenty/elementy** (Backstop `selectors`, Playwright `locator.toHaveScreenshot`) – czułe, małe,
  szybkie; wykrywają zmiany kształtu.
- **Całe strony** (`fullPage`) – wykrywają zmiany układu i wysokości; mniej czułe na detale.
- **Stany**: hover, focus, błąd formularza, otwarte menu, pusty koszyk, tryb ciemny (`colorScheme`).
- **Szerokości**: 375 (telefon), 768 (tablet), 1280 (desktop) – tam, gdzie zmienia się układ (punkty
  przełamania CSS), nie „wszystkie możliwe”.
- **Dokumenty**: PDF → `pdftoppm -png -r 100` → porównanie katalogów (przykład 03).

## 5. Zarządzanie wzorcami

- Wzorce w repozytorium (małe PNG; duże – Git LFS, skill `git-lfs`), generowane w tym samym
  środowisku co CI.
- Aktualizacja tylko po przeglądzie różnic: Backstop `approve` (po `test`), Playwright
  `--update-snapshots` (lub `-u changed`), reg-cli `-U` (nadpisuje DRUGI katalog – kolejność!).
- W PR: obraz różnicy jako artefakt (raport HTML reg-cli to jeden plik z osadzonymi obrazami).
- Zmiana celowa (redesign) – zatwierdzenie całego zestawu w osobnym commicie „aktualizacja wzorców”.
