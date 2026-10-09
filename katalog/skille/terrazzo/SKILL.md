---
name: terrazzo
description: "Terrazzo CLI 2.7 z wtyczkami CSS, JS/TypeScript, Sass i Tailwind (doinstalowane 01.10.2026) — tokeny projektowe w standardzie DTCG (W3C Design Tokens): zapis kolorów, odstępów, typografii, cieni, przejść; aliasy; tryby (jasny/ciemny, marki) przez $extensions.mode; walidacja i lint regułami (kontrast WCAG, nazewnictwo, wymagane tryby, poprawność typów) z kodem wyjścia 1; formatowanie; build do zmiennych CSS z selektorami trybów (@media prefers-color-scheme, [data-theme]), modułu JS z typami, Sass i motywu Tailwind; import zmiennych z Figmy. Użyj, gdy pada „tokeny projektowe”, „design tokens z Figmy do CSS”, „zmienne CSS z palety marki”, „tryb ciemny ze zmiennych”, „sprawdź kontrast kolorów w tokenach”, „tokens.json”, „DTCG”. Starszy format Style Dictionary i transformacje niestandardowe — style-dictionary; skala tonalna z koloru marki — okolors, apca-kontrast."
license: Terrazzo (CLI, parser i wtyczki) — MIT; użycie komercyjne dozwolone.
---

# Terrazzo — tokeny projektowe DTCG: walidacja i build

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Tokeny projektowe to nazwane decyzje projektowe (kolor marki, odstęp „m”, krój tekstu, cień karty)
zapisane w pliku JSON zgodnym ze standardem **DTCG** (Design Tokens Community Group, W3C). Jeden plik
`tokens.json` jest źródłem prawdy dla projektu w Figmie, CSS strony, aplikacji mobilnej i dokumentacji —
zmiana koloru marki to zmiana jednej wartości.

Terrazzo czyta tokeny DTCG, sprawdza je (składnia, typy, aliasy, reguły lint) i buduje z nich pliki
dla platform: zmienne CSS, moduł JavaScript/TypeScript, Sass, motyw Tailwind. Na serwerze: **Terrazzo
2.7.1** z wtyczkami `@terrazzo/plugin-css`, `plugin-js`, `plugin-sass`, `plugin-tailwind` (2.7.1)
w `/danaco-nexus/danaco-programs/grafika/terrazzo/program` (doinstalowane 01.10.2026 — wcześniej była sama CLI
i `build` kończył się „No config file found”).

Kiedy sięgać:
- nowy projekt strony/aplikacji: paleta, odstępy i typografia jako tokeny → zmienne CSS;
- tryb ciemny i wiele marek z jednego pliku (tryby);
- kontrola jakości tokenów od projektanta (aliasy, typy, kontrast WCAG) przed wdrożeniem;
- eksport zmiennych z Figmy do repozytorium (`import`, wymaga tokenu Figma).

Kiedy NIE — i czym:

