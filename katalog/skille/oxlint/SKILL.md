---
name: oxlint
description: "Lintuje JavaScript i TypeScript bardzo szybko bez formatowania i bez node_modules (oxlint 1.86, Rust, projekt Oxc): 871 reguł zgodnych z ESLint, wtyczki wbudowane — typescript, unicorn, react, jsx-a11y, import, jest, vitest, promise, node, vue, nextjs — kategorie correctness, suspicious, pedantic, poprawki --fix, raporty json, github, sarif, junit, reguły z typami przez oxlint-tsgolint. Używaj jako pierwszego, szybkiego filtra po zmianie kodu JS/TS, w haku i kontroli, w dużym repozytorium, gdy projekt nie ma konfiguracji ESLint, przy „szybko sprawdź kod JS”, „lint całego monorepo”, „.oxlintrc.json”, także gdy użytkownik nie wymienia oxlint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0811
  program: oxlint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.86.0"
---

# oxlint

Linter JS/TS w Rust, rzędy wielkości szybszy od ESLint (pojedynczy plik ok. 0,1 s z uruchomieniem,
monorepo w sekundy na 32 rdzeniach). Nie formatuje i nie potrzebuje konfiguracji ani `node_modules`,
więc nadaje się na pierwszy filtr w haku i kontroli.

## 1. Kiedy oxlint, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szybki lint JS/TS bez konfiguracji, hak, kontrola, duże repozytorium | `oxlint` |
| React, jsx-a11y, Jest, import bez instalowania wtyczek | `oxlint --react-plugin --jsx-a11y-plugin ...` |
| projekt z `eslint.config.*`, wtyczki spoza listy oxlint, własne reguły | `eslint` (oxlint może działać przed nim jako filtr) |
| reguły z typami w pełnym zakresie typescript-eslint | `eslint`; podzbiór: `oxlint --type-aware` z `oxlint-tsgolint` |
| lint i formatowanie jednym narzędziem | `biome` |
| formatowanie | `prettier` albo `biome format` |
| błędy typów | `tsc --noEmit` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/oxlint` → `kod/node/lib/node_modules/oxlint/bin/oxlint` (pakiet npm z plikiem natywnym) |
| wersja | `Version: 1.86.0` |
| reguły | 871 (`oxlint --rules -f json`), 111 włączonych domyślnie (kategoria `correctness`), 60 wymaga typów |
| konfiguracja | `.oxlintrc.json` w bieżącym katalogu (także zagnieżdżone w podkatalogach); `eslint.config.*` nie jest czytany |
| reguły z typami | wymagają pakietu `oxlint-tsgolint` w `node_modules` projektu (npm, ok. 1 s) |
| rejestr | dział `kod`, `w_kontroli_jakosci: true` |

## 3. Zasady pracy

1. Domyślnie wszystkie zgłoszenia są **ostrzeżeniami** i kod wyjścia to 0. W kontroli zawsze
   `--deny-warnings` albo `-D correctness` (błędy dają kod 1).
2. Opcje `-A` (allow), `-W` (warn), `-D` (deny) kumulują się od lewej: `-A all -D no-debugger` włącza
   tylko jedną regułę; `-D correctness -A no-console` wyłącza jedną z kategorii.
3. Kategorie: `correctness` (domyślna), `suspicious`, `pedantic`, `perf`, `style`, `restriction`,
   `nursery`, `all` (bez `nursery`, nie włącza wtyczek).
4. Wtyczki `typescript`, `unicorn`, `oxc` są włączone domyślnie; `react`, `jsx-a11y`, `import`,
   `jest`, `vitest`, `promise`, `node`, `vue`, `nextjs`, `jsdoc`, `react-perf` włączasz flagą
   `--<nazwa>-plugin` albo polem `plugins` w `.oxlintrc.json`.
5. `--fix` nanosi poprawki bezpieczne; `--fix-suggestions` i `--fix-dangerously` mogą zmienić
   zachowanie programu — tylko z `git diff` i testami.
6. Wyciszenie: `// oxlint-disable-next-line no-debugger -- powód`; oxlint rozumie też komentarze
   `eslint-disable`.
7. Bez ścieżki sprawdza bieżący katalog, pomijając pliki z `.gitignore` i `node_modules`. W katalogu
   bez `.gitignore` podawaj `src/`, żeby nie lintować zbudowanych plików.

## 4. Przepisy

### Przepis 1: domyślne ostrzeżenia a kontrola

```bash przepis
printf 'const a = 1;\nif (a == NaN) { debugger; }\nlet u = 2;\n' > a.js
oxlint a.js; echo "domyslnie kod=$?"
oxlint --deny-warnings a.js > /dev/null || echo "kontrola kod=$?"
oxlint -A all -D no-debugger a.js || echo "jedna regula kod=$?"
# oczekiwane: eslint(use-isnan)
# oczekiwane: domyslnie kod=0
# oczekiwane: kontrola kod=1
# oczekiwane: Found 0 warnings and 1 error.
# oczekiwane: jedna regula kod=1
```

### Przepis 2: konfiguracja projektu i wyciszenie

