---
name: gdb
description: "GDB 17.1 w trybie wsadowym dla programów natywnych (C, C++, Rust, kod po gcc i clang): stos wywołań w chwili SIGSEGV i SIGABRT, wartości w ramkach, pułapki warunkowe, punkty obserwacji (kto zmienia zmienną), analiza zrzutów core z apport, dołączanie do działającego procesu, skrypty Pythona w gdb. Sięgaj po ten skill przy zleceniach: program się wywala, pokaż backtrace, kto nadpisuje tę wartość, przeanalizuj plik core, proces wisi i zjada CPU, uruchom program pod debugerem. Bez -batch gdb czeka na terminal i zawiesza sesję agenta. LLDB, kod w Go (dlv) i zdalny cel (gdbserver) to osobne programy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0708
  program: gdb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "17.1"
---

# gdb — debugger programów natywnych w trybie wsadowym

Pracujesz jako agent bez terminala, więc gdb służy Ci do jednego: dostać z programu odpowiedź
„gdzie i dlaczego” jednym wywołaniem, które samo się kończy. Ten plik daje mapę; szczegóły są w
plikach `references/`, a gotowy raport awarii w `scripts/stos-awarii.sh`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gdb` → `/danaco-nexus/danaco-programs/bin/gdb`, wersja GNU gdb 17.1, ma wbudowany Python |
| powiązane polecenia | `gcore`, `gdb-add-index`, `gdbtui`, `gstack` (aliasy pakietu); `gdbserver` i `lldb` mają własne skille |
| `kernel.yama.ptrace_scope` | 1: gdb uruchamia program sam, ale `gdb -p PID` na działającym procesie wymaga sudo |
| zrzuty core | `core_pattern` kieruje do apport: plik trafia do `/var/lib/apport/coredump/`, nie do bieżącego katalogu |
| `rr` | nie działa (`perf_event_paranoid=4`), nagrywania i cofania nie użyjesz |

## Wybór narzędzia

| Objaw | Pierwsze narzędzie | Gdb potem do… |
|---|---|---|
| SIGSEGV, SIGABRT, znane wywołanie | `gdb -batch -ex run -ex bt --args …` | wartości w ramkach, warunek awarii |
| odczyt lub zapis poza tablicą, wyciek | AddressSanitizer (`gcc -fsanitize=address`) | zatrzymanie w miejscu raportu |
| wartość psuje się nie wiadomo gdzie | punkt obserwacji `watch` | — |
| proces wisi albo zjada CPU | `sudo gdb -p PID` + `thread apply all bt` | stan wątków i blokad |
| awaria była, procesu już nie ma | plik core z apport | pełny stan z chwili awarii |
| program w Go | `dlv` | gdb nie rozumie gorutyn |
| program z clang lub Rust | `lldb` jest naturalniejszy, gdb też działa | — |
| program w kontenerze lub na innym koncie | `gdbserver` + `target remote` | — |

## Zasady pracy

1. **Zawsze `-batch` i `timeout 60`.** Bez `-batch` gdb czeka na polecenia z terminala; program
   czekający na wejście albo pętla w skrypcie zawiesza sesję bez `timeout` i `< /dev/null`.
2. **Zawsze `--args`, gdy program ma argumenty.** `gdb -batch -ex run ./prog 3` traktuje `3` jako PID
   albo plik core i kończy się komunikatem „Could not attach to process” (przepis 6).
3. **Buduj wersję diagnostyczną:** `-g -O0` (albo `-Og`). Z `-O2` ramki są wchłaniane przez inlining, a
   zmienne dają `<optimized out>`. Jeśli błąd znika przy `-O0`, podejrzewaj niezdefiniowane
   zachowanie i użyj sanitizerów, nie debuggera.
4. **Wynik oddaj jako dane.** Do raportu bierz `bt`, `info args`, `info locals` i skrypt Pythona
   (`gdb.parse_and_eval`), a nie zrzuty ekranu sesji.
5. **Nie dołączaj do cudzego procesu produkcyjnego bez uprzedzenia.** Dołączenie zatrzymuje proces;
   zrób jeden szybki zrzut (`thread apply all bt`, `detach`).

## Procedura awarii

1. Ustal polecenie odtwarzające (program, argumenty, dane wejściowe). Zbuduj z `-g -O0`.
2. Uruchom `bash $SKILL_DIR/scripts/stos-awarii.sh ./program ARGUMENTY` — dostaniesz sygnał,
   miejsce, stos, argumenty i zmienne ramki 0. Kod wyjścia 10 oznacza złapany sygnał.
3. Ramka `#0` to miejsce awarii, a nie zawsze przyczyna. Przejdź w górę (`frame N`, `info locals`)
   do ramki, z której przyszła zła wartość.
