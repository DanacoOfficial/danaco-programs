---
name: biome
description: "Lintuje i formatuje JavaScript, TypeScript, JSX, JSON, CSS i GraphQL jednym szybkim programem (Biome 2.5.15, Rust): biome check łączy lint, formatowanie i sortowanie importów, --write nanosi poprawki bezpieczne, biome ci sprawdza bez zmian, raporty json, github, junit, sarif, migracja konfiguracji z ESLint i Prettier. Używaj, gdy projekt ma biome.json, gdy trzeba jednym poleceniem zlintować i sformatować kod JS/TS bez node_modules, przy „przejdźmy z eslint i prettier na biome”, „posortuj importy”, „sformatuj JSON i CSS”, „biome check nie przechodzi w CI”, także gdy użytkownik nie wymienia Biome."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0642
  program: biome
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.5.15"
---

# biome

Linter i formater w jednym pliku wykonywalnym. Zastępuje parę ESLint + Prettier w projektach, które
nie potrzebują wtyczek ESLint; działa bez `node_modules` i na całym repozytorium kończy w ułamku sekundy.

## 1. Kiedy biome, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| lint + formatowanie + sortowanie importów jednym poleceniem, projekt z `biome.json` | `biome check` |
| projekt z `eslint.config.*`, wtyczkami, regułami z typami (typescript-eslint) | `eslint` |
| najszybszy lint bez formatowania, filtr w haku, ponad 800 reguł z wtyczkami (React, Jest, import) | `oxlint` |
| formatowanie HTML, Markdown, YAML, SCSS, Handlebars | `prettier` (biome ich domyślnie nie formatuje) |
| projekt ma już `.prettierrc` i zespół trzyma się prettier | `prettier` — nie mieszaj formaterów |
| błędy typów | `tsc --noEmit` |
| jakość CSS (kolejność, jednostki, nieznane właściwości w pełnym zakresie) | `stylelint` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/biome` → `kod/node/lib/node_modules/@biomejs/biome/bin/biome` (pakiet npm z plikiem natywnym) |
| wersja | `Version: 2.5.15` |
| konfiguracja | `biome.json` / `biome.jsonc` szukany od bieżącego katalogu w górę; bez niego ustawienia domyślne |
| dzienniki | tylko serwer w tle (`biome start`, LSP); zwykłe `check`, `lint`, `format` niczego nie zapisują poza plikami z `--write` |
| rejestr | dział `kod`, `w_kontroli_jakosci: true` |

Domyślne formatowanie biome różni się od prettier: wcięcie **tabulatorem**, cudzysłowy podwójne,
szerokość 80. Projekt przechodzący z prettier zaczyna od `biome migrate prettier --write`.

## 3. Zasady pracy

1. `biome check` = lint + format + akcje asystenta (sortowanie importów). Sam lint: `biome lint`,
   samo formatowanie: `biome format`. Wszystkie bez `--write` tylko raportują.
2. `--write` nanosi poprawki bezpieczne i formatowanie; `--write --unsafe` także niebezpieczne
   (`==` → `===`, usunięcie `debugger`) — tylko z przeglądem `git diff` i testami.
3. W CI używaj `biome ci` (nigdy nie zapisuje, kod 1 przy błędach lub różnicy formatowania).
4. W skryptach i przepisach dodawaj `--colors=off`; `biome ci` w potoku potrafi wypisać kody ANSI.
5. W konfiguracji używaj `"preset": "recommended"` — pole `"recommended": true` jest przestarzałe
   (komunikat `DEPRECATED`, `biome migrate` je przepisze).
6. Wyciszenie z uzasadnieniem: `// biome-ignore lint/suspicious/noDebugger: powód`.
7. Kody wyjścia: 0 czysto (ostrzeżenia nie blokują, chyba że `--error-on-warnings`), 1 błędy lint,
   formatowania albo parsowania.

## 4. Przepisy

### Przepis 1: kontrola i poprawki bezpieczne, potem niebezpieczne

```bash przepis
printf 'let  b= {x:1}\nif (b.x == 2) { debugger }\nconsole.log(b)\n' > b.js
biome check --colors=off b.js > raport.txt 2>&1 || echo "kod=$?"
grep -oE 'lint/[a-zA-Z/]+|b.js format' raport.txt | sort -u
biome check --write --colors=off b.js > /dev/null 2>&1 || echo "po --write zostały błędy"
biome check --write --unsafe --colors=off b.js && echo czysto
cat b.js
# oczekiwane: kod=1
# oczekiwane: lint/suspicious/noDoubleEquals
# oczekiwane: b.js format
# oczekiwane: po --write zostały błędy
# oczekiwane: if (b.x === 2) {
```

`--write` poprawił `let` → `const` i formatowanie; `==` i `debugger` wymagały `--unsafe`.

### Przepis 2: przejście z prettier — konfiguracja i formatowanie

