---
name: shellcheck
description: "ShellCheck 0.11.0 na serwerze Danaco (obowiązkowy dla każdego skryptu .sh i .bash): analiza statyczna sh, bash, dash, ksh i busybox, np. niecytowane zmienne (SC2086), rm -rf na pustej zmiennej (SC2115), cd bez obsługi błędu (SC2164), pętle po ls (SC2045), bashizmy w #!/bin/sh (SC3xxx). Formaty gcc, json1, checkstyle i diff z łatką do git apply, .shellcheckrc, dyrektywy, reguły opcjonalne, hooki lefthook i pre-commit, actionlint, raporty dla całego repozytorium. Sięgaj, gdy pada: sprawdź skrypt, lint bash, shellcheck, SC2086, błąd w skrypcie powłoki."
---

# ShellCheck 0.11.0 — analiza statyczna skryptów powłoki na serwerze Danaco

ShellCheck parsuje skrypty `sh`, `bash`, `dash`, `ksh` i `busybox` bez ich uruchamiania i wskazuje błędy
oraz pułapki, zanim zadziałają na produkcji. Są wśród nich niecytowane zmienne, `rm -rf "$KATALOG/"*`,
które przy pustej zmiennej kasuje `/*`, `cd` bez obsługi błędu, pętle po wyniku `ls` i bashizmy w
skryptach `#!/bin/sh`. Każdy komunikat ma kod `SCxxxx` z opisem na `https://www.shellcheck.net/wiki/SCxxxx`.

Na serwerze Danaco **ShellCheck jest obowiązkowy dla każdego skryptu `.sh` i `.bash`**. W rejestrze
(`kod.json`) ma pole `"obowiazkowy_dla": ["kod"]`. Wszystkie wyniki w tym skillu sprawdzono 29.09.2026
w `$TMPDIR/rozb/sc`.

## Do czego służy i kiedy sięgać

