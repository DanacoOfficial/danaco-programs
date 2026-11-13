---
skill: mitosis
danaco-id: danaco-id-1092
program: mitosis
plik: references/targets-and-options.md
temat: "Opcje celów i konfiguracja mitosis, różnica między compile i build, nazwy plików, diagnoza wyniku"
---

# Cele i opcje

Kiedy czytać ten plik: konfigurujesz build, dodajesz cel albo diagnozujesz wadliwy wynik.

## Konfiguracja `mitosis.config.cjs`

Pola (typ `MitosisConfig` w pakiecie): `targets` (lista celów), `files` (wzorzec albo lista wzorców; domyślnie `src/*`), `exclude`, `dest` (katalog wyniku, domyślnie `output`), `commonOptions` (opcje dla wszystkich celów), `options` (opcje na cel), `overridesDir` (domyślnie `overrides`: pliki w `overrides/<cel>/` zastępują wynik), `getTargetPath`. Plik używa `module.exports` (rozszerzenie `.cjs`), a domyślna nazwa to `mitosis.config.js`, więc przy `.cjs` zawsze podawaj `--config`.

## Opcje celów sprawdzone w tej paczce

| Cel | Opcja | Wartości | Wybór dla tego środowiska |
|---|---|---|---|
| react | `stateType` | `useState`, `mobx`, `valtio`, `solid`, `builder`, `variables` | `useState` (bez dodatkowych pakietów) |
| react | `stylesType` | `emotion`, `styled-components`, `styled-jsx`, `style-tag`, `react-native`, `twrnc`, `native-wind` | `style-tag` (nic poza Reactem) |
| react | `typescript` | `true`, `false` | `true` |
| vue | `api` | `options`, `composition` | `composition` (`options` zostawia `state.` w szablonie) |
| vue | `typescript` | `true`, `false` | `true` |
| svelte | `typescript` | `true`, `false` | `false` (kompilator Svelte w środowisku to 3.59 bez TypeScript) |

Pozostałe cele (angular, solid, qwik, lit, alpine, html i dalsze) mają własne opcje w typach pakietu (`dist/src/generators/<cel>/types.d.ts`). Zanim dodasz cel, zbuduj próbny komponent i obejrzyj wynik, bo ta paczka weryfikuje tylko React, Vue i Svelte.

## compile kontra build

| | `compile` | `build` |
|---|---|---|
| zakres | jeden plik na stdout (lub `--out-dir`) | wszystkie pliki i cele z konfiguracji |
| opcje celu | tylko z linii poleceń (`--state`, `--api`, `--styles`) | z `options` w konfiguracji |
| nazwy plików | `.lite.tsx` zostaje w nazwie przy `--out-dir` | `Karta.tsx`, `Karta.vue`, `Karta.svelte` w `output/<cel>/src/` |
| ostrzeżenia | `Could not replace node.` na stdout razem z kodem | w logu buildu |

Używaj `compile` do szybkiej próby składni, a do wyniku, który trafia do repozytorium, `build`.

## Wejście z innych formatów

`mitosis compile --from=svelte` i `--from=builder` czytają komponenty Svelte i Builder i tłumaczą je na wybrany cel. Wynik ma te same ograniczenia co przy `.lite.tsx` i wymaga kontroli.

## Diagnoza wadliwego wyniku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot find name 's'` w kontroli | magazyn stanu o innej nazwie niż `state` | `const state = useStore(...)` |
| w wyniku `useLocalProxy` | `compile -t react` bez `--state=useState` | opcja albo `build` z konfiguracją |
| w szablonie Vue `state.pole` | `compile -t vue` bez `--api=composition` | opcja albo `build` z konfiguracją |
| ostrzeżenia `Could not replace node.` | składnia poza podzbiorem lub zła nazwa magazynu | uprość wyrażenie, użyj `Show` i `For` |
| `<style jsx>` w React | domyślne `stylesType: styled-jsx` | `stylesType: "style-tag"` |
| `Unexpected token` w Svelte | TypeScript w składni Svelte przy kompilatorze 3.59 | `svelte: { typescript: false }` |
| brak wyniku dla pliku | plik poza `files` lub w `exclude` | sprawdź wzorzec (`files: "src/**"`) |

## Wydajność

Generowanie trzech komponentów dla trzech celów trwa ok. 1,3 s. Kontrola `sprawdz-cele` z TypeScriptem trwa kilka sekund (start kompilatora). Koszt rośnie z liczbą komponentów i celów liniowo, więc nie ma potrzeby wyróżniać trybu szybkiego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitosis` · danaco-id-1092 · plik `references/targets-and-options.md`
