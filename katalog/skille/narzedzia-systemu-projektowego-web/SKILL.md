---
name: narzedzia-systemu-projektowego-web
description: "Pięć narzędzi systemu projektowego frontendu: katalogi komponentów `ladle` (React, bez konfiguracji) i `histoire` (Vue/Svelte), kompilator jednego komponentu do wielu frameworków `mitosis`, motyw shadcn/ui z koloru marki `motyw-shadcn` (z kontrolą kontrastu `references/kontrast_motywu.py`) i reguła kroju zastępczego `kroj-zastepczy` (mniej przeskoku układu przy ładowaniu fontu). Uczy, jakie warianty i stany pokazać w katalogu, jak sprawdzić motyw pod WCAG (biały tekst na jasnym kolorze marki: 3,13:1), dlaczego `mitosis compile -t vue` daje wadliwy kod, a `mitosis build` poprawny, i dlaczego `local(\"Arial\")` nie działa na Linuksie (zmierzone: 483 vs 525 px). Sięgaj po ten skill przy „katalog komponentów dla klienta”, „ten sam komponent w React i Vue”, „motyw shadcn w kolorach marki”, „strona skacze przy ładowaniu fontu (CLS)”. Duży katalog z dodatkami → `storybook`; instalacja komponentów → `shadcn`; ekstrakcja systemu ze strony → `designlang`."
license: histoire, ladle, mitosis, fontaine/capsize — MIT; presety tweakcn — MIT.
---

# Narzędzia systemu projektowego web

## 1. Co jest na serwerze

| Polecenie | Do czego | Wersja / środowisko (sprawdzone 02.10.2026) |
|---|---|---|
| `ladle` | katalog komponentów React (stories CSF), `ladle build` → `build/` | 5.1.1, Vite; zero konfiguracji |
| `histoire` | katalog Vue 3/Svelte, `histoire build` → `.histoire/dist/` | 1.0.0-beta.1, Vite |
| `mitosis` | komponent `.lite.tsx` → React, Vue, Svelte, Qwik, Angular, Solid… | 0.14.0 |
| `motyw-shadcn` | zmienne CSS motywu shadcn/ui (jasny/ciemny) z presetu tweakcn + kolor marki | 38 presetów (`--lista`) |
| `kroj-zastepczy` | `@font-face` kroju zastępczego (`size-adjust`, `ascent/descent-override`) | fontaine + capsize |

`ladle`, `histoire`, `mitosis` i `kroj-zastepczy` korzystają z projektu
`/danaco-nexus/danaco-programs/web/prototypy-ui/program` (Vite 7, Vue 3, React 19, wtyczki). We własnym
katalogu próbnym dowiąż jego `node_modules` zamiast instalować:
`ln -sfn /danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules node_modules`.

Kiedy NIE: system z testami interakcji, dodatkami i publikacją Chromatic → `storybook`; komponent
tylko w jednym frameworku → pisz go wprost (mitosis ma sens dla biblioteki marki w kilku stosach);
pełna księga tokenów → `designlang`/style-dictionary; pomiar CLS całej strony → `lighthouse`.

## 2. Wiedza: dobry katalog komponentów

Katalog służy do akceptacji przez klienta i do wykrywania regresji. Dla każdego komponentu pokaż
**macierz**, nie jeden przykład:

| Oś | Co pokazać |
|---|---|
| warianty | `glowny`, `drugi`, `obrys`, `destrukcyjny` — tyle, ile ma API komponentu |
| stany | domyślny, `:hover`/`:focus-visible` (na zrzucie: wymuszony), wyłączony, ładowanie, błąd |
| treść skrajna | bardzo długi tekst, pusty, polskie znaki i długie złożenia, liczby z separatorem |
| motywy | jasny i ciemny |
| szerokości | telefon i komputer (komponenty responsywne) |

Zasady: nazwy wariantów po polsku i czytelne dla klienta („Wyłączony”, „Długi tekst”); każdy
wariant renderuje się bez reszty aplikacji (dane w story, nie z API); w katalogu nie ma stanów,
których produkt nie używa. Zrzuty wariantów (shot-scraper, regresja `odiff`) to druga połowa
wartości katalogu.

## 3. Przepisy (sprawdzone 02.10.2026)

### Przepis 1. Ladle — katalog React bez konfiguracji

```tsx
// src/Przycisk.stories.tsx  (obok src/Przycisk.tsx)
import { Przycisk } from "./Przycisk";
export const Glowny = () => <Przycisk>Zamów</Przycisk>;
export const Drugi = () => <Przycisk wariant="drugi">Anuluj</Przycisk>;
export const Wylaczony = () => <Przycisk disabled>Zamów</Przycisk>;
export const DlugiTekst = () => <Przycisk>Zamów ekspres z bezpłatną dostawą jutro do 12:00</Przycisk>;
```

