---
skill: benchstat
danaco-id: danaco-id-0641
program: benchstat
plik: references/raport-wydajnosci-i-powiazania.md
temat: "benchstat: raport wydajności przed i po zmianie, bramka regresji w CI, dane próbne paczki, powiązania z go test, pprof, goda i mockery"
---

# Raport wydajności i powiązania benchstat

**Kiedy czytać ten plik.** Sięgnij po niego, gdy przygotowujesz raport wydajności dla zmiany, chcesz wykrywać regresje w CI albo szukasz powiązanych narzędzi Go. Fakty z rejestru (zweryfikowano 2026-10-02); dane próbne paczki to wejścia sztuczne, utworzone do przepisów.

## Dane próbne paczki

| Plik | Zawartość |
|---|---|
| `assets/przed.txt` | dziesięć pomiarów benchmarku `BenchmarkSuma` z wartościami około 1200 ns/op, w formacie wyjścia `go test -bench` |
| `assets/po.txt` | dziesięć pomiarów tego samego benchmarku z wartościami około 900 ns/op |
| `assets/modul-probny` | mały moduł Go z benchmarkiem `BenchmarkSuma` w pakiecie `domena` |

Pliki `przed.txt` i `po.txt` są danymi wejściowymi do ćwiczenia programu, a nie wynikiem prawdziwego pomiaru. Prawdziwe pomiary zbieraj poleceniem `go test -bench`.

## Raport wydajności dla zmiany

1. Zbierz `przed.txt` na gałęzi bazowej (`go test -bench=. -count=10 ./pakiet`).
2. Zastosuj zmianę i zbierz `po.txt` tym samym poleceniem na tej samej maszynie.
3. Uruchom `benchstat przed.txt po.txt`.
4. Wklej wynik do opisu zmiany: mediany, przedziały i p-wartości.
5. Opisz zmiany istotne i zaznacz benchmarki bez istotnej różnicy.

## Regresje w CI

- Zapisuj wynik benchmarków z gałęzi głównej jako plik odniesienia.
- Dla zmiany zbieraj `po.txt` i porównuj z plikiem odniesienia.
- Pomiary w CI bywają niestabilne, więc używaj stałego `count` i traktuj wynik jako sygnał do przeglądu, a nie automatyczne odrzucenie.

## Treść raportu wydajności

Raport dla zmiany powinien zawierać:

1. Polecenie, którym zebrano pomiary, z wartością `count`.
2. Wersję Go oraz opis maszyny, na której mierzono.
3. Wynik `benchstat` w całości, bez edycji liczb.
4. Wniosek: które benchmarki zmieniły się istotnie, a które mieszczą się w szumie.
5. Pliki `przed.txt` i `po.txt` jako dane źródłowe do późniejszego porównania.
6. Informację, czy pomiary zebrano na maszynie bez dodatkowego obciążenia.

## Powiązane narzędzia

| Narzędzie | Zastosowanie |
|---|---|
| `go test -bench` | zbieranie pomiarów |
| `pprof` | profilowanie: dlaczego kod jest wolny |
| `goda` | graf i waga zależności pakietów Go |
| `mockery` | atrapy interfejsów Go do testów |
| `gotestsum` | uruchamianie testów z czytelnym raportem |

## Sprawdzenie raportu przed publikacją

- Liczby w raporcie pochodzą wprost z wyniku `benchstat`, bez zaokrągleń własnych.
- Oba pliki pomiarów zachowano obok raportu.
- Wniosek nie przypisuje przyczyny zmianie, dopóki profilowanie jej nie potwierdzi.
- Benchmarki bez istotnej różnicy wymieniono w raporcie, żeby czytelnik wiedział, że zostały sprawdzone.

## Miejsce zapisu

Pliki pomiarów i raporty zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `benchstat` · danaco-id-0641 · plik `references/raport-wydajnosci-i-powiazania.md`
