---
skill: prettier
danaco-id: danaco-id-0822
program: prettier
plik: references/opcje-per-jezyk.md
temat: "Pełna tabela opcji prettier, zachowanie dla CSS, HTML, Markdown, YAML, overrides w .prettierrc, wspólna konfiguracja, hak lefthook, cache"
---

# Opcje, języki i konfiguracja

## Kiedy czytać ten plik

Czytaj, gdy ustawiasz styl projektu w `.prettierrc`, wynik dla konkretnego języka (CSS, HTML,
Markdown, YAML) jest inny, niż się spodziewasz, potrzebujesz różnych opcji dla różnych plików
(`overrides`) albo wpinasz prettier w hak gita.

## 1. Opcje (prettier 3.9.9, `prettier --help`)

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `-c`, `--check` | | sprawdza, nie zmienia; kod 1, gdy coś wymaga formatowania |
| `-l`, `--list-different` | | sama lista niesformatowanych plików, do skryptów |
| `-w`, `--write` | | zapisuje w miejscu; wypisuje `plik NNms` albo `(unchanged)` |
| `--parser NAZWA` | z rozszerzenia | `babel`, `typescript`, `css`, `scss`, `less`, `json`, `json5`, `jsonc`, `yaml`, `markdown`, `mdx`, `html`, `vue`, `angular`, `graphql`, `glimmer` |
| `--stdin-filepath ŚCIEŻKA` | | parser z rozszerzenia dla stdin; ścieżka decyduje też o ignorowaniu i `overrides` |
| `--print-width N` | 80 | docelowa szerokość wiersza (cel, nie twardy limit) |
| `--tab-width N`, `--use-tabs` | 2, spacje | wcięcia |
| `--single-quote`, `--jsx-single-quote` | podwójne | cudzysłowy |
| `--no-semi` | ze średnikami | średniki tylko tam, gdzie konieczne |
| `--trailing-comma all\|es5\|none` | `all` | przecinek końcowy w konstrukcjach wielowierszowych |
| `--quote-props as-needed\|consistent\|preserve` | `as-needed` | cudzysłowy przy kluczach obiektu |
| `--arrow-parens always\|avoid` | `always` | nawias wokół jedynego parametru funkcji strzałkowej |
| `--bracket-same-line`, `--single-attribute-per-line` | | układ atrybutów HTML/JSX |
| `--prose-wrap always\|never\|preserve` | `preserve` | zawijanie akapitów Markdown |
| `--html-whitespace-sensitivity css\|strict\|ignore` | `css` | białe znaki w HTML |
| `--end-of-line lf\|crlf\|cr\|auto` | `lf` | końce wierszy |
| `--embedded-language-formatting auto\|off` | `auto` | formatowanie kodu osadzonego (CSS w JS, bloki w Markdown) |
| `--config PLIK`, `--no-config` | szukanie w górę | plik konfiguracji / bez konfiguracji |
| `--config-precedence cli-override\|file-override\|prefer-file` | `cli-override` | co wygrywa: flagi czy plik |
| `--find-config-path PLIK` | | ścieżka konfiguracji użytej dla pliku |
| `--no-editorconfig` | czyta | pomija `.editorconfig` |
| `--ignore-path PLIK` | `.gitignore`, `.prettierignore` | pliki wzorców ignorowania (można powtarzać) |
| `--file-info PLIK` | | JSON `{ "ignored": ..., "inferredParser": ... }` |
| `-u`, `--ignore-unknown` | | pomija pliki bez parsera zamiast kodu 2 |
| `--no-error-on-unmatched-pattern` | | kod 0, gdy wzorzec nic nie dopasował |
| `--with-node-modules` | pomija | formatuje także `node_modules` |
| `--cache`, `--cache-location`, `--cache-strategy metadata\|content` | | pomijanie niezmienionych plików; lokalizację podawaj w `$TMPDIR` |
| `--plugin ŚCIEŻKA` | | wtyczka (na serwerze żadnej nie ma) |
| `--support-info` | | JSON z językami i opcjami (23 języki w 3.9.9) |

