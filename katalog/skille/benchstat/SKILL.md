---
name: benchstat
description: "benchstat (golang.org/x/perf): statystycznie porównuje wyniki go test -bench z dwóch przebiegów (przed i po zmianie), liczy medianę, przedział i p-wartość, żeby odróżnić realną zmianę wydajności od szumu pomiaru. Sięgaj po benchstat przy „czy zmiana przyspieszyła kod Go”, „porównanie benchmarków Go z p-wartością”, „regresja wydajności w benchmarku Go”. Jeden pomiar nie wystarcza: zbieraj go test -bench=. -count=10 do przed.txt i po.txt na nieobciążonej maszynie, z tym samym count i tymi samymi benchmarkami, potem benchstat przed.txt po.txt. Przyczynę wolnego kodu wskaże pprof, nie benchstat; atrapy interfejsów generuje mockery, graf zależności pakietów goda."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program benchstat (golang.org/x/perf): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0641
  program: benchstat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "golang.org/x/perf v0.0.0-20260929162123-406019bb8b68"
---

# benchstat — statystyczne porównanie benchmarków Go

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`benchstat` porównuje statystycznie wyniki `go test -bench` z dwóch zestawów pomiarów.
Liczy medianę i przedział oraz p-wartość między zestawami.
Dzięki temu odróżnisz realną zmianę wydajności od szumu pomiaru.

Jeden pomiar benchmarku nie wystarcza do wniosku.
`benchstat` wymaga wielu powtórzeń (`-count`) w każdym z dwóch plików.

Program należy do rodziny pracy nad dużymi bazami kodu Go.
Pozostałe programy rodziny to `goda` i `mockery`.

### Kiedy użyć `benchstat`

- czy zmiana przyspieszyła kod Go (przed i po);
- porównanie benchmarków Go z p-wartością;
- raport wydajności dla zmiany;
- wykrywanie regresji wydajności w benchmarku Go.

### Kiedy nie używać

