---
name: shellcheck
description: "Analizuje statycznie skrypty powłoki sh, bash, dash, ksh i busybox (ShellCheck 0.11.0): niecytowane zmienne (SC2086), rm -rf na pustej zmiennej (SC2115), cd bez obsługi błędu (SC2164), pętle po ls, bashizmy w #!/bin/sh, pliki dołączane przez source; formaty gcc, json1, checkstyle i diff z łatką. Używaj zawsze przy pisaniu, zmianie albo przeglądzie skryptu .sh lub .bash, przed commitem i wdrożeniem, w hakach i CI oraz przed uruchomieniem cudzego skryptu, także gdy użytkownik mówi tylko o poprawieniu skryptu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/shellcheck), offline, bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0881
  program: shellcheck
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.11.0"
---

# shellcheck — analiza statyczna skryptów powłoki

ShellCheck parsuje skrypt bez uruchamiania go i wskazuje błędy, które `bash -n` przepuszcza:
niecytowane rozwinięcia, `rm -rf "$KATALOG/"*` kasujące `/*` przy pustej zmiennej, `cd` bez
obsługi błędu, pętle po wyniku `ls`, konstrukcje niedostępne w docelowej powłoce. Każde
zgłoszenie ma kod `SCxxxx` (opis: `https://www.shellcheck.net/wiki/SCxxxx`). Statyczne binarium,
offline, milisekundy na plik, niczego nie zapisuje. Na serwerze Danaco jest obowiązkowy dla
każdego skryptu `.sh` i `.bash`.

## Kiedy sięgać, a kiedy po inny program

- Każdy nowy albo zmieniony skrypt powłoki, przed commitem i wdrożeniem; cudzy skrypt przed
  pierwszym uruchomieniem.
- Kontrola przenośności skryptu `#!/bin/sh` (dash, BusyBox).
- Formatowanie (wcięcia, układ `then`, `do`) robi `shfmt` — najpierw shellcheck, potem shfmt.
- Skrypty w krokach `run:` workflow GitHub Actions sprawdza `actionlint` (wywołuje shellcheck sam).
- Instrukcje `RUN` w Dockerfile sprawdza `hadolint` (ma wbudowany, okrojony shellcheck).
- `danaco-quality-check` nie uruchamia shellchecka — skrypty sprawdzaj osobno albo w haku (`lefthook`, `pre-commit`).

## Sposób użycia

Format `gcc` daje jedno zgłoszenie na wiersz (`plik:wiersz:kolumna: poziom: opis [SCxxxx]`),
wygodny dla CI, edytorów i `grep`. Poziomy info i style są w nim oznaczone jako `note`.

```bash przepis
printf '#!/bin/bash\nKATALOG=$1\nfor f in $(ls *.txt); do echo $f; done\ncd /tmp\nrm -rf "$KATALOG/"*\n' > s.sh
shellcheck -f gcc s.sh || echo "kod=$?"
# oczekiwane: error: Iterating over ls output is fragile. Use globs. [SC2045]
# oczekiwane: [SC2164]
# oczekiwane: Use "${var:?}" to ensure this never expands to /* . [SC2115]
# oczekiwane: kod=1
```

Kody wyjścia: 0 — brak zgłoszeń na wybranym poziomie, 1 — są zgłoszenia (także błędy
parsowania), 2 — pliku nie dało się odczytać, 3 — nieznana opcja, 4 — zła wartość opcji
(`-f yaml`, `-s fish`). W skrypcie odróżniaj 1 (wynik kontroli) od 2–4 (błąd wywołania).

`-S error|warning|info|style` ustawia minimalny poziom. `-S warning` ukrywa SC2086 (poziom info) —
w nowym kodzie trzymaj pełny poziom, a przy wdrażaniu do starego repozytorium zacznij od
`-S error` i podnoś próg.

### Poprawki automatyczne

`-f diff` daje łatkę unified diff dla reguł, które mają poprawkę mechaniczną (cudzysłowy,
`cd … || exit`). Reszta (SC2045, SC2115) wymaga ręcznej zmiany — łatka jej nie obejmie.

```bash przepis
printf '#!/bin/bash\nfor f in "$@"; do echo $f; done\ncd /tmp\n' > a.sh
shellcheck -f diff a.sh > a.patch || true
patch -p1 < a.patch && shellcheck a.sh && echo "po łatce: czysto"
grep -c '|| exit' a.sh
# oczekiwane: po łatce: czysto
# oczekiwane: 1
```

W funkcji zamiast wstawionego `|| exit` zwykle właściwe jest `|| return` — przejrzyj łatkę przed
`git apply` albo `patch -p1`.

### Dialekt i przenośność

Dialekt pochodzi z shebangu, nie z rozszerzenia. Plik bez shebangu dostaje SC2148 — dodaj
`#!/bin/bash`, dyrektywę `# shellcheck shell=bash` (pliki dołączane) albo `-s` w wywołaniu.

