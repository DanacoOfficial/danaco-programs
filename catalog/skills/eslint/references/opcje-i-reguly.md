---
skill: eslint
danaco-id: danaco-id-0701
program: eslint
plik: references/opcje-i-reguly.md
temat: "Opcje wiersza poleceń ESLint 10, formatery, kody wyjścia, najważniejsze reguły wbudowane, wtyczki, diagnoza reguły, która się nie stosuje"
---

# Opcje, reguły i diagnoza

## Kiedy czytać ten plik

Czytaj, gdy potrzebujesz opcji spoza przepisów w `SKILL.md`, dobierasz reguły wbudowane albo wtyczki
dla projektu, albo reguła „nie działa”, choć jest w konfiguracji.

## 1. Opcje (ESLint 10.12.0, `eslint --help`)

| Opcja | Działanie |
|---|---|
| `-c PLIK` | konkretny plik konfiguracji zamiast szukania `eslint.config.*` |
| `--no-config-lookup` | bez szukania konfiguracji; działają tylko reguły z `--rule` |
| `--rule 'eqeqeq: error'` | reguła z wiersza poleceń (składnia levn albo JSON), można powtarzać |
| `--global console,process` | zmienne globalne bez pliku konfiguracji |
| `--fix` / `--fix-dry-run` | poprawki z zapisem / bez zapisu (pole `output` w raporcie JSON) |
| `--fix-type problem,suggestion,layout,directive` | rodzaje poprawek |
| `--quiet` | tylko błędy |
| `--max-warnings N` | kod 1, gdy ostrzeżeń jest więcej niż N; w kontroli `0` |
| `-f stylish\|json\|json-with-metadata\|html` | formatery wbudowane; `compact`, `checkstyle`, `junit` wymagają pakietu `eslint-formatter-*` w projekcie |
| `-o PLIK` | raport do pliku |
| `--stdin --stdin-filename a.ts` | kod ze stdin; nazwa decyduje o dopasowaniu `files` |
| `--ignore-pattern WZORZEC`, `--no-ignore` | dodatkowe ignorowanie / wyłączenie ignorowania |
| `--no-warn-ignored` | bez ostrzeżeń o plikach podanych wprost, a ignorowanych |
| `--no-error-on-unmatched-pattern`, `--pass-on-no-patterns` | kod 0, gdy wzorzec nic nie dopasował / nie podano wzorców (hak bez plików) |
| `--report-unused-disable-directives-severity error` | zbędne `eslint-disable` jako błąd |
| `--report-unused-inline-configs error` | zbędne komentarze `/* eslint regula: ... */` |
| `--no-inline-config` | ignoruje komentarze zmieniające reguły (audyt) |
| `--cache --cache-location ŚCIEŻKA --cache-strategy content` | pamięć wyników; `content` po zawartości, gdy CI zmienia daty plików |
| `--suppress-all`, `--suppress-rule R`, `--prune-suppressions`, `--suppressions-location` | tłumienia masowe (`references/konfiguracja-typy-wdrozenie.md`) |
| `--concurrency auto\|N\|off` | lint wielowątkowy |
| `--print-config PLIK` | efektywna konfiguracja dla pliku (JSON) |
| `--stats` | czasy reguł w raporcie JSON |
| `--env-info` | wersje Node, npm, ESLint (do zgłoszeń błędów) |
| `--mcp` | serwer MCP ESLint na stdin/stdout |
| `--inspect-config` | inspektor w przeglądarce — na serwerze bez okna używaj `--print-config` |

Kody wyjścia: 0 czysto, 1 błędy albo ostrzeżenia ponad `--max-warnings`, 2 błąd konfiguracji,
uruchomienia albo niewyczyszczone tłumienia.

## 2. Reguły wbudowane, które warto mieć jako `error`

| Grupa | Reguły |
|---|---|
| błędy logiczne | `no-unused-vars`, `no-undef`, `no-fallthrough`, `no-dupe-keys`, `no-constant-condition`, `use-isnan`, `no-self-compare` |
| bezpieczeństwo | `no-eval`, `no-implied-eval`, `no-new-func`, `no-script-url` |
| współczesny JS | `eqeqeq` (`["error", "smart"]` przepuszcza `== null`), `no-var`, `prefer-const` |
| porządek | `no-console` (`warn`, `allow: ["warn", "error"]`), `no-debugger` |

`js.configs.recommended` z `@eslint/js` włącza zestaw błędów logicznych; bezpieczeństwo i współczesny
JS dokładaj sam.

## 3. Wtyczki (instalowane w projekcie)

| Pakiet | Do czego |
|---|---|
| `typescript-eslint` | parser i reguły `.ts`/`.tsx`, warianty z typami (`recommendedTypeChecked`, `strictTypeChecked`) |
| `eslint-plugin-react-hooks` | zasady hooków |
| `eslint-plugin-react` | JSX: `jsx-key`, `no-unknown-property` |
| `eslint-plugin-jsx-a11y` | dostępność w JSX |
| `eslint-plugin-import` albo `eslint-plugin-import-x` | poprawność ścieżek importu, cykle w obrębie pliku |
| `eslint-config-prettier` | wyłącza reguły kolidujące z formatowaniem prettier; ostatni obiekt konfiguracji |
| `@stylistic/eslint-plugin` | reguły stylistyczne wyniesione z rdzenia |

## 4. Reguła „nie działa”

1. `eslint --print-config dokladny/plik.ts` — czy reguła jest w efektywnej konfiguracji tego pliku.
2. Czy plik pasuje do `files` obiektu, który ustawia regułę (obiekt z `files: ["**/*.ts"]` nie
   obejmuje `.js`).
3. Czy późniejszy obiekt nie nadpisuje reguły (ostatni wygrywa).
4. Czy w pliku nie ma `/* eslint-disable */` bez nazwy reguły — wyłącza wszystko do końca pliku.
   `--no-inline-config` pokaże, co ukrywają komentarze.
5. Czy plik nie jest ignorowany: jawne `eslint plik` wypisze `File ignored ...`.

## 5. Komentarze w kodzie

- `// eslint-disable-next-line no-eval -- powód` — zawsze z nazwą reguły i uzasadnieniem po `--`.
- `/* eslint eqeqeq: "off" */` — zmiana reguły dla pliku; wykrywa ją `--report-unused-inline-configs`.
- Zbędne wyłączenia jako błąd: `linterOptions.reportUnusedDisableDirectives: "error"`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eslint` · danaco-id-0701 · plik `references/opcje-i-reguly.md`
