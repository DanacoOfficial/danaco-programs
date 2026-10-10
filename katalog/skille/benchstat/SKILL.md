---
name: benchstat
description: "Statystycznie porównuje wyniki go test -bench (benchstat z golang.org/x/perf): mediana, przedział ufności i p-wartość dla czasu, B/op i allocs/op, znak ~ przy różnicy w granicach szumu, porównanie plików przed i po albo wariantów z jednego pliku (-col /klucz), filtr benchmarków, etykiety kolumn. Używaj zawsze, gdy trzeba ocenić, czy zmiana przyspieszyła albo spowolniła kod Go, przy regresji wydajności w benchmarku, przy raporcie wydajności do przeglądu kodu i przy wyborze szybszego wariantu implementacji. Przyczynę wolnego kodu pokazuje pprof, nie benchstat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0641
  program: benchstat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "golang.org/x/perf v0.0.0-20260929162123-406019bb8b68"
---

# benchstat — statystyczne porównanie benchmarków Go

Pojedynczy wynik benchmarku zawiera szum (obciążenie serwera, planista, pamięć podręczna). benchstat bierze
wiele powtórzeń z każdego pliku, liczy medianę i przedział, a test Manna-Whitneya mówi, czy różnica jest
istotna. Wniosek „przyspieszyło o 12%” bez p-wartości nie jest wnioskiem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `benchstat` → `/danaco-nexus/danaco-programs/bin/benchstat` |
| wersja | `golang.org/x/perf v0.0.0-20260929162123-406019bb8b68` |
| kod wyjścia | **0 także przy braku pliku** (`open …: no such file or directory` na stderr) — w skryptach sprawdzaj pliki sam |
| obciążenie | serwer współdzielony: wyniki mają większy rozrzut; zbieraj `-count=10` i oba przebiegi tuż po sobie |

## Kiedy benchstat, a kiedy inny program

| Zadanie | Program |
|---|---|
| czy różnica przed/po jest istotna | **benchstat** |
| zebranie pomiarów | `go test -run '^$' -bench . -benchmem -count=10` |
| gdzie kod traci czas lub alokuje | `pprof` |
| pomiar całego polecenia z zewnątrz | `hyperfine` |

## Opcje

| Opcja | Działanie |
|---|---|
| `etykieta=plik` | nazwa kolumny zamiast ścieżki pliku (`przed=a.txt po=b.txt`) |
| `-col /klucz` | kolumny według klucza podbenchmarku (`BenchmarkX/metoda=plus`) — porównanie wariantów z jednego pliku |
| `-row`, `-table` | podział na wiersze i tabele (domyślnie `.fullname`, `.config`) |
| `-filter 'zapytanie'` | tylko pasujące benchmarki, np. `.name:Suma`, `/metoda:plus` |
| `-alpha 0.01` | próg istotności (domyślnie 0.05) |
| `-confidence 0.99` | poziom przedziału (domyślnie 0.95) |
| `-ignore klucze` | pomija różnice w kluczach konfiguracji (np. `cpu`, `goos`) |
| `-format csv` | CSV; ostrzeżenia na stderr |

## Czytanie wyniku

```
       │    przed     │                 po                  │
       │    sec/op    │   sec/op     vs base                │
Suma-8   1202.5n ± 1%   901.5n ± 0%  -25.03% (p=0.000 n=10)
```

- `1202.5n ± 1%` — mediana i połowa przedziału ufności względem mediany.
- `-25.03%` — zmiana względem pierwszej kolumny (bazy); ujemna przy `sec/op` to przyspieszenie.
- `~` zamiast procentu — różnica w granicach szumu (p ≥ alpha); nie raportuj jej jako zmiany.
- `n=10` — liczba próbek; przy n < 4 benchstat nie poda istotności.
- Z `-benchmem` dochodzą tabele `B/op` i `allocs/op`.

## Przepisy

### Porównanie dwóch plików z etykietami

```bash przepis
benchstat przed="$SKILL_DIR/assets/przed.txt" po="$SKILL_DIR/assets/po.txt" | tail -3
# oczekiwane: │    przed     │                 po                  │
# oczekiwane: Suma-8   1202.5n ± 1%   901.5n ± 0%  -25.03% (p=0.000 n=10)
```

