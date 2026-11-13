---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/integracje.md
temat: "Tailwind na serwerze: wersje, sposoby budowy (CLI, Vite, PostCSS), współpraca z shadcn, vite, playwright, apca-kontrast, lighthouse, dembrandt, bloki-ui i fontami"
---

# Integracje i potok pracy

Kiedy czytać ten plik: przy wyborze sposobu budowy CSS, wpinaniu Tailwinda w projekt z Vite,
Next.js lub shadcn oraz przy składaniu potoku „zbuduj, zrzuć, zmierz”. Paczek innych programów
nie zmieniasz; tu opisano tylko, jak współpracują z Tailwindem. Wersje i wyniki sprawdzone 10.10.2026.

## Wersje na serwerze

| Program | Wersja | Uwaga |
|---|---|---|
| `tailwindcss` (samodzielny CLI) | 4.3.3 | jedna binarka, bez Node w projekcie; wtyczki typography i forms wbudowane |
| `vite` (globalny) | 8.3.2 | silnik Rolldown; wtyczka Tailwinda jest **zależnością projektu** |
| `shadcn` | 4.21.1 | komponenty jako kod w projekcie React z Tailwind 4 |
| `playwright` | 1.63.0 | Chromium, Firefox, WebKit; silniki w `web/playwright` |
| `apca-kontrast` | apca-w3 0.1.9 | pary tekst–tło, kod 2 przy błędnym kolorze |
| `lighthouse` | 13.4.1 | Chrome for Testing 153; kod 0 niezależnie od wyniku |
| `tailwindcss-language-server` | 0.16.0 | podpowiedzi klas w edytorach |
| `dembrandt` / `designlang` | 0.37.0 / 13.3.2 | tokeny ze strony (szkic motywu Tailwind v4) |

Globalne moduły Node (`/danaco-nexus/danaco-programs/code/node/lib/node_modules`) zawierają
`@tailwindcss/language-server`, ale **nie** `@tailwindcss/vite` ani `@tailwindcss/postcss` — instalujesz
je lokalnie w projekcie (`npm install -D`).

## Trzy sposoby budowy

| Sposób | Kiedy | Polecenie | Uwagi |
|---|---|---|---|
| samodzielny CLI | strona statyczna, szablony Zoli/Hugo/Django/Jinja, prototyp, wzorce, próby wariantów | `tailwindcss -i wejscie.css -o style.css --minify` | skanuje pliki od katalogu roboczego; `@source` dla jawnych źródeł |
| wtyczka Vite | aplikacja JS (React, Vue, Svelte) z `node_modules` | `npm i -D tailwindcss@4.3.3 @tailwindcss/vite@4.3.3`, w `vite.config.js` `plugins: [tailwindcss()]`, w CSS `@import "tailwindcss";` | odświeżanie na żywo; skanowanie z grafu modułów |
| PostCSS | Next.js i inne frameworki z PostCSS | `@tailwindcss/postcss` w `postcss.config.mjs` (tak działa e-kancelaria) | `@plugin "@tailwindcss/typography"` jako zależność |

Ten sam plik CSS (`assets/wzorce/panel/wejscie.css` z jedną zmianą importów) zbudowany **CLI**
(20 902 B po `--minify`) i **wtyczką Vite** (21 004 B, `vite build` 153 ms, Vite 8.3.2) dał strony
o zerowej liczbie błędów w pomiarze paczki — wybór sposobu budowy nie zmienia wyglądu.

Minimalny projekt Vite sprawdzony na serwerze:

```js
// vite.config.js
import { defineConfig } from 'vite';
import tailwindcss from '@tailwindcss/vite';
export default defineConfig({ plugins: [tailwindcss()] });
```

```css
/* src/styl.css */
@import "tailwindcss";
@import "./podstawy.css";
@theme { /* tokeny projektu */ }
```

`index.html` z `<script type="module" src="/src/glowny.js">` i importem CSS w pliku wejściowym (lub
`<link rel="stylesheet" href="/src/styl.css">`). Zasada Vite: konfiguracja z `import … from "vite"`
wymaga `npm install -D vite` w projekcie (inaczej `Could not resolve 'vite'`); sama wtyczka tego nie
wymaga, gdy konfiguracja nie importuje `vite`.

## shadcn i motywy

`shadcn` dodaje komponenty do projektu React i czyta zmienne CSS (`--background`, `--primary`,
`--radius`…). W Tailwind 4 te zmienne łączy się z klasami przez `@theme inline` — dokładnie ten
wzorzec ról co w `tokeny-theme.md` i `assets/wzorce/panel`. Nowy projekt w kolorach marki:

```bash
motyw-shadcn modern-minimal --glowny '#895737' --promien 0.75rem -o app/globals.css   # nadpisuje cały plik
python3 $MOTYW_SKILL/scripts/kontrast-motywu.py app/globals.css                       # po wygenerowaniu z --format hex
```

Pułapki programów (szczegóły w ich paczkach): `shadcn init` i `add` bez pełnych odpowiedzi kończą się
kodem 0 bez zmian, wymagają sieci i `</dev/null` w automatyzacji; `--overwrite` kasuje lokalne zmiany
w `ui/*`; `--glowny` nie zmienia koloru tekstu przycisku. Własność wyglądu (koncepcja, tokeny,
rytm) zostaje w warstwie opakowań i zmiennych CSS, nie w plikach `ui/*`.

