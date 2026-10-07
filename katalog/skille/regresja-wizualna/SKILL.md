---
name: regresja-wizualna
description: "Pakiet kompetencji: wykrywanie niezamierzonych zmian wyglądu stron, komponentów i dokumentów przez porównanie zrzutów na serwerze Danaco Nexus – BackstopJS 6.3 (scenariusze, viewporty, selektory, raport JUnit/JSON), Playwright toHaveScreenshot (wzorce per silnik, maski, stały czas, stany hover/focus), reg-cli i odiff (porównanie dowolnych katalogów obrazów, także PDF wyrenderowanych do PNG). Uczy stabilizacji zrzutów (czas, animacje, fonty, treści losowe), doboru progów (czułość piksela vs liczba pikseli, wymiary), pułapki pomijania wygładzania krawędzi (zmiana promienia niewidoczna w zrzucie sekcji), zarządzania wzorcami i przeglądu różnic. Zawiera skrypty: stabilne zrzuty stron, porównanie katalogów z obszarem zmiany i trybem ścisłym, bramkę BackstopJS z podsumowaniem i zatwierdzaniem. Użyj po zmianie CSS/layoutu/motywu/szablonu, przy przeglądzie PR ze zmianami wizualnymi, porównaniu wersji strony lub wydruku PDF. Nie mylić z lhci/pa11y (jakość, dostępność) ani vnu (walidacja HTML)."
---

# Regresja wizualna – czy nic się nie przesunęło

Regresja wizualna porównuje zrzuty z zatwierdzonym wzorcem i odpowiada na pytanie, którego nie zada
żaden test funkcjonalny: czy strona/komponent/dokument nadal **wygląda** tak, jak zatwierdzono.
Na Nexusie: `backstop` 6.3.25, `reg-cli` 0.19.0-rc3, `odiff`, Playwright 1.63 (`toHaveScreenshot`),
`magick compare`.

## 1. Kiedy i po co

| Sytuacja | Narzędzie |
|---|---|
| Strona/szablon klienta: kilka adresów × szerokości, deklaratywnie, bez kodu testów | **BackstopJS** (`examples/01`) |
| Projekt ma testy Playwright; komponenty i stany (hover, focus, błąd, modal) | **Playwright `toHaveScreenshot`** (`examples/02`) |
| Zrzuty z dowolnego źródła (skrypt, Figma, render 3D, aplikacja mobilna) | **reg-cli + odiff** (`scripts/porownaj-katalogi.sh`) |
| Wydruk/PDF (faktury, oferty, raporty) | `pdftoppm` → **porownaj-katalogi.sh** (`examples/03`) |
| Zachowanie (kliknięcia, przepływy) | `playwright` (testy funkcjonalne) |
| Wydajność, dostępność, SEO | `lhci`, `pa11y` |
| Jakość obrazów/renderów (SSIM, PSNR) | `regresja-wizualna-obrazow`, `jakosc-obrazu-metryki` |

## 2. Model mentalny specjalisty

1. **Najpierw stabilność, potem czułość.** Test bez zmian w kodzie ma być zielony 3× pod rząd.
   Niestabilny test uczy klikać „zatwierdź” bez patrzenia – wtedy łapie zero regresji.
2. **Deterministyczne wejście:** stały czas, wyłączone animacje i kursor, fonty załadowane, treści
   losowe ukryte/zamaskowane, ten sam silnik, DPR i środowisko co wzorzec.
3. **Dwa progi to dwa pytania:** jak bardzo piksel może się różnić (szum kolorów) i ile pikseli może
   się różnić (tolerancja zmian). Komponenty marki: 0 pikseli; strony z treścią: 0,1–1 %.
4. **Granulacja decyduje o czułości.** Zrzut elementu wykrywa zmianę kształtu, której zrzut strony
   nie widzi (pomijanie wygładzania: promień 6 → 8 px – sekcja zielona, przycisk czerwony).
5. **Czerwony test to pytanie, nie wyrok.** Zmiana celowa → przegląd i świadome zatwierdzenie;
   niecelowa → błąd. Narzędzie nie zna intencji – zna ją zadanie.
6. **Obraz różnicy jest dowodem.** Raport z podglądem obok siebie i obszarem zmiany należy do PR.

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- `env -u DISPLAY` przed `backstop` (DISPLAY ustawiona, wspólny ekran bywa zawieszony); nakładka
  `backstop` sama wskazuje Chrome (`PUPPETEER_EXECUTABLE_PATH`); w configu `--no-sandbox`.
- Playwright: lokalny `@playwright/test` 1.63.0 (`playwright/scripts/przygotuj-projekt.sh`), wzorce
  per projekt (`snapshotPathTemplate` z `{projectName}`).
- Kod wyjścia nigdy przez potok (`backstop test | tail` → kod `tail`); skrypty pakietu robią to dobrze.
- Czasy: Backstop 4 zrzuty (2 scenariusze × 2 viewporty) 1,9 s; Playwright 6 testów z wzorcami 0,9 s;
  `reg-cli` + `odiff` na stronie A4 0,27 s; zrzuty 2 szerokości `zrzuty-stron.mjs` 1,3 s.
- Wzorce generuj na tym samym serwerze/obrazie, na którym działa test – inne fonty systemowe to
  różnice w całym tekście.

## 4. Przepisy

### A. Strona klienta – BackstopJS
1. Skopiuj `examples/01-backstop-strona/backstop.json` + `engine_scripts/onReady.js`; ustaw `url`
   (bezwzględny), viewporty z punktów przełamania CSS, `hideSelectors` dla treści zmiennych.
2. Scenariusze: cała strona (`misMatchThreshold` 0,1, `requireSameDimensions`) + kluczowe sekcje
   przez `selectors` (próg 0).
