---
name: profilery-wydajnosci
description: "Pakiet kompetencji wydajności kodu: metoda (cel w liczbach, linia bazowa, badanie skalowania O(n)/O(n²), profil, prawo Amdahla, pomiar przed/po z niepewnością) i profilery na serwerze – py-spy, scalene i memray (Python, CPU na linie i pamięć), V8 --cpu-prof i 0x (Node.js, także serwer pod obciążeniem autocannon), pprof (Go, CPU i alokacje z benchmarków), perf przez sudo i valgrind callgrind (natywne), hyperfine; gotowe skrypty z czytelną tabelą SELF/TOTAL w terminalu, porównaniem czasów z testem istotności i kontrolą identyczności wyniku oraz dopasowaniem wykładnika złożoności. Sięgaj po ten skill przy „dlaczego to jest wolne”, „co zjada CPU”, „zrób flame graph”, „profil linia po linii”, „gdzie program alokuje pamięć”, „czy ta optymalizacja coś dała”, „jak to się skaluje dla większych danych”, „serwer nie wyrabia pod obciążeniem”, przed optymalizacją kodu klienta i gdy trzeba dowieść liczbami, który fragment warto przepisać."
license: >
  0x — MIT. scalene — Apache-2.0. py-spy — MIT. memray — Apache-2.0. hyperfine — MIT/Apache-2.0.
  Go pprof — BSD-3-Clause. valgrind — GPL-2.0. perf — GPL-2.0.
---

# Profilery wydajności – pakiet inżyniera wydajności

## Kiedy i po co

Gdy program działa poprawnie, ale za wolno albo zużywa za dużo pamięci – i trzeba wiedzieć GDZIE
oraz udowodnić liczbami, że poprawka pomogła. Zawieszenia i błędy – skill `debugowanie`;
obciążenie API z progami – skill `k6`; budżety wydajności stron – `lhci`.

## Model mentalny specjalisty

1. **Mierz, zanim zmienisz** – intuicja o „wolnym miejscu” myli się regularnie (Node: 19% czasu
   w strzałce w `find`, a nie w formatowaniu kwot).
2. **Skalowanie przed profilem** – wykładnik ≈ 2 to błąd algorytmu; mikrooptymalizacje go nie naprawią.
3. **Amdahl** – całość przyspieszy najwyżej 1/(1−udział); zaczynaj od góry tabeli SELF/TOTAL.
4. **Alokacje to czas** – GC i kopiowanie (`memmove`, `scanObject`) wysoko w profilu = profil pamięci.
5. **Wynik musi być ten sam** – suma kontrolna wyjścia / test równoważności przy każdej optymalizacji.
6. **Różnica bez niepewności nie jest wynikiem** – serwer współdzielony szumi; przyspieszenie z
   przedziałem 95% i testem istotności.

## Uruchamianie i ograniczenia serwera

py-spy, scalene, memray, 0x, autocannon, k6, hyperfine, go (`. /etc/profile.d/51-danaco-cache.sh`),
pprof, valgrind, heaptrack – w PATH. `ptrace_scope=1`: py-spy `--pid` tylko przez
`sudo /danaco-nexus/danaco-programs/bin/py-spy`; profilując od startu (`py-spy record -- …`) sudo zbędne.
`perf_event_paranoid=4`: `perf`/`samply` tylko `sudo /usr/bin/perf` (albo callgrind bez sudo).
Ciężkie pomiary: `nice`, `GOMAXPROCS=8`, porty serwerów testowych z puli zadania na 127.0.0.1.
Szczegóły: `references/narzedzia.md`.

## Przepisy

