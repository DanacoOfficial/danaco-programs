---
skill: eslint
danaco-id: danaco-id-0701
program: eslint
plik: references/konfiguracja-typy-wdrozenie.md
temat: "Szablon eslint.config.mjs dla JS, TS i React, reguły z typami, tłumienia masowe w starym kodzie, monorepo, wspólna konfiguracja"
---

# Konfiguracja, reguły z typami i wdrożenie w starym kodzie

## Kiedy czytać ten plik

Czytaj, gdy zakładasz `eslint.config.mjs` od zera albo ręcznie (bez `scripts/przygotuj-eslint.sh`),
włączasz reguły typescript-eslint z informacją o typach, wpinasz React i dostępność JSX, wprowadzasz
ESLint do starego projektu bez blokowania zespołu albo porządkujesz konfigurację w monorepo.

## 1. Szablon konfiguracji płaskiej

Sprawdzone 10.10.2026: ESLint 10.12.0, `@eslint/js` 10.0.1, `globals` 17.13.0, `typescript-eslint`
8.71.0, TypeScript 6.0.3, `eslint-plugin-react-hooks` 7.1.1, `eslint-plugin-jsx-a11y` 6.10.2.

```js
import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default [
  { ignores: ["dist/**", "build/**", "coverage/**", "**/*.min.js"] },
  { files: ["**/*.{js,mjs,cjs,jsx}"], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } },
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,
  { languageOptions: { parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } } },
  { files: ["**/*.js", "**/*.mjs", "**/*.cjs"], ...tseslint.configs.disableTypeChecked },
  {
    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: { ...globals.browser, ...globals.node } },
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: { eqeqeq: ["error", "smart"], "no-eval": "error", "prefer-const": "error", "no-var": "error" },
  },
];
```

- Moduły z `import` (`@eslint/js`, `globals`, wtyczki) są rozwiązywane względem pliku konfiguracji,
  więc muszą leżeć w `node_modules` projektu. Globalny `eslint` z katalogu programów ich nie ma, ale
  poprawnie używa wtyczek zainstalowanych lokalnie w projekcie.
- `@eslint/js` ma własną numerację (10.0.x). `npm install @eslint/js@10.12.0` kończy się `ETARGET`;
  instaluj `@eslint/js@^10`.
- Bez pakietu `globals` deklaruj zmienne środowiska wprost:
  `globals: { console: "readonly", process: "readonly" }`, inaczej `no-undef` zgłosi `console`.
- Kolejność obiektów ma znaczenie: późniejszy nadpisuje wcześniejszy dla pasujących plików.
  `eslint --print-config plik` pokazuje wynik scalenia.

## 2. Pułapki `files` i `sourceType`

- Pliki inne niż `.js`, `.mjs`, `.cjs` (np. `.jsx`, `.vue`) są lintowane tylko wtedy, gdy pasują do
  `files` któregoś obiektu. Inaczej `eslint .` kończy się kodem 0 bez problemów, a jawne
  `eslint plik.jsx` daje ostrzeżenie `File ignored because no matching configuration was supplied`.
  `.ts` i `.tsx` dodaje konfiguracja `typescript-eslint`.
- Obiekt z `sourceType: "commonjs"` bez `files` obejmuje też `eslint.config.mjs` i kończy się
  `Parsing error: 'import' and 'export' may appear only with 'sourceType: module'`. Ogranicz go:
  `files: ["src/**/*.js"]`.
- ESLint szuka konfiguracji osobno dla katalogu każdego pliku. Osierocony `eslint.config.mjs`
  w podkatalogu (np. po próbie bez `node_modules`) wywraca lint całego drzewa błędem
  `ERR_MODULE_NOT_FOUND`.

## 3. Reguły świadome typów

`recommendedTypeChecked` z `projectService: true` czyta `tsconfig.json` i łapie błędy, których nie
widzi ani `tsc`, ani ESLint bez typów. Na `assets/zamowienia.ts` (sprawdzone 10.10.2026): `tsc` 1
błąd, ESLint `recommended` 4 problemy, ESLint z typami 11 problemów, w tym:

| Reguła | Co łapie |
|---|---|
| `@typescript-eslint/no-floating-promises` | wywołanie funkcji `async` bez `await` i bez `catch` — błąd ginie po cichu |
| `@typescript-eslint/no-misused-promises` | obietnica w `if` (zawsze prawda), `async` w `forEach` |
| `@typescript-eslint/no-unsafe-member-access` | operacje na `any` |
| `@typescript-eslint/require-await` | `async` bez `await` |