```bash przepis
printf 'f() { local x=1; echo -n "$x"; }\n[[ -n "$1" ]] && f\n' > d.sh
for s in sh dash bash; do echo "== $s"; shellcheck -s "$s" -f gcc d.sh || true; done
# oczekiwane: In POSIX sh, 'local' is undefined. [SC3043]
# oczekiwane: In dash, [[ ]] is not supported. [SC3010]
# oczekiwane: == bash
```

Skrypt `#!/bin/sh` sprawdzaj dodatkowo `-s dash` (to `/bin/sh` Debiana). ShellCheck 0.11.0
zgłasza SC3028 (`$RANDOM`) także dla `-s busybox`, choć BusyBox 1.37 tę zmienną ma — to fałszywy
alarm; wycisz go dyrektywą z komentarzem.

### Pliki dołączane przez `source`

Bez `-x` plik z `source` nie jest czytany (SC1091). Z `-x` ścieżka z dyrektywy
`# shellcheck source=…` liczy się od katalogu bieżącego, więc uruchomienie z innego katalogu nadal
daje SC1091; `-P SCRIPTDIR` każe liczyć ją od katalogu skryptu.

```bash przepis
mkdir -p p/lib
printf '#!/bin/bash\n# shellcheck source=lib/w.sh\nsource "$(dirname "$0")/lib/w.sh"\necho "$WSPOLNA"\n' > p/g.sh
printf '# shellcheck shell=bash\nWSPOLNA=1\nexport WSPOLNA\n' > p/lib/w.sh
shellcheck -x -f gcc p/g.sh || echo "bez -P kod=$?"
shellcheck -x -P SCRIPTDIR p/g.sh && echo "z -P SCRIPTDIR: czysto"
# oczekiwane: Not following: lib/w.sh
# oczekiwane: bez -P kod=1
# oczekiwane: z -P SCRIPTDIR: czysto
```

`-a` dodaje zgłoszenia z plików dołączanych. W repozytorium wpisz `source-path=SCRIPTDIR`
i `external-sources=true` do `.shellcheckrc` (wzór w `assets/`), żeby hak i CI dawały ten sam wynik.

### Stdin i JSON

`-` czyta skrypt ze standardowego wejścia (plik w wyniku nazywa się `-`). `-f json1` daje obiekt
`{"comments":[…]}` z polami `file`, `line`, `column`, `level`, `code`, `message` i `fix`.

```bash przepis
printf 'echo $1\n' | shellcheck -s sh -f json1 - > wynik.json || true
python3 -c "import json; c=json.load(open('wynik.json'))['comments']; print([(k['code'], k['level']) for k in c])"
# oczekiwane: [(2086, 'info')]
```

## Wyciszanie i konfiguracja

- Dyrektywa przed pierwszym poleceniem pliku (`# shellcheck disable=SC2035`) działa na cały plik,
  w środku pliku — tylko na następne polecenie. Obok wyciszenia dopisz, dlaczego jest bezpieczne.
- `.shellcheckrc` jest szukany od katalogu skryptu w górę; `--norc` go pomija, `--rcfile=PLIK`
  wskazuje inny. Nie zakładaj go w `~` (katalog domowy jest zamknięty do zapisu) — trzymaj go
  w repozytorium.
- `SHELLCHECK_OPTS` dodaje domyślne opcje (np. `SHELLCHECK_OPTS='-e SC2059'`).
- Reguły opcjonalne (`--list-optional`, 11 reguł) włącza `-o nazwa` albo `enable=` w `.shellcheckrc`.

## Pułapki

- `rm`, `mv`, `cp` na ścieżce ze zmiennej zawsze z cudzysłowem i `${VAR:?}` — SC2115 to najgroźniejsze
  zgłoszenie; na serwerze `rm` przenosi do kosza, ale w CI i u klienta kasuje naprawdę.
- Wbudowany shellcheck w `hadolint` i `actionlint` nie zgłasza wszystkiego (np. SC2045 w `RUN`);
  złożoną logikę trzymaj w pliku `.sh` sprawdzanym tym programem.
- `--extended-analysis=false` przyspiesza o około 30%, ale dodaje fałszywe alarmy — w CI zostaw
  analizę przepływu danych włączoną.
- Duże zbiory: `xargs -P 8 -n 40 shellcheck -f gcc` jest kilkukrotnie szybsze niż jeden proces.
- Raporty kieruj do `$TMPDIR` albo katalogu projektu; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/codes-and-integrations.md` — czytaj, gdy trzeba naprawić konkretny kod SC (tabela
  najczęstszych z poprawkami), włączyć reguły opcjonalne albo wpiąć shellcheck w lefthook,
  pre-commit lub raport dla całego repozytorium.
- `assets/shellcheckrc` — wzorcowy `.shellcheckrc` projektu (skopiuj do korzenia repozytorium jako
  `.shellcheckrc`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shellcheck` · danaco-id-0881 · plik `SKILL.md`
