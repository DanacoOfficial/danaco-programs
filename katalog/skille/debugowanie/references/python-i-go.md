# Python i Go – narzędzia i przepisy

## Python

```bash
py-spy dump --pid PID [--locals]        # stos teraz (ptrace: potomek albo sudo z pełną ścieżką)
py-spy top --pid PID
py-spy record -o $TMPDIR/p.svg -- python skrypt.py        # jako rodzic – działa bez sudo
py-spy record -f speedscope -o $TMPDIR/p.json -- python -m pytest -k wolny -p no:cacheprovider
python -X faulthandler skrypt.py        # stos przy segfaulcie w rozszerzeniu C
python -m pdb -c continue skrypt.py     # post-mortem po wyjątku
pytest --pdb -x -p no:cacheprovider; pytest --trace -k nazwa
memray run -o $TMPDIR/m.bin skrypt.py && memray flamegraph $TMPDIR/m.bin
```
`py-spy dump -- python …` NIE istnieje (tylko `--pid`); dla nowego procesu: `record`.
Przykłady sprawdzone (`scripts/zrzut-stosu.sh`): zakleszczenie dwóch `threading.Lock` – oba wątki
`przelew (zakleszczenie.py:6)`, `idle`, CPU 0%; pętla sha256 – `szukaj (petla.py:5)`, `active+gil`,
CPU 102%. Ten sam stos dwa razy nie znaczy jeszcze „zawieszony” – rozstrzyga zużycie CPU.
`PYTHONPYCACHEPREFIX=$TMPDIR/pycache` – bez `__pycache__` w projekcie.

## Go

```bash
. /etc/profile.d/51-danaco-cache.sh
dlv debug ./cmd/serwer -- -port 8080; dlv test ./pakiet -- -test.run '^TestX$'; dlv exec ./prog; dlv core ./prog core
go test -race -count=1 ./...           # każde zgłoszenie DATA RACE to prawdziwy błąd
go test -run TestX -count=500 ./pakiet
GOTRACEBACK=all ./prog                  # wszystkie gorutyny przy panice; =crash – zrzut pamięci
```
Sesja dlv: `break pakiet.F`, `condition 1 i == 17`, `goroutines -t`, `goroutine N`, `stack`, `locals`,
`trace pakiet.F`. Wsadowo: `dlv attach PID --init plik_polecen --allow-non-terminal-interactive`
(tak robi `zrzut-stosu.sh`; wyjście zawiera kody kolorów ANSI – skrypt je usuwa).
Zakleszczenie mutexów (sprawdzone): gorutyny w `sync.(*Mutex).Lock` z `main.przelew` – wzajemne
czekanie. Wyciek gorutyn: tysiące w `chan send` tej samej funkcji – nadawca bez odbiorcy
(kanał buforowany 1 albo `select` z `ctx.Done()`); test: `goleak` / `runtime.NumGoroutine()`.
Wyścig (sprawdzone): `suma += len(s)` w gorutynach – 96/100 porażek, `-race` wskazał
`licznik.go:13–14`; po `atomic.Int64` 0/300 i `-race` czyste.

## Testy – izolacja

| Język | Jeden test | Debugger | Szczegóły |
|---|---|---|---|
| Python | `pytest -k nazwa -p no:cacheprovider` | `--pdb`, `--trace` | `-vv --showlocals` |
| Go | `go test -run '^TestX$' -count=1` | `dlv test` | `-v` |
| Rust | `cargo nextest run nazwa` | `rust-gdb target/debug/deps/…` | `--no-capture`, `RUST_BACKTRACE=1` |
| TS | `vitest run -t 'nazwa'` | `node --inspect-brk …` | `--reporter=verbose` |

Przechodzi sam, pada w zestawie → stan współdzielony / kolejność; zawęź połową zestawu.