Koszt: pierwszy przebieg z `projectService` trwa kilka sekund (start serwera TypeScriptu), w dużym
repozytorium wielokrotnie dłużej niż bez typów. W CI włączaj, w haku pre-commit rozważ wariant bez
typów z `--cache`. `disableTypeChecked` dla plików JS (konfiguracja, skrypty) usuwa błąd „file not
in project”.

## 4. React i dostępność JSX

- `eslint-plugin-react-hooks`: `rules-of-hooks` (hook w warunku, błąd) i `exhaustive-deps`
  (brakujące zależności `useEffect`, ostrzeżenie).
- `eslint-plugin-jsx-a11y` (`flatConfigs.recommended`): `alt-text`, `anchor-is-valid`,
  `click-events-have-key-events`, `no-static-element-interactions`, `label-has-associated-control`.
  Wersja 6.10.2 deklaruje peer `eslint` do 9: instaluj z `--legacy-peer-deps`, działa pod 10.
- Brak `key` w liście (`react/jsx-key`) zgłasza `eslint-plugin-react`, nie powyższe. Na
  `assets/Koszyk.jsx` obie wtyczki dają 6 problemów, brak `key` nie jest wśród nich.
- jsx-a11y sprawdza kod źródłowy; kontrast i stany wyrenderowanej strony sprawdza `pa11y`.

## 5. Stary kod: tłumienia masowe i zapadka

```bash
npx eslint . --suppress-all            # eslint-suppressions.json: liczniki błędów per plik i reguła
npx eslint . --suppress-rule no-var    # tylko wybrana reguła
npx eslint .                           # nowe naruszenie ponad licznik: kod 1, pokazuje wszystkie wystąpienia reguły w pliku
npx eslint . --prune-suppressions      # po naprawie zmniejsza liczniki
```

- Tłumione są tylko błędy (`error`); ostrzeżenia zostają widoczne.
- Po naprawie starego naruszenia ESLint kończy się kodem 2 z komunikatem o tłumieniach, które już
  nie występują — `--prune-suppressions` w tym samym commicie. `--pass-on-unpruned-suppressions`
  wyłącza tę kontrolę (tylko przejściowo).
- `eslint-suppressions.json` trzymaj w repozytorium; `--suppressions-location` zmienia ścieżkę.
- Kolejność wdrożenia: konfiguracja i `files` → `--fix` reguł naprawialnych (osobny commit) →
  `--suppress-all` → kontrola w CI → spłata długu od reguł bezpieczeństwa (`no-eval`,
  `no-implied-eval`), potem logicznych.

Tłumienia są lepsze niż `--max-warnings 999`, obniżanie reguł do `warn` albo `/* eslint-disable */`
na górze plików: nowy kod od razu spełnia pełne reguły, a dług może tylko maleć.

## 6. Szybkość

- `--cache --cache-location "$TMPDIR/eslint-<projekt>"` — drugi przebieg tylko zmienione pliki;
  nie zostawiaj `.eslintcache` w repozytorium.
- `--concurrency auto` — wątki dla dużych repozytoriów (32 rdzenie CPU); na małych bez zysku.
- Hak pre-commit (lefthook, pre-commit): `eslint --cache --max-warnings 0 {staged_files}`.
- `--fix-type problem,suggestion` — tylko poprawki merytoryczne, bez układu.

## 7. Monorepo i wspólna konfiguracja

Jeden `eslint.config.mjs` w korzeniu z obiektami `files: ["packages/api/**"]` albo wspólny moduł
importowany przez projekty:

```js
// eslint-bazowy.mjs
export const bazowy = [
  { ignores: ["dist/**", "build/**"] },
  { rules: { "no-unused-vars": "error", "no-undef": "error", eqeqeq: "error", "no-eval": "error" } },
];
```

```js
// eslint.config.mjs projektu
import { bazowy } from "../wspolne/eslint-bazowy.mjs";
import tseslint from "typescript-eslint";
export default [...bazowy, ...tseslint.configs.recommended];
```

Przy wielu projektach opublikuj moduł jako mały pakiet npm z numerem wersji, żeby kopie się nie
rozjeżdżały.

## 8. Formatowanie a ESLint

Reguły stylistyczne (`indent`, `quotes`, `semi`) wyniesiono z rdzenia do `@stylistic/eslint-plugin`.
Formatowanie zostaw programowi `prettier` albo `biome format`; gdy projekt ma starsze reguły
stylistyczne, dodaj `eslint-config-prettier` jako ostatni obiekt konfiguracji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eslint` · danaco-id-0701 · plik `references/konfiguracja-typy-wdrozenie.md`
