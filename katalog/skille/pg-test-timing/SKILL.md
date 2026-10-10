---
name: pg-test-timing
description: "Mierzy narzut odczytu zegara systemowego i rozkład odstępów między kolejnymi odczytami (histogram) tak, jak robi to PostgreSQL 18.6 przy EXPLAIN ANALYZE i track_io_timing; działa bez serwera, test trwa -d sekund. Używaj zawsze, gdy zlecenie brzmi: czy można włączyć track_io_timing albo track_wal_io_timing bez spowolnienia, dlaczego EXPLAIN ANALYZE pokazuje czasy dłuższe niż zapytanie bez niego, sprawdź źródło zegara w maszynie wirtualnej. Szybkość synchronizacji dysku pod WAL mierzy pg_test_fsync, przepustowość bazy pgbench."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0180
  program: pg_test_timing
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_test_timing

`pg_test_timing` (PostgreSQL 18.6) w pętli odczytuje zegar i podaje średni czas jednego odczytu
(`Per loop time including overhead`) oraz histogram odstępów w mikrosekundach. `EXPLAIN ANALYZE` odczytuje
zegar dwa razy na każdy wiersz każdego węzła planu, więc wolny zegar potrafi wielokrotnie zawyżyć zmierzony czas.

## Kiedy pg_test_timing, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| koszt odczytu zegara, decyzja o `track_io_timing` | `pg_test_timing` |
| szybkość `fsync` dysku pod WAL | `pg_test_fsync` |
| przepustowość i opóźnienia bazy | `pgbench` |
| czas zapytania bez narzutu pomiaru węzłów | `EXPLAIN (ANALYZE, TIMING OFF)` w `psql` |

## Składnia

```bash
pg_test_timing -d SEKUNDY
```

| Opcja | Znaczenie |
|---|---|
| `-d N` | czas testu w sekundach (domyślnie 3, co najmniej 1) |

## Zasady i pułapki

- Orientacyjnie: poniżej ok. 100 ns na odczyt (zegar `tsc`) narzut jest pomijalny i `track_io_timing` można
  włączyć; setki nanosekund i więcej (np. zegar `hpet`, `acpi_pm` w maszynie wirtualnej) — mierz zapytania
  z `TIMING OFF` i zostaw `track_io_timing` wyłączone.
- Histogram powinien mieć ponad 90% odczytów w przedziale poniżej 1 µs; długi ogon (ms) przy obciążonym
  serwerze to wywłaszczenia procesu, nie wada zegara.
- Liczby są w formacie locale (pod `pl_PL` przecinek: `23,59 ns`); do parsowania uruchamiaj z `LC_ALL=C`.
- Wynik dotyczy maszyny, na której działa test — mierz na serwerze bazy, nie na stacji roboczej.

## Przepisy

Pomiar narzutu z odczytem źródła zegara jądra:

```bash przepis
LC_ALL=C pg_test_timing -d 1 > wynik.txt
ns=$(awk '/Per loop time including overhead/ {print $(NF-1)}' wynik.txt)
echo "zegar: $(cat /sys/devices/system/clocksource/clocksource0/current_clocksource), narzut ${ns} ns"
awk -v n="$ns" 'BEGIN { if (n < 100) print "narzut pomijalny dla track_io_timing"; else print "narzut duzy: TIMING OFF" }'
# oczekiwane: zegar:
# oczekiwane: narzut pomijalny dla track_io_timing
```

Udział odczytów krótszych niż 1 µs z histogramu:

```bash przepis
LC_ALL=C pg_test_timing -d 1 > wynik.txt
grep -E 'Histogram of timing durations' wynik.txt
awk '$1 == 1 && $2 ~ /^[0-9.]+$/ { print ($2 > 90 ? "ponad 90% ponizej 1 us" : "mniej niz 90% ponizej 1 us"); exit }' wynik.txt
# oczekiwane: Histogram of timing durations
# oczekiwane: ponad 90% ponizej 1 us
```

Czas testu musi wynosić co najmniej sekundę; zapis pod `pl_PL` używa przecinka:

```bash przepis
{ pg_test_timing -d 0 2>&1 || true; } | grep -o 'must be in range 1'
LC_ALL=pl_PL.UTF-8 pg_test_timing -d 1 | grep -E -o 'overhead: [0-9]+,[0-9]+ ns' | sed 's/[0-9]\+,[0-9]\+/N,NN/'
# oczekiwane: must be in range 1
# oczekiwane: overhead: N,NN ns
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-test-timing` · danaco-id-0180 · plik `SKILL.md`
