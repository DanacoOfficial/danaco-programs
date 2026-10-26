---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/profil-i-raport.md
temat: "perf record -g i perf report: częstotliwość, tryby stosów (ramka, DWARF), czas własny i łączny, czytanie raportu od najgorętszej ścieżki"
---

# Profil i raport: `perf record` i `perf report`

## Kiedy czytać ten plik

Gdy pomiar wskazał procesor albo pamięć i potrzebujesz funkcji. Tu są decyzje, które model zwykle
podejmuje źle: tryb stosów, rodzaj czasu w raporcie i interpretacja raportu z samych adresów.

## Nagranie

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
bash "$SKILL_DIR/scripts/profil.sh" "$TMPDIR/k4-profil" -- ./program argumenty
bash "$SKILL_DIR/scripts/profil.sh" -d "$TMPDIR/k4-profil" -- ./program argumenty
```

Skrypt nagrywa (`sudo perf record -F 999 -g`), czyta raporty, oddaje plik kontu i buduje
`stosy.folded`. `-d` przełącza na stosy DWARF. Ręcznie: `sudo perf record -F 999 -g -o perf.data -- ./program`.

## Częstotliwość: 999 Hz, krótkie programy 4999 Hz

Program na 50 ms przy 999 Hz daje 50 próbek, czyli szum. Reguła: co najmniej 300 próbek, inaczej
podnieś `-F` (4999) albo wydłuż obciążenie. Próba Pythona `szybki` (43 ms) dała 128 próbek i
profil bezwartościowy; wolny wariant (1,4 s) przy 4999 Hz dał 7197 próbek.

## Tryb stosów: ramka (`-g`) czy DWARF

| Tryb | Rozmiar `perf.data` (próba 0,6 s) | Kiedy |
|---|---|---|
| `-g` (wskaźnik ramki) | 88 KB | kod zbudowany z `-fno-omit-frame-pointer`, Go, Python z `-X perf`, Node z `--perf-basic-prof` |
| `--call-graph dwarf,16384` | 9 MB | kod bez wskaźnika ramki; **także wtedy, gdy liść jest w bibliotece** |

Liść bez ramki ukrywa swojego wołającego. Próba w C: funkcja `suma_kolumnami` pod `-g` miała stos
`suma_kolumnami → [libc] → __libc_start_main` bez `main`; pod DWARF pełny `suma_kolumnami → main`.
Próba w Rust: pod `-g` 99,7% czasu to adresy w `libc.so.6` pod samym `main`, a pod DWARF
`przetworz_wolno → Vec::remove → copy → [libc]`. To jedna przyczyna (memmove w libc bez ramki)
i jedno lekarstwo: gdy najgorętszy liść jest w bibliotece systemowej, nagraj ponownie z `-d`.

## Raport: własny czy łączny

```bash
sudo perf report -i perf.data --stdio --no-children --percent-limit 1 -g none --sort dso,sym   # własny
sudo perf report -i perf.data --stdio --children --percent-limit 5 -g none --sort sym           # łączny
```

- **Własny** (`--no-children`): czas w samej funkcji. Wskazuje liść: gdzie procesor naprawdę stoi.
- **Łączny** (`--children`): funkcja razem z tym, co woła. Wskazuje **twoją** funkcję wysoko w stosie.
  `main` i `_start` mają zawsze 100% — pomijaj je.
- Najgorętszą ścieżkę czytasz od góry łącznego: pierwsza funkcja z twojego kodu, której udział łączny
  jest duży, a własny mały, jest miejscem poprawki; liść z dużym własnym mówi, co robi się wewnątrz.
  Przykład Pythona: `py::unikalne_klienci` 98,5% łącznie (twoja funkcja), `PyUnicode_RichCompare`
  48,7% własnego (liść: porównania napisów wywołane przez `in` na liście).

## Odczyt, gdy raport jest zły

| Co widzisz | Znaczy | Naprawa |
|---|---|---|
| tylko `0x000000000020bf83` w `python3.14` lub `libc.so.6` | binarka bez symboli lub libc bez wewnętrznych symboli | sortuj `dso,sym`; nazwę podaje wołający: nagraj `-d` |
| `[k] 0xffffffff…` | jądro; `kptr_restrict=2` ukrywa nazwy nawet przed rootem | nie wnioskuj z jądra; sprawdź udział `[k]` jako sumę czasu w jądrze |
| `[unknown]` w wielu poziomach stosu | urwany stos | `-d` |
| funkcji nie ma, a kod ją wołał | wstawienie funkcji (inline) | `#[inline(never)]` w Rust, `-fno-inline` w C na czas profilu |
| `[perf-PID.map]` zamiast `py::` | mapa symboli nieczytelna dla konta | `sudo perf report` (plik jeszcze roota) |
| `File perf.data not owned by current user or root` | niezgodność właściciela | do raportu przez `sudo` plik musi należeć do roota; po `chown` czytaj bez sudo |
| `wolny` wariant ma 0 próbek | program zakończył się zanim perf zaczął, albo błąd uruchomienia | `perf-record.txt` w katalogu wyników |

## Adnotacja instrukcji

`sudo perf annotate -i perf.data --stdio -s suma_kolumnami` pokazuje, na której instrukcji zbierają się
próbki. Dla pętli z chybieniami pamięci próbki ustawiają się na pierwszej instrukcji po załadowaniu
(`movslq (%rax),%rcx`), to potwierdza, że czas to oczekiwanie na dane, a nie arytmetyka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/profil-i-raport.md`