```bash
ladle build        # 1,2 s: „Ladle finished the production build in 1s producing 0.46 MiB of assets.” → build/ (508 KB)
```

Pliki `src/**/*.stories.tsx` są wykrywane same; każdy nazwany eksport to wariant. `ladle --version`
nie istnieje (`unknown option`) — do sprawdzenia działania `ladle --help`.

### Przepis 2. Histoire — katalog Vue (dwie wtyczki obowiązkowo)

```ts
// histoire.config.ts
import { defineConfig } from "histoire";
import { HstVue } from "@histoire/plugin-vue";
import vue from "@vitejs/plugin-vue";
export default defineConfig({ plugins: [HstVue()], vite: { plugins: [vue()] } });
```

```vue
<!-- src/Przycisk.story.vue -->
<script setup lang="ts">import Przycisk from "./Przycisk.vue";</script>
<template>
  <Story title="Przycisk">
    <Variant title="Główny"><Przycisk>Zamów</Przycisk></Variant>
    <Variant title="Drugi"><Przycisk wariant="drugi">Anuluj</Przycisk></Variant>
    <Variant title="Wyłączony"><Przycisk disabled>Zamów</Przycisk></Variant>
  </Story>
</template>
```

```bash
nice -n 10 histoire build     # 9,4 s: „Built 1 story (3 variants)” → .histoire/dist (12 MB)
```

Brak `@vitejs/plugin-vue` kończy się `Install @vitejs/plugin-vue to handle .vue files`; import
`histoire/vue` — `Cannot find module`. Kilkanaście ostrzeżeń Rollupa `"setupVanilla"/"setupVue3"
is not exported by "virtual:…"` jest nieszkodliwych (w próbie 12, build zakończony sukcesem).
Log zawiera znaki sterujące — szukaj w nim `grep -a`.

### Przepis 3. mitosis — `build` z konfiguracją, nie `compile -t vue`

Ten sam komponent (`Karta.lite.tsx`: `useStore` ze stanem `otwarta` i metodą `przelacz`):

```bash
mitosis compile -t vue Karta.lite.tsx      # 0,37 s, ale WADLIWY kod
```

Wynik pojedynczego `compile` dla Vue: siedem ostrzeżeń `Could not replace node.`, szablon z
`{{ props.tytul }}` i `state.otwarta` (w Options API nie istnieją), metoda `state.otwarta =
!state.otwarta` (niezdefiniowane `state`), brak importu `defineComponent` — komponent nie zadziała.

```bash
# mitosis.config.cjs: { files: 'src/**', targets: ['react','vue','svelte'],
#   options: { react: { stateType: 'useState', typescript: true }, vue: { api: 'composition', typescript: true }, svelte: { typescript: true } } }
ln -sfn /danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules node_modules
mitosis build --config mitosis.config.cjs          # 0,5 s → output/{react,vue,svelte}/src/Karta.*
```

Wynik `build`: Vue `<script setup lang="ts">` z `defineProps<KartaProps>()`, `ref(false)`,
`otwarta.value = !otwarta.value`, szablon `{{ tytul }}`; React z `useState` i interfejsem
`KartaProps` — poprawny, idiomatyczny kod. Zasady:
- zawsze `mitosis build` z konfiguracją i opcjami per framework;
- **sprawdź wynik w docelowym frameworku** (build `vite`, `vue-tsc`/`tsc`, story w katalogu) —
  komunikat `Could not replace node.` oznacza nieudaną transformację;
- glob dla `compile --out-dir` podawaj bez cudzysłowu (`-- src/**/*.tsx`), cytowany kończy się
  `"src/**/*.tsx" is not a file`;
- mitosis rozumie podzbiór JSX (bez dowolnych hooków Reacta); logikę specyficzną dla frameworka
  trzymaj poza komponentem `.lite`.

### Przepis 4. motyw-shadcn — kolor marki i kontrola kontrastu

```bash
motyw-shadcn modern-minimal --glowny '#c08552' --format hex -o motyw.css
python3 /danaco-nexus/danaco-programs/katalog/skille/narzedzia-systemu-projektowego-web/references/kontrast_motywu.py motyw.css; echo $?
```

Wynik (fragment):

```
== jasny
  ZLE tekst primary-foreground  #ffffff na primary      #c08552   3.13:1 (prog 4.5)
  ZLE tekst destructive-foreground #ffffff na destructive #ef4444 3.76:1 (prog 4.5)
  OK  tekst muted-foreground    #6b7280 na background   #ffffff   4.83:1 (prog 4.5)
  ZLE UI    border              #e5e7eb na background   #ffffff   1.24:1 (prog 3.0)
== ciemny
  ZLE tekst primary-foreground  #ffffff na primary      #c08552   3.13:1 (prog 4.5)
kod wyjścia 1
```

