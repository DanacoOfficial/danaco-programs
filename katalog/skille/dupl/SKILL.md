---
name: dupl
description: "Wykrywa powielony kod w projektach Go (dupl 1.1.0): porównuje drzewa składni, więc znajduje klony różniące się nazwami zmiennych i literałami, raportuje zakresy wierszy w tekście, w formacie maszynowym -plumbing albo jako raport HTML, czyta listę plików ze stdin. Używaj zawsze, gdy zlecenie dotyczy duplikacji w kodzie Go: przegląd jakości przed scaleniem, kontrola w CI, wyszukiwanie funkcji do wydzielenia, dług techniczny, także gdy użytkownik pisze tylko „czy ten kod się powtarza” albo „znajdź skopiowane funkcje”. Kod wyjścia jest zawsze 0, nawet gdy są klony, więc kontrolę trzeba liczyć na wierszach wyniku. Powtórzenia w innych językach znajduje jscpd, a ogólną jakość kodu golangci-lint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-1270"
  program: "dupl"
  dziedzina: "kod"
  plik: "SKILL.md"
  wersja-programu: "1.1.0"
---

# dupl — klony kodu w Go

`dupl` buduje drzewa składni plików Go i szuka w nich powtarzających się sekwencji tokenów. Nazwy
zmiennych i funkcji nie mają znaczenia, liczy się kształt kodu, więc znajduje klony po kopiuj-wklej-zmień
nazwy. Dla Go jest pierwszym wyborem; wynik dotyczy wyłącznie plików `.go`.

