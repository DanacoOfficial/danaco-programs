# Przykład 2: „kto zapisał złą wartość?” – watchpoint zamiast rr

**Objaw.** `./nadpis` → `limit uszkodzony: 80` (oczekiwano 100). Miejsce wykrycia ≠ miejsce błędu.
rr (odtwarzanie wstecz) nie działa na serwerze: `rr needs /proc/sys/kernel/perf_event_paranoid <= 3,
but it is 4`.

```bash
gcc -g -O0 pliki/nadpis.c -o nadpis
gdb -q -batch -ex 'break main' -ex run -ex 'watch -l cfg.limit' -ex continue -ex 'bt 3' -ex 'print i' ./nadpis
```
**Wynik:** `Hardware watchpoint 2: -location cfg.limit`, `Old value = 100 / New value = 80`,
`wczytaj_progi (n=8) at nadpis.c:4`, `$1 = 8`.
**Przyczyna:** pętla `for (i = 0; i <= n; i++)` przy `progi[8]` zapisuje `progi[8]`, czyli pole
`limit` leżące tuż za tablicą. **Poprawka:** `i < n` + `assert(n <= 8)`. Watchpoint sprzętowy nie
spowalnia programu – działa także dla długich przebiegów (do 4 adresów naraz na x86).