| Potrzeba | Program | Dlaczego |
|---|---|---|
| Tokeny w starym formacie Style Dictionary (`value` bez `$`), własne transformacje, Android/iOS | `style-dictionary` (skill `style-dictionary`) | dojrzały ekosystem formatów platform |
| Wygenerowanie skali kolorów z koloru marki | `okolors`, `pastel` (skill `narzedzia-koloru-i-tekstur`) | Terrazzo nie generuje palet |
| Kontrast APCA (WCAG 3) | `apca-kontrast` | Terrazzo liczy WCAG 2 |
| Pojedyncza zmienna CSS w małym projekcie | ręcznie w CSS | narzędzie zbędne |
| Komponenty UI z tokenów | skill `tokeny-projektowe`, `shadcn` | Terrazzo daje zmienne, nie komponenty |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/terrazzo` → `node …/terrazzo/program/node_modules/@terrazzo/cli/bin/cli.js`; ustawia `TERRAZZO_WTYCZKI` |
| Wtyczki | `/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/plugin-{css,js,sass,tailwind}/dist/index.js` |
| `defineConfig` | `…/@terrazzo/cli/dist/index.js` |
| Reguły lint | `…/@terrazzo/parser/dist/lint/plugin-core/rules/` |
| Node | `node` z `/danaco-nexus/danaco-programs/kod/node` (w PATH) |

Konfiguracja projektu (`terrazzo.config.mjs`) importuje wtyczki **ścieżką bezwzględną** — projekt
nie musi mieć własnego `node_modules` (przepis 3).

## 3. Pliki tymczasowe i cache

Terrazzo zapisuje tylko do `outDir` z konfiguracji (domyślnie `./dist/`). Pracuj w katalogu projektu;
nic nie trafia do `~`. `terrazzo lab` (interfejs WWW do edycji tokenów) uruchamia serwer — na serwerze
tylko na 127.0.0.1 i na czas pracy człowieka przez tunel.

## 4. Format DTCG — ściąga

```json
{
  "color": {
    "$type": "color",
    "marka":  { "$value": { "colorSpace": "srgb", "components": [0.294, 0.231, 1] }, "$description": "Główny kolor marki" },
    "tlo":    { "$value": { "colorSpace": "srgb", "components": [0.957, 0.945, 1] } },
    "akcent": { "$value": "{color.marka}" }
  },
  "space": { "$type": "dimension",
    "s": { "$value": { "value": 8, "unit": "px" } },
    "m": { "$value": { "value": 16, "unit": "px" } } },
  "font": { "$type": "fontFamily", "tekst": { "$value": ["Inter", "system-ui", "sans-serif"] } }
}
```

- Grupy (`color`, `space`) mogą nieść `$type` dziedziczony przez tokeny w środku.
- Alias: `"$value": "{color.marka}"` — wskazuje inny token; Terrazzo sprawdza, że istnieje.
- Typy: `color`, `dimension`, `fontFamily`, `fontWeight`, `duration`, `cubicBezier`, `number`, `string`,
  `boolean`, `link`, złożone: `shadow`, `border`, `typography`, `gradient`, `transition`, `strokeStyle`.
- Kolor zapisuj obiektowo (`colorSpace` + `components` 0–1). Zapis tekstowy `"#4b3bff"` przechodzi, ale
  z ostrzeżeniem `string colors will be deprecated in a future version`.
- Wymiar: obiekt `{ "value": 16, "unit": "px" }` (lub `rem`); `$description` trafia do komentarzy w wyjściu.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Walidacja pliku tokenów

```bash
terrazzo check tokens.json        # ✔ No errors 6ms — kod 0
```

Sprawdzone: alias do nieistniejącego tokenu (`{color.brak}`) → `parser:init: Could not resolve alias
{color.brak}`, kod 1. Zawsze sprawdzaj kod wyjścia w CI.

### Przepis 2. Formatowanie (porządek w pliku od projektanta)

```bash
terrazzo format tokens.json -o tokens-fmt.json
```

Opcja wyjścia to `-o` lub `--output`; pomoc pokazuje `--o [file]`, ale `--o` kończy się `Unknown option
'--o'` i śladem stosu Node.

### Przepis 3. Build: zmienne CSS i moduł JS

`terrazzo.config.mjs` w katalogu projektu:

```js
import { defineConfig } from "/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/cli/dist/index.js";
import css from "/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/plugin-css/dist/index.js";
import js from "/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/plugin-js/dist/index.js";
export default defineConfig({
  tokens: ["./tokens.json"],
  outDir: "./dist/",
  plugins: [css({ filename: "tokens.css" }), js()],
});
```

```bash
terrazzo build -c terrazzo.config.mjs     # ✔ 6 tokens built 9ms
```

Wynik sprawdzony — `dist/tokens.css`:

```css
:root {
  --color-akcent: var(--color-marka);
  --color-marka: rgb(29.4% 23.1% 100%);
  --color-tlo: rgb(95.7% 94.5% 100%);
  --font-tekst: "Inter", system-ui, sans-serif;
  --space-m: 16px;
  --space-s: 8px;
}
```

oraz `dist/index.js` + `dist/index.d.ts` (wtyczka JS — tokeny z typami do aplikacji). Aliasy zostają
aliasami (`var(--color-marka)`), więc zmiana marki w jednym miejscu działa także w przeglądarce.
Kolory wychodzą w nowoczesnym zapisie `rgb(29.4% 23.1% 100%)` — obsługiwane przez współczesne
przeglądarki; dla bardzo starych przeglądarek zastanów się nad Style Dictionary z formatem hex.

### Przepis 4. Tryb jasny i ciemny z jednego pliku

Token z trybami (`$extensions.mode`):

```json
"tlo": {
  "$value": { "colorSpace": "srgb", "components": [1, 1, 1] },
  "$extensions": { "mode": {
    "jasny":  { "colorSpace": "srgb", "components": [1, 1, 1] },
    "ciemny": { "colorSpace": "srgb", "components": [0.07, 0.067, 0.165] } } }
}
```

Konfiguracja wtyczki CSS:

```js
css({ filename: "motyw.css", modeSelectors: [
  { mode: "ciemny", selectors: ["@media (prefers-color-scheme: dark)", "[data-theme=\"dark\"]"] } ] })