4. Gdy trzeba wiedzieć, kto zmienia wartość: `watch zmienna if warunek` (przepis 4).
5. Gdy podejrzewasz pamięć: zbuduj z ASan (przepis 7) i porównaj z raportem.
6. Oddaj: polecenie odtwarzające, stos z ramką przyczyny, przyczynę jednym zdaniem i dowód poprawki
   (ten sam przypadek bez sygnału, najlepiej test regresyjny).

## Przepisy

Program próbny `assets/awaria.c`: funkcja `poziom(n, p)` schodzi rekurencyjnie i dereferencjonuje
`NULL`, a `suma()` czyta jeden element tablicy za daleko.

### Przepis 1: wersja i budowa programu próbnego

```bash przepis
gdb --version > wersja.txt
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
head -n 1 wersja.txt
test -x awaria && echo zbudowano
# oczekiwane: GNU gdb
# oczekiwane: zbudowano
```

### Przepis 2: awaria — gdzie i dlaczego

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -ex run -ex bt -ex 'frame 0' -ex 'info args' --args ./awaria 3 < /dev/null > wynik.txt 2>&1
grep -c 'SIGSEGV' wynik.txt
grep -m1 -o 'poziom (n=0, p=0x0)' wynik.txt
grep -m1 -o 'main (argc=2' wynik.txt
# oczekiwane: poziom (n=0, p=0x0)
# oczekiwane: main (argc=2
```

### Przepis 3: pułapka warunkowa i wartości w ramce

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -ex 'break poziom if n == 1' -ex run -ex 'print n' -ex bt --args ./awaria 4 < /dev/null > wynik.txt 2>&1
grep -m1 '^\$1 = ' wynik.txt
grep -m1 'Breakpoint 1, poziom (n=1' wynik.txt | cut -c1-30
# oczekiwane: $1 = 1
# oczekiwane: Breakpoint 1, poziom
```

### Przepis 4: punkt obserwacji — kto zmienia zmienną

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/zmiana-licznika.c" -o licznik
timeout 60 gdb -batch -ex 'break main' -ex run -ex 'watch licznik if licznik < 0' -ex continue -ex bt ./licznik < /dev/null > wynik.txt 2>&1
grep -m1 'Hardware watchpoint 2: licznik' wynik.txt
grep -m1 'New value = -4' wynik.txt
grep -m1 '^#0  psuj ()' wynik.txt | cut -c1-14
# oczekiwane: Hardware watchpoint 2: licznik
# oczekiwane: New value = -4
# oczekiwane: #0  psuj ()
```

### Przepis 5: skrypt Pythona zwraca dane

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -x "$SKILL_DIR/assets/stos.py" --args ./awaria 4 < /dev/null > wynik.txt 2>&1
grep -m1 '^ramka:' wynik.txt
grep -m1 '^ramek:' wynik.txt
# oczekiwane: ramka: poziom n = 1
# oczekiwane: ramek: 5
```

