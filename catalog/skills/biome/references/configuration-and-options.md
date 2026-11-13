---
skill: biome
danaco-id: danaco-id-0642
program: biome
plik: references/configuration-and-options.md
temat: "Wzorzec biome.json (includes, overrides, VCS, preset reguł), opcje check, lint, format i ci, hak i kontrola, praca tylko na zmienionych plikach"
---

# Konfiguracja biome.json i opcje

## Kiedy czytać ten plik

Czytaj, gdy piszesz `biome.json` dla projektu, wykluczasz katalogi, ustawiasz inne reguły dla testów,
włączasz zgodność z `.gitignore`, wpinasz biome w hak albo CI, albo potrzebujesz opcji spoza
przepisów w `SKILL.md`.

## 1. Wzorzec `biome.json` (sprawdzony z 2.5.15)

```json
{
  "$schema": "https://biomejs.dev/schemas/2.5.15/schema.json",
  "vcs": { "enabled": true, "clientKind": "git", "useIgnoreFile": true, "defaultBranch": "main" },
  "files": { "includes": ["**", "!dist", "!**/*.min.js"] },
  "formatter": { "enabled": true, "indentStyle": "space", "indentWidth": 2, "lineWidth": 100 },
  "javascript": { "formatter": { "quoteStyle": "single", "semicolons": "asNeeded" } },
  "linter": {
    "enabled": true,
    "rules": { "preset": "recommended", "suspicious": { "noConsole": "warn" } }
  },
  "assist": { "enabled": true, "actions": { "source": { "organizeImports": "on" } } },
  "overrides": [
    { "includes": ["**/*.test.js"], "linter": { "rules": { "suspicious": { "noDebugger": "off" } } } }
  ]
}
```

- `files.includes` z wykluczeniem `!katalog` zastępuje dawne `ignore` z biome 1.x.
- `vcs.useIgnoreFile` działa tylko z `"enabled": true` i `"clientKind": "git"`; z wiersza poleceń:
  `--vcs-enabled=true --vcs-client-kind=git --vcs-use-ignore-file=true`.
- `overrides` stosuje się w kolejności; ostatni pasujący wygrywa.
- Poziomy reguł: `"off"`, `"info"`, `"warn"`, `"error"` albo obiekt `{ "level": "error", "options": {...} }`.
- `biome init` tworzy plik startowy (wcięcie tabulatorem, `"preset": "recommended"`); `biome migrate`
  aktualizuje konfigurację po zmianie wersji.
- `.editorconfig` jest uwzględniany, gdy `formatter.useEditorconfig` jest włączone (tak ustawia
  migracja z prettier).

## 2. Polecenia

| Polecenie | Działanie |
|---|---|
| `biome check [--write [--unsafe]]` | lint + formatowanie + akcje asystenta |
| `biome lint [--write] [--only R] [--skip R] [--suppress --reason TEKST]` | sam lint; `--suppress` dopisuje komentarze `biome-ignore` do zastanych naruszeń |
| `biome format [--write]` | samo formatowanie |
| `biome ci` | jak `check`, ale nigdy nie zapisuje; do potoków CI |
| `biome migrate [eslint\|prettier] --write` | aktualizacja konfiguracji albo import z ESLint i Prettier |
| `biome explain REGUŁA` | opis reguły offline (rodzaj poprawki, waga domyślna) |
| `biome search 'WZORZEC_GRITQL' ŚCIEŻKA` | eksperymentalne wyszukiwanie wzorców w kodzie |
| `biome rage` | wersja, zmienne środowiska, użyta konfiguracja |
| `biome start`, `biome stop`, `biome lsp-proxy` | serwer w tle dla edytorów |

## 3. Opcje wspólne

| Opcja | Działanie |
|---|---|
| `--reporter=json\|json-pretty\|github\|gitlab\|junit\|checkstyle\|sarif\|rdjson\|summary\|concise` | format raportu; `--reporter-file=PLIK` |
| `--diagnostic-level=info\|warn\|error` | najniższa pokazywana waga |
| `--error-on-warnings` | ostrzeżenia też dają kod 1 |
| `--max-diagnostics=none\|N` | limit wypisanych diagnoz |
| `--colors=off` | bez kodów ANSI |
| `--config-path=ŚCIEŻKA` | konfiguracja spoza drzewa |
| `--staged` | tylko pliki dodane do indeksu git (hak pre-commit) |
| `--changed [--since=REF]` | tylko pliki zmienione względem `vcs.defaultBranch` albo REF |
| `--no-errors-on-unmatched` | kod 0, gdy nic nie przetworzono (hak bez plików) |
| `--stdin-file-path=PLIK` | kod ze stdin, wynik na stdout |
| `--profile-rules` | czasy reguł |
| `--indent-style`, `--indent-width`, `--line-width`, `--trailing-commas`, `--semicolons` | jednorazowe nadpisanie formatowania |

## 4. Hak i kontrola

- Hak pre-commit (lefthook): `biome check --staged --no-errors-on-unmatched` (bez zapisu); wariant
  z `--write` wymaga ponownego `git add` poprawionych plików.
- CI: `biome ci --reporter=github .` daje adnotacje w Actions.
- `--staged` i `--changed` wymagają włączonej integracji VCS (`vcs.enabled`, `clientKind: git`).
- W projekcie z ESLint dla reguł z typami można łączyć: `biome format` do formatowania, `eslint`
  do lintu; wtedy wyłącz linter biome (`"linter": { "enabled": false }`), żeby dwa lintery nie
  zgłaszały tego samego.

## 5. Języki

Lint i formatowanie: JavaScript, TypeScript, JSX/TSX, JSON/JSONC, CSS, GraphQL. W plikach `.vue`
formatowana jest część `<script>`. HTML, Markdown i YAML w 2.5.15 nie są formatowane domyślnie
(komunikat „The content was not formatted because the formatter is currently disabled”, kod 1) —
do nich `prettier`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biome` · danaco-id-0642 · plik `references/configuration-and-options.md`