```

Wynik sprawdzony: `:root { --color-tlo: rgb(100% 100% 100%); … }`, blok `@media (prefers-color-scheme:
dark) { :root { --color-tlo: rgb(7% 6.7% 16.5%); … } }` i blok `[data-theme="dark"] { … }` — strona
reaguje na ustawienie systemu, a przełącznik w interfejsie ustawia `data-theme`. Ten sam mechanizm
obsłuży wiele marek (tryby `marka-a`, `marka-b` z selektorami `[data-brand="a"]`).

### Przepis 5. Reguły jakości (lint) — kontrast, nazewnictwo, wymagane tryby

```js
export default defineConfig({
  tokens: ["./tokens.json"],
  lint: { rules: {
    "core/consistent-naming": ["error", { format: "kebab-case" }],
    "a11y/min-contrast": ["error", { level: "AA", pairs: [{ foreground: "color.tekst", background: "color.tlo" }] }],
    "core/required-modes": ["error", { matches: [{ match: ["color.*"], modes: ["jasny", "ciemny"] }] }],
  } },
});
```

```bash
terrazzo check -c terrazzo.config.mjs     # przy niskim kontraście:
# ✗ lint:a11y/min-contrast: Pair 1 failed; expected 4.5, got 1.61 (AA)   — kod 1
```

Pułapka sprawdzona: `a11y/min-contrast` liczy kontrast **wartości domyślnych** (`$value`), nie trybów —
para dobra w jasnym i zła w ciemnym przejdzie. Kontrast trybu ciemnego sprawdź osobnym plikiem tokenów
(wartości ciemne jako domyślne) albo narzędziem `apca-kontrast` na wartościach z `dist/motyw.css`.
Dostępne reguły (01.10.2026): `a11y/min-contrast`, `a11y/min-font-size`, `core/colorspace`,
`core/consistent-naming`, `core/descriptions`, `core/duplicate-values`, `core/max-gamut`,
`core/required-children`, `core/required-modes`, `core/required-type`,
`core/required-typography-properties` oraz `core/valid-*` dla każdego typu (color, dimension,
font-family, font-weight, duration, cubic-bezier, shadow, border, gradient, typography, transition,
stroke-style, number, string, boolean, link).

### Przepis 6. Tailwind i Sass

```js
import tailwind from "/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/plugin-tailwind/dist/index.js";
import sass from "/danaco-nexus/danaco-programs/grafika/terrazzo/program/node_modules/@terrazzo/plugin-sass/dist/index.js";
plugins: [css(), sass(), tailwind({ /* mapowanie grup tokenów na klucze motywu, np. colors: { marka: "color.marka" } */ })]
```

Wtyczka Tailwind wymaga wtyczki CSS w tej samej konfiguracji (korzysta z jej zmiennych) i mapowania
tokenów na klucze motywu — opis opcji w `…/plugin-tailwind/README.md`. W Tailwind 4 alternatywa
bez wtyczki: dołącz `tokens.css` i w `@theme` odwołuj się do zmiennych (`--color-marka: var(--color-marka)`).

### Przepis 7. Import z Figmy

```bash
FIGMA_ACCESS_TOKEN=… terrazzo import 'https://www.figma.com/design/KLUCZ/Nazwa' -o tokens.json
```

Opcje: `--unpublished` (także nieopublikowane zmienne), `--skip-styles`, `--skip-variables`. Wymaga tokenu
osobistego Figma (z uprawnieniem do zmiennych — w planach Enterprise dla Variables API) i sieci —
na serwerze nie sprawdzone (brak klucza). Alternatywa bez API: projektant eksportuje zmienne wtyczką
Figmy do DTCG JSON, a Ty walidujesz i formatujesz (przepisy 1–2).

### Przepis 8. Projekt od zera — kolejność pracy

1. Paleta podstawowa (kolory marki, neutralne, stany: sukces, ostrzeżenie, błąd) — wygeneruj skale
   `okolors`/`pastel`, zapisz w `color.*` jako tokeny podstawowe (prymitywy).
2. Tokeny semantyczne (aliasy): `color.tlo`, `color.tekst`, `color.przycisk.tlo` → `{color.marka}`.
   Komponenty używają TYLKO tokenów semantycznych — zmiana motywu nie dotyka komponentów.
3. Odstępy w skali (4, 8, 12, 16, 24, 32, 48, 64 px), promienie, cienie, czasy animacji.
4. Typografia: krój (`fontFamily`), grubości, skala rozmiarów (np. 14/16/20/24/32), wysokość linii.
5. Tryby (`jasny`, `ciemny`) dla tokenów semantycznych.
6. `terrazzo check` z regułami (przepis 5) → `build` → `tokens.css` dołączony na stronie.

### Przepis 9. Pomiar kontrastu wartości trybu ciemnego

```bash
grep -A6 'prefers-color-scheme: dark' dist/motyw.css      # wartości ciemne
apca-kontrast '#ffffff' '#12112a'                          # skill narzedzia-koloru-i-tekstur
```

Tekst podstawowy: WCAG 2 AA ≥ 4,5:1 (duży tekst ≥ 3:1); APCA Lc ≥ 75 dla tekstu treści.

### Przepis 10. Tokeny w CI repozytorium

```bash
terrazzo check -c terrazzo.config.mjs && terrazzo build -c terrazzo.config.mjs && git diff --exit-code dist/
```

Pierwsza część zatrzymuje błędne tokeny, ostatnia wykrywa, że ktoś zmienił `tokens.json` bez
przebudowania `dist/` (albo odwrotnie: ręcznie edytował wygenerowany plik — nagłówek „DO NOT EDIT!”).

### Przepis 11. Tokeny złożone: cień, typografia, przejście

```json
{
  "shadow": { "$type": "shadow", "karta": { "$value": {
    "color": { "colorSpace": "srgb", "components": [0, 0, 0], "alpha": 0.15 },
    "offsetX": { "value": 0, "unit": "px" }, "offsetY": { "value": 4, "unit": "px" },
    "blur": { "value": 12, "unit": "px" }, "spread": { "value": 0, "unit": "px" } } } },
  "typography": { "$type": "typography", "naglowek": { "$value": {
    "fontFamily": ["Inter", "sans-serif"], "fontSize": { "value": 32, "unit": "px" },
    "fontWeight": 700, "lineHeight": 1.2, "letterSpacing": { "value": -0.02, "unit": "em" } } } },
  "motion": { "$type": "transition", "szybko": { "$value": {
    "duration": { "value": 150, "unit": "ms" }, "delay": { "value": 0, "unit": "ms" },
    "timingFunction": [0.2, 0, 0, 1] } } }
}
```

Wynik sprawdzony (`check` → No errors, `build` → 4 tokens built):

```css
--motion-szybko: 150ms 0ms cubic-bezier(0.2, 0, 0, 1);
--shadow-karta: 0px 4px 12px 0px rgb(0% 0% 0% / 0.15);
--typography-naglowek-font-family: "Inter", sans-serif;
--typography-naglowek-font-size: 32px;
--typography-naglowek-font-weight: 700;
--typography-naglowek-line-height: 1.2;
--typography-naglowek-letter-spacing: -0.02em;
--typography-naglowek: var(--typography-naglowek-font-weight) var(--typography-naglowek-font-size)/var(--typography-naglowek-line-height) var(--typography-naglowek-font-family);
```

Typografia rozkłada się na zmienne cząstkowe i skrót `font` — w CSS: `h1 { font: var(--typography-naglowek);
letter-spacing: var(--typography-naglowek-letter-spacing); }` (skrót `font` nie obejmuje odstępu liter).
Cień i przejście wstawiasz wprost: `box-shadow: var(--shadow-karta); transition: opacity var(--motion-szybko);`.

### Przepis 12. Dwie marki z jednego zestawu tokenów

Ten sam mechanizm trybów co dla ciemnego motywu, z selektorem atrybutu marki:

```json
"marka": { "$value": { "colorSpace": "srgb", "components": [0.294, 0.231, 1] },
  "$extensions": { "mode": {
    "danaco":  { "colorSpace": "srgb", "components": [0.294, 0.231, 1] },
    "partner": { "colorSpace": "srgb", "components": [0.9, 0.35, 0.1] } } } }