- Pojedynczy, niestabilny pomiar: najpierw zbierz powtórzenia.
- Szukanie przyczyny wolnego kodu: `pprof`.
- Pomiar całego programu z zewnątrz: narzędzia wydajnościowe spoza Go.
- Benchmarki innych języków: osobne narzędzia.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| profilowanie kodu Go | `pprof` | pokazuje, gdzie kod traci czas |
| zbieranie pomiarów | `go test -bench` | źródło plików dla `benchstat` |
| graf zależności pakietów Go | `goda` | druga część rodziny |
| atrapy interfejsów Go | `mockery` | trzecia część rodziny |
| testy z raportem | `gotestsum` | uruchamianie testów |
| graf wywołań funkcji | `go-callvis` | inny poziom niż pakiety |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/benchstat` |
| Wersja | golang.org/x/perf v0.0.0-20260929162123-406019bb8b68 |
| Opis w rejestrze | `danaco-id-0641`, dział `kod` |
| Dane próbne paczki | `/danaco-nexus/danaco-programs/katalog/skille/benchstat/assets` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Czyta pliki z wynikami `go test -bench` i wypisuje porównanie na standardowe wyjście.
- Pliki pomiarów zapisuj w katalogu projektu lub w `$TMPDIR`.
- Pomiary zbieraj na maszynie bez dodatkowego obciążenia.

## 4. Opcje i wzorce wywołań

```
benchstat PRZED.txt PO.txt
```

| Element | Znaczenie |
|---|---|
| `PRZED.txt` | wynik `go test -bench` sprzed zmiany |
| `PO.txt` | wynik `go test -bench` po zmianie |
| `-h` | pomoc programu |

Zbieranie pomiarów: `go test -bench=. -count=10 ./pakiet > plik.txt`.
Interpretację wyniku opisuje `references/pomiary-i-interpretacja.md`.
Raport i powiązania: `references/raport-wydajnosci-i-powiazania.md`.

### Wzorce wywołań

Zebranie pomiarów przed zmianą:

```
go test -bench=. -count=10 ./... > przed.txt
```

Zebranie pomiarów po zmianie:

```
go test -bench=. -count=10 ./... > po.txt
```

Porównanie:

```
benchstat przed.txt po.txt
```

### Czytanie wyniku

| Element | Znaczenie |
|---|---|
| mediana z każdego pliku | typowa wartość benchmarku |
| przedział | rozrzut pomiarów |
| p-wartość | ocena, czy różnica jest istotna |
| tylda zamiast zmiany procentowej | różnica nieistotna, w granicach szumu |

## 5. Zasady pracy

- **Wiele powtórzeń.** `-count=10` w obu przebiegach.
- **Ten sam `count`.** Porównywalna liczba próbek.
- **Te same benchmarki.** Benchmark tylko w jednym pliku nie ma pary.
- **Wolna maszyna.** Obciążenie fałszuje wynik.
- **Ta sama wersja Go.** Zmiana kompilatora zmienia wydajność.
- **Wniosek z p-wartości.** Mała p-wartość oznacza różnicę istotną.
- **Przyczyna to praca dla profilera.** `pprof` pokaże, gdzie kod traci czas.
- **Pliki w projekcie.** Katalog domowy jest zamknięty do zapisu.

### Jak działa program

1. Program wczytuje oba pliki z wynikami `go test -bench`.
2. Grupuje pomiary według benchmarków.
3. Dla każdego benchmarku liczy medianę, przedział i p-wartość.
4. Wypisuje tabelę porównania.

### Warunki rzetelnego porównania

| Warunek | Powód |
|---|---|
| maszyna bez dodatkowego obciążenia | obciążenie fałszuje wynik |
| ten sam `count` | porównywalna liczba próbek |
| te same benchmarki | para do porównania |
| ta sama wersja Go | wpływ kompilatora |

## 6. Przepisy

Przepisy używają danych próbnych paczki (`assets/przed.txt`, `assets/po.txt`) i małego modułu Go (`assets/modul-probny`).
Dane próbne są wejściami sztucznymi, a nie prawdziwym pomiarem.

### 6.1. Próba działania z rejestru

```bash przepis
benchstat -h > /dev/null 2>&1 && echo benchstat-dziala
# oczekiwane: benchstat-dziala
```

### 6.2. Porównanie zawiera p-wartość

```bash przepis
benchstat /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/przed.txt /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/po.txt 2>&1 | awk '/p=/ {print "jest-p-wartosc"; exit}'
# oczekiwane: jest-p-wartosc
```

### 6.3. Porównanie wymienia benchmark

```bash przepis
benchstat /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/przed.txt /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/po.txt 2>&1 | awk '/Suma/ {print "benchmark-porownany"; exit}'
# oczekiwane: benchmark-porownany
```

### 6.4. Plik porównany ze sobą nie daje istotnej różnicy

```bash przepis
benchstat /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/przed.txt /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/przed.txt 2>&1 | awk '/~/ {print "brak-roznicy"; exit}'
# oczekiwane: brak-roznicy
```

### 6.5. Kod wyjścia porównania

```bash przepis
benchstat /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/przed.txt /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/po.txt > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 0
```

### 6.6. Brak pliku kończy się błędem

```bash przepis
benchstat nie-ma-takiego-pliku.txt /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/po.txt > /dev/null 2>&1 || echo blad-oczekiwany
# oczekiwane: blad-oczekiwany
```

### 6.7. Zebranie pomiarów benchmarku

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/modul-probny modul
(cd modul && go test -bench=. -count=5 ./domena) 2>&1 | awk '/^BenchmarkSuma/ {n++} END {print "pomiarow: " n}'
# oczekiwane: pomiarow: 5
```

### 6.8. Porównanie dwóch zebranych przebiegów

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/benchstat/assets/modul-probny modul
(cd modul && go test -bench=. -count=5 ./domena) > przed.txt 2>&1
(cd modul && go test -bench=. -count=5 ./domena) > po.txt 2>&1
benchstat przed.txt po.txt 2>&1 | awk '/p=/ {print "jest-p-wartosc"; exit}'
# oczekiwane: jest-p-wartosc
```

### 6.9. Porównanie na prawdziwym repozytorium

```bash przepis-bez-uruchomienia
# powód: wymaga repozytorium Go z benchmarkami i dwóch wersji kodu do porównania
go test -bench=. -count=10 ./... > przed.txt
go test -bench=. -count=10 ./... > po.txt
benchstat przed.txt po.txt
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik zmienia się między uruchomieniami | maszyna pod obciążeniem | powtórz na wolnej maszynie |
| brak p-wartości lub szeroki przedział | zbyt mało powtórzeń | zwiększ `count` |
| benchmark bez pary w porównaniu | inna lista benchmarków | porównuj te same benchmarki |
| wniosek z jednego pomiaru | brak powtórzeń | `-count=10` |
| porównanie różnych wersji Go | zmieniony toolchain | ta sama wersja w obu przebiegach |
| błąd odczytu pliku | zła ścieżka | popraw ścieżkę |
| plik z innym formatem | to nie jest wynik `go test -bench` | zbierz pomiary poleceniem `go test -bench` |
| mała zmiana uznana za regresję | różnica w granicach szumu | sprawdź p-wartość i przedział |

