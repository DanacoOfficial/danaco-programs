---
skill: shellcheck
danaco-id: danaco-id-0881
program: shellcheck
plik: references/codes-and-integrations.md
temat: "Najczęstsze kody SC z poprawkami, reguły opcjonalne, hooki lefthook i pre-commit, raport dla repozytorium"
---

# shellcheck — kody, reguły opcjonalne, integracje

Kiedy czytać ten plik: gdy trzeba naprawić konkretne zgłoszenie SC (poniżej najczęstsze kody
z poprawką), gdy ustalasz zestaw reguł opcjonalnych dla projektu, wpinasz shellcheck w hak
przed commitem albo budujesz zestawienie zgłoszeń dla całego repozytorium.

## Najczęstsze kody i naprawa

| Kod | Komunikat (skrót) | Naprawa |
|---|---|---|
| SC2086 | Double quote to prevent globbing and word splitting | `"$zmienna"` |
| SC2046 | Quote this to prevent word splitting (`rm $(find …)`) | `find … -delete` albo `find … -print0 \| xargs -0 …` |
| SC2068 | Double quote array expansions | `"$@"`, `"${tab[@]}"` |
| SC2045 | Iterating over ls output is fragile | `for f in ./*.txt; do [ -e "$f" ] \|\| continue; …` |
| SC2035 | Use ./\*glob\* or -- \*glob\* | `./*` albo `-- *` |
| SC2115 | Use "${var:?}" to ensure this never expands to /\* | `rm -rf "${KATALOG:?}/"*` |
| SC2164 | Use 'cd ... \|\| exit' | `cd katalog \|\| exit 1` (w funkcji `\|\| return`) |
| SC2155 | Declare and assign separately | `X=$(polecenie); export X` |
| SC2207 | Prefer mapfile or read -a | `mapfile -t tab < <(polecenie)` |
| SC2006 | Use $(...) notation | `$(…)` zamiast odwrotnych apostrofów |
| SC2016 | Expressions don't expand in single quotes | podwójny cudzysłów, chyba że chodzi o dosłowny tekst |
| SC2181 | Check exit code directly | `if ! grep -q …; then` |
| SC2034 | appears unused | usuń albo `export`, gdy zmienna jest dla procesu potomnego |
| SC2148 | Tips depend on target shell | shebang albo `# shellcheck shell=bash` |
| SC1091 | Not following | `-x -P SCRIPTDIR` albo `source-path=SCRIPTDIR` w `.shellcheckrc` |
| SC3xxx | In POSIX sh, … is undefined | konstrukcja POSIX albo shebang `#!/bin/bash` |

## Reguły opcjonalne

`shellcheck --list-optional` wypisuje 11 reguł wyłączonych domyślnie. Sprawdzone kody (0.11.0):
`deprecate-which` (SC2230), `useless-use-of-cat` (SC2002), `add-default-case` (SC2249),
`check-extra-masked-returns` (SC2312), `check-set-e-suppressed` (SC2310),
`require-variable-braces` (SC2250), `require-double-brackets` (SC2292),
`quote-safe-variables` (SC2248), `avoid-nullary-conditions` (SC2244),
`check-unassigned-uppercase` (SC2154), `avoid-negated-conditions` (SC2335).

`-o all` jest zbyt głośne dla starych skryptów (SC2250 i SC2312 przy prawie każdym wierszu).
Dla nowych skryptów rozsądny zestaw to `deprecate-which`, `useless-use-of-cat`, `add-default-case`,
`check-set-e-suppressed` — jest w `assets/shellcheckrc`.

## Hak przed commitem

lefthook (zadanie w `lefthook.yml`):

```yaml
pre-commit:
  jobs:
    - name: shellcheck
      glob: "*.{sh,bash}"
      run: shellcheck -f gcc {staged_files}
```

pre-commit (lokalny hook, binarium z PATH serwera, bez pobierania z sieci):

```yaml
repos:
  - repo: local
    hooks:
      - id: shellcheck
        name: shellcheck
        entry: shellcheck
        language: system
        types: [shell]
        args: [-f, gcc]
```

W cronie i środowisku `env -i` podaj pełną ścieżkę `/danaco-nexus/danaco-programs/bin/shellcheck`.

## Raport dla całego repozytorium

```
fd -e sh -e bash --type f . repo/ -0 | xargs -0 -P 8 -n 40 shellcheck -f gcc > "$TMPDIR/sc.txt"
grep -o 'SC[0-9]*' "$TMPDIR/sc.txt" | sort | uniq -c | sort -rn | head
```

Wyklucz `node_modules` i katalogi środowisk — zawierają setki cudzych skryptów. Format
`checkstyle` (XML) przyjmują serwery CI czytające raporty checkstyle; `json1` nadaje się do
własnych zestawień. Najczęstsze kody w skryptach tego serwera to SC2086, SC2034, SC2164, SC2046,
SC2207 — zaczynaj porządki od SC2115, SC2164 i SC2046, bo grożą skasowaniem albo pracą w złym
katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shellcheck` · danaco-id-0881 · plik `references/codes-and-integrations.md`