```

```js
css({ filename: "t.css", modeSelectors: [{ mode: "partner", selectors: ["[data-brand=\"partner\"]"] }] })
```

Wynik sprawdzony: w `:root` kolor Danaco, a blok `[data-brand="partner"] { --color-marka: rgb(90% 35% 10%); }`
przełącza markę dla fragmentu strony albo całego dokumentu (`<html data-brand="partner">`). Zastosowanie:
white-label (jedna aplikacja, wielu klientów), podstrony partnerów, materiały co-brandingowe. Łącz
z trybem ciemnym, podając w `modeSelectors` kolejne wpisy (każdy tryb ma swój selektor).

### Przepis 13. Nazewnictwo i struktura — dobre praktyki

- Nazwy po angielsku albo konsekwentnie po polsku, bez polskich znaków (zmienne CSS i JS):
  `color.tlo`, nie `color.tło`. Reguła `core/consistent-naming` z `kebab-case` pilnuje formy.
- Trzy warstwy: **prymitywy** (`color.fiolet.500`), **semantyczne** (`color.tekst`, `color.tlo.karta`,
  `color.obramowanie.focus`), opcjonalnie **komponentowe** (`button.tlo`). Projektanci zmieniają
  prymitywy i mapowanie, programiści używają tylko semantycznych.
- Nazywaj według roli, nie wyglądu: `color.blad`, nie `color.czerwony` — po zmianie marki „czerwony”
  może być pomarańczowy, a „błąd” zostaje błędem.
- Skale numeryczne z odstępami (100, 200 … 900) zostawiają miejsce na wartości pośrednie.
- Każdy token semantyczny z `$description` — kiedy go używać (opis trafia do komentarzy w CSS/JS
  i do dokumentacji w Storybook).
- Nie duplikuj wartości — reguła `core/duplicate-values` wskaże dwa tokeny o tej samej wartości,
  które powinny być aliasem.

### Przepis 14. Tokeny w projekcie WWW (Vite, Astro, Next)

```bash
terrazzo build -c terrazzo.config.mjs --watch &      # przebudowa przy każdej zmianie tokens.json (opcja z pomocy CLI)
```

```js
// main.ts / layout
import "./tokeny/dist/tokens.css";
import tokens from "./tokeny/dist/index.js";      // wartości w JS (np. do canvas, wykresów)
```

```css
.przycisk { background: var(--color-marka); padding: var(--space-s) var(--space-m);
            box-shadow: var(--shadow-karta); transition: transform var(--motion-szybko); }
