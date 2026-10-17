---
name: eslint
description: "Lintuje JavaScript i TypeScript według płaskiej konfiguracji eslint.config.mjs (ESLint 10.12): błędy logiczne, niebezpieczne wzorce, pełny ekosystem wtyczek — typescript-eslint z regułami świadomymi typów (no-floating-promises, no-misused-promises, no-unsafe-*), React hooks, jsx-a11y — poprawki --fix, tłumienia masowe dla starego kodu, raporty JSON i HTML. Używaj, gdy projekt ma eslint.config.* albo wtyczki ESLint, gdy trzeba złapać błędy asynchroniczności i any w TypeScript, wdrożyć lint w starym kodzie, przy komunikatach „couldn't find an eslint.config”, „File ignored because no matching configuration”, „ERR_MODULE_NOT_FOUND”, „ERESOLVE”, także gdy użytkownik mówi tylko „sprawdź kod JS/TS”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0701
  program: eslint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "10.12.0"
---

# eslint

Linter JavaScript i TypeScript z największym ekosystemem wtyczek. Jest wolniejszy od oxlint i biome,
ale tylko on uruchomi reguły z informacją o typach, reguły wtyczek projektu i własne reguły zespołu.

## 1. Kiedy eslint, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt ma `eslint.config.*`, wtyczki, własne reguły | `eslint` |
| obietnice bez `await`, `async` w `forEach`, operacje na `any` w TS | `eslint` + `typescript-eslint` z typami |
| hooki React, dostępność JSX z pełną konfiguracją wtyczek | `eslint` (szybki podzbiór: `oxlint --react-plugin --jsx-a11y-plugin`) |
| bardzo szybki lint bez konfiguracji, filtr w haku, duże repozytorium | `oxlint` |
| lint i formatowanie jednym szybkim narzędziem w nowym projekcie | `biome` |
| formatowanie (wcięcia, cudzysłowy, łamanie wierszy) wielu języków | `prettier` |
| błędy typów | `tsc --noEmit` (reguły z typami w ESLint to uzupełnienie, nie zamiennik) |
| przepływ danych i bezpieczeństwo w wielu językach | `semgrep` |
| CSS | `stylelint` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/eslint` → `kod/node/lib/node_modules/eslint/bin/eslint.js` |
| wersja | `v10.12.0` (Node v26.8.2) |
| wtyczki obok | **brak**: globalnie nie ma `@eslint/js`, `globals`, `typescript-eslint` ani wtyczek React |
| instalacja wtyczek | w projekcie: `scripts/przygotuj-eslint.sh` (npm, sieć działa, ok. 5–9 s); pamięć npm `/danaco-nexus/danaco-cache/packages/npm` |
| rejestr | dział `kod`, `obowiazkowy_dla: kod, web`, `w_kontroli_jakosci: true` |

Konfiguracja importuje moduły względem własnego położenia, więc wtyczki muszą być w `node_modules`
projektu. Globalny `eslint` używa ich poprawnie (sprawdzone z typescript-eslint 8.71.0); w projekcie
z własnym `eslint` w `devDependencies` uruchamiaj `npx eslint`, żeby wersja zgadzała się z CI.
Bez wtyczek działają tylko reguły wbudowane i parser JS (espree) — plików `.ts` nie sparsuje.

## 3. Zasady pracy

1. Bez `eslint.config.*` ESLint kończy się kodem 2. Starego `.eslintrc*` wersja 10 nie czyta —
   przenieś go do `eslint.config.mjs` (albo `biome migrate eslint`, jeśli projekt przechodzi na biome).
2. Kod 0 nie znaczy „sprawdzone”: pliki spoza `files` są pomijane. Sprawdzaj `--print-config` dla
   reprezentatywnego pliku i liczbę plików w raporcie JSON.
3. `--fix` zmienia kod: osobny commit, przejrzany `git diff`. Najpierw `--fix-dry-run -f json`.
4. Każde `eslint-disable` z nazwą reguły i powodem po `--`; zbędne wyłączenia jako błąd
   (`reportUnusedDisableDirectives: "error"`).
5. Kolejność kontroli web: `prettier --check` albo `biome format` → `eslint` → `tsc --noEmit` → testy.
6. Kody wyjścia: 0 czysto, 1 błędy lub ostrzeżenia ponad `--max-warnings`, 2 błąd konfiguracji,
   parsowania konfiguracji albo niewyczyszczone tłumienia.

## 4. Przepisy

### Przepis 1: konfiguracja płaska bez wtyczek, lint i poprawki

```bash przepis
cat > eslint.config.mjs <<'EOF'
export default [
  { files: ["**/*.{js,mjs,cjs,jsx}"], ignores: ["dist/**"],
    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: { console: "readonly" } },
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: { "no-unused-vars": "error", "no-undef": "error", eqeqeq: ["error", "smart"], "no-var": "error", "prefer-const": "error" } },
];
EOF
printf 'var suma = 0;\nlet x = 5;\nif (x == "5") console.log(suma, wynik);\n' > koszyk.js
eslint koszyk.js || echo "kod=$?"
eslint --fix koszyk.js || true
head -2 koszyk.js
# oczekiwane: no-undef
# oczekiwane: kod=1
# oczekiwane: const suma = 0;
```

`globals: { console: "readonly" }` zastępuje pakiet `globals`, którego globalnie nie ma. `--fix`
działa w kilku przebiegach (`var` → `let` → `const`); `==` i `no-undef` zostają do naprawy ręcznej.

### Przepis 2: szybka kontrola fragmentu bez konfiguracji

```bash przepis
printf 'if (a == b) { eval("x"); }\n' | eslint --no-config-lookup --rule 'eqeqeq: error' --rule 'no-eval: error' --stdin --stdin-filename fragment.js -f json -o r.json || true
python3 -c "import json; [print(m['ruleId'], m['line']) for m in json.load(open('r.json'))[0]['messages']]"
# oczekiwane: eqeqeq 1
# oczekiwane: no-eval 1
```

Sam `--no-config-lookup` bez `--rule` nie włącza żadnej reguły i przepuszcza wszystko — to nie jest
kontrola jakości. Do kontroli bez konfiguracji lepszy jest `oxlint`.

### Przepis 3: pliki pominięte przez `files` i efektywna konfiguracja

```bash przepis
printf 'export default [{ rules: { "no-debugger": "error" } }];\n' > eslint.config.mjs
printf 'export const K = () => { debugger; return <p />; };\n' > K.jsx
eslint K.jsx; echo "kod=$?"
printf 'export default [{ files: ["**/*.{js,jsx}"], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } }, rules: { "no-debugger": "error" } }];\n' > eslint.config.mjs
eslint K.jsx || true
eslint --print-config K.jsx | python3 -c "import json,sys; print('reguly:', list(json.load(sys.stdin)['rules']))"
# oczekiwane: File ignored because no matching configuration was supplied
# oczekiwane: kod=0
# oczekiwane: reguly: ['no-debugger']
```

Pierwsze wywołanie kończy się kodem 0 mimo `debugger` — `.jsx` nie pasował do żadnego `files`.

### Przepis 4: stary kod — tłumienia masowe i zapadka

```bash przepis
printf 'export default [{ rules: { eqeqeq: "error", "no-var": "error" } }];\n' > eslint.config.mjs
printf 'var a = 1;\nif (a == 1) a = 2;\n' > stary.js
eslint --suppress-all . && echo "zapisano tłumienia"
printf 'if (a == 3) a = 4;\n' >> stary.js
eslint . > /dev/null || echo "nowe naruszenie: kod=$?"
printf 'var a = 1;\n' > stary.js
eslint . > /dev/null 2>&1 || echo "zapadka: kod=$?"
eslint --prune-suppressions . && eslint . && echo czysto
# oczekiwane: zapisano tłumienia
# oczekiwane: nowe naruszenie: kod=1
# oczekiwane: zapadka: kod=2
# oczekiwane: czysto
```

`eslint-suppressions.json` trafia do repozytorium. Nowy kod od razu spełnia pełne reguły, a po każdej
naprawie kod 2 wymusza `--prune-suppressions` w tym samym commicie.

### Przepis 5: TypeScript z regułami świadomymi typów (sieć)

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/zamowienia.ts" .
printf '{"compilerOptions":{"strict":true,"target":"es2022","module":"nodenext","noEmit":true},"include":["*.ts"]}\n' > tsconfig.json
"$SKILL_DIR/scripts/przygotuj-eslint.sh" . --typy
npx eslint . -f json -o raport.json || echo "kod=$?"
python3 -c "import json,collections; print(collections.Counter(m['ruleId'] for f in json.load(open('raport.json')) for m in f['messages']).most_common())"
# oczekiwane: zapisano eslint.config.mjs
# oczekiwane: kod=1
# oczekiwane: @typescript-eslint/no-floating-promises
# oczekiwane: @typescript-eslint/no-misused-promises
```

