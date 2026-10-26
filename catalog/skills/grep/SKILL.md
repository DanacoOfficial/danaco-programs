---
name: grep
description: "GNU grep 3.12 filtruje wiersze pliku lub strumienia według wzorca: BRE domyślnie, rozszerzony -E, Perl -P z lookahead i \\d, dosłowny tekst -F, całe słowa -w, liczenie -c, samo dopasowanie -o, kontekst -A -B -C, rekurencja -r z --include i --exclude-dir, kody wyjścia do warunków w skryptach. Sięgaj po ten skill, gdy trzeba wyłowić wiersze z logu, policzyć wystąpienia, wyciągnąć wartość wzorcem, sprawdzić warunek w skrypcie, a zwłaszcza gdy wynik grep w sesji Danaco Code CLI różni się od wyniku w skrypcie: w powłoce sesji grep to funkcja wywołująca ugrep, który pomija pliki binarne i z .gitignore. Przeszukiwanie repozytorium kodu to rg, podmiana to sed, obliczenia na kolumnach to awk."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0139
  program: grep
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.12"
---

# grep

Skill opcjonalny: opcje grep znasz, ten plik opisuje dwa różne programy kryjące się pod tą nazwą
na serwerze oraz wpływ polskiego locale.

## Dwa różne `grep` na serwerze

| Gdzie wołasz | Co działa | Jak sprawdzić |
|---|---|---|
| narzędzie Bash w sesji Danaco Code CLI | funkcja powłoki → wbudowany ugrep 7.8.4 z `-G --ignore-files --hidden -I --exclude-dir=.git` (i `.svn`, `.hg`, `.bzr`, `.jj`, `.sl`) | `type grep` → „grep jest funkcją”; `grep --version` → ugrep |
| skrypt, `bash -c`, przepis, cron, usługa, narzędzie `uruchom` | GNU grep 3.12: `/danaco-nexus/danaco-programs/bin/grep` → `/usr/bin/grep` | `bash -c 'type grep'` |
| sesja, ale chcesz GNU | `command grep …` albo `/usr/bin/grep …` | `command grep --version` |

Różnice, które zmieniają wynik (sprawdzone 10.10.2026 na repozytorium z `.gitignore` = `build/`):

| Sytuacja | funkcja sesji (ugrep) | GNU grep |
|---|---|---|
| `grep -r X .` w katalogu z `.gitignore` | pomija ścieżki z `.gitignore` | przeszukuje wszystko |
| plik binarny z trafieniem | pomija po cichu (`-I`) | `grep: plik: plik binarny pasuje do wzorca` |
| katalog `.git` | pomija | przeszukuje |
| prefiks ścieżki przy `grep -r X .` | `src/a.txt:` | `./src/a.txt:` |
| jawnie podany katalog ignorowany (`grep -r X build`) | przeszukuje | przeszukuje |

Funkcja przekazuje do GNU grep wywołania z `-z`, `-Z`, `--null`, `--null-data`. Wniosek: polecenie
sprawdzone ręcznie w sesji może dać w skrypcie więcej trafień (pliki ignorowane, binarne, `.git`).
Gdy wynik ma się zgadzać ze skryptem, pisz w sesji `command grep`. Gdy pomijanie `.gitignore` jest
pożądane także w skrypcie, użyj `rg` jawnie.

## Locale `pl_PL.UTF-8`

- `-i` dopasowuje `ż`/`Ż`, `ó`/`Ó`; pod `LC_ALL=C` już nie.
- `\w` i `[[:alpha:]]` obejmują polskie litery; pod `LC_ALL=C` przerywają się na nich.
- `[a-z]` w GNU grep 3.12 to zakres kodów: nie obejmuje `ą`, `ż` ani wielkich liter. Polskie litery
  łap klasą `[[:lower:]]` albo jawnie `[a-ząćęłńóśźż]`.
- `LC_ALL=C` przyspiesza `-i` około trzech razy (3 mln wierszy: 0,15 s → 0,05 s) — bezpieczne tylko
  dla wzorców ASCII bez `-i` na polskich literach.
- Komunikaty błędów są po polsku — w skryptach sprawdzaj kod wyjścia.

## Przepisy

### Plik binarny i `.git`: zachowanie GNU grep w skrypcie

```bash przepis
mkdir -p src .git && echo SZUKANE > src/a.txt && printf 'SZUKANE\0bin\n' > src/p.bin && echo SZUKANE > .git/x
LC_ALL=pl_PL.UTF-8 grep -r SZUKANE . 2>&1 | sort
echo "--- z -I i --exclude-dir:"; grep -rI --exclude-dir=.git SZUKANE .
# oczekiwane: plik binarny pasuje do wzorca
# oczekiwane: ./.git/x:SZUKANE
# oczekiwane: --- z -I i --exclude-dir:
```