```

Zasady: w komponentach wyłącznie `var(--…)`, żadnych surowych kolorów (`stylelint` z regułą
`color-no-hex` w katalogach komponentów); wygenerowany `dist/` może być w repozytorium (prostsze
wdrożenie) albo budowany w CI — byle nie edytowany ręcznie. W trybie `--watch` proces działa do
zatrzymania — po pracy `kill %1`.

### Przepis 15. Przejście ze Style Dictionary na DTCG

Stary plik Style Dictionary (`{"color": {"marka": {"value": "#4b3bff"}}}`) nie jest DTCG — brak `$`.
Kroki: (1) zamień klucze `value`→`$value`, `type`→`$type`, `comment`→`$description` (jq:
`jq 'walk(if type=="object" and has("value") then {"$value": .value} + (if has("type") then {"$type": .type} else {} end) else . end)'`),
(2) kolory tekstowe zostaw na początek (działają z ostrzeżeniem), (3) `terrazzo check`, (4) popraw
aliasy (`{color.marka.value}` → `{color.marka}`), (5) dopiero potem zapis obiektowy kolorów.
Style Dictionary 4+ też czyta DTCG — można utrzymywać jeden plik dla obu narzędzi przez okres przejściowy.

## 6. Integracja z innymi programami serwera

- `style-dictionary` — gdy potrzebne formaty Android/iOS, stary format tokenów lub własne transformacje.
- `okolors`, `pastel`, `apca-kontrast` — budowa palet i kontrola kontrastu.
- `figma-mcp` — odczyt projektu z Figmy przez MCP (z kluczem).
- `vite`, `astro`, `next` (skille web) — dołączenie `tokens.css` w projekcie; `stylelint` — kontrola
  użycia zmiennych w CSS (np. zakaz surowych kolorów hex poza tokenami).
- `storybook` — dokumentacja komponentów korzystających z tokenów.
- `designlang`, `dembrandt` — wydobycie kolorów i typografii z istniejącej strony jako punkt wyjścia.

## 7. Wydajność

Walidacja i build trwają milisekundy (6 tokenów: 6–9 ms; setki tokenów: poniżej sekundy). Start Node
to ok. 0,3 s — w CI nie ma potrzeby optymalizacji.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No config file found` przy `build` | brak `terrazzo.config.*` | plik z przepisu 3 i `-c` |
| `Cannot find package '@terrazzo/plugin-css'` | import po nazwie pakietu z projektu bez node_modules | import ścieżką bezwzględną (przepis 3) |
| `Could not resolve alias {…}` | literówka lub usunięty token | popraw alias; kod 1 zatrzyma CI |
| `string colors will be deprecated` | kolor zapisany jako `"#hex"` | zapis obiektowy `colorSpace` + `components` |
| `Unknown option '--o'` | opcja z pomocy | `-o`/`--output` |
| Kontrast „OK”, a tryb ciemny nieczytelny | lint liczy tylko `$value` | przepis 5 (pułapka) i 9 |
| Wtyczka JS nie przyjmuje nazwy pliku | opcje inne niż w CSS | domyślnie `index.js` + `index.d.ts` w `outDir` |
| Zmienne CSS bez trybu ciemnego | brak `modeSelectors` | przepis 4 |