### A. „Jest wolne” – pełna pętla (dowolny język)
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/profilery-wydajnosci/scripts
bash $S/skalowanie.sh "python3 raport.py" "4000 8000 16000 32000"     # program czyta $N
bash $S/profil-python.sh wyn --scalene --memray -- python3 raport.py   # albo profil-node.sh / profil-go.sh
# … zmiana w kodzie …
bash $S/porownaj-czasy.sh "python3 raport.py" "python3 raport_nowy.py" 15 2
```
Decyzje: wykładnik ≥ 1,7 → zmień algorytm/strukturę danych; SELF skupiony w jednej linii → ta
linia; dużo GC/alokacji → profil pamięci; dużo `(idle)` → I/O, nie CPU. Przykład:
`examples/01-python-kwadratowy.md` (10,8×, wykładnik 1,89 → ~liniowy).

### B. Python
`profil-python.sh` (py-spy → tabela SELF/TOTAL + `flame.svg` + speedscope; `--scalene` – linie
z podziałem Python/natywny/system; `--memray` – szczyt i największe alokacje). Pojedynczy profil
z pliku: `python3 scripts/top-folded.py p.folded --filtr moj_modul`.

### C. Node.js – skrypt i serwer
```bash
bash $S/profil-node.sh wyn --0x -- node skrypt.js
node --cpu-prof --cpu-prof-dir=srv serwer.js & autocannon -c 10 -d 5 http://127.0.0.1:PORT/; kill -INT %1
python3 $S/top-cpuprofile.py srv/*.cpuprofile
```
Serwer musi obsłużyć SIGINT wyjściem (`process.exit`), inaczej profil się nie zapisze.
`examples/02-node-i-serwer.md`.

### D. Go
```bash
bash $S/profil-go.sh ./pakiet 'BenchmarkX$' $TMPDIR/pprof
```
ns/op, B/op, allocs/op + pprof CPU (flat/cum) i alokacje. `examples/03-go-alokacje.md` (425×).

### E. Natywne (C/C++/Rust)
`sudo /usr/bin/perf record -o $TMPDIR/perf.data -g ./prog` lub bez sudo
`valgrind --tool=callgrind … && callgrind_annotate`; Rust: `cargo-flamegraph` (perf – sudo).

## Kryteria jakości efektu

| Kryterium | Próg / dowód |
|---|---|
| cel | zapisany w liczbach przed pracą (czas, rps, p95, pamięć) |
| profil | ≥ kilkaset próbek; wniosek z SELF/TOTAL, nie z intuicji |
| złożoność | wykładnik zmierzony dla ≥ 4 rozmiarów, prognoza dla danych produkcyjnych |
| poprawność | identyczne wyjście (sha256) / test równoważności zielony |
| efekt | przyspieszenie z przedziałem 95%, t Welcha > 3; rozrzut < 10% |
| pamięć | szczyt i alokacje przed/po (memray, `-benchmem`) |
| raport | „przed → po (×), co zmieniono, co dalej wg Amdahla” |

## Lista kontrolna

- [ ] Cel i linia bazowa zapisane; dane testowe reprezentatywne (rozmiar jak w produkcji).
- [ ] Skalowanie zmierzone; profil z dostateczną liczbą próbek.
- [ ] Jedna zmiana naraz; wynik identyczny.
- [ ] Pomiar przed/po z niepewnością; ograniczone wątki (8) i `nice` przy ciężkich pomiarach.
- [ ] Serwery testowe zatrzymane (po PID), pliki 0x/perf.data/profilów usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

`debugowanie` (gdy „wolno” okazuje się zawieszeniem), `k6`/`autocannon` (obciążenie + profil),
`lhci` (wydajność stron), `ast-grep` (ten sam antywzorzec – `x in lista` w pętli, `s +=` – w całym
kodzie), `testy-mutacyjne-i-pokrycie`/`vitest`/`pytest` (testy równoważności), `hyperfine`.

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| metoda, statystyka, czytanie flame graph, Amdahl | `references/metoda.md` |
| polecenia narzędzi, ograniczenia serwera, zmierzone wyjścia | `references/narzedzia.md` |
| typowe gorące punkty i naprawy z liczbami | `references/wzorce-optymalizacji.md` |
| coś nie działa | `references/bledy.md` |
| skalowanie | `scripts/skalowanie.sh` |
| porównanie przed/po | `scripts/porownaj-czasy.sh` |
| Python / Node / Go | `scripts/profil-python.sh`, `scripts/profil-node.sh` + `top-cpuprofile.py`, `scripts/profil-go.sh` |
| tabela z profilu folded (py-spy, perf) | `scripts/top-folded.py` |
| przykłady z kodem przed/po | `examples/01…03`, `examples/pliki/` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 02.10.2026.