3. `env -u DISPLAY backstop reference --config=backstop.json`, potem 3× `scripts/bramka-backstop.sh backstop.json`
   – musi być 3× zielono (jeśli nie: §1 w `references/stabilizacja-i-progi.md`).
4. Po każdej zmianie CSS: `bramka-backstop.sh` → przejrzyj obrazy różnic → celowe:
   `bramka-backstop.sh backstop.json --zatwierdz`, niecelowe: popraw kod.

### B. Komponenty i stany – Playwright
`expect(locator).toHaveScreenshot('nazwa.png')` z `animations: 'disabled'`, `caret: 'hide'`,
`scale: 'css'`, `mask` na zmiennych, `page.clock.setFixedTime`; stany przez `hover()`, `focus()`,
wypełnienie formularza. Wzorce: `--update-snapshots` (pierwszy raz) / `-u changed` (po przeglądzie).
Wzorzec konfiguracji i testów: `examples/02-playwright-komponenty`.

### C. Dowolne obrazy, raport dla PR
`node scripts/zrzuty-stron.mjs wz URL=nazwa …` (wzorzec) i to samo do `akt` po zmianie →
`scripts/porownaj-katalogi.sh wz akt [--scisle]` → zmienione/nowe/usunięte, liczba i odsetek pikseli,
wiersze zmiany, rodzaj (realna vs tylko wygładzanie), raport HTML z podglądem, JUnit.

### D. Dokument PDF
Render obu wersji tą samą rozdzielczością (`pdftoppm -png -r 100`), `porownaj-katalogi.sh`, a treść
dodatkowo `pdftotext` + `diff`. Przykład: faktura – jedna zmiana w wierszach 312–324 (`examples/03-pdf-faktura`).

### E. Redesign / zmiana celowa całego wyglądu
Nie poprawiaj wzorców punktowo: przejrzyj raport, zatwierdź cały zestaw osobnym commitem
(„aktualizacja wzorców”), od tej chwili nowy stan jest punktem odniesienia.

## 5. Kryteria jakości efektu

- Konfiguracja stabilna: 3 przebiegi bez zmian = 0 różnic (wynik podany).
- Celowa drobna zmiana (np. +0,1 rem odstępu, inny promień) wykrywana w zrzutach komponentów
  (sprawdzone, nie założone).
- Progi uzasadnione typem materiału; `requireSameDimensions` dla stron.
- Wzorce z tego samego środowiska co test, per silnik/szerokość, w repozytorium.
- Raport różnic (obraz, %, obszar) dołączony do PR; każde zatwierdzenie wzorca świadome i opisane.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Elementy zmienne ukryte/zamaskowane, czas ustalony, animacje wyłączone, fonty załadowane.
- [ ] 3× zielono bez zmian; wynik testu po zmianie wklejony z bieżącego przebiegu.
- [ ] Kod wyjścia sprawdzony bez potoku.
- [ ] Obrazy różnic obejrzane (Read na PNG) – decyzja: błąd czy zmiana celowa.
- [ ] Wzorce zaktualizowane tylko po decyzji; serwery testowe zatrzymane; katalogi `wyniki/`, `test-results/` usunięte (`rm -r`).

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web:** `eslint`/`stylelint` → `vitest` → build → `playwright` (zachowanie) → `lhci`, `pa11y`
  → **regresja-wizualna** (wygląd) – najdroższa, na końcu.
- **Zrzuty:** `playwright` (`przeglad-responsywny.mjs` – usterki responsywności; `toHaveScreenshot` –
  regresja), `shot-scraper` (szybkie zrzuty z CLI).
- **Dokumenty:** `playwright/scripts/pdf-z-strony.mjs`, `pagedjs-cli`, `typst` → `pdftoppm` → porównanie.
- **System projektowy:** `storybook` (komponenty w izolacji) → zrzuty historii → porównanie;
  tokeny (`tokeny-projektowe`) – zmiana tokenu = oczekiwana zmiana wielu wzorców.
- **Obrazy i rendery:** `regresja-wizualna-obrazow`, `jakosc-obrazu-metryki` (SSIM/PSNR/VMAF).
- **Wzorce w repo:** `git-lfs` dla dużych zestawów PNG.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Źródła niestabilności i lekarstwa, progi (piksel vs liczba), wygładzanie, miary AE/SSIM/PHASH, co zrzucać, wzorce | `references/stabilizacja-i-progi.md` |
| BackstopJS i reg-cli: polecenia, pola configu, haki, 12 sprawdzonych przepisów, łączenie narzędzi | `references/backstop-i-reg-cli.md` |
| Stabilne zrzuty stron do porównania | `node scripts/zrzuty-stron.mjs KATALOG URL[=nazwa]… [--szerokosci 375,1280] [--ukryj SEL] [--maskuj SEL] [--pelna] [--czas ISO]` |
| Porównanie dwóch katalogów obrazów z obszarem zmiany | `scripts/porownaj-katalogi.sh WZORZEC AKTUALNE [--wyniki W] [--prog-procent 0] [--prog-piksela 0.1] [--scisle]` |
| Bramka BackstopJS z podsumowaniem / zatwierdzanie | `scripts/bramka-backstop.sh backstop.json [--filtr REGEX] [--zatwierdz]` |
| BackstopJS: strona, stabilizacja, regresja paddingu | `examples/01-backstop-strona/` |
| Playwright: strona, sekcja, stany, lekcja wygładzania | `examples/02-playwright-komponenty/` |
| PDF faktury: render i porównanie | `examples/03-pdf-faktura/` |

Licencje: BackstopJS MIT, reg-cli MIT, odiff MIT, Playwright Apache 2.0; Chrome for Testing – warunki
Google (użycie do zrzutów bez ograniczeń dla wyników).