```bash przepis
mkdir -p src dist
printf 'debugger;\n' > dist/bundle.js
printf 'console.log(1);\n// oxlint-disable-next-line no-debugger -- punkt zatrzymania w teście\ndebugger;\nif (x == 1) {}\n' > src/b.js
printf '{\n "categories": { "correctness": "error" },\n "rules": { "no-console": "warn", "eqeqeq": "error" },\n "ignorePatterns": ["dist/**"]\n}\n' > .oxlintrc.json
oxlint || echo "kod=$?"
# oczekiwane: ! eslint(no-console)
# oczekiwane: x eslint(eqeqeq)
# oczekiwane: kod=1
```

`dist/bundle.js` i wyciszony `debugger` nie są zgłaszane. Plik startowy daje `oxlint --init`
(kategoria `correctness` jako błąd, wtyczki typescript, unicorn, oxc).

### Przepis 3: React i dostępność bez instalowania wtyczek

```bash przepis
printf 'export function Lista({ l }) {\n  return <ul>{l.map((x) => <li>{x}</li>)}<img src="a.png" /></ul>;\n}\n' > Lista.jsx
oxlint --react-plugin --jsx-a11y-plugin --deny-warnings Lista.jsx || echo "kod=$?"
# oczekiwane: react(jsx-key)
# oczekiwane: jsx-a11y(alt-text)
# oczekiwane: kod=1
```

ESLint zgłasza brak `key` dopiero z `eslint-plugin-react`; oxlint ma tę regułę wbudowaną.

### Przepis 4: poprawki automatyczne

```bash przepis
printf 'const a = 1;\nif (a == NaN) { console.log(a); }\n' > fix.js
oxlint --fix fix.js > /dev/null || true
cat fix.js
# oczekiwane: if (isNaN(a)) {
```

### Przepis 5: raport JSON i przegląd reguł

```bash przepis
printf 'debugger;\nlet nieuzywana = 1;\n' > r.js
oxlint -f json r.js > raport.json || true
python3 -c "import json; d=json.load(open('raport.json')); print('pliki:', d['number_of_files']); [print(x['code'], x['severity']) for x in d['diagnostics']]"
oxlint --rules -f json | python3 -c "import json,sys; d=json.load(sys.stdin); print('reguly:', len(d), 'domyslne:', sum(r['default'] for r in d))"
# oczekiwane: pliki: 1
# oczekiwane: eslint(no-debugger) warning
# oczekiwane: reguly: 871 domyslne: 111
```

`oxlint --rules` bez `-f json` poza terminalem nic nie wypisuje — używaj `-f json`. Inne formaty:
`github`, `gitlab`, `junit`, `sarif`, `checkstyle`, `unix`, `stylish`, `agent`.

### Przepis 6: reguły z typami (sieć: oxlint-tsgolint)

```bash przepis
# limit: 300
printf '{"name":"p","private":true}\n' > package.json
npm install -D --prefer-offline --no-audit --no-fund --loglevel=error oxlint-tsgolint
printf '{"compilerOptions":{"strict":true,"module":"nodenext","target":"es2022"},"include":["*.ts"]}\n' > tsconfig.json
printf 'async function zapisz(): Promise<void> {}\nexport function obsluz(): void { zapisz(); }\n' > z.ts
oxlint --type-aware --deny-warnings z.ts || echo "kod=$?"
# oczekiwane: typescript(no-floating-promises)
# oczekiwane: kod=1
```

Bez pakietu: `Failed to find tsgolint executable` i kod 1. `--type-check` dokłada diagnostykę
kompilatora TypeScript (eksperymentalne).

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kontrola przechodzi mimo zgłoszeń | domyślnie ostrzeżenia, kod 0 | `--deny-warnings` albo `-D correctness` |
| reguły z `eslint.config.*` nie działają | oxlint czyta tylko `.oxlintrc.json` | przenieś reguły do `.oxlintrc.json`; wtyczki spoza listy oxlint zostają w `eslint` |
| `Failed to find tsgolint executable` | `--type-aware` bez `oxlint-tsgolint` | `npm install -D oxlint-tsgolint` w projekcie |
| zgłoszenia z `dist/` albo `build/` | brak `.gitignore` w katalogu | podaj `src/` albo `ignorePatterns` w `.oxlintrc.json` |
| `oxlint --rules` nic nie wypisuje | wyjście poza terminalem | `oxlint --rules -f json` |
| brak zgłoszeń React | wtyczka `react` wyłączona domyślnie | `--react-plugin` albo `"plugins": [...]` w konfiguracji |
| `-A all` i nic nie działa | kolejność `-A`/`-D` od lewej | `-A all -D reguła`, nie odwrotnie |
| kod się zmienił inaczej niż oczekiwano | `--fix-suggestions`/`--fix-dangerously` | tylko `--fix`; resztę ręcznie |

## 6. Pliki paczki

Paczka składa się z samego `SKILL.md`: oxlint działa bez konfiguracji, a wszystkie opcje mieszczą się
w `oxlint --help`. Pełną listę reguł z kategorią i informacją o poprawce daje `oxlint --rules -f json`,
efektywną konfigurację `oxlint --print-config`, listę lintowanych plików `oxlint --debug=files`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oxlint` · danaco-id-0811 · plik `SKILL.md`
