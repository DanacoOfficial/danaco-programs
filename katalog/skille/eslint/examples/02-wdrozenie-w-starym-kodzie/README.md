# Przykład 02: wdrożenie ESLint w starym kodzie – tłumienia masowe i zapadka

**Zadanie.** Stary kod sklepu (`src/koszyk.js`, `src/raporty.js`, CommonJS) ma dziesiątki naruszeń.
Wprowadzić ESLint tak, by od dziś nowy kod był czysty, stare błędy nie blokowały pracy, a ich liczba
mogła tylko maleć.

**Polecenia (sprawdzone 02.10.2026, ESLint 10.10.0).**
```bash
E=/danaco-nexus/danaco-programs/katalog/skille/eslint/examples/02-wdrozenie-w-starym-kodzie
W=$TMPDIR/es2 && mkdir -p $W && cp -a $E/. $W/ && cd $W
printf '{"name":"sklep","private":true}\n' > package.json
npm install -D --no-audit --no-fund eslint@10.10.0 "@eslint/js@^10" globals
npx eslint . -f json -o pierwszy.json        # stan wyjściowy
npx eslint . --suppress-all                  # zapis eslint-suppressions.json (do repozytorium)
# … nowy kod z `==`, naprawa jednego starego `==`, --prune-suppressions, --fix
```
**Przebieg i wyniki.**
| Krok | Wynik |
|---|---|
| pierwszy przebieg (config bez `files`) | **błąd parsowania samego `eslint.config.mjs`**: `'import' and 'export' may appear only with 'sourceType: module'` – blok `sourceType: "commonjs"` objął też config; naprawa: `files: ["src/**/*.js"]` |
| pierwszy poprawny przebieg | 12 problemów: `no-var` 7 (naprawialne `--fix`), `eqeqeq` 2, `no-unused-vars` 1, `no-eval` 1, `no-console` 1 (warn) |
| `--suppress-all` | `eslint-suppressions.json` z licznikami per plik i reguła (np. `koszyk.js: eqeqeq 2, no-var 5`); kod 0 – zostało tylko ostrzeżenie (tłumione są błędy) |
| nowa funkcja z `kwota == "200"` | kod 1 – licznik `eqeqeq` 3 > 2, ESLint pokazuje **wszystkie 3** wystąpienia reguły w pliku |
| naprawa jednego starego `==` | kod 2: `There are suppressions left that do not occur anymore…` – zapadka wymusza aktualizację |
| `--prune-suppressions` | licznik `eqeqeq` 2 → 1, kod 0 |
| `--fix` + przycięcie | `no-var` znika całkowicie (7 poprawek automatycznych); tłumienia: `koszyk.js` eqeqeq 1, no-unused-vars 1; `raporty.js` no-eval 1 |

**Wniosek.** Tłumienia masowe zamiast `--max-warnings 999` czy wyłączania reguł: reguły od razu
pełne dla nowego kodu, dług zapisany i malejący (kod 2 przy każdej naprawie wymusza `--prune-suppressions`
w tym samym commicie). Zostaw `no-eval` jako zadanie naprawcze z priorytetem – to bezpieczeństwo, nie styl.
