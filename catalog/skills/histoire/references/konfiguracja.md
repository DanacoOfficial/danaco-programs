---
skill: histoire
danaco-id: danaco-id-1083
program: histoire
plik: references/konfiguracja.md
temat: "Pola konfiguracji histoire, kontrolki, presety, motyw i plik ustawień dla katalogu w kolorach marki"
---

# Konfiguracja

Kiedy czytać ten plik: dostosowujesz katalog do marki klienta, ograniczasz obciążenie serwera albo dodajesz kontrolki, presety szerokości i tła.

Nazwy pól pochodzą z typów pakietu `@histoire/shared` (`HistoireConfig`) w wersji 1.0.0-beta.1. Plik nazywa się `histoire.config.ts` (rozpoznawane są też inne rozszerzenia) i leży w katalogu projektu.

## Pola, które zmieniasz najczęściej

| Pole | Znaczenie |
|---|---|
| `plugins` | `[HstVue()]` z `@histoire/plugin-vue` |
| `vite` | konfiguracja Vite: tu `plugins: [vue()]` z `@vitejs/plugin-vue` (obowiązkowe) |
| `storyMatch`, `storyIgnored` | wzorce plików historii i wykluczeń |
| `outDir` | katalog wyniku, domyślnie `.histoire/dist` |
| `setupFile` | plik wykonywany przy każdym podglądzie wariantu: tu importujesz CSS tokenów (`"/src/histoire-setup.ts"`) |
| `routerMode` | `history` (czyste adresy, wymaga przepisywania tras) albo `hash` (adresy `/#/…`, działają na każdym hostingu statycznym) |
| `collectMaxThreads` | wątki zbierania historii; domyślnie według rdzeni, na serwerze ustaw 2–4 |
| `responsivePresets` | przyciski szerokości w podglądzie (`label`, `width`, opcjonalnie `height`) |
| `backgroundPresets` | tła podglądu (`label`, `color`, `contrastColor`); `autoApplyContrastColor` stosuje kolor tekstu |
| `theme.title` | tytuł katalogu |
| `theme.colors` | kolory `primary` i `gray` jako obiekty odcieni 50–900 (`defaultColors` jest eksportowane z `histoire`) |
| `theme.defaultColorScheme` | `light`, `dark` albo `auto` |
| `theme.darkClass` | klasa dodawana do podglądu w trybie ciemnym |
| `tree.file`, `tree.groups` | układ drzewa: z tytułów (`title`, ścieżka rozdzielona `/`) albo ze struktury katalogów (`path`); grupy z własnymi tytułami |
| `markdown` | rozszerzenie renderera dokumentów markdown |

Wzór konfiguracji z presetami szerokości i tła: `assets/histoire.config.ts`.

## Plik ustawień

Funkcja domyślna eksportowana z `setupFile` jest wykonywana przy każdym wariancie, tu importuj style globalne:

```ts
import "./tokeny.css";
```

Zmienne CSS ustawione w tym pliku są widoczne w wariantach, więc komponent korzysta z tokenów produktu, a nie z domyślnych wartości przeglądarki. Bez tego komponent z tokenami wygląda w katalogu inaczej niż w aplikacji.

## Kontrolki w wariancie

Kontrolki są dostępne bez importu w szablonie historii i wymagają szczeliny `#controls` wariantu:

```vue
<Variant title="Z kontrolkami">
  <Przycisk :wariant="stan.wariant">{{ stan.tekst }}</Przycisk>
  <template #controls>
    <HstText v-model="stan.tekst" title="Tekst" />
    <HstSelect v-model="stan.wariant" title="Wariant" :options="['glowny', 'drugi']" />
    <HstCheckbox v-model="stan.disabled" title="Wyłączony" />
  </template>
</Variant>
```

Stan trzymaj w `reactive` w `<script setup>`. Panel kontrolek pokazuje też źródło wariantu (`Source`), co ułatwia skopiowanie użycia.

## Układ historii

- `<Story title="Formularze/Przycisk">`: ukośnik w tytule tworzy grupę w drzewie przy `tree.file: 'title'` (to jest wartość domyślna).
- `<Story title="Przycisk" :layout="{ type: 'grid', width: 200 }">` pokazuje warianty obok siebie w siatce (typ `StoryLayout` z `@histoire/shared`: `single` albo `grid` z opcjonalną szerokością): przydatne, gdy klient ma porównać wszystkie na jednym ekranie.
- `<Story group="Formularze">` przypisuje historię do grupy (pole `group`).
- Wariant `Variant` bez zawartości kontrolek jest najlepszy do zrzutów: jego `__sandbox.html` renderuje sam komponent.

## Wydajność

Zbieranie historii uruchamia wątki Node, a pakiet `vendor` (ok. 11 MB) powstaje przy każdym buildzie. Na serwerze współdzielonym uruchamiaj `nice -n 10 histoire build` i ustaw `collectMaxThreads: 2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `histoire` · danaco-id-1083 · plik `references/konfiguracja.md`
