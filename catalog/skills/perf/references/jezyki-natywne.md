---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/jezyki-natywne.md
temat: "C, Go i Rust w perf: flagi budowania z symbolami i ramkami, wstawianie funkcji, symbole bibliotek, ślady z prób"
---

# Języki natywne: C, Go, Rust

## Kiedy czytać ten plik

Gdy profil programu skompilowanego jest nieczytelny (adresy, brak twojej funkcji, urwane stosy) albo
zanim zbudujesz binarkę do profilowania.

## Zasada: osobna kompilacja do profilu, ta sama optymalizacja co w produkcji

Profil `-O0` mierzy inny program (nie ma wstawiania funkcji, pętle są inaczej zbudowane). Zmieniasz
tylko symbole i ramki, optymalizację zostawiasz.

| Język | Polecenie (sprawdzone 11.10.2026) | Co daje |
|---|---|---|
| C | `gcc -O1 -g -fno-omit-frame-pointer -fno-inline -o macierz macierz.c` | symbole, ramka, osobne funkcje |
| Rust | `rustc --edition 2024 -O -g -C force-frame-pointers=yes -o kolejka kolejka.rs` | symbole i ramka; `cargo`: `RUSTFLAGS="-C force-frame-pointers=yes" cargo build --release` z `debug = 1` w profilu |
| Go | `go build -o sklejanie sklejanie.go` | działa od razu: Go zawsze trzyma wskaźnik ramki, symbole są w binarce |

Nie używaj `-s -w` (Go) ani `strip`: usuwają symbole.

## Czego flagi nie naprawiają

- **Funkcja-liść bez ramki** (pętla w C, `memmove` w libc): pod `-g` zniknie jej bezpośredni wołający.
  GCC 15 nie zakłada ramki w liściu nawet z `-fno-omit-frame-pointer -mno-omit-leaf-frame-pointer`
  (sprawdzone na `suma_kolumnami`: brak `push %rbp`). Rozwiązanie: `profil.sh -d` (DWARF).
- **Wstawiona funkcja** (inline): Rust z `-O` wstawił `przetworz_wolno` do `main`, więc w profilu jej
  nie było. `#[inline(never)]` na podejrzanych funkcjach na czas profilu, w C `-fno-inline`.
- **libc bez symboli wewnętrznych**: najgorętsze adresy `libc.so.6 0x1b0c2f` to wariant `memmove`.
  Samych adresów nie interpretuj; pod DWARF wołający podaje przyczynę (tu `Vec::remove` w pętli).

## Ślady z prób

| Program | Co pokazał profil | Poprawka | Zysk (task-clock lub czas) |
|---|---|---|---|
| C: suma macierzy po kolumnach | `suma_kolumnami` 93% własnego | pętle zamienione miejscami (po wierszach) | 575 → 68 ms procesora, 8,5x |
| Rust: `Vec::remove(0)` w pętli | `przetworz_wolno → remove → copy → memmove` 99,6% | `VecDeque::pop_front` | 4,2 s → poniżej 10 ms (300 tys. elementów) |
| Go: `s += fmt.Sprintf` w pętli | `concatstring2` 52% łącznie, `memmove` 24% własnego, `bgsweep` 44% łącznie (GC) | `strings.Builder` | 7,9 s → 0,02 s (60 tys. pozycji) |

Go: profil pokazuje, że koszt rośnie kwadratowo: każde `+=` kopiuje cały dotychczasowy napis, a stare
kopie obciążają zbieranie nieużytków. Do pamięci i GC Go służy dalej `pprof`; `perf` odpowiada na pytanie,
które funkcje zjadają procesor, łącznie z funkcjami środowiska uruchomieniowego.

## Cache-miss w praktyce

Program `macierz` czyta tablicę 4096x4096 liczb całkowitych (64 MB) kolumnami: każdy odczyt trafia w
inną linię pamięci podręcznej. Pomiar: IPC 0,33, 116 chybień na 1000 instrukcji, 101 mln chybień.
Po zamianie pętli (ta sama liczba instrukcji, 875 → 854 mln) IPC 2,78, chybień 1,1 na 1000, 0,9 mln
chybień. Rozpoznanie: **instrukcje bez zmian, cykle ośmiokrotnie mniejsze** — zysk pochodzi wyłącznie z
pamięci. Dowód tego rodzaju zawsze podaj z liczbą instrukcji obok cykli.

Kod źródłowy wszystkich prób: `assets/obciazenia/`; budowa: `scripts/zbuduj-obciazenia.sh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/jezyki-natywne.md`
