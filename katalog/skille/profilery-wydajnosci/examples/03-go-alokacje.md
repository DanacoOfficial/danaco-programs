# Przykład 3: Go – raport CSV i 1,79 GB alokacji na operację

```bash
bash scripts/profil-go.sh pliki/go-csv 'BenchmarkCSV$' $TMPDIR/pprof     # wersja przed (raport_przed.go.txt)
```
Przed: `BenchmarkCSV-8  4  274322038 ns/op  1787871574 B/op  65334 allocs/op`;
pprof CPU: `runtime.memmove` 30,9% flat, dalej `madvise`, `scanObject` (GC);
alokacje: 9,93 GB w `raport.CSV`. Przyczyna: `s += …` kopiuje cały dotychczasowy napis przy
każdym dopisaniu (O(n²) bajtów) + `fmt.Sprintf` na każdą liczbę.

Po (`pliki/go-csv/raport.go`): `strings.Builder` z `Grow`, `strconv.AppendFloat` do wspólnego bufora:
`BenchmarkCSV-8  2790  644744 ns/op  163888 B/op  1 allocs/op` → **425× szybciej, 10 900× mniej
pamięci, 1 alokacja**. Test `rowne_test.go` potwierdza identyczny wynik z `fmt.Sprintf("%.2f")`
(sprawdzone: `ok raport`).
Uwaga z pomiaru: bez `GOMAXPROCS=8` benchmark działał na 32 rdzeniach (`BenchmarkCSV-32`) – na
serwerze współdzielonym wyniki skaczą; skrypt ustawia 8.
