---
name: lldb
description: "LLDB 21.1.8 (LLVM) w trybie wsadowym dla programów C, C++, Rust i Swift: stos wywołań po SIGSEGV i SIGABRT, zmienne w ramkach, pułapki warunkowe, punkty obserwacji, zrzuty core, dołączanie do procesu, skrypty Pythona, zdalny cel przez lldb-server i serwer DAP lldb-dap. Sięgaj po ten skill przy zleceniach: program zbudowany clangiem albo Rustem się wywala, pokaż backtrace w lldb, przeanalizuj plik core w lldb, debuguj Rust (rust-lldb), uruchom program pod debugerem LLVM. Polecenia po awarii wykonują się tylko z opcją -k, a lldb -p wymaga sudo przy ptrace_scope=1. Binarki z gcc wygodniej debuguje gdb, a kod w Go dlv."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0775
  program: lldb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# lldb — debugger LLVM w trybie wsadowym

LLDB robi to samo co gdb, ale ma inną składnię i inne zachowanie trybu wsadowego. Używasz go,
gdy program zbudował clang albo Rust (nazwy typów i szablony C++ czyta lepiej), albo gdy potrzebny jest
serwer DAP dla edytora. Ten plik jest mapą; szczegóły są w `references/`, a raport awarii w
`scripts/stos-awarii.sh`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lldb` → `/danaco-nexus/danaco-programs/bin/lldb`, LLDB 21.1.8 (Ubuntu LLVM) z wbudowanym Pythonem |
| powiązane polecenia | `lldb-server` (zdalny cel), `lldb-dap` (serwer DAP), `lldb-argdumper`, `lldb-instr`; `rust-lldb` to osobne polecenie Rusta |
| `ptrace_scope` | 1: `lldb -p PID` na cudzym lub niepotomnym procesie kończy się błędem „attach failed”, wymaga sudo |
| zrzuty core | apport zapisuje w `/var/lib/apport/coredump/` po `ulimit -c unlimited`; `lldb -c PLIK` je czyta |

## Wybór debuggera

| Sytuacja | Narzędzie |
|---|---|
| binarka z clang, Rust, Swift; typy C++ z szablonami | `lldb` |
| binarka z gcc, skrypty gdb już istnieją | `gdb` |
| program w Go | `dlv` |
| zdalny cel w kontenerze | `gdbserver` + `gdb`, albo `lldb-server gdbserver` + `lldb` |
| Rust ze ładnym wypisywaniem typów | `rust-lldb` |

## Zasady pracy

1. **Tryb wsadowy: `lldb -b -o polecenie … -- program argumenty < /dev/null`.** Opcja `--` oddziela
   program i jego argumenty. Bez `-b` i `< /dev/null` lldb zostaje na monicie i zjada kolejne polecenia.
2. **Po awarii działają tylko polecenia `-k`.** `-o run -o 'bt 3'` pomija `bt`, gdy program dostał
   sygnał; poprawnie jest `-o run -k 'bt 3' -k quit` (przepis 2). To najczęstsza pomyłka przy przejściu z gdb.
3. **Zawsze `timeout 60`**: program czekający na wejście albo pętla zawiesza sesję.
4. **Buduj `-g -O0`** (albo `-Og`). Z optymalizacją ramki znikają, a zmienne dają `<variable not available>`.
5. **Dołączenie do procesu wymaga sudo** przy `ptrace_scope=1`: `sudo "$(command -v lldb)" -b -p PID …`.
   Dołączenie zatrzymuje proces — uprzedź i zrób jeden szybki zrzut.

## Odpowiedniki poleceń gdb

| gdb | lldb |
|---|---|
| `run`, `bt`, `bt 10` | `run`, `bt`, `bt 10` (też `thread backtrace`) |
| `info locals`, `info args` | `frame variable` |
| `print x`, `print *p` | `expression x`, `expression *p` (skrót `p`) |
| `break f if n == 1` | `breakpoint set -n f -c "n == 1"` |
| `watch x if x < 0` | `watchpoint set variable x` + `watchpoint modify -c "x < 0"` |
| `thread apply all bt` | `thread backtrace all` |
| `frame 3` | `frame select 3` |
| `gdb -p PID` | `lldb -p PID` albo `process attach --pid PID` |
| `gdb prog core` | `lldb -c core prog` |
| `kill` | `kill` |

## Przepisy

Program próbny `assets/awaria.c` kończy się SIGSEGV (dereferencja `NULL` w rekurencji).

### Przepis 1: wersja i budowa programu próbnego

```bash przepis
lldb --version > wersja.txt
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
cat wersja.txt
test -x awaria && echo zbudowano
# oczekiwane: lldb version 21
# oczekiwane: zbudowano
```

### Przepis 2: stos po awarii wymaga opcji -k

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 lldb -b -o run -o 'bt 2' -- ./awaria 3 < /dev/null > zle.txt 2>&1
timeout 60 lldb -b -o run -k 'bt 2' -k quit -- ./awaria 3 < /dev/null > dobrze.txt 2>&1
echo "bt po -o: $(grep -c '(lldb) bt 2' zle.txt)"
echo "bt po -k: $(grep -c '(lldb) bt 2' dobrze.txt)"
grep -m1 -o 'poziom(n=0' dobrze.txt
# oczekiwane: bt po -o: 0
# oczekiwane: bt po -k: 1
# oczekiwane: poziom(n=0
```