## 9. Checklista

- [ ] Tokeny w DTCG z `$type`, kolory w zapisie obiektowym, opisy (`$description`) dla tokenów semantycznych.
- [ ] Podział prymitywy → tokeny semantyczne (aliasy); komponenty używają semantycznych.
- [ ] `terrazzo check` z regułami (nazewnictwo, wymagane tryby, kontrast) — kod 0.
- [ ] Kontrast trybu ciemnego sprawdzony osobno.
- [ ] `build` do `dist/` w CI, `dist/` nie edytowany ręcznie.
- [ ] Odbiorcy (strona, aplikacja) dołączają wygenerowane pliki, nie kopiują wartości.
- [ ] Nazwy bez polskich znaków, według roli (nie wyglądu), z opisami; brak zdublowanych wartości.

## 10. Ścieżka nauki

Zasada: jeden plik tokenów jest źródłem prawdy — zmiany zaczynają się w `tokens.json`, nigdy w CSS.

1. Format DTCG (p. 4) i przepisy 1–3: walidacja, format, build CSS.
2. Przepis 4 — tryby (ciemny, marki).
3. Przepis 5 — reguły jakości i ich ograniczenia.
4. Przepis 8 — budowa systemu tokenów od zera; przepis 10 — CI.

## 11. Licencja

Terrazzo i wtyczki — MIT. Same tokeny (paleta, nazwy, wartości) są częścią identyfikacji klienta — traktuj
je jak materiały marki (nie publikuj bez zgody).