`--glowny` podmienia `--primary`, `--ring`, `--sidebar-primary` (w obu motywach, chyba że podasz
`--glowny-ciemny`), ale **nie** zmienia `--primary-foreground` — biały tekst na jasnym kolorze
marki nie spełnia WCAG AA. Naprawa: ciemniejszy odcień marki w motywie jasnym
(`--glowny '#895737'` → 6,03:1) i ciemny tekst przycisku w motywie ciemnym, jeśli akcent jest
jasny (`--glowny-ciemny '#e0a370'` z białym tekstem: 2,18:1 — zmień `--primary-foreground` w
`.dark` na ciemny, np. `#1f1410`). Po poprawkach skrypt: wszystkie pary tekstowe OK, kod 0.
`border` 1,24:1 jest dopuszczalne dla obramowań dekoracyjnych (karty), ale nie dla pól formularza,
których granica musi być widoczna (WCAG 1.4.11: 3:1).

Inne opcje: `--promien 0.5rem` (jeden promień dla wszystkich komponentów), `--font-sans`,
`--tailwind 3`, `--json`; własny motyw z pliku `{"light": {...}, "dark": {...}}`. Dla Tailwind 4
zostań przy `oklch` (domyślne) w pliku produkcyjnym; `--format hex` — do kontroli i dla ludzi.
Kontrast APCA (czytelność tekstu): `apca-kontrast '#ffffff' '#c08552'`.

### Przepis 5. kroj-zastepczy — bez przeskoku, także na Linuksie

```bash
kroj-zastepczy "Inter"                         # baza capsize, bez pliku
kroj-zastepczy "Inter" --plik Inter.woff2      # metryki z pliku (te same wartości dla Inter)
# @font-face { font-family: "Inter fallback"; src: local("Arial"); size-adjust: 107.1194%;
#   ascent-override: 90.4365%; descent-override: 22.518%; line-gap-override: 0%; }
```

Pomiar (Chromium na tym serwerze, akapit 40 zdań, szerokość 800 px, 18 px): wysokość bloku
z właściwym krojem Inter **525 px**; z Arialem bez korekty **483 px** (o 8% niżej — tyle
„skoczy” strona przy podmianie); z regułą `src: local("Arial")` — **483 px**: na serwerze
i u wielu użytkowników Linuksa nie ma Ariala, więc reguła jest pomijana. Z listą źródeł:

```css
src: local("Arial"), local("ArialMT"), local("Liberation Sans"), local("Arimo");
```

— **525 px**, identycznie jak krój docelowy. Liberation Sans i Arimo mają metryki Ariala, więc
te same wartości `size-adjust`/`override` pasują. Nie używaj `--lokalny "Liberation Sans"`:
narzędzie nie zna jego metryk i wypisuje `size-adjust: 100%` (bez korekty). Kolejność w CSS:
`font-family: "Inter", "Inter fallback", sans-serif;` i `font-display: swap` dla kroju webowego.
Sprawdzenie u siebie: wysokość bloku tekstu z samym krojem zastępczym vs z docelowym
(`shot-scraper javascript … "document.fonts.ready.then(() => el.getBoundingClientRect().height)"`).

## 4. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Install @vitejs/plugin-vue to handle .vue files` | histoire bez wtyczki Vite | dwie wtyczki (przepis 2) |
| `Cannot find module …/histoire/vue` | zły import | `@histoire/plugin-vue` |
| `ladle: unknown option '--version'` | brak tej flagi | `ladle --help` |
| kod Vue z mitosis nie działa, `Could not replace node.` | `compile -t vue` pojedynczego pliku | `mitosis build --config` |
| `"src/**/*.tsx" is not a file` | glob w cudzysłowie | glob rozwija powłoka |
| biały tekst na przycisku nieczytelny | `motyw-shadcn` nie zmienia `primary-foreground` | przepis 4 |
| tekst skacze mimo reguły zastępczej | `local("Arial")` niedostępny | lista `local()` z Liberation Sans/Arimo |
| `size-adjust: 100%` | `--lokalny` z krojem spoza bazy capsize | metryki Ariala + lista `local()` |

## 5. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `shadcn` | komponenty shadcn/ui do motywu z `motyw-shadcn` |
| `storybook` | większy katalog z dodatkami (a11y, testy interakcji) |
| `shot-scraper`, `odiff` | zrzuty wariantów z katalogu i regresja wizualna |
| `designlang`, `apca-kontrast` | tokeny ze strony klienta, kontrast APCA |
| `vite`, `lighthouse` | budowa projektu, pomiar CLS całej strony |

## 6. Licencje

histoire, ladle, mitosis, fontaine, capsize — MIT; presety tweakcn — MIT. Kroje: licencje ich
autorów (Inter — SIL OFL 1.1, Liberation Sans — SIL OFL 1.1).