## 8. Weryfikacja wyniku

- Oba pliki powstały tym samym poleceniem i z tym samym `count`.
- Pomiary zebrano na maszynie bez dodatkowego obciążenia.
- Wynik zawiera p-wartość dla każdego benchmarku.
- Zmiany bez istotnej różnicy są oznaczone tyldą.
- Wniosek opiera się na p-wartości i przedziale, a nie na pojedynczej wartości.
- Wersja Go jest taka sama w obu przebiegach.
- Pliki pomiarów leżą w katalogu projektu lub w `$TMPDIR`.
- Raport zawiera wynik porównania.

## 9. Licencja programu

`benchstat` pochodzi z pakietu `golang.org/x/perf` i jest udostępniany na licencji BSD-3-Clause.
Licencja zezwala na dowolne użycie, w tym komercyjne.

Program nie zawiera modeli ani danych z osobną licencją.
Pomiary opisują kod projektu, więc dziedziczą jego poufność.

## 10. Procedury krok po kroku

### 10.1. Czy zmiana przyspieszyła kod

1. Zbierz pomiary przed zmianą: `go test -bench=. -count=10 ./pakiet > przed.txt`.
2. Zastosuj zmianę.
3. Zbierz pomiary po zmianie tym samym poleceniem do `po.txt`.
4. Uruchom `benchstat przed.txt po.txt`.
5. Odczytaj p-wartość i przedział dla każdego benchmarku.

### 10.2. Raport wydajności dla zmiany

1. Wykonaj procedurę 10.1.
2. Wklej wynik do opisu zmiany.
3. Opisz zmiany istotne i benchmarki bez istotnej różnicy.
4. Zapisz wersję Go i warunki pomiaru.

### 10.3. Wykrywanie regresji

1. Zapisz pomiary z gałęzi głównej jako plik odniesienia.
2. Zbierz pomiary dla zmiany.
3. Porównaj z plikiem odniesienia.
4. Zmianę z istotnym pogorszeniem przejrzyj przed scaleniem.

### 10.4. Wynik niestabilny

1. Sprawdź obciążenie maszyny.
2. Zwiększ `count`.
3. Powtórz oba przebiegi.
4. Jeśli przedział nadal jest szeroki, uruchom pomiar na innej maszynie.

### 10.5. Szukanie przyczyny

1. Potwierdź regresję poleceniem `benchstat`.
2. Uruchom profilowanie `pprof` dla wolnego benchmarku.
3. Zlokalizuj funkcję, która traci czas.
4. Popraw kod i powtórz porównanie.

### 10.6. Porównanie kilku wariantów

1. Zbierz pomiary dla każdego wariantu do osobnego pliku.
2. Porównuj warianty parami.
3. Wybierz wariant z istotną poprawą.
4. Zapisz wybór w opisie zmiany.

### 10.7. Ćwiczenie na danych próbnych

1. Uruchom `benchstat assets/przed.txt assets/po.txt`.
2. Odczytaj p-wartość i różnicę.
3. Porównaj `przed.txt` samo ze sobą i zobacz tyldę.

### 10.8. Kontrola przed oddaniem

1. Sprawdź, czy oba pliki pochodzą z tego samego polecenia.
2. Sprawdź p-wartości i przedziały.
3. Zapisz parametry w raporcie dostawy.

### 10.9. Sprzątanie

1. Usuń pliki pomiarów próbnych poleceniem `rm`.
2. Zostaw plik odniesienia, jeśli jest używany w CI.

### 10.10. Zebranie pomiarów dla jednego pakietu

1. Przejdź do korzenia modułu Go.
2. Uruchom `go test -bench=. -count=10 ./pakiet > przed.txt`.
3. Sprawdź, że plik zawiera dziesięć wierszy dla każdego benchmarku.
4. Powtórz to samo polecenie po zmianie, zapisując wynik do `po.txt`.
5. Porównaj pliki poleceniem `benchstat`.

### 10.11. Filtrowanie benchmarków

1. Ogranicz uruchomienie do wybranego benchmarku opcją `-bench=NazwaBenchmarku`.
2. Zachowaj w obu przebiegach ten sam wzorzec.
3. Sprawdź, że oba pliki zawierają ten sam benchmark.
4. Porównaj pliki poleceniem `benchstat`.

### 10.12. Porównanie przed i po scaleniu gałęzi

1. Zbierz pomiary na gałęzi głównej przed scaleniem.
2. Scal zmianę.
3. Zbierz pomiary na gałęzi głównej po scaleniu.
4. Porównaj pliki i zapisz wynik w opisie wydania.