Kody wyjścia: 0 wszystko sformatowane albo pominięte, 1 pliki do formatowania (`--check`, `-l`),
2 błąd składni, brak parsera, wzorzec bez dopasowań, złe użycie.

## 2. Zachowanie dla języków

- **CSS, SCSS, Less** — jedna deklaracja w wierszu, spacja po `:`, średniki. Nie sortuje
  właściwości, nie usuwa nieużywanych selektorów, nie sprawdza wartości — to `stylelint`.
- **HTML** — elementy blokowe rozbija na wiersze, elementy inline zostawia razem, jeśli się mieszczą
  (`<div class="a"><p>tekst</p></div>` zostaje w jednym wierszu przy `css`). `ignore` może zmienić
  wygląd strony dla elementów inline — używaj ostrożnie.
- **Markdown** — znaczniki list ujednolica do `-`, numerację list poprawia, tabele wyrównuje
  kolumnowo; `--prose-wrap preserve` nie rusza łamania akapitów (bezpieczne dla treści, które idą
  dalej do generatora HTML).
- **YAML** — wcięcia 2 spacje; wcięcia w YAML są znaczące, więc po formatowaniu plików CI,
  `docker-compose` i Ansible przejrzyj `git diff`.
- **JSON** — krótka struktura zostaje w jednym wierszu, jeśli mieści się w `printWidth`.
- `.astro`, `.svelte`, sortowanie klas Tailwind, PHP wymagają wtyczek `prettier-plugin-*`, których na
  serwerze nie ma; instaluj je w projekcie (`npm install -D`) i wskazuj w `.prettierrc` (`"plugins"`).

## 3. Konfiguracja z `overrides`

```json
{
  "singleQuote": true,
  "printWidth": 100,
  "trailingComma": "all",
  "endOfLine": "lf",
  "overrides": [
    { "files": "*.md", "options": { "printWidth": 80, "proseWrap": "always" } },
    { "files": "*.json", "options": { "printWidth": 120 } }
  ]
}
```

Nazwy plików konfiguracji: `.prettierrc` (JSON albo YAML), `.prettierrc.json`, `.prettierrc.yaml`,
`.prettierrc.mjs`, `prettier.config.js`, pole `"prettier"` w `package.json`. Prettier szuka ich w górę
drzewa od formatowanego pliku. Przy wielu projektach trzymaj jedną konfigurację bazową jako mały pakiet
npm i odwołuj się do niej w `package.json` (`"prettier": "@firma/prettier-config"`).

`.editorconfig` jest czytany domyślnie i daje wartości `tabWidth`, `useTabs`, `endOfLine`,
`printWidth`, o ile `.prettierrc` ich nie ustawia — trzymaj oba pliki spójne.

## 4. Hak gita (lefthook)

```yaml
pre-commit:
  commands:
    prettier:
      glob: "*.{js,ts,jsx,tsx,css,scss,md,json,yaml}"
      run: prettier --write --ignore-unknown {staged_files}
      stage_fixed: true
```

`stage_fixed: true` dodaje poprawione pliki z powrotem do commita. W CI zamiast zapisu: `prettier
--check .`.

## 5. Wydajność

Narzut startu Node dominuje przy wielu małych plikach — jedno wywołanie z wieloma plikami albo
wzorcem jest szybsze niż pętla. Pamięć rośnie z rozmiarem pojedynczego pliku (setki MB dla pliku
kilkuset KB); zbite bundle i zrzuty danych wykluczaj w `.prettierignore`. W dużym repozytorium
ograniczaj zakres do plików zmienionych i używaj `--cache --cache-location "$TMPDIR/prettier-<projekt>"`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `prettier` · danaco-id-0822 · plik `references/opcje-per-jezyk.md`