## Kiedy `dupl`, a kiedy inny program

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| powielone funkcje i bloki w Go | `dupl` | porównanie struktury, nie tekstu |
| powtórzenia w innych językach lub mieszanych repozytoriach | `jscpd` | działa na tokenach wielu języków |
| ogólne zgłoszenia jakości Go (błędy, styl, złożoność) | `golangci-lint` | `dupl` jest tylko jednym z jego linterów |
| kontrola w CI na liczbę klonów | `dupl -plumbing` i liczenie wierszy | kod wyjścia `dupl` nie zależy od wyniku |
| formatowanie i importy | `gofmt`, `goimports` | `dupl` nie zmienia plików |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dupl` → `/danaco-nexus/danaco-programs/bin/dupl` → `kod/narzedzia/dupl/dupl` |
| wersja | `dupl` v1.1.0 zbudowany ze źródeł (`github.com/mibk/dupl@v1.1.0`, Go 1.26.0) |
| tryb | CPU, tylko odczyt plików, bez okna |
| wejście | pliki lub katalogi; katalog jest przeszukiwany rekurencyjnie po `*.go`; plik podany wprost jest użyty bez względu na rozszerzenie |

## Opcje

| Opcja | Działanie |
|---|---|
| `-t`, `-threshold N` | minimalna długość klonu w tokenach (domyślnie 100) |
| `-plumbing` | wiersze `plik:od-do: duplicate of plik:od-do`, łatwe do przetwarzania |
| `-html` | pełny raport HTML z fragmentami kodu na stdout |
| `-files` | nazwy plików ze stdin, po jednej w wierszu |
| `-vendor` | uwzględnij katalogi `vendor` (domyślnie pomijane) |
| `-v`, `-verbose` | pokazuje etapy pracy na stderr |

Bez ścieżki przeszukuje bieżący katalog.

## Zasady

1. **Próg dobieraj do rozmiaru klonu.** Domyślne 100 tokenów to kilkanaście wierszy złożonego kodu; dwie
   9-wierszowe funkcje z pętlą i warunkiem mają około 30–39 tokenów i wychodzą dopiero przy `-t 30`
   (przy `-t 40` raport jest pusty). Zacznij od 100, zejdź do 50–60 przy przeglądzie, nie schodź poniżej 30
   w projekcie z dużą ilością powtarzalnego kodu (testy tabelaryczne).
2. **Kod wyjścia to 0 także przy klonach.** Raport pustych i niepustych wyników kończy się tym samym kodem;
   kontrolę zbuduj na liczbie wierszy z `-plumbing` (skrypt `scripts/kontrola-klonow.sh`).
3. **Pliki testowe są analizowane.** `*_test.go` wchodzą do wyniku i potrafią zdominować go powtarzalnymi
   przypadkami testów. Do przeglądu produkcyjnego wyłącz je listą plików ze stdin
   (`find … -not -name '*_test.go' | dupl -files`).
4. **Plik z błędem składni jest pomijany.** `dupl` wypisuje błąd na stderr i kontynuuje z kodem 0; sprawdź stderr,
   zanim uznasz wynik za pełny.
5. **Para jest raportowana z obu stron** w trybie `-plumbing`, a w trybie tekstowym jako jedna grupa; liczba grup
   (`Found total N clone groups.`) różni się od liczby wierszy `-plumbing`.
6. **Nie zmienia plików.** Wydzielenie wspólnej funkcji robisz ręcznie lub refaktoryzatorem; `dupl` tylko wskazuje miejsca.

## Przepisy

Przepisy kopiują z `assets/klony.go` plik z dwiema podobnymi funkcjami (suma i iloczyn dodatnich liczb); klony zajmują wiersze 8–16 i 18–26.

### 1. Znalezienie klonów

```bash przepis
cp "$SKILL_DIR/assets/klony.go" a.go
dupl -t 30 a.go
# oczekiwane: found 2 clones:
# oczekiwane: a.go:8,16
# oczekiwane: a.go:18,26
# oczekiwane: Found total 1 clone groups.
```

### 2. Próg odcina krótkie klony i kod wyjścia zostaje 0

```bash przepis
cp "$SKILL_DIR/assets/klony.go" a.go
dupl a.go
echo "kod domyslny=$?"
dupl -t 30 a.go > /dev/null
echo "kod z klonami=$?"
# oczekiwane: Found total 0 clone groups.
# oczekiwane: kod domyslny=0
# oczekiwane: kod z klonami=0
```

### 3. Format maszynowy i lista plików ze stdin

```bash przepis
cp "$SKILL_DIR/assets/klony.go" a.go
dupl -t 30 -plumbing a.go
printf 'a.go\n' | dupl -t 30 -files -plumbing | wc -l
# oczekiwane: a.go:8-16: duplicate of a.go:18-26
# oczekiwane: a.go:18-26: duplicate of a.go:8-16
# oczekiwane: 2
```

### 4. Pliki testowe wchodzą do wyniku i wykluczasz je listą

```bash przepis
mkdir -p pakiet
cp "$SKILL_DIR/assets/klony.go" pakiet/a.go
cp pakiet/a.go pakiet/a_test.go
dupl -t 30 -plumbing pakiet | wc -l
find pakiet -name '*.go' -not -name '*_test.go' | dupl -t 30 -files -plumbing | wc -l
# oczekiwane: 6
# oczekiwane: 2
```

Plik `a.go` i jego kopia `a_test.go` dają razem sześć wierszy (cały plik, funkcje w obu plikach); po wyłączeniu testów
zostaje dwa wiersze: para funkcji wewnątrz samego `a.go`.

### 5. Błędy: brak ścieżki i plik z błędem składni

```bash przepis
dupl nie-ma.go 2> blad.txt || echo "kod=$?"
grep -o 'no such file or directory' blad.txt
printf 'package a\nfunc {{{\n' > zly.go
dupl -plumbing zly.go 2> skladnia.txt; echo "kod pliku z bledem=$?"
grep -o "expected 'IDENT'" skladnia.txt
# oczekiwane: kod=1
# oczekiwane: no such file or directory
# oczekiwane: kod pliku z bledem=0
# oczekiwane: expected 'IDENT'
```

### 6. Kontrola na liczbę klonów (skrypt paczki)

```bash przepis
mkdir -p kod
cp "$SKILL_DIR/assets/klony.go" kod/a.go
PROG=30 sh "$SKILL_DIR/scripts/kontrola-klonow.sh" kod || echo "kontrola=$?"
PROG=30 DOPUSZCZONE=1 sh "$SKILL_DIR/scripts/kontrola-klonow.sh" kod && echo "kontrola przechodzi"
# oczekiwane: pary klonów: 1 (dopuszczone: 0, próg: 30 tokenów)
# oczekiwane: kontrola=1
# oczekiwane: kontrola przechodzi
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| raport pusty mimo oczywistego powtórzenia | klony krótsze niż próg 100 tokenów | `-t 50`, zmierz długość w tokenach próbą |
| kontrola w CI zawsze zielona | kod wyjścia jest 0 także przy klonach | liczyć wiersze `-plumbing` (`scripts/kontrola-klonow.sh`) |
| w wyniku same testy | `*_test.go` są analizowane | lista plików ze stdin bez testów |
| brak wyniku dla katalogu `vendor` | domyślnie pomijany | `-vendor` |
| plik nie występuje w raporcie, brak błędu w wyniku | błąd składni zgłoszony tylko na stderr | czytaj stderr, napraw plik |
| powtórzenia w TypeScript albo Pythonie | `dupl` czyta tylko Go | `jscpd` |

## Pliki paczki

- `assets/klony.go` — skopiuj, gdy potrzebujesz małego pliku Go z dwiema funkcjami-klonami do prób progu i formatów wyniku.
- `scripts/kontrola-klonow.sh` — uruchom, gdy liczba klonów ma zatrzymać zmianę (CI, pre-commit): liczy pary z trybu
  `-plumbing`, domyślnie pomija testy, zwraca kod 1 powyżej dopuszczonej liczby.

## Powiązane programy

`jscpd` (powtórzenia w wielu językach), `golangci-lint` (zestaw linterów Go), `gofmt`, `goimports`
(format i importy), `gopls` (refaktoryzacja wydzielająca wspólny kod), `staticcheck` (analiza statyczna Go).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dupl` · danaco-id-1270 · plik `SKILL.md`
