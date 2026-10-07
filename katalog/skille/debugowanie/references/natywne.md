# C, C++, Rust – gdb, lldb, valgrind, sanitizery, watchpointy

## gdb wsadowo (najczęstsze)

```bash
gdb -q -batch -ex run -ex 'bt full' --args ./prog arg1          # stos przy awarii
gdb -q -batch -ex 'break plik.c:42 if i == 17' -ex run -ex 'info locals' --args ./prog
lldb -b -o run -o bt -- ./prog arg1
```
Polecenia: `break`, `watch`/`watch -l` (sprzętowy, adres), `bt`, `frame N`, `p/x`, `next/step/finish`,
`info threads`, `thread apply all bt`, `catch throw` (C++), `set pagination off`.
Rust: `rust-gdb`, `break rust_panic`, `RUST_BACKTRACE=1`. Kompilacja do debugowania: `-g -O0`.

## Zamiast rr: watchpoint przy ponownym uruchomieniu

rr nie działa na tym serwerze (perf_event_paranoid=4). Dla błędów deterministycznych to samo
pytanie „kto zapisał tę wartość?” rozwiązuje watchpoint od startu:
```bash
gdb -q -batch -ex 'break main' -ex run -ex 'watch -l cfg.limit' -ex continue -ex 'bt 3' -ex 'print i' ./nadpis
```
Sprawdzone (`examples/02-…`): `Old value = 100, New value = 80` w `wczytaj_progi (n=8) at nadpis.c:4`,
`i = 8` – pętla `i <= n` pisała poza tablicę `progi[8]` w pole `limit`. Objaw („limit uszkodzony: 80”)
był w innym miejscu programu.

## valgrind i ASan – błędy, które NIE powodują awarii

Off-by-one przy `malloc(strlen+1+strlen)` (brak miejsca na `'\0'`) – program kończy się „koniec”,
kod 0, gdb: `exited normally`. valgrind: `Invalid write of size 1 … pelne (bufor.c:8) … 0 bytes after
a block of size 29 alloc'd`; ASan: `heap-buffer-overflow … in pelne bufor.c:8:5`. Błąd pamięci
musi wykryć instrument – testy funkcjonalne go nie złapią. `scripts/awaria-natywna.sh` robi wszystkie
trzy kroki.

```bash
valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./prog
valgrind --tool=helgrind ./prog                      # wyścigi pthread
valgrind --tool=massif --massif-out-file=$TMPDIR/m.out ./prog && ms_print $TMPDIR/m.out
clang -g -O1 -fno-omit-frame-pointer -fsanitize=address,undefined prog.c -o prog
ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer) ./prog
clang -g -O1 -fsanitize=thread prog.c -o prog        # wyścigi
cargo miri test                                      # UB w unsafe Rust
```
Czytanie valgrind: `Invalid read/write of size N` + stos; `N bytes after a block of size M` –
przekroczenie; `uninitialised value` + `--track-origins=yes` – skąd; `definitely lost` – wyciek.
valgrind spowalnia 10–50×, ASan ~2×.

## Zawieszenie wątków

`scripts/zrzut-stosu.sh PID` → gdb `thread apply all bt`. Przykład (`zawis.c`): dwa wątki
w `pthread_mutex_lock` (`w1` czeka na `b`, `w2` na `a`), CPU 0% → zakleszczenie; poprawka: stała
kolejność blokad.

## Zrzuty pamięci

`core_pattern` → apport. `gcore PID` zapisuje zrzut działającego procesu (ptrace); `gdb ./prog core`.