Te dwie opcje odtwarzają w skrypcie część zachowania funkcji sesji; `.gitignore` respektuje tylko
`rg` (albo `git grep`).

### Funkcja sesji kontra GNU grep (do uruchomienia w narzędziu Bash)

```bash przepis-bez-uruchomienia
# powód: funkcja grep istnieje tylko w powłoce sesji Danaco Code CLI, nie w bash -c przepisu
grep -r SZUKANE .           # src/a.txt:SZUKANE                     (build/ z .gitignore i plik binarny pominięte)
command grep -r SZUKANE .   # ./build/b.txt:SZUKANE, ./src/a.txt:SZUKANE i komunikat o pliku binarnym
type grep                   # grep jest funkcją
```

### Polskie litery: `-i`, zakres `[a-z]`, `\w`

```bash przepis
printf 'Żółw\nżółw\nzolw\n' > pl.txt
echo "pl -i: $(LC_ALL=pl_PL.UTF-8 grep -ci 'żółw' pl.txt), C -i: $(LC_ALL=C grep -ci 'żółw' pl.txt)"
printf 'ą\nb\n' | LC_ALL=pl_PL.UTF-8 grep -c '^[a-z]$'
echo 'gęś' | LC_ALL=pl_PL.UTF-8 grep -o '\w*'
# oczekiwane: pl -i: 2, C -i: 1
# oczekiwane: 1
# oczekiwane: gęś
```

### Dosłowny tekst, liczba trafień zamiast wierszy, wyciąganie wartości

```bash przepis
printf 'v 3.14\nv 3a14\nFV/12/2026 FV/7/2026\n' > d.txt
echo "regex: $(grep -c '3.14' d.txt), -F: $(grep -cF '3.14' d.txt)"
echo "wierszy: $(grep -c 'FV/' d.txt), trafień: $(grep -o 'FV/' d.txt | wc -l)"
grep -oP '(?<=FV/)\d+(?=/2026)' d.txt | paste -sd,
# oczekiwane: regex: 2, -F: 1
# oczekiwane: wierszy: 1, trafień: 2
# oczekiwane: 12,7
```

### Kody wyjścia pod `set -e`

```bash przepis
echo ok > p.txt
if grep -q BRAK p.txt; then echo jest; else echo "brak trafienia (kod 1)"; fi
grep -q x nie-ma-pliku.txt 2>/dev/null || echo "kod=$? (2 = błąd)"
n=$(grep -c BRAK p.txt || true); echo "licznik=$n"
# oczekiwane: brak trafienia (kod 1)
# oczekiwane: kod=2 (2 = błąd)
# oczekiwane: licznik=0
```

Kod 1 (brak trafień) zatrzymuje skrypt z `set -e` albo `pipefail`; łap go `if`, `|| true` albo
`|| echo`. `grep -c` przy zerze trafień wypisuje 0, ale kończy się kodem 1.

### Strumień na żywo i plik z Windows

```bash przepis
printf 'BLAD a\r\nOK\r\n' > win.log
echo "z \$: $(grep -c 'a$' win.log || true), po tr: $(tr -d '\r' < win.log | grep -c 'a$')"
printf 'BLAD 1\nOK\n' | grep --line-buffered BLAD
# oczekiwane: z $: 0, po tr: 1
# oczekiwane: BLAD 1
```

`--line-buffered` jest potrzebne przy `tail -f … | grep … | dalej`, inaczej wiersze przychodzą paczkami.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w sesji 1 trafienie, w skrypcie 3 | funkcja ugrep w sesji | `command grep` w sesji, `-I --exclude-dir=.git` w skrypcie albo `rg` |
| `(a\|b)+` nic nie trafia | domyślnie BRE | `-E` |
| `\d` nie działa | `\d` jest tylko w `-P` | `-P` albo `[0-9]` |
| `-c` zaniża liczbę | liczy wiersze, nie trafienia | `-o … \| wc -l` |
| „plik binarny pasuje do wzorca” zamiast treści | bajt NUL w pliku | `-a` (traktuj jako tekst) albo `-I` (pomiń) |
| `-R` przeszukuje za dużo | `-R` wchodzi w dowiązania | `-r` |
| kolory ANSI w pliku wyniku | `--color=always` | `--color=never` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grep` · danaco-id-0139 · plik `SKILL.md`