## Playwright: zrzuty i pomiar

Skrypt paczki `scripts/zrzuty-i-pomiar.mjs` ładuje bibliotekę z globalnych modułów przez
`createRequire` i ustawia `PLAYWRIGHT_BROWSERS_PATH`, jeśli aktualna ścieżka nie ma Chromium. Własne
skrypty:

| Zadanie | Droga |
|---|---|
| zrzut jednej strony | `playwright screenshot --full-page --viewport-size=375,812 URL plik.png` |
| zrzut w trzech szerokościach i pomiary | `node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs URL` |
| ścieżki krytyczne (klikanie, formularze) | paczka `playwright`: `playwright test`, `workers: 2` |
| interaktywne oglądanie strony przez agenta | `playwright-mcp` |
| regresja wizualna | `odiff`, `backstop` (porównanie ze wzorcem) |

Pułapki: nie uruchamiaj `playwright install`; `Executable doesn't exist` to zła
`PLAYWRIGHT_BROWSERS_PATH` albo inna wersja `@playwright/test` niż 1.63.0; serwer jest współdzielony,
więc `workers: 2` i `nice -n 10`. Strony `file://` wystarczają dla statycznego HTML, ale `fetch`, moduły ES
i `<use href="plik.svg#id">` wymagają serwera HTTP (`python3 -m http.server PORT --bind 127.0.0.1` na
wolnym porcie z zakresu 20000–40000; zakończ proces po pomiarze).

## apca-kontrast

```bash
apca-kontrast '#4d4132' '#f5efe4' '#ffffff' '#8a4719'        # pary: tekst, tło, tekst, tło
```

Najpierw tekst, potem tło; kolory w apostrofach; `|Lc|` z progami z `kolor-i-kontrast.md`;
półprzezroczysty tekst jest mieszany z tłem, przezroczyste tło trzeba podać wynikowe. Skrypt paczki
wylicza te same wartości z DOM (implementacja zgodna co do dziesiątych Lc). APCA uzupełnia WCAG 2,
nie zastępuje go w dokumentach zgodności.

## Lighthouse

```bash
lighthouse http://127.0.0.1:PORT/index.html --output=json --output-path=./lh.json \
  --chrome-flags="--headless --no-sandbox" --only-categories=accessibility,performance --quiet
jq '.categories | map_values(.score)' lh.json
```

Kod wyjścia 0 niezależnie od wyniku: próg sprawdzaj w skrypcie. Audytuj wersję produkcyjną (po
`--minify` albo `vite build`), na serwerze HTTP, nie `file://`. Wydajność waha się: mediana 3–5
przebiegów. `scripts/porownaj-warianty.sh --lighthouse` robi to dla wariantów.

## dembrandt i designlang

Tokeny ze strony wzorcowej do `@theme` (szkic): `dembrandt URL --tailwind --no-sandbox` zapisuje
`output/<domena>/theme.css`; `designlang URL -o katalog --no-history --quiet` zapisuje 35 plików,
w tym `*-tailwind-v4.css`, `*-tailwind.config.js`, tokeny DTCG i `DESIGN.md`. Obie strony lokalne
serwuj na wolnym porcie. Wynik wymaga ręcznego uzupełnienia (stan `:hover`, część odstępów) i pomiaru.

## bloki-ui i danaco-web-catalog

Bloki HTML + Tailwind z `bloki-ui` budujesz tym samym `tailwindcss` (skanuje skopiowane pliki);
Kit `danaco-web-catalog` korzysta z Astro + Tailwind 4 i tokenów motywu. Szczegóły: `gotowce.md`.

## Kroje

Kroje serwera (`assets/kroje`) przytnij do polskiego WOFF2 przed publikacją:
`scripts/fonty-na-strone.sh RODZINA KROJ.ttf "ZAKRES_GRUBOSCI" KATALOG` (używa `pyftsubset`, opcja
`--no-ignore-missing-unicodes` zatrzymuje budowę przy braku znaku, cechy `tnum`, `lnum`, `case` zachowane).
Wynik: plik `.woff2` i blok `@font-face` w `fonty.css` do dołączenia przed `@import "tailwindcss"` lub
w `<link>`. Pokrycie treści sprawdza `pokrycie.py` z paczki `pyftsubset`.

## Kontrola CSS i HTML

| Zadanie | Program |
|---|---|
| lint własnego CSS | `stylelint` (nie lintuje klas Tailwind) |
| walidacja HTML po zbudowaniu strony | `vnu` |
| linki wewnętrzne | `lychee` |
| dostępność całej witryny | `pa11y`, `axe`, `achecker` (WCAG 2.2) |
| rozmiar CSS i kod martwy | rozmiar po `--minify`; Tailwind generuje tylko użyte klasy |

## Potok „zbuduj, zrzuć, zmierz” w jednym poleceniu

```bash
$SKILL_DIR/scripts/buduj-wzorzec.sh KATALOG_Z_WEJSCIE_CSS wyniki --nazwa strona   # CSS + zrzuty + pomiary
```

Skrypt buduje CSS (`--minify`), kopiuje HTML, uruchamia pomiar w 375/768/1280 px i zwraca kod 1 przy
błędach. Dla projektu Vite: `vite build`, serwuj `dist/` na wolnym porcie i uruchom pomiar na adresie
HTTP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/integracje.md`
