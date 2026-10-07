# Konfiguracja dla TS/React, reguły z typami, wdrożenie w starym kodzie, szybkie alternatywy

Sprawdzone 02.10.2026 (ESLint 10.10.0, typescript-eslint 8.71, react-hooks 7.1.1, jsx-a11y 6.10.2).

## 1. Szablon konfiguracji (`scripts/przygotuj-eslint.sh` generuje go automatycznie)

```js
import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";
export default [
  { ignores: ["dist/**", "build/**", "coverage/**", "**/*.min.js"] },
  { files: ["**/*.{js,mjs,cjs,jsx}"], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } },
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,                       // albo .recommended (bez typów)
  { languageOptions: { parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } } },
  { files: ["**/*.js", "**/*.mjs", "**/*.cjs"], ...tseslint.configs.disableTypeChecked },
  {
    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: { ...globals.browser, ...globals.node } },
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: { eqeqeq: ["error", "smart"], "no-eval": "error", "prefer-const": "error", "no-var": "error",
             "no-console": ["warn", { allow: ["warn", "error"] }] },
  },
];
```
- `@eslint/js` ma własną numerację (10.0.x) – `@eslint/js@10.10.0` nie istnieje (`ETARGET`); instaluj `@eslint/js@^10`.
- **`files` decyduje, co jest lintowane:** ESLint 9+ bierze pliki inne niż `.js/.mjs/.cjs` (np. `.jsx`,
  `.vue`) tylko, gdy pasują do `files` któregoś obiektu. Bez tego `eslint .` kończy się kodem 0 bez
  żadnego problemu, a jawne wskazanie pliku daje `File ignored because no matching configuration was supplied`
  (przykład 03). `.ts/.tsx` dodaje `typescript-eslint`.
- **Blok z `sourceType: "commonjs"` bez `files`** obejmuje też `eslint.config.mjs` → `Parsing error:
  'import' and 'export' may appear only with 'sourceType: module'` (przykład 02).
- `globals` – bez nich `console`, `process`, `window` to `no-undef`.
- Kolejność obiektów ma znaczenie: późniejszy nadpisuje wcześniejszy dla pasujących plików;
  `eslint --print-config plik` pokazuje wynik (np. 96 aktywnych reguł dla `zamowienia.ts`).

## 2. Reguły świadome typów – kiedy warto

`recommendedTypeChecked` + `projectService: true` (czyta `tsconfig.json`) łapie błędy, których nie
widzi ani `tsc`, ani ESLint bez typów (przykład 01: 4 → 11 problemów):
`no-floating-promises` (obietnica bez `await`/`catch`), `no-misused-promises` (obietnica w `if`,
`async` w `forEach`/handlerze), `no-unsafe-*` (operacje na `any`), `require-await`, `await-thenable`,
`restrict-template-expressions`. Koszt: na małym projekcie +0,17 s; na dużym kilka–kilkanaście razy
wolniej niż bez typów – w CI tak, w haku pre-commit rozważ wariant bez typów + `--cache`.
`disableTypeChecked` dla plików JS (config, skrypty) – inaczej błąd „file not in project”.

## 3. React i dostępność

- `eslint-plugin-react-hooks` (`rules-of-hooks` – error, `exhaustive-deps` – warn): łapie hook w `if`
  i brakujące zależności efektu.
- `eslint-plugin-jsx-a11y` (`flatConfigs.recommended`): `alt-text`, `anchor-is-valid`,
  `click-events-have-key-events`, `no-static-element-interactions`, `label-has-associated-control`…
  Pod ESLint 10 wymaga `npm i --legacy-peer-deps` (peer `eslint ≤ 9` w 6.10.2), działa poprawnie.
- `react/jsx-key` (brak `key` w liście) jest w `eslint-plugin-react`, nie w powyższych – dołóż ją.
- jsx-a11y sprawdza kod źródłowy; stronę wyrenderowaną (kontrast, stany) sprawdza `pa11y`.

## 4. Wdrożenie w istniejącym kodzie – tłumienia masowe (ESLint ≥ 9.24, sprawdzone w 10.10)

```bash
npx eslint . --suppress-all                 # eslint-suppressions.json: liczniki per plik i reguła (tylko błędy)
npx eslint . --suppress-rule no-var         # tylko wybrana reguła
npx eslint .                                # nowe naruszenia ponad licznik → kod 1 (pokazane WSZYSTKIE wystąpienia reguły w pliku)
npx eslint . --prune-suppressions           # po naprawie: zmniejsz liczniki (bez tego kod 2: „suppressions left that do not occur anymore”)
```
To zapadka: dług może tylko maleć, nowy kod od razu spełnia pełne reguły. Plik
`eslint-suppressions.json` trzymaj w repozytorium. Lepsze niż `--max-warnings 999`, obniżanie reguł
do `warn` czy `/* eslint-disable */` na górze plików.

Kolejność wdrożenia: (1) config i `files`, (2) `--fix` dla reguł naprawialnych (osobny commit),
(3) `--suppress-all`, (4) bramka w CI z kodem wyjścia, (5) plan spłaty długu (najpierw reguły
bezpieczeństwa: `no-eval`, `no-implied-eval`, potem logiczne).

## 5. Szybkość: cache, współbieżność, hak

- `--cache --cache-location wyniki/.eslintcache` – drugi przebieg tylko zmienione pliki (bramka robi to sama).
- `--concurrency auto` (ESLint 10) – wątki dla dużych repozytoriów; na małych bez zysku.
- Hak pre-commit (`lefthook`/`pre-commit`): `eslint --cache --max-warnings 0 {staged_files}`.
- `--fix-type problem,suggestion` – tylko poprawki merytoryczne, bez układu.

## 6. Monorepo i wspólna konfiguracja

Jeden `eslint.config.mjs` w korzeniu z obiektami `files: ["packages/api/**"]` itd. albo wspólny
pakiet konfiguracji importowany przez projekty (`references/reguly-i-wtyczki.md`). Uwaga na
osierocone `eslint.config.*` w podkatalogach – ESLint szuka configu dla każdego katalogu osobno
(`ERR_MODULE_NOT_FOUND` z cudzego configu).

## 7. Szybkie alternatywy: oxlint i biome

| Narzędzie | Wersja | Czas na `src/` z przykładu 02 | Uwagi |
|---|---|---|---|
| `oxlint` | 1.86.0 | 0,05 s | reguły „correctness” domyślnie jako ostrzeżenia (np. `no-unused-vars`, `no-eval`), konfiguracja `.oxlintrc.json`; używany w szybkim trybie `bramka` |
| `biome` | 2.5.14 | 0,04 s | lint + formatowanie w jednym (`biome check --write`); bez `biome.json` – ustawienia domyślne, kod ≠ 0 przy błędach |
| ESLint | 10.10.0 | 0,3–0,8 s | pełny ekosystem wtyczek (TS z typami, React, a11y, bezpieczeństwo) |

oxlint/biome jako szybki filtr w edytorze/haku; ESLint jako bramka projektu. Nie zastępuj reguł
projektu klienta innym narzędziem bez zgody właściciela repozytorium.