### 10.13. Wynik do dokumentacji projektu

1. Zapisz wynik `benchstat` do pliku tekstowego w katalogu dokumentacji.
2. Dodaj wersję Go, opis maszyny i polecenie, którym zebrano pomiary.
3. Dołącz pliki `przed.txt` i `po.txt` jako dane źródłowe.
4. Przy kolejnej zmianie porównaj nowe pomiary z tym zapisem.

### 10.14. Odrzucenie zmiany z pogorszeniem

1. Odczytaj p-wartość i przedział dla pogorszonego benchmarku.
2. Zweryfikuj wynik drugim zestawem pomiarów.
3. Jeśli pogorszenie jest istotne, uruchom `pprof` i popraw kod.
4. Powtórz porównanie po poprawce.

### 10.15. Sprawdzenie warunków pomiaru

1. Sprawdź, czy na maszynie nie działają inne zadania.
2. Zapisz wersję Go (`go version`).
3. Zapisz wartość `count` i polecenie pomiaru.
4. Dołącz te informacje do raportu wydajności.
5. Powtórz pomiar, jeśli warunki się zmieniły.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| benchmark | test wydajności w pakiecie Go |
| `-count` | liczba powtórzeń benchmarku |
| mediana | środkowa wartość pomiarów |
| przedział | rozrzut pomiarów |
| p-wartość | miara istotności różnicy |
| szum | losowa zmienność pomiarów |
| regresja | pogorszenie wydajności po zmianie |
| profilowanie | szukanie, gdzie kod traci czas |
| `ns/op` | czas jednej operacji w nanosekundach |
| tylda | znak braku istotnej różnicy |

## 12. Najczęstsze pytania

**Do czego służy `benchstat`?**
Do statystycznego porównania wyników `go test -bench` z dwóch przebiegów.

**Dlaczego jeden pomiar nie wystarcza?**
Wynik zawiera szum. Potrzebne są powtórzenia.

**Ile powtórzeń zebrać?**
W przykładach rejestru używa się `-count=10`.

**Co oznacza p-wartość?**
Ocenę, czy różnica między przebiegami jest istotna.

**Co oznacza tylda w wyniku?**
Różnicę nieistotną, w granicach szumu.

**Czy wynik zależy od obciążenia maszyny?**
Tak. Obciążenie fałszuje pomiary.

**Czy mogę porównać różne benchmarki?**
Nie. Porównuj te same benchmarki w obu plikach.

**Czy `benchstat` wskaże, dlaczego kod jest wolny?**
Nie. Do tego służy `pprof`.

**Skąd wziąć pliki wejściowe?**
Z poleceń `go test -bench=. -count=10`.

**Czy dane próbne paczki to prawdziwy pomiar?**
Nie. To sztuczne wejścia do ćwiczeń.

**Gdzie zapisać pliki?**
W katalogu projektu lub w `$TMPDIR`.

**Czy program wymaga sieci?**
Nie.

## 13. Lista kontrolna przed oddaniem

- [ ] Oba pliki zebrano tym samym poleceniem i z tym samym `count`.
- [ ] Maszyna nie była obciążona.
- [ ] Wersja Go była taka sama.
- [ ] Wynik zawiera p-wartości.
- [ ] Wniosek opiera się na p-wartości i przedziale.
- [ ] Raport zawiera wynik porównania.
- [ ] Pliki pomiarów leżą w projekcie lub w `$TMPDIR`.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pomiary-i-interpretacja.md](references/pomiary-i-interpretacja.md) | gdy zbierasz pomiary albo interpretujesz medianę, przedział i p-wartość |
| [references/raport-wydajnosci-i-powiazania.md](references/raport-wydajnosci-i-powiazania.md) | gdy przygotowujesz raport wydajności, bramkę regresji lub szukasz powiązanych narzędzi |
| [assets/przed.txt](assets/przed.txt) | dane próbne: pomiary przed zmianą |
| [assets/po.txt](assets/po.txt) | dane próbne: pomiary po zmianie |
| [assets/modul-probny/go.mod](assets/modul-probny/go.mod) | moduł próbny z benchmarkiem |
| [assets/modul-probny/domena/suma.go](assets/modul-probny/domena/suma.go) | funkcja mierzona w benchmarku |
| [assets/modul-probny/domena/suma_test.go](assets/modul-probny/domena/suma_test.go) | benchmark `BenchmarkSuma` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `benchstat` · danaco-id-0641 · plik `SKILL.md`
