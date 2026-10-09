---
name: unexpand
description: "unexpand: zamienia ciągi spacji na tabulatory, uutils coreutils 0.10.0; domyślnie tylko we wcięciach na początku wiersza, opcja -a zamienia wszędzie, -t ustala krok tabulacji, --first-only ogranicza do wcięć. Odwrotność expand. Sięgaj po ten skill przy zleceniach: zamień wcięcia spacjami na tabulatory (Makefile, Go), wyrównanie spacjami na kolumny TSV, ujednolicenie wcięć przed porównaniem plików, missing separator w make, unexpand nic nie zmienia. Do formatowania kodu Go służą gofmt i goimports, do wyrównania kolumn tekstu tabulate."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program unexpand (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie unexpand; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0229
  program: unexpand
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# unexpand — spacje na tabulatory

Polecenie `unexpand` zamienia ciągi spacji na tabulatory. Domyślnie działa tylko na wcięciach na
początku wiersza i przy kroku tabulacji równym 8. Opcja `-a` zamienia ciągi spacji w całym wierszu,
`-t` ustala krok tabulacji (i włącza `-a`), a `--first-only` ogranicza zamianę do samych wcięć.
`unexpand` jest odwrotnością `expand`.

Najważniejsza wiedza: `unexpand` zamienia tylko ciągi spacji sięgające pozycji tabulacji. Cztery
spacje przy domyślnym kroku 8 zostają spacjami, więc dla wcięć czterospacjowych zawsze podawaj
`-t 4`, a do samych wcięć dodaj `--first-only`.

Na serwerze `unexpand` pochodzi z uutils coreutils 0.10.0 (Rust). Ten plik jest rdzeniem paczki: mówi,
kiedy użyć `unexpand`, jak go uruchamiać, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne
i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `unexpand`

- Zamiana wcięć spacjami na tabulatory w Makefile i kodzie Go.
- Wyrównanie spacjami na kolumny TSV (`-a`).
- Ujednolicenie wcięć przed porównaniem plików.
- Odtworzenie Makefile po tym, jak edytor zamienił tabulatory na spacje.

## 2. Kiedy inny program zamiast `unexpand`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Formatowanie kodu Go | `gofmt`, `goimports` | formatują cały kod, nie tylko wcięcia |
| Poprawa Makefile w edytorze | edytor | gdy zmiana dotyczy kilku wierszy |
| Wyrównanie kolumn tekstu | `tabulate` | tworzy tabele z danych |
| Odwrotna zamiana (tabulatory na spacje) | `expand` | para `unexpand` |
| Zamiana innych znaków białych | `tr` | pojedyncze znaki ASCII |
| Rozdzielanie kolumn po strukturze danych | `awk`, `mlr`, `qsv` | znają format |

Wybierz `unexpand`, gdy zadanie sprowadza się do zamiany wcięć lub wyrównania spacjami na tabulatory.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `unexpand`, plik `/danaco-nexus/danaco-programs/bin/unexpand` |
| Implementacja | uutils coreutils 0.10.0 |
| Dział | dane |
| Wywołanie | `unexpand --first-only -t 4 Makefile.spacje > Makefile` |
| Sprawdzenie działania | `printf '        a\n' \| unexpand \| grep -qP '^\ta'` |
| Powiązane | `expand`, `goimports`, `tabulate` |
| Serwer | tylko danaco-nexus |

Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/pokaz-zachowanie.sh
printf 'all:\n    echo gotowe\n' > Makefile.spacje
bash $SKILL_DIR/scripts/spacje-na-tabulatory.sh Makefile.spacje Makefile 4
```

Pierwsze polecenie pokazuje, kiedy `unexpand` zamienia spacje. Drugie i trzecie tworzą Makefile ze
spacjami i zamieniają wcięcia na tabulatory.

## 5. Opcje

| Opcja | Znaczenie |
|---|---|
| (brak) | zamiana tylko we wcięciach na początku wiersza, krok 8 |
| `-a` | zamiana ciągów spacji w całym wierszu |
| `-t N` | krok tabulacji N; włącza zamianę w całym wierszu |
| `--first-only` | zamiana tylko wcięć na początku wiersza; łącz z `-t` |

Wejście: plik jako argument albo standardowe wejście; wynik na standardowe wyjście. Nie zapisuj do
pliku wejściowego (`unexpand plik > plik` opróżnia plik); zapisuj do nowego pliku.

## 6. Pułapki, które decydują o wyniku

1. **Domyślny krok to 8 kolumn.** Przy wcięciach czterospacjowych podaj `-t 4`, inaczej zostaną
   spacje.
2. **Zamiana tylko ciągów sięgających pozycji tabulacji.** Cztery spacje przy kroku 8 zostają
   spacjami.
3. **`-t` włącza `-a`.** Do samych wcięć dodaj `--first-only`, inaczej spacje w środku wiersza też
   zostaną zamienione.

Zmierzone (tabulator pokazany jako `^I` przez `cat -A`):

| Wejście | Wywołanie | Wynik |
|---|---|---|
| 8 spacji i `a` | `unexpand` | `^Ia$` |
| 4 spacje i `a` | `unexpand` | bez zmian |
| 4 spacje i `a` | `unexpand -t 4` | `^Ia$` |
| 16 spacji i `a` | `unexpand` | `^I^Ia$` |
| `a` i 7 spacji i `b` | `unexpand -a` | `a^Ib$` |
| 4 spacje, `a`, 2 spacje, `b` | `unexpand -a` | bez zmian (krok 8) |

Szczegóły kroków tabulacji i dobór opcji: `references/kroki-tabulacji.md`.

## 7. Makefile i kod Go

Wiersze poleceń w regułach Makefile muszą zaczynać się tabulatorem; wcięcie spacjami daje błąd
`missing separator`. Odtworzenie:

```
unexpand --first-only -t 4 Makefile.spacje > Makefile
```

Konwencja Go to wcięcia tabulatorami; kod Go formatuj `gofmt` lub `goimports`, a `unexpand` stosuj
tylko do samej zamiany wcięć. Nie używaj `unexpand` do plików, w których tabulatory są niedozwolone
(YAML) lub zmieniają znaczenie (Python). Szczegóły: `references/makefile-i-kod-go.md`.

## 8. Skrypty paczki

### 8.1. `scripts/spacje-na-tabulatory.sh`

| Argument | Znaczenie |
|---|---|
| 1. plik wejściowy | plik ze wcięciami spacjami |
| 2. plik wyjściowy | musi być inny niż wejściowy |
| 3. krok (opcjonalny) | domyślnie 4 |

Skrypt wykonuje `unexpand --first-only -t KROK` i wypisuje
`wiersze z wcięciem spacjami: <przed> -> <po>` oraz
`wiersze z wcięciem tabulatorem w wyniku: <liczba>`. Nieczytelny plik albo ten sam plik wejściowy i
wyjściowy kończą się kodem 1.

### 8.2. `scripts/pokaz-zachowanie.sh`

Bez argumentów. Wypisuje wiersze `opis: wynik` dla siedmiu przypadków z tabeli w sekcji 6.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
printf '        a\n' | unexpand | grep -qP '^\ta' && echo tabulator
# oczekiwane: tabulator
```

### Przepis 2: osiem spacji to tabulator

```bash przepis
printf '        a\n' | unexpand | cat -A
# oczekiwane: ^Ia$
```

### Przepis 3: cztery spacje przy domyślnym kroku zostają

```bash przepis
echo "wiersze ze spacjami: $(printf '    a\n' | unexpand | grep -c '^ ')"
# oczekiwane: wiersze ze spacjami: 1
```

### Przepis 4: cztery spacje przy kroku 4

```bash przepis
printf '    a\n' | unexpand -t 4 | cat -A
# oczekiwane: ^Ia$
```

### Przepis 5: szesnaście spacji to dwa tabulatory

```bash przepis
printf '                a\n' | unexpand | cat -A
# oczekiwane: ^I^Ia$
```

### Przepis 6: --first-only zostawia spacje w środku wiersza

```bash przepis
printf '    a    b\n' | unexpand --first-only -t 4 | cat -A
# oczekiwane: ^Ia    b$
```

### Przepis 7: -a zamienia wyrównanie na kolumnę

Siedem spacji po `a` sięga pozycji tabulacji 8.

```bash przepis
printf 'a       b\n' | unexpand -a | cat -A
# oczekiwane: a^Ib$
```

### Przepis 8: odtworzenie Makefile

Makefile ze wcięciami czterospacjowymi dostaje tabulatory przed poleceniem reguły.

```bash przepis
printf 'all:\n    echo gotowe\n' > Makefile.spacje
unexpand --first-only -t 4 Makefile.spacje > Makefile
cat -A Makefile
# oczekiwane: all:$
# oczekiwane: ^Iecho gotowe$
```

### Przepis 9: skrypt z raportem przed i po

```bash przepis
printf 'all:\n    echo gotowe\n    echo koniec\n' > Makefile.spacje
bash $SKILL_DIR/scripts/spacje-na-tabulatory.sh Makefile.spacje Makefile 4
# oczekiwane: wiersze z wcięciem spacjami: 2 -> 0
# oczekiwane: wiersze z wcięciem tabulatorem w wyniku: 2
```

### Przepis 10: para expand i unexpand

Tabulator rozwinięty do spacji i zwinięty z powrotem daje oryginał.

```bash przepis
printf '\ta\n' | expand -t 4 | unexpand -t 4 | cat -A
# oczekiwane: ^Ia$
```

### Przepis 11: pełna diagnostyka zachowań

```bash przepis
bash $SKILL_DIR/scripts/pokaz-zachowanie.sh
# oczekiwane: 8 spacji, domyślnie: ^Ia$
# oczekiwane: 4 spacje, -t 4: ^Ia$
# oczekiwane: 7 spacji w środku, -a: a^Ib$
```

### Przepis 12: gotowy Makefile w projekcie

```bash przepis-bez-uruchomienia
# powód: wymaga projektu z Makefile, w którym edytor zamienił tabulatory na spacje
unexpand --first-only -t 4 Makefile.spacje > Makefile
make -n
```

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| wcięcia 4 spacje na tabulatory | `unexpand --first-only -t 4 we > wy` |
| wcięcia 8 spacji na tabulatory | `unexpand --first-only we > wy` |
| wyrównanie spacjami na kolumny | `unexpand -a we > wy` |
| inny krok kolumn | `unexpand -a -t 4 we > wy` |
| tabulatory z powrotem na spacje | `expand -t 4 we > wy` |
| zmiana ze standardowego wejścia | `polecenie \| unexpand --first-only -t 4` |
| podgląd tabulatorów | `unexpand ... \| cat -A` |
| liczba wierszy z wcięciem spacjami | `grep -c '^ ' plik` |

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Nic się nie zmienia | domyślny krok 8, wcięcia po 4 spacje | `-t 4` |
| Spacje w środku wiersza zamienione | `-t` włącza `-a` | `--first-only` |
| Zostały pojedyncze spacje po tabulatorach | wcięcie nie jest wielokrotnością kroku | popraw wcięcia w źródle |
| Plik pusty po zamianie | zapis do pliku wejściowego | zapis do nowego pliku |
| `missing separator` w `make` | polecenia reguł ze spacjami | `unexpand --first-only -t 4` |
| Zepsuty YAML lub Python | tabulatory niedozwolone lub znaczące | nie używaj `unexpand` na tych plikach |
| `diff` pokazuje wszystkie wiersze | różne rodzaje wcięć | ujednolić oba pliki |
| Kolumny TSV rozdzielone źle | spacje w wartościach | `awk`, `mlr`, `qsv` |
| Kod Go dalej brzydki | `unexpand` nie formatuje | `gofmt` |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 12. Weryfikacja wyniku

1. Liczba wierszy przed i po jest równa (`wc -l`).
2. `cat -A` pokazuje `^I` tam, gdzie oczekujesz tabulatorów.
3. Liczba wierszy z wcięciem spacjami spadła do oczekiwanej wartości (`grep -c '^ '`).
4. Spacje w środku wierszy nie zostały zmienione, jeśli użyto `--first-only`.
5. Dla Makefile: `make -n` nie zgłasza `missing separator`.
6. Dla kodu Go: wynik sprawdzony `gofmt`.
7. Oryginał zachowano, wynik jest w nowym pliku w katalogu projektu lub w `$TMPDIR`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Makefile przestał działać, jest missing separator” | `unexpand --first-only -t 4` do nowego pliku, `cat -A`, `make -n` |
| „Zamień wcięcia na tabulatory w pliku” | ustal szerokość wcięcia, `--first-only -t N` |
| „Zrób z tego kolumny TSV” | `unexpand -a` i kontrola struktury danych |
| „Porównaj dwa pliki z innymi wcięciami” | ujednolić oba tą samą metodą, potem `diff -u` |
| „Unexpand nic nie zmienia” | zmierz wcięcie, dodaj `-t N` |
| „Sformatuj kod Go” | `gofmt`, nie `unexpand` |
| „Zamień tabulatory na spacje” | `expand -t N` |

## 14. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| pliki wejściowe | tam, gdzie leżą (tylko odczyt) |
| pliki wynikowe i pośrednie | katalog projektu albo `$TMPDIR` |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 15. Wersja uutils i wersja GNU

Na serwerze `unexpand` to uutils coreutils 0.10.0. Obok są wersje GNU z przedrostkiem `gnu`, jeśli
zachowanie uutils różni się od dokumentacji GNU albo skrypt musi działać jak na innych dystrybucjach.
Wyniki z sekcji 6 zmierzono na wersji uutils; wersja GNU przy innych danych może zachować się
inaczej w skrajnych przypadkach, więc dla niestandardowych wcięć zawsze sprawdzaj wynik `cat -A`.

## 16. Pytania i odpowiedzi

**Dlaczego `unexpand` nie zmienia czterech spacji?** Domyślny krok to 8, a cztery spacje nie sięgają
pozycji tabulacji. Podaj `-t 4`.

**Czym różni się `-a` od `-t`?** `-a` zamienia ciągi spacji w całym wierszu przy kroku 8; `-t N` ustala
krok i też zamienia w całym wierszu. Do samych wcięć dodaj `--first-only`.

**Czy `unexpand` zamieni jedną spację na tabulator?** Tylko jeśli sięga pozycji tabulacji;
pojedyncze spacje między słowami zwykle zostają.

**Czy mogę zapisać wynik do tego samego pliku?** Nie. Zapisz do nowego pliku i dopiero potem podmień.

**Czy `unexpand` formatuje kod?** Nie. Zamienia tylko białe znaki; kod Go formatuj `gofmt`.

**Jak sprawdzić, czy zamiana się udała?** `cat -A` pokazuje `^I` dla tabulatorów, a
`scripts/spacje-na-tabulatory.sh` liczy wiersze przed i po.

## 17. Lista kontrolna przed oddaniem wyniku

1. Wybrałem krok zgodny z szerokością wcięcia w pliku.
2. Dla samych wcięć użyłem `--first-only`.
3. Zapisałem do nowego pliku.
4. Liczba wierszy się zgadza, a `cat -A` pokazuje tabulatory.
5. Dla Makefile sprawdziłem `make -n`; dla Go uruchomiłem `gofmt`.
6. Nie zmieniłem plików, w których tabulatory są niedozwolone.
7. W raporcie podałem polecenie, krok i liczby wierszy przed i po.

## 18. Jak zmierzyć szerokość wcięcia w pliku

Zanim wybierzesz krok `-t`, sprawdź, jakie wcięcia ma plik:

```
grep -o '^ *' plik | awk '{ print length }' | sort -n | uniq -c
```

Wynik pokazuje, ile wierszy ma wcięcie o danej liczbie spacji. Jeśli liczby to 4, 8, 12, krok wynosi
4. Jeśli 2, 4, 6, krok wynosi 2. Wcięcia niebędące wielokrotnością jednego kroku (np. 3, 5, 7)
oznaczają niespójny plik; popraw go w źródle przed zamianą. Plik bez wcięć spacjami nie wymaga
`unexpand`.

## 19. Praca w potokach

`unexpand` czyta też standardowe wejście, więc może być krokiem potoku:

```
polecenie | unexpand --first-only -t 4 | cat -A | head
```

Zasady:

1. W skryptach ustaw `set -o pipefail`.
2. Podgląd przez `cat -A` jest jedynym pewnym sposobem odróżnienia tabulatora od spacji.
3. Wynik zapisuj do nowego pliku; nie czytaj i nie pisz do tego samego pliku w jednym potoku.
4. Po zamianie porównaj liczbę wierszy (`wc -l`) z wejściem.

## 20. Scenariusze krok po kroku

### 20.1. Naprawa Makefile po edycji

1. Zachowaj plik ze spacjami pod nową nazwą (`Makefile.spacje`).
2. Zmierz wcięcia (sekcja 18).
3. `bash $SKILL_DIR/scripts/spacje-na-tabulatory.sh Makefile.spacje Makefile 4`.
4. `cat -A Makefile` i sprawdź `^I` przed poleceniami reguł.
5. `make -n` nie powinien zgłaszać `missing separator`.
6. Usuń zbędny plik ze spacjami przez `rm`.

### 20.2. Ujednolicenie dwóch plików przed porównaniem

1. Zmierz wcięcia w obu plikach.
2. Zamień oba tą samą komendą: `unexpand --first-only -t 4`.
3. `diff -u a.tab b.tab`; różnice dotyczą już treści, nie wcięć.

### 20.3. Tekst wyrównany spacjami na TSV

1. Sprawdź, czy kolumny są wyrównane do wielokrotności kroku.
2. `unexpand -a plik > plik.tsv`.
3. `cat -A plik.tsv` i upewnij się, że tabulatory stoją między kolumnami.
4. Gdy wartości mają spacje, użyj `awk` albo `mlr`.

### 20.4. Wcięcia ośmiospacjowe

1. `unexpand --first-only plik > nowy` (krok domyślny 8).
2. Sprawdź `cat -A nowy`.

## 21. Czego nie robić

- Nie zapisuj wyniku do pliku wejściowego.
- Nie zamieniaj wcięć w YAML i Pythonie.
- Nie zakładaj, że `unexpand` sformatuje kod; użyj `gofmt` dla Go.
- Nie używaj samego `-t` do wcięć, bo zamieni też spacje w środku wierszy.
- Nie pomijaj kroku `-t 4` dla wcięć czterospacjowych.
- Nie zostawiaj plików pośrednich po pracy; usuń je przez `rm`.

## 22. Raport z użycia

Raport dla właściciela zawiera: polecenie z opcjami, krok tabulacji i sposób jego ustalenia, plik
wejściowy i wyjściowy, liczbę wierszy z wcięciem spacjami przed i po, liczbę wierszy z tabulatorem w
wyniku, wynik sprawdzenia (`cat -A`, `make -n`, `gofmt`) oraz zastrzeżenia (wcięcia niespójne,
pliki wyłączone z zamiany).

## 23. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| tabulator | znak `\t`, przesuwa kursor do następnej pozycji tabulacji |
| pozycja tabulacji | kolumna, do której skacze tabulator: 8, 16, 24 przy kroku 8 |
| krok tabulacji | odległość między pozycjami tabulacji, opcja `-t` |
| wcięcie | spacje lub tabulatory na początku wiersza |
| `^I` | zapis tabulatora w wyjściu `cat -A` |
| `$` | koniec wiersza w wyjściu `cat -A` |
| TSV | dane tekstowe rozdzielone tabulatorami |
| `expand` | polecenie odwrotne: tabulatory na spacje |

## 24. Kolejność działań przy każdym zleceniu

1. Ustal, czy chodzi o wcięcia, czy o wyrównanie kolumn w całym wierszu.
2. Zmierz szerokość wcięcia (sekcja 18).
3. Wybierz opcje: `--first-only -t N` dla wcięć, `-a` dla kolumn.
4. Zapisz wynik do nowego pliku.
5. Sprawdź `cat -A`, liczbę wierszy i, jeśli dotyczy, `make -n` albo `gofmt`.
6. Opisz w raporcie polecenie i wynik kontroli.

## 25. Licencja programu

- `unexpand` z uutils coreutils: licencja MIT; wersje GNU na licencji GPL-3.0-lub-nowszej.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 26. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/kroki-tabulacji.md](references/kroki-tabulacji.md) | gdy `unexpand` nic nie zmienia, zamienia za dużo albo dobierasz opcje i krok |
| [references/makefile-i-kod-go.md](references/makefile-i-kod-go.md) | gdy odtwarzasz Makefile lub wybierasz między `unexpand` a `gofmt` |
| [references/expand-i-kolumny.md](references/expand-i-kolumny.md) | gdy zamieniasz w obie strony, wyrównujesz kolumny TSV albo ujednolicasz wcięcia przed `diff` |
| [scripts/spacje-na-tabulatory.sh](scripts/spacje-na-tabulatory.sh) | gdy zamieniasz wcięcia w pliku i chcesz raport przed i po |
| [scripts/pokaz-zachowanie.sh](scripts/pokaz-zachowanie.sh) | gdy chcesz zobaczyć, kiedy `unexpand` zamienia spacje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unexpand` · danaco-id-0229 · plik `SKILL.md`