Pliki w `assets/` są sztuczne (do ćwiczeń); wiersze zaczynające się od `#` benchstat pomija.

### Brak różnicy i brak pliku

```bash przepis
benchstat a="$SKILL_DIR/assets/przed.txt" b="$SKILL_DIR/assets/przed.txt" | tail -1 | grep -o '~ (p=1.000 n=10)'
benchstat nie-ma.txt "$SKILL_DIR/assets/po.txt" 2>&1 | head -1
echo "kod=$?"
# oczekiwane: ~ (p=1.000 n=10)
# oczekiwane: open nie-ma.txt: no such file or directory
# oczekiwane: kod=0
```

Kod 0 przy braku pliku oznacza, że skrypt CI musi sam sprawdzić `test -s przed.txt`.

### Warianty z jednego pliku (-col)

```bash przepis
{ echo 'pkg: przyklad'
  for i in 1 2 3 4 5 6; do
    echo "BenchmarkSklej/metoda=plus-8 1000 $((5000+i*10)) ns/op 4096 B/op 20 allocs/op"
    echo "BenchmarkSklej/metoda=builder-8 1000 $((1200+i*5)) ns/op 512 B/op 3 allocs/op"
  done; } > wyniki.txt
benchstat -col /metoda wyniki.txt | grep -E 'Sklej-8' | head -2
# oczekiwane: -75.82% (p=0.002 n=6)
# oczekiwane: -87.50% (p=0.002 n=6)
```

Podbenchmarki `b.Run("metoda=plus", …)` dają klucz `/metoda`; jeden przebieg `go test` porównuje wtedy
warianty bez przełączania gałęzi.

### Pomiar na prawdziwym benchmarku

```bash przepis
# limit: 300
cp -r "$SKILL_DIR/assets/modul-probny" modul
(cd modul && GOMAXPROCS=4 go test -run '^$' -bench . -benchmem -count 5 ./domena) > przed.txt
(cd modul && GOMAXPROCS=4 go test -run '^$' -bench . -benchmem -count 5 ./domena) > po.txt
grep -c '^BenchmarkSuma' przed.txt
benchstat przed.txt po.txt | grep -c 'n=5'
# oczekiwane: 5
# oczekiwane: 3
```

Dwa przebiegi tego samego kodu zwykle dają `~`. Jeśli wychodzi „istotna” różnica, serwer był obciążony —
powtórz pomiar, zanim cokolwiek ogłosisz.

## Zasady rzetelnego porównania

- Ten sam `-count` (co najmniej 10 przy wnioskach), te same benchmarki, ta sama wersja Go w obu przebiegach.
- Oba przebiegi tuż po sobie, z `GOMAXPROCS` ustawionym tak samo; na współdzielonym serwerze najlepiej
  przeplatane (`-count 1` w pętli na zmianę dla obu wersji, wyniki dopisywane do dwóch plików).
- Zmiana kodu między przebiegami jedyną zmianą: bez aktualizacji zależności i innych flag.
- W raporcie podaj tabelę benchstat, polecenie pomiaru, `go version` i liczbę powtórzeń.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `~` mimo widocznej różnicy średnich | za mało próbek albo duży rozrzut | `-count 10` lub więcej, spokojniejszy moment |
| „istotna” różnica dla identycznego kodu | obciążenie serwera między przebiegami | przebiegi przeplatane, powtórzenie |
| benchmark bez pary | inna lista benchmarków w plikach | ten sam `-bench` w obu przebiegach |
| kolumny nazwane długimi ścieżkami | brak etykiet | `przed=plik po=plik` |
| tabele rozbite na kilka | różne `cpu`, `goos` w plikach | `-ignore cpu` albo pomiar na tej samej maszynie |
| skrypt nie zauważył braku pliku | kod wyjścia 0 | `test -s plik` przed porównaniem |

## Pliki paczki

- `assets/przed.txt`, `assets/po.txt` — sztuczne wyniki `BenchmarkSuma` (10 próbek) do ćwiczeń i przepisów.
- `assets/modul-probny/go.mod`, `assets/modul-probny/domena/suma.go`, `assets/modul-probny/domena/suma_test.go` — moduł Go z funkcją `Suma` i benchmarkiem; kopiuj go do prawdziwego pomiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `benchstat` · danaco-id-0641 · plik `SKILL.md`