### Przepis 6: argument bez `--args` jest wzięty za PID

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -ex run ./awaria 3 < /dev/null > wynik.txt 2>&1
grep -c 'Could not attach to process' wynik.txt
# oczekiwane: 1
```

Program ruszył i tak, tylko bez argumentu (komunikat o PID pojawia się przed uruchomieniem), więc wynik
wygląda jak inny błąd. Zawsze `--args`.

### Przepis 7: błąd pamięci, którego debugger nie widzi

`suma()` czyta `t[3]` w tablicy trzyelementowej; zwykła kompilacja przechodzi bez śladu.

```bash przepis
gcc -g -O0 -fsanitize=address "$SKILL_DIR/assets/awaria.c" -o awaria-asan
./awaria-asan 2 > /dev/null 2> asan.txt || echo "kod=$?"
grep -m1 -o 'stack-buffer-overflow' asan.txt
grep -m1 -o 'in suma' asan.txt
# oczekiwane: stack-buffer-overflow
# oczekiwane: in suma
```

### Przepis 8: raport skryptem paczki

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
bash "$SKILL_DIR/scripts/stos-awarii.sh" ./awaria 2 > raport.txt || echo "kod=$?"
head -n 1 raport.txt
# oczekiwane: kod=10
# oczekiwane: sygnał: SIGSEGV
```

### Przepis 9: zrzut core po awarii

```bash przepis-bez-uruchomienia
# powód: zostawia plik zrzutu w /var/lib/apport/coredump (sprząta go system), a apport ogranicza liczbę zrzutów
ulimit -c unlimited
./awaria 5
C=$(ls -t /var/lib/apport/coredump/core.*awaria* | head -n 1)
gdb -batch -ex bt -ex 'frame 0' -ex 'info locals' ./awaria "$C"
```

### Przepis 10: proces, który wisi

```bash przepis-bez-uruchomienia
# powód: dołączenie do cudzego procesu wymaga uprawnień administratora (ptrace_scope=1)
sudo "$(command -v gdb)" -batch -p "$PID" -ex 'thread apply all bt' -ex detach > stosy.txt
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Could not attach to process” przy zwykłym `run` | argument programu bez `--args` | `--args ./prog arg…` |
| `ptrace: Operation not permitted` przy `-p` | `ptrace_scope=1` | `sudo "$(command -v gdb)" -p PID` |
| `bt` pokazuje tylko `main`, zmienne `<optimized out>` | `-O2`, inlining | `-O0 -g` albo `-Og` |
| `No symbol table is loaded` | brak `-g` albo odarta binarka | przebuduj z `-g`, symbole wydania trzymaj osobno |
| brak pliku core w katalogu | `ulimit -c 0` i apport zapisuje gdzie indziej | `ulimit -c unlimited`, szukaj w `/var/lib/apport/coredump` |
| ostatni `printf` nie pojawił się, choć kod tam doszedł | bufor stdout zginął razem z procesem | `stdbuf -oL`, `fflush`; ufaj `bt`, nie logowi |
| `watch` bardzo wolny | punkt programowy zamiast sprzętowego | `watch -l wskaźnik->pole`, mniejszy obszar |
| skrypt gdb nie kończy się | pętla w Pythonie albo program czeka na stdin | `timeout 60`, `< /dev/null` |

Rozszerzenia: pułapki warunkowe, ASan i punkty obserwacji — `references/diagnoza-awarii.md`; zrzuty
core, dołączanie, wiszące procesy — `references/zrzuty-core-i-procesy.md`; Python w gdb —
`references/skrypty-python-w-gdb.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/diagnoza-awarii.md](references/diagnoza-awarii.md) | gdy szukasz przyczyny awarii: ramki, pułapki, punkty obserwacji, ASan, programy z wątkami |
| [references/zrzuty-core-i-procesy.md](references/zrzuty-core-i-procesy.md) | gdy analizujesz plik core albo proces, który wisi lub zjada CPU |
| [references/skrypty-python-w-gdb.md](references/skrypty-python-w-gdb.md) | gdy wynik debugowania ma trafić do raportu jako dane albo trzeba przejść pętlą po ramkach i wątkach |
| [scripts/stos-awarii.sh](scripts/stos-awarii.sh) | gdy chcesz jednym poleceniem dostać raport awarii programu (sygnał, stos, zmienne) |
| [assets/awaria.c](assets/awaria.c) | gdy ćwiczysz diagnozę na programie z awarią rekurencji i przepełnieniem tablicy |
| [assets/zmiana-licznika.c](assets/zmiana-licznika.c) | gdy ćwiczysz punkt obserwacji `watch` |
| [assets/stos.py](assets/stos.py) | gdy potrzebujesz wzoru skryptu Pythona dla gdb |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdb` · danaco-id-0708 · plik `SKILL.md`
