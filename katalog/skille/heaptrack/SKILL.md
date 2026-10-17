---
name: heaptrack
description: "heaptrack 1.5.0 śledzi każdą alokację sterty programu C, C++, Rusta czy Go z cgo (malloc, new, realloc, free) ze stosem wywołań i liczy wycieki, szczyt zużycia, najczęstsze i tymczasowe alokacje; heaptrack_print daje raport tekstowy, porównanie dwóch przebiegów (-d), tłumienia wycieków, histogram rozmiarów i foldowane stosy. Używaj zawsze, gdy pada „wyciek pamięci w programie C/C++”, „dlaczego program zużywa tyle RAM”, „gdzie jest szczyt pamięci”, „czy poprawka usunęła wyciek”, „za dużo małych alokacji”. Błędy dostępu do pamięci to valgrind, Python memray, JVM asprof."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0729
  program: heaptrack
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.5.0"
---

# heaptrack

Profiler sterty: przez `LD_PRELOAD` przechwytuje funkcje alokacji uruchomionego programu, zapisuje
stos każdego wywołania do skompresowanego pliku `.zst`, a `heaptrack_print` liczy z niego wycieki,
szczyty i najczęstsze miejsca alokacji. Program działa niemal z pełną prędkością, w odróżnieniu od
`valgrind`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `heaptrack` → `/danaco-nexus/danaco-programs/bin/heaptrack` |
| wersja | `heaptrack 1.5.0` |
| alias | `heaptrack_print` — analiza tekstowa pliku `.zst` |
| GUI | `heaptrack_gui` nie jest zainstalowany; `heaptrack --analyze plik.zst` drukuje ten sam raport co `heaptrack_print` |
| jądro | `ptrace_scope=1` — `heaptrack -p PID` (dołączenie do działającego procesu) nie działa |

Kiedy co innego: błędy dostępu (przepełnienie, użycie po zwolnieniu, niezainicjalizowana pamięć) —
`valgrind --tool=memcheck` albo `clang -fsanitize=address`; profil CPU — `valgrind --tool=callgrind`;
pamięć Pythona — `memray`; JVM — `asprof -e alloc`; sam szczyt RSS całego procesu — `/usr/bin/time -v`.

## Zasady pracy

1. Kompiluj z `-g`, inaczej stosy pokazują adresy zamiast funkcji i wierszy.
2. Uruchamiaj program od początku pod `heaptrack` — dołączanie `-p` blokuje `ptrace_scope=1`.
3. Podawaj `-o nazwa`: plik trafi do `nazwa.zst` w bieżącym katalogu (domyślnie
   `heaptrack.<program>.<PID>.zst`). Uruchamiaj w `$TMPDIR` albo katalogu projektu.
4. Szczegóły wycieków wymagają `heaptrack_print -l 1` — domyślnie raport pokazuje tylko szczyty,
   najczęstsze i tymczasowe alokacje, a wyciek widać jedynie w sumie `total memory leaked`.
5. Poprawkę potwierdzaj porównaniem dwóch przebiegów `heaptrack_print -d przed.zst po.zst`.
6. Wycieki bibliotek, których nie poprawisz, wycisz plikiem tłumień (`leak:funkcja`), zamiast
   ignorować całą sumę.

## Przepisy

### Wyciek ze stosem wywołań

```bash przepis
gcc -g -O0 -o wyciek "$SKILL_DIR/assets/wyciek.c"
heaptrack -o przed ./wyciek 2>&1 | grep -E 'leaked allocations'
heaptrack_print -l 1 przed.zst | grep -A3 'MEMORY LEAKS'
# oczekiwane: leaked allocations:
# oczekiwane: 342.02K leaked over 1000 calls from
# oczekiwane: bufor
```

334 z 1000 buforów po 1024 B nie trafia do `free()` — `heaptrack` liczy to jako 334 wycieki,
a `-l 1` wskazuje funkcję `bufor` i wiersz `wyciek.c`.

