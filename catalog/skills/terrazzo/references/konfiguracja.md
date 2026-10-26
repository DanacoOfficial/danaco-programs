---
skill: terrazzo
danaco-id: danaco-id-0615
program: terrazzo
plik: references/konfiguracja.md
temat: "terrazzo.config.mjs: wtyczki CSS, JS, Sass, Tailwind, selektory trybów, reguły lint, import z Figmy, tryb watch i CI"
---

# Konfiguracja, wtyczki i reguły jakości

## Kiedy czytać ten plik

Sięgnij tu, gdy dopasowujesz `terrazzo.config.mjs` do projektu: kolejne wtyczki (Sass, Tailwind),
selektory trybów i marek, lista reguł lint, import zmiennych z Figmy, przebudowa w trybie `--watch`
albo kontrola tokenów w CI.

## Wtyczki bez node_modules projektu

Nakładka ustawia `TERRAZZO_WTYCZKI=/danaco-nexus/danaco-programs/graphics/terrazzo/program/node_modules/@terrazzo`.
Konfiguracja ładuje wtyczki dynamicznie (komentarz `/* @vite-ignore */` wycisza ostrzeżenia Vite):

```js
const W = process.env.TERRAZZO_WTYCZKI;
const sass = (await import(/* @vite-ignore */ `${W}/plugin-sass/dist/index.js`)).default;
const tailwind = (await import(/* @vite-ignore */ `${W}/plugin-tailwind/dist/index.js`)).default;
```

Import po nazwie pakietu (`import css from "@terrazzo/plugin-css"`) w projekcie bez `node_modules`
kończy się `Cannot find package`. Dostępne: `plugin-css`, `plugin-js`, `plugin-sass`,
`plugin-tailwind` (2.7.1). Wtyczka Tailwind wymaga w tej samej konfiguracji wtyczki CSS i mapowania
grup tokenów na klucze motywu (opis w `$TERRAZZO_WTYCZKI/plugin-tailwind/README.md`). W Tailwind 4
prościej dołączyć `tokens.css` i odwołać się do zmiennych w `@theme`.

## Selektory trybów i marek

```js
css({ filename: "motyw.css", modeSelectors: [
  { mode: "ciemny", selectors: ["@media (prefers-color-scheme: dark)", "[data-theme=\"dark\"]"] },
  { mode: "partner", selectors: ["[data-brand=\"partner\"]"] } ] })
```

Wtyczka JS buduje permutacje dla każdego trybu (`index.js`, `index.d.ts`).

## Reguły lint

```js
lint: { rules: {
  "core/consistent-naming": ["error", { format: "kebab-case" }],
  "a11y/min-contrast": ["error", { level: "AA", pairs: [{ foreground: "color.tekst", background: "color.tlo" }] }],
  "core/required-modes": ["error", { matches: [{ match: ["color.*"], modes: ["jasny", "ciemny"] }] }],
} }
```

Reguły (wersja 2.7.1): `a11y/min-contrast`, `a11y/min-font-size`, `core/colorspace`,
`core/consistent-naming`, `core/descriptions`, `core/duplicate-values`, `core/max-gamut`,
`core/required-children`, `core/required-modes`, `core/required-type`,
`core/required-typography-properties` oraz `core/valid-*` dla każdego typu.

`a11y/min-contrast` liczy tylko wartości domyślne `$value`. Kontrast trybu ciemnego sprawdź osobnym
plikiem z wartościami ciemnymi jako domyślnymi albo programem `apca-kontrast` na wartościach z
wygenerowanego CSS. Progi: WCAG 2 AA 4,5:1 dla tekstu (3:1 dla dużego), APCA Lc ≥ 75 dla treści.

## Import z Figmy

```bash
FIGMA_ACCESS_TOKEN=… terrazzo import 'https://www.figma.com/design/KLUCZ/Nazwa' -o tokens.json
```

Opcje: `--unpublished`, `--skip-styles`, `--skip-variables`. Wymaga tokenu osobistego Figma z dostępem
do Variables API (plan Enterprise) i sieci; na serwerze niesprawdzone z braku klucza. Bez API projektant
eksportuje zmienne wtyczką Figmy do JSON DTCG, a Ty walidujesz i formatujesz.

## Watch i CI

```bash
terrazzo build -w &                         # przebudowa przy zmianie tokens.json; po pracy kill %1
terrazzo check && terrazzo build && git diff --exit-code dist/
```

Ostatnie polecenie wykrywa zmianę `tokens.json` bez przebudowy `dist/` albo ręczną edycję pliku
z nagłówkiem „DO NOT EDIT!”. W komponentach używaj wyłącznie `var(--…)`; surowe kolory wyłapie
`stylelint` z regułą `color-no-hex`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `terrazzo` · danaco-id-0615 · plik `references/konfiguracja.md`
