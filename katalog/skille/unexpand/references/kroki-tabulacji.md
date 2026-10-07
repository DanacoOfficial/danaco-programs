---
skill: unexpand
danaco-id: danaco-id-0229
program: unexpand
plik: references/kroki-tabulacji.md
temat: "Jak unexpand wybiera spacje do zamiany: krok tabulacji, opcje -a, -t i --first-only, przykłady zmierzone"
---

# Kroki tabulacji i opcje unexpand

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `unexpand` niczego nie zmienia mimo wcięć spacjami, gdy zamienia za dużo
albo za mało, albo gdy ustalasz, jakie opcje wybrać dla wcięć o różnej szerokości.

## Spis treści

1. Zasada: pozycje tabulacji
2. Domyślny krok 8
3. Opcje
4. Pomiary
5. Dobór opcji do zadania
6. Wcięcia mieszane
7. Typowe błędy

## 1. Zasada: pozycje tabulacji

Tabulator przesuwa kursor do następnej pozycji tabulacji. `unexpand` zamienia ciąg spacji na tabulator
tylko wtedy, gdy ten ciąg sięga pozycji tabulacji. Cztery spacje na początku wiersza przy kroku 8
nie dochodzą do pozycji 8, więc zostają spacjami. Osiem spacji sięga pozycji 8 i staje się jednym
tabulatorem; szesnaście spacji to dwa tabulatory.

## 2. Domyślny krok 8

Bez opcji `-t` krok wynosi 8 kolumn. Skutek praktyczny: dla kodu z wcięciami czterospacjowymi bez
`-t 4` nic się nie zmieni. Zawsze podawaj krok zgodny z szerokością wcięcia w pliku, np. `-t 4`.

## 3. Opcje

| Opcja | Znaczenie |
|---|---|
| (brak) | zamiana tylko we wcięciach na początku wiersza, krok 8 |
| `-a` | zamiana ciągów spacji w całym wierszu, nie tylko na początku |
| `-t N` | krok tabulacji N; włącza też zamianę w całym wierszu (`-a`) |
| `--first-only` | zamiana wyłącznie wcięć na początku wiersza; łącz z `-t` |

Zasada: samo `-t 4` zamienia też spacje w środku wiersza. Do samych wcięć użyj `-t 4 --first-only`,
jak w przykładzie z rejestru programów: `unexpand --first-only -t 4 Makefile.spacje > Makefile`.

## 4. Pomiary

Sprawdzone na serwerze (uutils coreutils 0.10; tabulator pokazany jako `^I` przez `cat -A`):

| Wejście | Wywołanie | Wynik |
|---|---|---|
| 8 spacji i `a` | `unexpand` | `^Ia$` |
| 4 spacje i `a` | `unexpand` | bez zmian (spacje) |
| 4 spacje i `a` | `unexpand -t 4` | `^Ia$` |
| 16 spacji i `a` | `unexpand` | `^I^Ia$` |
| 4 spacje, `a`, 4 spacje, `b` | `unexpand --first-only -t 4` | `^Ia    b$` |
| `a` i 7 spacji i `b` | `unexpand -a` | `a^Ib$` |
| 4 spacje, `a`, 2 spacje, `b` | `unexpand -a` | bez zmian (krok 8) |

Skrypt `$SKILL_DIR/scripts/pokaz-zachowanie.sh` powtarza te pomiary jednym poleceniem.

## 5. Dobór opcji do zadania

| Zadanie | Opcje |
|---|---|
| wcięcia czterospacjowe na tabulatory (Makefile, Go) | `--first-only -t 4` |
| wcięcia ośmiospacjowe na tabulatory | domyślnie, bez opcji |
| wyrównanie spacjami na kolumny TSV | `-a` (krok 8) albo `-a -t N` |
| ujednolicenie wcięć przed porównaniem | `--first-only -t N` na obu plikach |

## 6. Wcięcia mieszane

Plik może mieć wcięcia z tabulatorami i spacjami jednocześnie. `unexpand` zamienia spacje, które
sięgają pozycji tabulacji, a istniejące tabulatory zostawia. Wynik jest spójny dopiero po
sprawdzeniu: policz wiersze z wcięciem spacjami (`grep -c '^ '`) i tabulatorem; skrypt
`spacje-na-tabulatory.sh` raportuje oba przed i po. Wcięcia, które nie są wielokrotnością kroku (np. 6
spacji przy kroku 4), po zamianie zostawiają tabulator i dwie spacje; popraw je w źródle.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nic się nie zmienia | domyślny krok 8, wcięcia po 4 spacje | `-t 4` |
| spacje w środku wiersza zamienione na tabulatory | `-t` włącza `-a` | dodaj `--first-only` |
| zostały pojedyncze spacje po tabulatorach | wcięcie nie jest wielokrotnością kroku | popraw wcięcia w źródle |
| wynik niezgodny z oczekiwanym | zły krok dla pliku | policz szerokość wcięcia w pliku |
| plik źródłowy nadpisany | przekierowanie `> plik` do pliku wejściowego | zapis do nowego pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unexpand` · danaco-id-0229 · plik `references/kroki-tabulacji.md`
