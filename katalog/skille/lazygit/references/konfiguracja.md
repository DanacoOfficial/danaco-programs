---
skill: lazygit
danaco-id: danaco-id-0770
program: lazygit
plik: references/konfiguracja.md
temat: "Konfiguracja lazygit: pliki, diffRenderers z deltą, customCommands, język, aktualizacje, walidacja bez terminala"
---

# Konfiguracja lazygit

## Kiedy czytać ten plik

Czytaj go, gdy piszesz albo sprawdzasz plik konfiguracji lazygit lub chcesz dodać własne polecenia pod klawiszami.

## Spis treści

1. Pliki i katalogi
2. Diffy przez deltę
3. Własne polecenia
4. Język, gałęzie główne, aktualizacje
5. Walidacja bez terminala
6. Opcje wiersza poleceń

## 1. Pliki i katalogi

- Domyślnie `~/.config/lazygit/config.yml` (`lazygit --print-config-dir`); stan (ostatnie repozytoria) w `XDG_STATE_HOME`.
- Własna konfiguracja: `-ucd KATALOG` zmienia katalog, `-ucf PLIK[,PLIK]` wskazuje pliki (późniejsze nadpisują wcześniejsze).
  Zmienne środowiskowe `LG_CONFIG_FILE` i `CONFIG_DIR` robią to samo.
- Plik projektu trzymaj w repozytorium (np. `narzedzia/lazygit.yml`) i uruchamiaj z `-ucd`/`-ucf`, żeby nic nie powstawało w `~`.
- `lazygit -c` wypisuje pełną domyślną konfigurację (około 343 wierszy) — punkt odniesienia dla zmian.

## 2. Diffy przez deltę

```yaml
git:
  diffRenderers:
    - type: stdinFilter
      command: delta --dark --paging=never
```

W wersji 0.65.1 renderery ustawia lista `git.diffRenderers` (typy `stdinFilter`, `extDiff`, `rawGit`); dawne `git.paging.*`
usunięto. Wpis `stdinFilter` wymaga `command` i nie przyjmuje `args`. Klawisz `|` przełącza między rendererami, gdy jest ich
kilka. Duże diffy z deltą rysują się wolniej niż zwykłe.

## 3. Własne polecenia

```yaml
customCommands:
  - key: "<c-b>"
    context: "global"
    command: "danaco-quality-check"
    description: "Kontrola jakości dla zmian"
    output: terminal
  - key: "X"
    context: "files"
    command: "staticcheck ./..."
    output: popup
```

Dozwolone konteksty: `global`, `status`, `files`, `localBranches`, `remotes`, `worktrees`, `remoteBranches`, `tags`, `commits`,
`reflogCommits`, `subCommits`, `commitFiles`, `stash`, `normal`, `staging`, `patchBuilding`, `mergeConflicts`, `menu` i
inne (pełna lista w komunikacie walidacji). `output: terminal` oddaje terminal poleceniu, `popup` pokazuje wynik w okienku.
Haki git (lefthook, pre-commit) uruchamiają się normalnie przy commicie; klawisz `w` je pomija.

## 4. Język, gałęzie główne, aktualizacje

```yaml
gui:
  language: pl
git:
  mainBranches: [main, master]
update:
  method: never
```

`gui.language` przyjmuje m.in. `auto`, `en`, `pl`; `mainBranches` wpływa na fast-forward gałęzi głównych i wyróżnianie
commitów niewłączonych jeszcze do nich; `update.method: never` wyłącza pytanie o aktualizację (domyślnie `prompt` co 14 dni).

## 5. Walidacja bez terminala

```
mkdir -p "$TMPDIR/lazygit-konf"
timeout 20 lazygit -ucd "$TMPDIR/lazygit-konf" -ucf "$PWD/plik.yml" -p . < /dev/null
```

Błędny plik kończy się komunikatem `The config at … has a validation error.` z opisem (np. nieznany kontekst, brak
`command` dla `stdinFilter`) i kodem 1. Poprawny plik dochodzi do błędu `open /dev/tty` — czyli walidację przeszedł, a program
zatrzymał się na braku terminala.

## 6. Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-p`, `--path` | repozytorium (`--work-tree` i `--git-dir` jak w git) |
| `-f`, `--filter` | tryb filtra dla ścieżki |
| `-sm`, `--screen-mode` | `normal`, `half`, `full` |
| `-c`, `--config` | domyślna konfiguracja |
| `-cd`, `--print-config-dir` | katalog konfiguracji |
| `-ucd`, `-ucf` | własny katalog i pliki konfiguracji |
| `-d`, `--debug`, `-l`, `--logs` | tryb diagnostyczny i podgląd dziennika (poziom zmienną `LOG_LEVEL`) |
| `completion bash` lub `zsh` | skrypt uzupełniania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lazygit` · danaco-id-0770 · plik `references/konfiguracja.md`
