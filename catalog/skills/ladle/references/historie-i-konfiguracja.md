---
skill: ladle
danaco-id: danaco-id-1088
program: ladle
plik: references/historie-i-konfiguracja.md
temat: "Argumenty i kontrolki, dekoratory, globalny Provider, MDX, dodatki i pola konfiguracji ladle"
---

# Historie i konfiguracja

Kiedy czytać ten plik: piszesz historie z kontrolkami, ustawiasz globalny wygląd (tokeny, motyw) albo dopasowujesz konfigurację katalogu.

Nazwy pochodzą z typów pakietu `@ladle/react` w wersji 5.1.1 (`Config`, `StoryDefault`, `Story`) i z kodu generującego listę historii.

## Historie: eksport domyślny i nazwane

Eksport domyślny pliku opisuje wspólne ustawienia; każdy nazwany eksport to historia.

| Pole | Gdzie | Znaczenie |
|---|---|---|
| `title` | domyślny | ścieżka w drzewie (`"Formularze / Przycisk"`) |
| `args` | domyślny lub historia | wartości właściwości komponentu |
| `argTypes` | domyślny lub historia | kontrolki: `control: { type: "radio" }` z `options`, `boolean`, `number`, `range`, `select`, `text`, `color`, `date` i inne z typu `ControlType` |
| `decorators` | domyślny lub historia | funkcje `(Komponent) => …` otaczające historię (szerokość kontenera, tło) |
| `parameters`, `meta` | domyślny lub historia | dowolne dane dla dodatków |
| `storyName` | historia | nazwa w menu; zmienia identyfikator, gdy zawiera inne znaki niż podstawowe |
| `msw` | domyślny lub historia | atrapy zapytań sieciowych (dodatek msw) |

Wzór z `args`, `argTypes`, `storyName` i dekoratorem: `assets/Przycisk.stories.tsx`. Argumenty z adresu (`arg-<nazwa>`) nadpisują `args`, co daje stały adres sytuacji do zrzutu.

## Globalny `Provider` i tokeny

W `.ladle/components.tsx` eksportuj nazwane `Provider` (otacza każdą historię; dostaje `globalState` z bieżącym motywem), a także opcjonalnie `args`, `argTypes` i `StorySourceHeader`. Import CSS w tym pliku ładuje tokeny dla wszystkich historii (wzór: `assets/components.tsx`). Tryb ciemny katalogu ustawia `data-theme="dark"` na elemencie `html`, więc w tokenach użyj `[data-theme="dark"]`.

Dopisanie do `<head>` (czcionki z własnego źródła, metadane): plik `.ladle/head.html` albo pole `appendToHead` w konfiguracji.

## Dokumenty MDX

Plik `*.stories.mdx` łączy opis z działającymi przykładami:

```mdx
import { Meta, Story } from "@ladle/react";
import { Przycisk } from "./Przycisk";

<Meta title="Zasady / Przycisk" />

# Zasady użycia przycisku

Jeden przycisk główny na ekran.

<Story name="Para przycisków">
  <Przycisk>Zamów</Przycisk>
</Story>
```

Zbudowanie takiego pliku tworzy historię z opisem. Wstawiaj tylko to, co rzeczywiście obowiązuje w produkcie.

## Pola konfiguracji (`.ladle/config.mjs`)

| Pole | Domyślnie | Znaczenie |
|---|---|---|
| `stories` | `src/**/*.stories.{js,jsx,ts,tsx,mdx}` | wzorzec plików historii |
| `defaultStory` | pusto (alfabetycznie) | identyfikator historii otwieranej na starcie |
| `storyOrder` | alfabetycznie | tablica wzorców albo funkcja porządkująca |
| `port`, `previewPort` | 61000, 8080 | porty serwera deweloperskiego i podglądu |
| `outDir` | `build` | katalog wyniku |
| `base` | brak | ścieżka bazowa publikacji |
| `viteConfig` | brak | plik konfiguracji Vite |
| `expandStoryTree` | `false` | rozwinięte drzewo przy starcie |
| `addons` | wszystkie włączone | `control`, `theme`, `mode`, `action`, `rtl`, `source`, `a11y`, `msw`, `ladle`, `width` |
| `addons.width.options` | presety szerokości | np. `{ telefon: 390, tablet: 768, komputer: 1280 }` |
| `addons.theme.defaultState` | `light` | motyw startowy |
| `hotkeys` | skróty dla panelu | np. `d` dla motywu ciemnego, `f` pełny ekran, `a` dostępność |
| `i18n` | angielskie teksty | nadpisanie tekstów interfejsu (np. `buildTooltip`) |

Dodatek `a11y` uruchamia axe-core nad aktualną historią: wynik widać w panelu, a przy zrzutach do regresji dostępności uruchom go ręcznie dla kluczowych historii.

## Wydajność

Build trwa kilka sekund, ale dodatek `a11y` dokłada ok. 0,6 MiB do paczki. W katalogu na serwer produkcyjny klienta wyłącz go, jeśli nie jest potrzebny. Procesy `ladle serve` i `ladle preview` działają bez końca: zawsze `timeout` albo `trap` w skryptach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ladle` · danaco-id-1088 · plik `references/historie-i-konfiguracja.md`