### Podsumowanie i szczyt zużycia

```bash przepis
gcc -g -O0 -o wyciek "$SKILL_DIR/assets/wyciek.c"
heaptrack -o hp ./wyciek > /dev/null 2>&1
heaptrack_print hp.zst | grep -E 'peak heap memory consumption|total memory leaked'
heaptrack_print -a 0 -T 0 -n 1 hp.zst | grep -A1 'PEAK MEMORY CONSUMERS' | tail -1
# oczekiwane: peak heap memory consumption: 8.80M
# oczekiwane: total memory leaked: 342.02K
# oczekiwane: 8.39M peak memory consumed over 1 calls from
```

`-p`, `-a`, `-T`, `-l` włączają albo wyłączają sekcje (szczyty, najczęstsze, tymczasowe, wycieki);
`-n` ogranicza liczbę pozycji.

### Potwierdzenie poprawki porównaniem przebiegów

```bash przepis
gcc -g -O0 -o wyciek "$SKILL_DIR/assets/wyciek.c"
heaptrack -o przed ./wyciek > /dev/null 2>&1
heaptrack -o po ./wyciek napraw > /dev/null 2>&1
heaptrack_print po.zst | grep 'total memory leaked'
heaptrack_print -d przed.zst po.zst | grep 'total memory leaked'
# oczekiwane: total memory leaked: 0B
# oczekiwane: total memory leaked: -342.02K
```

Ujemna suma w trybie `-d` to pamięć, która przestała wyciekać — gotowa kontrola „czy poprawka działa”.

### Tłumienia, histogram i foldowane stosy

```bash przepis
gcc -g -O0 -o wyciek "$SKILL_DIR/assets/wyciek.c"
heaptrack -o hp ./wyciek > /dev/null 2>&1
echo 'leak:bufor' > tlumienia.txt
heaptrack_print --suppressions tlumienia.txt hp.zst | grep -E 'total memory leaked|suppressed leaks'
heaptrack_print -H histogram.tsv -F stosy.txt hp.zst > /dev/null
head -1 histogram.tsv
grep 'bufor' stosy.txt
# oczekiwane: total memory leaked: 0B
# oczekiwane: suppressed leaks: 342.02K
# oczekiwane: 1024	1000
# oczekiwane: main (wyciek.c);bufor (wyciek.c); 1000
```

Histogram (`rozmiar<TAB>liczba`) ujawnia lawinę drobnych alokacji. Foldowane stosy przyjmują
generatory wykresów płomieniowych; `--flamegraph-cost-type leaked|peak|temporary` zmienia miarę.

### Dołączenie do działającego procesu

```bash przepis-bez-uruchomienia
# powód: ptrace_scope=1 na serwerze — kończy się „Cannot runtime-attach, you need to set /proc/sys/kernel/yama/ptrace_scope to 0”
heaptrack -p "$(pgrep -f serwer-c)"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| raport bez sekcji `MEMORY LEAKS` | `-l` domyślnie wyłączone | `heaptrack_print -l 1` |
| adresy `0x7b12…` zamiast funkcji | brak symboli | `-g`; biblioteki systemowe bez symboli zostają adresami |
| `Cannot runtime-attach` | `ptrace_scope=1` | uruchom program pod `heaptrack` |
| `heaptrack_gui: nie znaleziono polecenia` | GUI niezainstalowane | `heaptrack_print`, `heaptrack --analyze` |
| suma wycieku z bibliotek systemowych | pamięć zwalniana przez system przy wyjściu | plik tłumień `leak:funkcja` |
| plik `-M` odrzucany przez `ms_print` (`missing 'cmd' line`) | niepełny format massif | analizuj `heaptrack_print` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/wyciek.c` | gdy potrzebujesz programu C z przewidywalnym wyciekiem (334 × 1024 B) i dużym szczytem do sprawdzenia raportu albo kontroli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `heaptrack` · danaco-id-0729 · plik `SKILL.md`