```bash przepis
printf '{ "singleQuote": true, "semi": false, "printWidth": 100 }\n' > .prettierrc.json
printf '{}\n' > biome.json
biome migrate prettier --write --colors=off > /dev/null 2>&1
grep -E '"quoteStyle"|"semicolons"|"lineWidth"' biome.json
printf 'const a = "x";\nconsole.log(a);\n' > a.js
biome format --write --colors=off a.js > /dev/null && cat a.js
# oczekiwane: "quoteStyle": "single"
# oczekiwane: "lineWidth": 100
# oczekiwane: const a = 'x'
```

`biome migrate` wymaga istniejącego `biome.json` (pusty `{}` wystarczy, albo `biome init`).

### Przepis 3: przejście z ESLint — reguły do biome.json

```bash przepis
printf '{}\n' > biome.json
printf 'export default [{ rules: { eqeqeq: "error", "no-debugger": "error" } }];\n' > eslint.config.mjs
biome migrate eslint --write --colors=off 2>&1 | grep -E 'fully covered|migrated'
grep -E 'noDoubleEquals|noDebugger' biome.json
# oczekiwane: 100% (2) of your ESLint rules are fully covered by Biome
# oczekiwane: "noDoubleEquals": "error"
```

Raport migracji podaje, ile reguł ESLint ma odpowiednik. Reguły z typami typescript-eslint i reguły
własnych wtyczek nie przechodzą — wtedy zostań przy `eslint`.

### Przepis 4: CI — raport JSON bez zmian w plikach

```bash przepis
printf 'if (a == 1) {}\n' > c.js
printf 'const ok = 1;\n' > ok.js
biome ci --reporter=json --colors=off . > raport.json 2>/dev/null || echo "kod=$?"
python3 -c "import json; d=json.load(open('raport.json')); print('bledy:', d['summary']['errors']); [print(x['category'], x['location']['path']) for x in d['diagnostics']]"
# oczekiwane: kod=1
# oczekiwane: lint/suspicious/noDoubleEquals c.js
```

Inne raporty: `--reporter=github` (adnotacje Actions), `junit`, `sarif`, `gitlab`, `checkstyle`,
`summary`; do pliku `--reporter-file=PLIK`.

### Przepis 5: formatowanie ze stdin (edytor, model, potok)

```bash przepis
printf 'type A={a:string}\nconst x:A={a:"1"}\n' | biome format --stdin-file-path=x.ts
echo '{"a":1,"b":[1,2]}' | biome format --stdin-file-path=dane.json
echo 'a{color:red;margin:0 }' | biome format --stdin-file-path=s.css
# oczekiwane: type A = { a: string };
# oczekiwane: { "a": 1, "b": [1, 2] }
# oczekiwane: 	color: red;
```

Rozszerzenie w `--stdin-file-path` wybiera język; ścieżka decyduje też o `overrides` z `biome.json`.

### Przepis 6: sortowanie importów, wybrane reguły i wyciszenie

```bash przepis
printf 'import { b } from "./b";\nimport { a } from "./a";\nconsole.log(a, b);\n' > i.js
biome check --write --colors=off i.js > /dev/null && head -1 i.js
printf 'debugger;\nif (x == 1) {}\n' > d.js
biome lint --only=suspicious/noDebugger --colors=off d.js 2>&1 | grep -E 'Found' || true
printf '// biome-ignore lint/suspicious/noDebugger: punkt zatrzymania na prośbę testu\ndebugger;\n' > e.js
biome lint --colors=off e.js && echo "wyciszone"
# oczekiwane: import { a } from "./a";
# oczekiwane: Found 1 error.
# oczekiwane: wyciszone
```

`--only` i `--skip` przyjmują regułę, grupę (`suspicious`) albo domenę. Opis reguły offline:
`biome explain noDoubleEquals`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `biome check` nic nie zmienia | bez `--write` tylko raportuje | `--write`, ewentualnie `--unsafe` |
| po formatowaniu tabulatory zamiast spacji, inny styl niż w repo | domyślny styl biome | `biome migrate prettier --write` albo `formatter.indentStyle: "space"` |
| `DEPRECATED ... recommended field` | stary klucz `linter.rules.recommended` | `"preset": "recommended"` albo `biome migrate --write` |
| pliki z `.gitignore` są sprawdzane | integracja VCS domyślnie wyłączona | `"vcs": { "enabled": true, "clientKind": "git", "useIgnoreFile": true }` |
| `biome migrate` kończy się błędem o braku konfiguracji | brak `biome.json` | `biome init` albo `printf '{}' > biome.json` |
| reguły z typami i wtyczek ESLint zniknęły po migracji | biome nie ma ich odpowiedników | zostaw `eslint` dla tych reguł albo cały projekt na ESLint |
| kody ANSI w logu CI | wykrycie terminala | `--colors=off` |
| „formatter is currently disabled” dla `.html`, `.md`, `.yaml` (kod 1) | te języki nie są formatowane domyślnie | `prettier` dla tych plików |
| wynik różni się między maszynami | inny `biome.json` wyżej w drzewie | `biome rage` pokazuje ścieżkę konfiguracji; `--config-path` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/configuration-and-options.md` | wzorzec `biome.json` (includes, overrides, VCS, preset), najważniejsze opcje `check`/`lint`/`format`/`ci`, hak i kontrola, `--staged`/`--changed` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biome` · danaco-id-0642 · plik `SKILL.md`
