# Debugowanie na tym serwerze – ograniczenia i jak je obejść (sprawdzone 02.10.2026)

| Ustawienie | Wartość | Skutek | Co robić |
|---|---|---|---|
| `kernel.yama.ptrace_scope` | 1 | podłączenie (`gdb -p`, `py-spy dump --pid`, `dlv attach`) tylko do procesów POTOMNYCH; do innych: py-spy `Permission Denied`, gdb `ptrace: Niewłaściwy ioctl dla urządzenia` | uruchamiaj program pod narzędziem od startu (`gdb --args`, `py-spy record -- python …`, `dlv exec`); konto admin: `sudo -n` z PEŁNĄ ścieżką (`sudo /danaco-nexus/danaco-programs/bin/py-spy …` – sudo nie widzi PATH `/danaco-nexus/danaco-programs/bin`) – `scripts/zrzut-stosu.sh` robi to sam |
| `kernel.perf_event_paranoid` | 4 | **rr nie działa**: `rr needs /proc/sys/kernel/perf_event_paranoid <= 3, but it is 4`; `perf` bez sudo ograniczony | zamiast „cofania” rr: sprzętowy watchpoint w gdb (`watch -l`) przy ponownym uruchomieniu – `references/natywne.md`; zmiana ustawienia to decyzja właściciela |
| `kernel.core_pattern` | `|/usr/share/apport/apport …` | zrzuty pamięci przechwytuje apport (nie plik `core` w katalogu) | analizuj awarię od razu pod gdb; zrzut z działającego procesu: `gcore PID` (wymaga ptrace) |
| katalog domowy | zamknięty do zapisu | narzędzia piszące do `~` (rr, historia gdb) dostają `Permission denied` | `_RR_TRACE_DIR=$TMPDIR/rr`, `set history filename $TMPDIR/gdb_history`, wyniki do `$TMPDIR` |
| `go` | wymaga zmiennych cache | „GOCACHE is not defined” w sesjach bez profilu | `. /etc/profile.d/51-danaco-cache.sh && go …` |
| ASan bez symbolizera | – | stos ASan to same adresy | `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)` (`/danaco-nexus/danaco-programs/bin/llvm-symbolizer`, LLVM 21) |

Wersje: gdb 17.1, lldb 21.1.8, dlv (Delve), py-spy 0.4.2, rr 5.9.0 (niedziałające), valgrind 3.26.0,
clang 21 (sanitizery), go, cargo/rustc, memray, heaptrack.

## Uwaga na „nieszkodliwe” sygnały

- **Go: `kill -QUIT PID` drukuje stosy wszystkich gorutyn i KOŃCZY proces** (sprawdzone: kod 2,
  7 gorutyn na stderr). Na produkcji zamiast tego: `dlv attach` (`zrzut-stosu.sh`) albo endpoint
  `net/http/pprof` `/debug/pprof/goroutine?debug=2`.
- `gdb -p` zatrzymuje proces na czas zrzutu (milisekundy–sekundy); `py-spy dump` – nie zatrzymuje
  (domyślnie krótko wstrzymuje przy odczycie; `--nonblocking` całkiem bez pauzy).