Ten sam plik: `tsc --noEmit` 1 błąd, ESLint bez typów 4 problemy, z typami 11. Pierwszy przebieg
z `projectService` trwa kilka sekund (serwer TypeScriptu).

### Przepis 6: kontrola z podsumowaniem według reguł

```bash przepis
cp "$SKILL_DIR/assets/koszyk.js" .
printf 'export default [{ files: ["**/*.js"], languageOptions: { sourceType: "commonjs", globals: { console: "readonly", module: "writable" } }, rules: { "no-var": "error", eqeqeq: "error", "no-unused-vars": "error" } }];\n' > eslint.config.mjs
"$SKILL_DIR/scripts/kontrola-eslint.sh" . --max-warnings 0 --wyniki "$PWD/.wyniki" || echo "kod=$?"
# oczekiwane: KONTROLA ESLINT: pliki=2 błędy=8
# oczekiwane: 5 x no-var  (--fix: 5)
# oczekiwane: kod=1
```

Blok `sourceType: "commonjs"` ma `files: ["**/*.js"]` — bez tego objąłby `eslint.config.mjs`
i ESLint zgłosiłby błąd parsowania samej konfiguracji.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ESLint couldn't find an eslint.config.(js\|mjs\|cjs) file` (kod 2) | brak konfiguracji albo stary `.eslintrc` | `scripts/przygotuj-eslint.sh` albo przeniesienie do płaskiej konfiguracji |
| kod 0, zero problemów na `.jsx`/`.vue` | pliki poza `files` | obiekt z `files: ["**/*.{js,jsx}"]`; jawne `eslint plik.jsx` pokaże „File ignored” |
| `Cannot find package '@eslint/js'` / `ERR_MODULE_NOT_FOUND` | wtyczki nie ma w `node_modules` projektu albo osierocony config w podkatalogu | `npm install -D` w projekcie; usuń stary `eslint.config.*` |
| `Parsing error: 'import' and 'export' may appear only with 'sourceType: module'` w konfiguracji | blok `commonjs` bez `files` | ogranicz `files` do kodu CommonJS |
| `ERESOLVE ... peer eslint@"... ^9"` | wtyczka nie deklaruje ESLint 10 (jsx-a11y 6.10.2) | `--legacy-peer-deps` i próba działania |
| `ETARGET @eslint/js@10.12.0` | inna numeracja pakietu | `@eslint/js@^10` |
| `Parsing error` na `.ts` przy globalnym eslint | brak `typescript-eslint` | zainstaluj w projekcie (przepis 5) |
| `The compact formatter is no longer part of core ESLint` | formater poza rdzeniem | `-f json` albo pakiet `eslint-formatter-compact` w projekcie |
| kod 2 „suppressions left that do not occur anymore” | naprawiono dług | `--prune-suppressions` |
| reguła „nie działa” | późniejszy obiekt nadpisuje, `files` nie pasuje, `/* eslint-disable */` w pliku | `--print-config plik`, `references/opcje-i-reguly.md` |
| `.eslintcache` w repozytorium | `--cache` bez lokalizacji | `--cache-location "$TMPDIR/eslint-<projekt>"` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/konfiguracja-typy-wdrozenie.md` | szablon `eslint.config.mjs` dla JS/TS/React, reguły z typami, tłumienia w starym kodzie, monorepo, wspólna konfiguracja |
| `references/opcje-i-reguly.md` | pełna tabela opcji i formaterów, reguły wbudowane i wtyczki, diagnoza reguły, która się nie stosuje |
| `scripts/przygotuj-eslint.sh` | przygotowanie ESLint w projekcie: wykrywa TS i React, instaluje wtyczki, zapisuje konfigurację (`KATALOG [--typy] [--bez-instalacji]`) |
| `scripts/kontrola-eslint.sh` | kontrola z cache, raportem JSON i podsumowaniem według reguł i plików (`KATALOG [--max-warnings N] [--napraw] [--wyniki K]`) |
| `assets/zamowienia.ts` | moduł TS z błędami asynchroniczności i `any` — porównanie `tsc`, ESLint bez typów i z typami |
| `assets/koszyk.js` | stary kod CommonJS z `var`, `==`, nieużywaną zmienną — próba kontroli, `--fix` i tłumień |
| `assets/Koszyk.jsx` | komponent React łamiący zasady hooków i dostępności — próba `react-hooks` i `jsx-a11y` (6 problemów) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eslint` · danaco-id-0701 · plik `SKILL.md`