- po każdej zmianie skryptu powłoki, przed commitem i wdrożeniem;
- przy przeglądzie cudzego albo archiwalnego skryptu, zanim zostanie uruchomiony;
- do kontroli przenośności: czy skrypt `#!/bin/sh` zadziała w `dash` i BusyBox;
- w CI, hookach `lefthook` i `pre-commit` oraz przy lintowaniu workflow GitHub Actions przez `actionlint`;
- do automatycznych poprawek: `-f diff` daje łatkę do `git apply`.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Co sprawdza | Relacja do ShellChecka |
|---|---|---|
| `bash -n skrypt.sh` | tylko składnię | przy braku `fi` daje „niespodziewany koniec pliku” (kod 2), ale `rm -rf $KATALOG` przepuszcza (kod 0); ShellCheck wskazuje oba problemy |
| `shfmt` v3.14.1 (`/danaco-nexus/danaco-programs/kod/narzedzia/shfmt/shfmt`) | formatowanie (wcięcia, spacje, `then`) | nie szuka błędów logicznych; kolejność: najpierw ShellCheck, potem `shfmt -d`/`-w` |
| `actionlint` | workflow GitHub Actions | skrypty z `run:` przekazuje ShellCheckowi (przepis 14) |
| `bats` | testy zachowania skryptów | ShellCheck sprawdza też pliki `.bats` (przepis 15) |
| `lefthook`, `pre-commit` | uruchamianie kontroli przy commicie | wzorzec `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` ma zadanie `lint-sh` (przepis 13) |
| `bramka` | go, ruff, mypy, pytest, oxlint/biome, tsc, vitest, cargo | **nie uruchamia ShellChecka**, więc skrypty sprawdzaj osobno albo w hooku |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Plik | `/danaco-nexus/danaco-programs/kod/narzedzia/shellcheck/shellcheck`, statyczny ELF, 16 MB |
| Wersja | `shellcheck --version` → `version: 0.11.0`, `license: GNU General Public License, version 3` |
| PATH | **nie ma go w `/danaco-nexus/danaco-programs/bin`**. Katalog trafia do PATH przez `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` (zmienna `DANACO_PROGRAMY_PATH`). W cronie, hookach i `env -i` podaj pełną ścieżkę albo ustaw PATH, jak robi wzorzec lefthook (`{sciezka}`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, wywołanie `shellcheck -S warning -f gcc skrypty/*.sh`, status „dziala”, zweryfikowano 2026-09-29 |
| Dostępne powłoki do porównań | `bash` 5.3.9, `dash`, `busybox` 1.37.0; `ksh`, `mksh`, `zsh` i `checkbashisms` nie są zainstalowane |

## Pliki tymczasowe, pamięć podręczna i konfiguracja

- ShellCheck **nie tworzy plików tymczasowych ani pamięci podręcznej**. Czyta skrypty i pisze na stdout.
  Raporty (`-f json1`, `-f checkstyle`) zapisuj w katalogu projektu albo w
  `$TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, nigdy w `~`.
- **`.shellcheckrc`** jest szukany od katalogu skryptu w górę. Plik w katalogu głównym repozytorium
  obejmuje wszystkie skrypty. `--norc` go pomija, a `--rcfile=PLIK` wskazuje inny. Globalnego pliku
  w `~` nie zakładaj: konfiguracja ma być w repozytorium (przepis 8).
- **`SHELLCHECK_OPTS`**: zmienna z domyślnymi opcjami. `SHELLCHECK_OPTS='-e SC2086 -f gcc' shellcheck skrypt.sh`
  zadziałała jak te opcje w wierszu poleceń.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-f, --format=tty/gcc/json/json1/checkstyle/diff/quiet` | format wyniku (tabela niżej) |
| `-S, --severity=error/warning/info/style` | minimalny poziom zgłoszeń |
| `-e, --exclude=SC2086,SC2035` | pominięcie kodów |
| `-i, --include=SC2086` | tylko wymienione kody |
| `-o, --enable=nazwa,…/all` | reguły opcjonalne (`--list-optional`) |
| `-s, --shell=sh/bash/dash/ksh/busybox` | dialekt, gdy nie ma shebangu albo chcesz sprawdzić inny |
| `-x, --external-sources` | wchodzenie do plików z `source`/`.` spoza listy wejść |
| `-P, --source-path=KATALOG` | gdzie szukać dołączanych plików; `SCRIPTDIR` oznacza katalog skryptu |
| `-a, --check-sourced` | zgłaszanie problemów także w plikach dołączanych |
| `--extended-analysis=false` | wyłączenie analizy przepływu danych (szybciej, ale więcej fałszywych alarmów, przepis 12) |
| `--norc`, `--rcfile=PLIK` | konfiguracja z pliku |
| `-W, --wiki-link-count=N` | liczba linków „For more information” (`-W 0` bez linków) |
| `-C, --color=auto/always/never` | kolory w formacie tty |
| `-` zamiast pliku | czytanie ze stdin |

### Formaty wyjścia

| Format | Wygląd | Zastosowanie |
|---|---|---|
| `tty` (domyślny) | linia źródła, `^--` pod miejscem problemu, „Did you mean:” z poprawką, linki do wiki | czytanie przez człowieka |
| `gcc` | `plik:linia:kolumna: poziom: opis [SCxxxx]`, po jednym wierszu; poziomy info i style widnieją jako `note` | CI, edytory, `grep` |
| `json` | tablica obiektów `file`, `line`, `endLine`, `column`, `endColumn`, `level`, `code`, `message`, `fix` | skrypty |
| `json1` | obiekt `{"comments":[…]}` z `fix.replacements` (kolumny, tekst do wstawienia) | skrypty, integracje |
| `checkstyle` | XML `<checkstyle version='4.3'>` ze `source='ShellCheck.SC2045'` | serwery CI czytające checkstyle |
| `diff` | unified diff `--- a/plik` i `+++ b/plik` z poprawkami, które da się wykonać automatycznie | `git apply`, `patch -p1` |
| `quiet` | nic, tylko kod wyjścia | warunki w skryptach |

### Reguły opcjonalne (`shellcheck --list-optional`, 11 reguł)

| Nazwa (`-o`) | Kod | Co zgłasza |
|---|---|---|
| `add-default-case` | SC2249 | `case` bez gałęzi `*)` |
| `avoid-negated-conditions` | SC2335 | `[ ! "$v" -eq 1 ]` zamiast `-ne` |
| `avoid-nullary-conditions` | SC2244 | `[ "$v" ]` zamiast `[ -n "$v" ]` |
| `check-extra-masked-returns` | SC2312 | kod wyjścia zgubiony w `$(…)` i potokach |
| `check-set-e-suppressed` | SC2310 | funkcja w `&&`/`if`, gdzie `set -e` nie działa |
| `check-unassigned-uppercase` | SC2154 | nieprzypisane zmienne WIELKIMI literami |
| `deprecate-which` | SC2230 | `which` zamiast `command -v` |
| `quote-safe-variables` | SC2248 | cytowanie także „bezpiecznych” zmiennych |
| `require-double-brackets` | SC2292 | `[` zamiast `[[` w bash i ksh |
| `require-variable-braces` | SC2250 | `$var` zamiast `${var}` |
| `useless-use-of-cat` | SC2002 | `cat plik \| grep x` |

Wszystkie kody z tabeli potwierdzono na plikach testowych z `-o all`. SC2292 dotyczy także BusyBox
(„Prefer [[ ]] over [ ] for tests in Bash/Ksh/Busybox.”).

### Dyrektywy w kodzie

```bash
#!/bin/bash
# shellcheck disable=SC2035        # przed pierwszym poleceniem: cały plik
# shellcheck source=lib/wspolne.sh # ścieżka dla -x, gdy source używa zmiennej
# shellcheck shell=sh              # dialekt pliku bez shebangu (np. dołączanego)
# shellcheck disable=SC2086        # w środku pliku: tylko następne polecenie
echo $1
```

Sprawdzone: dyrektywa na początku wyłączyła SC2035 w całym pliku. Dyrektywa w środku pliku wyłączyła
SC2086 tylko dla `echo $1`, a `echo $2` linię niżej nadal było zgłoszone. Dyrektywy są lepsze niż `-e`,
bo wyjątek widać w pliku. Dopisz obok komentarz, dlaczego jest bezpieczny.

### Kody wyjścia (sprawdzone)

| Kod | Kiedy |
|---|---|
| 0 | brak zgłoszeń na wybranym poziomie |
| 1 | są zgłoszenia, także błędy parsowania (SC1046, SC1073) |
| 2 | któregoś pliku nie dało się przetworzyć: `openBinaryFile: does not exist` |
| 3 | nieznana opcja, np. `--nie-ma-opcji` |
| 4 | zła wartość opcji: `Unknown format yaml`, `Unknown shell: fish` |

## Przepisy krok po kroku

Na początku: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh`. Plik `skrypt.sh` ma 9 linii i zawiera pętlę
`for f in $(ls *.txt)`, `echo $f`, `[ $1 == "x" ]`, `cd /tmp` i `rm -rf $TEMP_DIR`.

### 1. Pierwsze sprawdzenie

```bash
shellcheck skrypt.sh; echo "kod=$?"
```

Wynik: 6 zgłoszeń i `kod=1`:

- SC2045 (error): „Iterating over ls output is fragile. Use globs.”;
- SC2035 (info) przy `*.txt`;
- 3 × SC2086 (info): „Double quote to prevent globbing and word splitting.”, z propozycją `"$f"`,
  `"$1"` i `"$TEMP_DIR"`;
- SC2164 (warning): „Use 'cd ... || exit' or 'cd ... || return' in case cd fails.”

Na końcu wypisane są linki do wiki. Czas: 6,4 ms (`hyperfine`), a skrypt ze 113 liniami zajmuje 58 ms.

### 2. Wynik jednoliniowy do CI i edytora

```bash
shellcheck -f gcc skrypt.sh
```

```text
skrypt.sh:2:10: error: Iterating over ls output is fragile. Use globs. [SC2045]
skrypt.sh:2:15: note: Use ./*glob* or -- *glob* so names with dashes won't become options. [SC2035]
skrypt.sh:3:8: note: Double quote to prevent globbing and word splitting. [SC2086]
skrypt.sh:8:1: warning: Use 'cd ... || exit' or 'cd ... || return' in case cd fails. [SC2164]
```

Poziomy info i style są w formacie gcc oznaczone jako `note`. Filtrowanie po kodzie:
`shellcheck -f gcc … | grep SC2086`.

### 3. Próg ważności

Liczba zgłoszeń dla `skrypt.sh`:

| Wywołanie | Zgłoszenia |
|---|---|
| `-S error` | 1 |
| `-S warning` | 2 |
| `-S info` | 6 |
| `-S style` | 6 |

Rejestr zaleca `-S warning`. W nowym kodzie trzymaj pełny poziom, a przy wdrażaniu ShellChecka do
starego repozytorium zaczynaj od `-S error` i podnoś próg.

### 4. Poprawki automatyczne z `-f diff`

```bash
shellcheck -f diff skrypt.sh              # podgląd łatki
shellcheck -f diff skrypt.sh | git apply  # działa też poza repozytorium git
shellcheck -f diff skrypt.sh | patch -p1  # alternatywa
shellcheck -f gcc skrypt.sh               # co zostało
```

Łatka dodała cudzysłowy (`"$f"`, `"$1"`, `"$TEMP_DIR"`) i zmieniła `cd /tmp` na `cd /tmp || exit`. `git apply`
i `patch -p1` zakończyły się kodem 0. Zostały SC2045 i SC2035, które trzeba poprawić ręcznie, np.:

```bash
for f in ./*.txt; do
  [ -e "$f" ] || continue   # brak plików: glob zostaje dosłowny
  echo "$f"
done
```

Przejrzyj łatkę przed zastosowaniem. W funkcji zamiast `|| exit` zwykle właściwe jest `|| return`.

### 5. Kasowanie z niecytowaną albo pustą zmienną

```bash
cat > niebezpieczny.sh <<'EOF'
#!/bin/bash
KATALOG=$1
rm -rf "$KATALOG/"*
rm -rf "$KATALOG"/
rm -rf "${KATALOG:?}/"*
EOF
shellcheck -f gcc niebezpieczny.sh
```

Linie 3 i 4 dostają SC2115 (warning): `Use "${var:?}" to ensure this never expands to /* .` oraz
`… to / .`. Linia 5 z `${KATALOG:?}` jest czysta: przy pustej zmiennej powłoka przerywa polecenie
z błędem, zanim `rm` dostanie ukośnik z gwiazdką. Stosuj to przy każdym `rm`, `mv` i `cp` na ścieżce ze zmiennej.
Dodatkowo `set -u` wyłapuje literówki w nazwach zmiennych.

### 6. Przenośność: sh, dash, BusyBox, bash

```bash
cat > dialekt.sh <<'EOF'
f() { local x=1; echo -n "$x"; }
[[ -n "$1" ]] && f
echo $((RANDOM % 6))
EOF
for s in sh dash busybox bash; do shellcheck -s $s -f gcc dialekt.sh; done
```

| Dialekt | Zgłoszenia |
|---|---|
| `sh` (POSIX) | 4 warningi: SC3043 `local`, SC3037 flagi `echo`, SC3010 `[[ ]]`, SC3028 `RANDOM` |
| `dash` | 2 błędy: SC3010 `[[ ]]`, SC3028 `RANDOM` (`local` i `echo -n` dash obsługuje) |
| `busybox` | 1 błąd: SC3028 „In dash, RANDOM is not supported” |
| `bash` | brak |

Porównanie z prawdziwymi powłokami:

- `dash -c 'echo "[$RANDOM]"'` dał `[]`, a `[[` skończyło się `dash: 1: [[: not found`, więc ShellCheck
  ma rację.
- `busybox sh` wypisał `RANDOM=[10169]` i wykonał `[[ ]]`, więc zgłoszenie SC3028 dla BusyBox to
  **fałszywy alarm wersji 0.11.0**.

Dialekt ShellCheck bierze z shebangu, a nie z rozszerzenia pliku. `#!/bin/sh` sprawdza POSIX sh.

### 7. Pliki dołączane przez `source`

```bash
shellcheck --norc -x skrypty/glowny.sh               # SC1091: Not following: lib/wspolne.sh: … does not exist
shellcheck --norc -x -P SCRIPTDIR skrypty/glowny.sh  # kod 0
shellcheck -a skrypty/glowny.sh                      # zgłoszenia także z lib/wspolne.sh
```

`glowny.sh` ma `source "$(dirname "$0")/lib/wspolne.sh"` i dyrektywę `# shellcheck source=lib/wspolne.sh`.

- Bez `-x` jest SC1091 (info): „… was not specified as input (see shellcheck -x)”.
- Z `-x` uruchomionym z innego katalogu ścieżka z dyrektywy liczy się względem katalogu bieżącego.
  Dopiero `-P SCRIPTDIR` rozwiązuje ją względem skryptu.
- `-a` pokazało w `lib/wspolne.sh` SC2034 (nieużywana zmienna) i SC2230.

Plik dołączany bez shebangu powinien mieć `# shellcheck shell=bash`.

### 8. Konfiguracja projektu `.shellcheckrc`

```bash
cat > .shellcheckrc <<'EOF'
# .shellcheckrc projektu: szukany od katalogu skryptu w górę
enable=deprecate-which
disable=SC2035
source-path=SCRIPTDIR
external-sources=true
EOF
cd skrypty && shellcheck -f gcc glowny.sh && shellcheck --norc -f gcc glowny.sh
```

Z plikiem konfiguracyjnym zostało tylko SC2230 (`which`, reguła włączona przez `enable`). SC1091 zniknęło,
bo `external-sources` i `source-path` zadziałały, a SC2035 wyłączyło `disable`. Z `--norc` wróciły SC1091
i SC2035, a SC2230 zniknęło. Plik trzymaj w katalogu głównym repozytorium.

### 9. Fragment bez shebangu i stdin

```bash
printf 'echo $1\n' | shellcheck -f gcc -        # SC2148 (error): Tips depend on target shell … + SC2086
printf 'echo $1\n' | shellcheck -s sh -f gcc -  # tylko SC2086
shellcheck -s sh /danaco-nexus/danaco-programs/katalog/sciezki.sh
```

Plik `sciezki.sh` serwera nie ma shebangu, bo jest wczytywany przez `.`. Bez `-s` dostaje tylko SC2148,
a z `-s sh` przechodzi z kodem 0. Plik jest generowany („nie edytowac recznie”), więc dialekt podawaj
w wywołaniu, a nie w pliku.

### 10. Reguły opcjonalne

```bash
shellcheck -f gcc -o all niebezpieczny.sh
shellcheck -f gcc -o deprecate-which,useless-use-of-cat,check-extra-masked-returns skrypt.sh
```

`-o all` na pliku z `cat plik.txt | grep x` i `which ls` dołożył cztery kody:

- SC2002: „Useless cat …”;
- SC2230: „'which' is non-standard. Use builtin 'command -v' instead.”;
- SC2312: „Consider invoking this command separately to avoid masking its return value …”;
- SC2250: nawiasy klamrowe przy zmiennych.

Bez `-o` żadnego z nich nie było. Rozsądny zestaw dla nowych skryptów Danaco to `deprecate-which`,
`useless-use-of-cat`, `add-default-case` i `check-set-e-suppressed`, wpisane w `.shellcheckrc` jako
`enable=`.

### 11. Raport JSON dla całego repozytorium

```bash
fd -e sh -e bash --type f . /sciezka/repo > lista-sh.txt
xargs -d '\n' shellcheck -f json1 < lista-sh.txt > wynik.json
jq '.comments | length' wynik.json
jq -r '.comments[] | "SC\(.code) \(.level)"' wynik.json | sort | uniq -c | sort -rn | head
```

Próba na 629 skryptach z `/danaco-nexus/danaco-programs/kod`, `katalog` i `zasoby` (39 688 linii, w większości
z `node_modules` i gotowych pakietów) dała 2406 zgłoszeń. Najczęstsze:

| Kod | Liczba | Poziom |
|---|---|---|
| SC2086 | 1130 | info |
| SC2034 | 289 | warning |
| SC2164 | 101 | warning |
| SC2046 | 89 | warning |
| SC2207 | 77 | warning |
| SC2006 | 69 | style |
| SC2148 | 47 | error |
| SC1091 | 44 | info |

W 327 własnych skryptach serwera (bez `node_modules` i środowisk) kolejność była podobna: SC2086 276,
SC2034 188, SC2164 78, SC2207 50, SC2148 31.

### 12. Szybkość na dużym zbiorze

| Wariant (629 plików) | Czas | Zgłoszenia |
|---|---|---|
| jeden proces `xargs shellcheck` | 11,76 s, 88 MB RAM | 2406 |
| `xargs -P 16 -n 40 shellcheck -f gcc` | 2,49 s | 2406 |
| `--extended-analysis=false` | 8,22 s | 2663 |

Równoległość przez `xargs -P` daje prawie pięciokrotne przyspieszenie. Wyłączenie analizy przepływu
przyspiesza o 30%, ale dodaje 257 zgłoszeń, które analiza przepływu uznałaby za bezpieczne.
W CI zostaw ją włączoną.

### 13. Hook przy commicie: lefthook i pre-commit

Wzorzec serwera `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` zawiera zadanie:

```yaml
    - name: lint-sh
      glob: "*.{sh,bash}"
      run: "{sciezka} shellcheck {staged_files}"
```

`{sciezka}` ustawia PATH z katalogiem ShellChecka, bo hook nie wczytuje `sciezki.sh`. Dla `pre-commit`
wystarczy lokalny hook, bez pobierania czegokolwiek z sieci:

```yaml
repos:
  - repo: local
    hooks:
      - id: shellcheck
        name: shellcheck
        entry: shellcheck
        language: system
        types: [shell]
        args: [-S, warning, -f, gcc]
```

`pre-commit run --all-files` w repozytorium testowym wypisał `shellcheck….Failed`, a pod nim linie SC2045
i SC2164 z `skrypt.sh`. Czysty `dobry.sh` nie został zgłoszony.

### 14. Workflow GitHub Actions przez actionlint

```bash
actionlint -oneline
```

Dla kroku `run: for f in $(ls *.txt); do echo $f; done` actionlint zgłosił `shellcheck reported issue in
this script: SC2045:error…`, a także SC2035 i SC2086, i zakończył się kodem 1. Wymaga repozytorium git.
Poza nim kończy się komunikatem „No project was found” i kodem 3.

### 15. Testy bats

`shellcheck -f gcc test.bats` rozumie składnię `@test` i w teście z `echo $output` zgłosił SC2086.
Sprawdzaj pliki `.bats` razem ze skryptami.

### 16. Formatowanie po naprawie: shfmt

```bash
shfmt -d -i 2 styl.sh   # różnice (kod 1, gdy są)
shfmt -w -i 2 styl.sh   # zapis
```

Na pliku z `if [ -n "$1" ];then` i złymi wcięciami `shfmt -d` pokazał poprawkę `; then` i wcięcia 2 spacji.
shfmt nie zgłasza SC2086 i podobnych problemów, bo zajmuje się wyłącznie stylem.

## Najczęstsze kody i ich naprawa

| Kod | Komunikat (skrót) | Naprawa |
|---|---|---|
| SC2086 | Double quote to prevent globbing and word splitting | `"$zmienna"` |
| SC2046 | Quote this to prevent word splitting (`rm $(find …)`) | `find … -delete` albo `find … -print0 \| xargs -0 rm` |
| SC2068 | Double quote array expansions (`$@`) | `"$@"` |
| SC2045 | Iterating over ls output is fragile | glob `./*.txt` z `[ -e "$f" ]` |
| SC2035 | `Use ./*glob* or -- *glob*` | `grep -r wzorzec ./*` albo `-- *` |
| SC2115 | `Use "${var:?}" … never expands to /*` | `rm -rf "${KATALOG:?}/"*` |
| SC2164 | Use 'cd ... \|\| exit' | `cd katalog \|\| exit 1` albo `set -e` |
| SC2155 | Declare and assign separately (`export X=$(cmd)`) | `X=$(cmd); export X` |
| SC2207 | Prefer mapfile or read -a (`pliki=($(ls))`) | `mapfile -t pliki < <(polecenie)` |
| SC2006 | legacy backticks | `$(…)` |
| SC2016 | Expressions don't expand in single quotes | cudzysłów podwójny, chyba że chodzi o dosłowny tekst |
| SC2181 | Check exit code directly … not indirectly with $? | `if ! grep -q …; then` |
| SC2034 | … appears unused | usuń albo `export`, jeśli zmienna jest dla innego procesu |
| SC2148 | Tips depend on target shell … | shebang albo `# shellcheck shell=…` |
| SC1091 | Not following: … | `-x -P SCRIPTDIR` albo `.shellcheckrc` |
| SC2174 | When used with -p, -m only applies to the deepest directory | osobne `mkdir -p` i `chmod` |

Każdy komunikat z tabeli wywołano na plikach testowych, a SC2174 wystąpił w pliku serwera
`/etc/profile.d/51-danaco-cache.sh` (3 razy, linie 69, 76, 87).

## Integracja z innymi programami serwera

- **git:** `shellcheck -f diff | git apply` (przepis 4); lista zmienionych skryptów:
  `git diff --name-only --diff-filter=ACM | grep -E '\.(sh|bash)$' | xargs -r shellcheck -f gcc`.
- **fd, xargs, parallel:** duże repozytoria (przepisy 11–12). **jq:** raporty z `json1`.
- **lefthook, pre-commit:** hooki (przepis 13). **actionlint:** workflow (przepis 14). **bats:** testy
  (przepis 15). **shfmt:** styl (przepis 16).
- **Edytory i LSP:** format `gcc` rozumieją edytory i matchery problemów. bash-language-server używa
  ShellChecka z PATH (skill `serwery-jezyka-lsp`).

## Wydajność

- Pojedynczy skrypt analizuje się w milisekundach: 6,4 ms dla 9 linii, 58 ms dla 113 linii.
- Duże zbiory przyspiesza `xargs -P 16 -n 40`: 629 plików w 2,49 s zamiast 11,76 s. Proces zużywa około
  88 MB RAM.
- `--extended-analysis=false` przyspiesza o 30% kosztem 11% więcej zgłoszeń. Stosuj tylko przy bardzo
  dużych, generowanych plikach.
- Nie trzeba `nice` ani `ionice`, bo narzędzie jest lekkie.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `shellcheck: command not found` w hooku albo cronie | katalog ShellChecka jest w PATH tylko po `sciezki.sh` | pełna ścieżka `/danaco-nexus/danaco-programs/kod/narzedzia/shellcheck/shellcheck` albo PATH jak `{sciezka}` we wzorcu lefthook |
| `openBinaryFile: does not exist`, kod 2 | zła ścieżka albo glob bez dopasowań | sprawdź listę plików (`fd`) |
| kod 3 | nieznana opcja | `shellcheck --help` |
| `Unknown format …` / `Unknown shell …`, kod 4 | zła wartość `-f` albo `-s` | formaty: checkstyle, diff, gcc, json, json1, quiet, tty; dialekty: sh, bash, dash, ksh, busybox |
| SC2148 na każdym pliku dołączanym | brak shebangu | `# shellcheck shell=bash` albo `-s` |
| SC1091 mimo `-x` | ścieżka z dyrektywy liczona od katalogu bieżącego | `-P SCRIPTDIR` albo `source-path=SCRIPTDIR` w `.shellcheckrc` |
| SC3028 (RANDOM) dla `-s busybox` | błąd ShellChecka 0.11.0, BusyBox 1.37 ma `$RANDOM` | wyjątek dyrektywą z komentarzem |
| brak zgłoszeń `which` i `cat \| grep` | reguły opcjonalne są domyślnie wyłączone | `-o …` albo `enable=` w `.shellcheckrc` |
| `-f diff` nie poprawia SC2045 i SC2035 | nie każda reguła ma automatyczną poprawkę | poprawka ręczna (przepis 4) |
| `git apply` odrzuca łatkę | plik zmienił się od wygenerowania diffu | wygeneruj łatkę ponownie tuż przed `git apply` |
| actionlint: `No project was found`, kod 3 | brak repozytorium git | uruchom w repozytorium |

## Checklista

- [ ] Każdy skrypt ma shebang (`#!/bin/bash` albo `#!/bin/sh`), a plik dołączany dyrektywę `shell=`.
- [ ] `shellcheck -f gcc` na zmienionych plikach kończy się kodem 0 albo zostały tylko opisane wyjątki.
- [ ] Każde `rm`, `mv` i `cp` na ścieżce ze zmiennej ma cudzysłów i `${VAR:?}`, a każde `cd` ma obsługę błędu.
- [ ] W repozytorium jest `.shellcheckrc` z `source-path=SCRIPTDIR`, `external-sources=true` i wybranymi
  `enable=`.
- [ ] Hook `lint-sh` (lefthook) albo lokalny hook pre-commit jest włączony, a PATH w hooku zawiera
  ShellChecka.
- [ ] Łatkę `-f diff` przejrzano przed `git apply`, a skrypt po zmianach przeszedł testy (bats albo
  uruchomienie na danych próbnych).
- [ ] Skrypty `#!/bin/sh` sprawdzono także z `-s dash`.

## Ścieżka nauki

1. **Podstawy:** `shellcheck plik`, czytanie formatu tty, SC2086 i cudzysłowy (przepisy 1–2).
2. **Codzienna praca:** `-f gcc`, `-S`, `-e`, dyrektywy w kodzie, kody wyjścia (przepis 3 i sekcja
   „Dyrektywy”).
3. **Bezpieczeństwo:** SC2115 i `${VAR:?}`, SC2164, SC2046, SC2068; `set -euo pipefail` z rozwagą
   (przepis 5).
4. **Przenośność:** dialekty, SC3xxx, sprawdzanie w `dash` i `busybox` (przepis 6).
5. **Projekt:** `.shellcheckrc`, `-x`, `-P SCRIPTDIR`, `-a`, reguły opcjonalne (przepisy 7–10).
6. **Automatyzacja:** `-f diff` z `git apply`, hooki, actionlint, raporty `json1`, równoległość
   (przepisy 4 i 11–14).
7. **Źródło wiedzy:** strony `https://www.shellcheck.net/wiki/SCxxxx`. Link do każdego zgłoszenia jest
   na końcu wyniku tty.

## Licencja

ShellCheck jest wydany na licencji **GNU GPL v3** (`shellcheck --version`). Uruchamianie go na własnym
kodzie nie nakłada na ten kod żadnych obowiązków. GPL dotyczy tylko rozpowszechniania samego
ShellChecka i jego zmian.