### Przepis 3: pułapka warunkowa i zmienna w ramce

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 lldb -b -o 'breakpoint set -n poziom -c "n == 1"' -o run -o 'frame variable n' -o 'bt 2' -o kill -o quit -- ./awaria 4 < /dev/null > wynik.txt 2>&1
grep -m1 '(int) n = 1' wynik.txt
grep -m1 -o 'stop reason = breakpoint 1.1' wynik.txt
# oczekiwane: (int) n = 1
# oczekiwane: stop reason = breakpoint 1.1
```

### Przepis 4: punkt obserwacji

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/zmiana-licznika.c" -o licznik
timeout 60 lldb -b -o 'breakpoint set -n main' -o run -o 'watchpoint set variable licznik' -o 'watchpoint modify -c "licznik < 0"' -o continue -o 'bt 2' -o kill -o quit -- ./licznik < /dev/null > wynik.txt 2>&1
grep -m1 -o 'stop reason = watchpoint 1' wynik.txt
grep -m1 -o 'licznik`psuj at' wynik.txt
# oczekiwane: stop reason = watchpoint 1
# oczekiwane: licznik`psuj at
```

### Przepis 5: skrypt Pythona zwraca dane

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
cp "$SKILL_DIR/assets/stos.py" stos.py
timeout 60 lldb -b -o 'command script import stos.py' -o 'command script add -f stos.stos stos' -o run -k stos -k quit -- ./awaria 2 < /dev/null > wynik.txt 2>&1
grep -m1 '^sygnał:' wynik.txt | cut -c1-30
grep -m1 '^funkcja:' wynik.txt
# oczekiwane: sygnał: signal SIGSEGV
# oczekiwane: funkcja: poziom
```

### Przepis 6: raport skryptem paczki

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
bash "$SKILL_DIR/scripts/stos-awarii.sh" ./awaria 2 > raport.txt || echo "kod=$?"
head -n 1 raport.txt
grep -m1 -o 'frame #3: .*main(argc=2' raport.txt | cut -c1-12
# oczekiwane: kod=10
# oczekiwane: sygnał: SIGSEGV
# oczekiwane: frame #3:
```

### Przepis 7: zdalny cel przez lldb-server

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
lldb-server gdbserver "127.0.0.1:$port" -- ./awaria 2 > serwer.log 2>&1 &
serwer=$!
sleep 1
timeout 60 lldb -b -o 'target create ./awaria' -o "gdb-remote 127.0.0.1:$port" -o continue -k 'bt 2' -k quit < /dev/null > klient.txt 2>&1
kill "$serwer" 2> /dev/null || true
grep -m1 -o 'poziom(n=0' klient.txt
# oczekiwane: poziom(n=0
```

### Przepis 8: dołączenie do cudzego procesu jest zablokowane

```bash przepis
sleep 20 &
cel=$!
timeout 30 lldb -b -p "$cel" -o quit < /dev/null > blad.txt 2>&1 || true
kill "$cel"
grep -m1 -o 'ptrace_scope is 1' blad.txt
# oczekiwane: ptrace_scope is 1
```

### Przepis 9: zrzut core

```bash przepis-bez-uruchomienia
# powód: zostawia plik zrzutu w /var/lib/apport/coredump (sprząta go system), a apport ogranicza liczbę zrzutów
ulimit -c unlimited
./awaria 5
C=$(ls -t /var/lib/apport/coredump/core.*awaria* | head -n 1)
lldb -b -c "$C" -o 'bt 3' -o quit ./awaria
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `run` brak `bt` | polecenia `-o` są pomijane po sygnale | `-k 'bt'` |
| lldb wisi na `(lldb)` | brak `-b` albo stdin otwarty | `-b … -k quit < /dev/null` |
| `attach failed … ptrace_scope is 1` | zabezpieczenie jądra | `sudo "$(command -v lldb)" -b -p PID …` |
| `<variable not available>` | optymalizacja | `-O0 -g` |
| stos libc bez nazw (`___lldb_unnamed_symbol`) | brak symboli systemowych | to nie błąd; własny kod z `-g` |
| `invalid target` przy `thread backtrace` | polecenie przed `target create` albo `run` | najpierw program po `--` |
| `watchpoint` zatrzymuje po zapisie | taka jest semantyka | ramka 0 jest za instrukcją, która zapisała |
| nazwa typu Rusta nieczytelna | zwykły lldb nie ładuje wizualizatorów | `rust-lldb` |

Dalsze: `references/gdb-equivalents-and-expressions.md` (składnia), `references/python-lldb-scripts.md`
(automatyzacja), `references/remote-core-and-dap.md` (lldb-server, core, lldb-dap, rust-lldb).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/gdb-equivalents-and-expressions.md](references/gdb-equivalents-and-expressions.md) | gdy znasz polecenie gdb, a potrzebujesz zapisu lldb, albo budujesz wyrażenia i pułapki |
| [references/python-lldb-scripts.md](references/python-lldb-scripts.md) | gdy wynik debugowania ma trafić do raportu jako dane |
| [references/remote-core-and-dap.md](references/remote-core-and-dap.md) | gdy debugujesz zdalnie, czytasz plik core, używasz rust-lldb albo lldb-dap |
| [scripts/stos-awarii.sh](scripts/stos-awarii.sh) | gdy chcesz jednym poleceniem dostać raport awarii programu |
| [assets/awaria.c](assets/awaria.c) | gdy ćwiczysz diagnozę na programie z awarią rekurencji i przepełnieniem tablicy |
| [assets/zmiana-licznika.c](assets/zmiana-licznika.c) | gdy ćwiczysz punkt obserwacji |
| [assets/stos.py](assets/stos.py) | gdy potrzebujesz wzoru polecenia Pythona dla lldb |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lldb` · danaco-id-0775 · plik `SKILL.md`
