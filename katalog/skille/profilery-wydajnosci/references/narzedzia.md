# Narzędzia profilowania na serwerze (sprawdzone 02.10.2026)

| Język / cel | Narzędzie | Polecenie | Uwagi |
|---|---|---|---|
| Python CPU | py-spy 0.4.2 | `py-spy record -r 200 -f raw -o p.folded -- python skrypt.py` → `scripts/top-folded.py` | bez zmian kodu, mały narzut; jako rodzic działa bez sudo (ptrace_scope=1); `--pid` – sudo z pełną ścieżką |
| Python linie | scalene 2.3.0 | `scalene run -o p.json skrypt.py` → `scalene view --cli --reduced p.json` | podział Python/natywny/system na linie; narzut ~2–5×; ZAWSZE podkomenda `run`/`view` |
| Python pamięć | memray 1.20 | `memray run -q -f -o m.bin skrypt.py` → `memray stats m.bin`, `memray flamegraph m.bin` | szczyt, największe alokacje z linią |
| Node CPU | V8 | `node --cpu-prof --cpu-prof-dir=K skrypt.js` → `scripts/top-cpuprofile.py` | `.cpuprofile` do DevTools/speedscope |
| Node flame graph | 0x 6.0.0 | `0x --output-dir wyn -- node skrypt.js` | zostawia surowe logi V8 (MB) obok `flamegraph.html` – sprzątaj; `--kernel-tracing` wymaga sudo |
| Node serwer | V8 + autocannon | `node --cpu-prof … serwer.js &` → `autocannon -c 10 -d 5 URL` → `kill -INT` | serwer musi wyjść przez `process.exit` na SIGINT, inaczej profil się nie zapisze |
| Go | pprof | `go test -bench X -benchmem -cpuprofile c.prof -memprofile m.prof` → `go tool pprof -top` | `scripts/profil-go.sh`; `-http=127.0.0.1:PORT` interaktywnie |
| natywne | perf | `sudo /usr/bin/perf record -o $TMPDIR/perf.data -g ./prog` → `sudo /usr/bin/perf report -i … --stdio` | **bez sudo nie działa** (perf_event_paranoid=4; sprawdzone: z sudo działa, plik należy do root – `sudo chown`); samply też korzysta z perf |
| natywne bez sudo | valgrind callgrind | `valgrind --tool=callgrind --callgrind-out-file=$TMPDIR/cg.out ./prog` → `callgrind_annotate cg.out` | liczniki instrukcji z linią źródła (sprawdzone: `280,000,012 (99.94%) hot.c:f`), spowolnienie 20–50× |
| natywna pamięć | heaptrack | `heaptrack ./prog` → `heaptrack_print plik` | alokacje C/C++ |
| czas poleceń | hyperfine 1.20 | `scripts/porownaj-czasy.sh`, `scripts/skalowanie.sh` | `-N` bez powłoki dla krótkich poleceń |
| obciążenie HTTP | autocannon, k6 | skill `k6` (progi jako bramka) | |

## Zmierzone przykłady wyjścia

- py-spy na `raport.py` (0,24 s): `95.0% unikalne (raport.py:8)` – linia `if r["email"] not in widziane`.
- scalene: linia 9 – 35% Python + 37% native; podsumowanie `unikalne: 45% Python, 39% native`.
- memray: szczyt 4,5 MB; `suma_kwot:raport.py:14 -> 171.007MB` alokacji łącznie.
- V8 `--cpu-prof` na `ceny.js`: SELF `wycen ceny.js:5` 63,4%, `(anonimowa) ceny.js:7` 19,0%,
  `formatuj ceny.js:10` 11,3%.
- serwer Node pod autocannon (10 połączeń, 5 s): ~809 żądań/s, opóźnienie średnio 11,8 ms; profil:
  `Hash` 23,5%, GC 23,2%, `digest` 13,9% – synchroniczne haszowanie blokuje pętlę zdarzeń.
- pprof Go (`s += …`): `runtime.memmove` 30,9% flat; alokacje 9,93 GB w `raport.CSV`.
