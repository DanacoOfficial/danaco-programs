---
name: tr
description: "tr: zamienia, usuwa (-d) albo ściska (-s) pojedyncze znaki, uutils coreutils 0.10: CRLF na LF, zamiana separatorów, ściskanie spacji. Działa bajtowo: polskie litery w zbiorach znaków psują UTF-8, a zakres a-z ich nie obejmuje. Sięgaj po ten skill przy zleceniach: usuń znaki CR z pliku z Windows, zamień średnik na tabulator, ściśnij wielokrotne spacje do jednej, zamień nowe linie na przecinki, dlaczego po tr znikają polskie litery, dlaczego tr nie zmienia ą ć ę w wielkie litery. Do zamiany słów i polskich liter służą sed lub sd, do kodowania iconv."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program tr (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie tr; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0226
  program: tr
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10"
---

# tr — zamiana, usuwanie i ściskanie pojedynczych znaków

Polecenie `tr` czyta standardowe wejście i zamienia, usuwa albo ściska pojedyncze znaki. Typowe
zastosowania to usunięcie CR z plików z Windows (`tr -d '\r'`), zamiana separatora pól (`tr ';' '\t'`)
i ściśnięcie powtórzonych spacji (`tr -s ' '`).

Najważniejsza wiedza: `tr` działa na bajtach, nie na znakach. Polskie litery w zbiorach znaków psują
tekst UTF-8, a zakres `a-z` nie obejmuje ą, ć, ę, ł, ń, ó, ś, ź, ż. Do polskich liter służą `sed`,
`sd` i `iconv`.

Na serwerze `tr` pochodzi z uutils coreutils 0.10 (implementacja w Rust). Ten plik jest rdzeniem paczki:
mówi, kiedy użyć `tr`, jak go uruchamiać, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne
i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `tr`

- Usunięcie znaków CR z pliku z Windows (`tr -d '\r'`).
- Zamiana separatora, np. średnika na tabulator (`tr ';' '\t'`).
- Ściśnięcie wielokrotnych spacji do jednej (`tr -s ' '`).
- Usunięcie cyfr lub pojedynczych znaków (`tr -d '0-9'`).
- Zamiana nowych linii na inny znak (`tr '\n' ','`).
- Zamiana wielkości liter ASCII (`tr 'a-z' 'A-Z'`) w identyfikatorach i nazwach bez polskich liter.

## 2. Kiedy inny program zamiast `tr`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Zamiana słów i wzorców | `sed`, `sd` | `tr` zamienia pojedyncze znaki |
| Polskie litery, wielkość liter w tekście polskim | `sed 's/.*/\U&/'` | `tr` działa bajtowo |
| Konwersja kodowania (cp1250 na UTF-8) | `iconv` | zadanie kodowania, nie znaków |
| Transliteracja do ASCII (slugi, nazwy plików) | `iconv -t ascii//TRANSLIT` | poprawnie zamienia ogonki |
| CSV z polami w cudzysłowach | `mlr`, `qsv`, `duckdb` | `tr` zamieni znak także w cudzysłowie |
| Złożone przekształcenia kolumn | `awk` | logika na polach |
| Łączenie listy bez końcowego separatora | `paste -sd,` | `tr` zostawia separator na końcu |

Wybierz `tr` dla czystego ASCII: separatory, końce linii, białe znaki.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `tr`, plik `/danaco-nexus/danaco-programs/bin/tr` |
| Implementacja | uutils coreutils 0.10 |
| Dział | dane |
| Wywołanie | `tr -d '\r' < eksport-windows.csv \| tr ';' '\t' > eksport.tsv` |
| Sprawdzenie działania | `echo 'a;b' \| tr ';' ',' \| grep -qx 'a,b'` |
| Powiązane | `sed`, `sd`, `awk` |
| Serwer | tylko danaco-nexus |

Wersja GNU tego polecenia jest dostępna pod nazwą `gnutr`. Wyniki zapisuj w katalogu projektu albo w
`$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/sprawdz-tr.sh
printf 'a\r\nb\r\n' > windows.txt
bash $SKILL_DIR/scripts/wykryj-crlf.sh windows.txt unix.txt
```

Pierwsze polecenie pokazuje zachowanie `tr` na ASCII i na polskich literach. Drugie i trzecie
tworzą plik z CRLF, liczą znaki CR i zapisują wersję bez nich.

## 5. Składnia w skrócie

```
tr [OPCJE] ZBIÓR1 [ZBIÓR2]
```

| Wywołanie | Działanie |
|---|---|
| `tr 'abc' 'xyz'` | zamienia a na x, b na y, c na z |
| `tr -d 'abc'` | usuwa a, b, c |
| `tr -s ' '` | ściska powtórzone spacje do jednej |
| `tr -cd '\r'` | zostawia tylko CR (dopełnienie zbioru z `-c`) |

Sekwencje specjalne: `\n`, `\r`, `\t`, `\\`. Zbiory ujmuj w apostrofy. `tr` czyta wyłącznie standardowe
wejście i nie przyjmuje nazwy pliku (`tr -d '\r' < plik`). Pełna składnia, zakresy i błędy:
`references/skladnia-zbiorow-znakow.md`.

## 6. Pułapka numer jeden: polskie litery

`tr` mapuje bajty. Zmierzone na serwerze (locale `pl_PL.UTF-8`):

| Polecenie | Wynik | Ocena |
|---|---|---|
| `echo 'zażółć' \| tr 'ż' 'z'` | `zazzóz�ć` | uszkodzony UTF-8 |
| `echo 'Zażółć gęślą jaźń' \| tr 'a-z' 'A-Z'` | `ZAżółć GęśLą JAźń` | polskie litery pominięte |
| `echo 'Zażółć gęślą jaźń' \| tr 'ąćęłńóśźż' 'acelnoszz'` | `Zazzzzzznl gnozzlnc jazzzz` | tekst zniszczony |
| `echo 'Zażółć gęślą jaźń' \| sed 's/.*/\U&/'` | `ZAŻÓŁĆ GĘŚLĄ JAŹŃ` | poprawnie |
| `echo 'Zażółć gęślą jaźń' \| iconv -f utf-8 -t ascii//TRANSLIT` | `Zazolc gesla jazn` | poprawna transliteracja |

Reguła: w zbiorach `tr` nie umieszczaj polskich liter, a wielkość liter w tekście polskim ustawiaj
`sed`. Limit „N znaków” mierz `wc -m`, a limit rozmiaru pliku `wc -c`. Szczegóły:
`references/bajty-i-polskie-znaki.md`.

## 7. Końce linii i separatory

Plik z Windows ma końce CRLF. Usunięcie CR:

```
tr -d '\r' < eksport-windows.csv > eksport.csv
```

Zamiana separatora po usunięciu CR:

```
tr -d '\r' < eksport-windows.csv | tr ';' '\t' > eksport.tsv
```

Kolejność dla pliku z Windows: najpierw CR (`tr`), potem kodowanie (`iconv -f cp1250 -t utf-8`). Zamiana
działa na wszystkich wystąpieniach znaku, także w cudzysłowach CSV, więc CSV z cytowaniem
przetwarzaj programem do CSV. Wzorce i import krok po kroku: `references/koniec-linii-i-separatory.md`.

## 8. Skrypty paczki

### 8.1. `scripts/sprawdz-tr.sh`

Bez argumentów. Wypisuje wiersze `nazwa: wynik`: separator, wielkie litery ASCII, usunięcie cyfr,
ściśnięcie spacji, zamiana nowych linii na przecinki, liczba bajtów po usunięciu CR, polskie litery w
zakresie `a-z`, polska litera w zbiorze i poprawna wielkość liter przez `sed`.

### 8.2. `scripts/wykryj-crlf.sh`

| Argument | Znaczenie |
|---|---|
| 1. plik wejściowy | plik do sprawdzenia |
| 2. plik wyjściowy (opcjonalny) | zapis wersji bez CR |

Wyjście: `znaków CR w <plik>: <liczba>` i, gdy podano drugi argument, `zapisano <plik>: <liczba> znaków CR`.
Nieczytelny plik kończy się kodem 1.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki.

### Przepis 1: test działania i zamiana separatora

```bash przepis
echo 'a;b' | tr ';' ','
# oczekiwane: a,b
```

### Przepis 2: usunięcie CR z pliku z Windows

Plik ma 6 bajtów (a, CR, LF, b, CR, LF), po usunięciu CR zostaje 4.

```bash przepis
printf 'a\r\nb\r\n' > windows.txt
tr -d '\r' < windows.txt > unix.txt
echo "bajty: $(wc -c < windows.txt) -> $(wc -c < unix.txt)"
# oczekiwane: bajty: 6 -> 4
```

### Przepis 3: CR widoczne w cat -A

`cat -A` pokazuje CR jako `^M`.

```bash przepis
printf 'a\r\n' | cat -A
printf 'a\r\n' | tr -d '\r' | cat -A
# oczekiwane: a^M$
# oczekiwane: a$
```

### Przepis 4: separator na tabulator

Tabulator `cat -A` pokazuje jako `^I`.

```bash przepis
printf 'a;b;c\n' | tr ';' '\t' | cat -A
# oczekiwane: a^Ib^Ic$
```

### Przepis 5: ściskanie spacji

```bash przepis
printf 'a   b    c\n' | tr -s ' '
# oczekiwane: a b c
```

### Przepis 6: usunięcie cyfr i zamiana nowych linii

```bash przepis
echo 'a1b2c3' | tr -d '0-9'
printf 'a\nb\nc\n' | tr '\n' ','
echo
# oczekiwane: abc
# oczekiwane: a,b,c,
```

### Przepis 7: zakres a-z nie obejmuje polskich liter

Małe litery ASCII zostają zamienione, polskie z ogonkami zostają bez zmian.

```bash przepis
echo 'Zażółć' | tr 'a-z' 'A-Z'
# oczekiwane: ZAżółć
```

### Przepis 8: polska litera w zbiorze psuje tekst

Zamiana `ż` na `z` dotyka bajtów, więc inne litery też się zmieniają i tekst jest uszkodzony.

```bash przepis
echo 'zażółć' | tr 'ż' 'z'
# oczekiwane: zazzóz
```

### Przepis 9: poprawna wielkość liter przez sed

```bash przepis
echo 'Zażółć gęślą jaźń' | sed 's/.*/\U&/'
# oczekiwane: ZAŻÓŁĆ GĘŚLĄ JAŹŃ
```

### Przepis 10: poprawna transliteracja przez iconv

```bash przepis
echo 'Zażółć gęślą jaźń' | iconv -f utf-8 -t ascii//TRANSLIT
# oczekiwane: Zazolc gesla jazn
```

### Przepis 11: liczba znaków CR i wersja bez CR

```bash przepis
printf 'a\r\nb\r\n' > windows.txt
bash $SKILL_DIR/scripts/wykryj-crlf.sh windows.txt unix.txt
# oczekiwane: znaków CR w windows.txt: 2
# oczekiwane: zapisano unix.txt: 0 znaków CR
```

### Przepis 12: pełna diagnostyka zachowań

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-tr.sh
# oczekiwane: separator: a,b
# oczekiwane: wielkie ASCII: ALA
# oczekiwane: cyfry usunięte: abc
# oczekiwane: CR usunięte (bajty): 4
```

### Przepis 13: pełny import pliku z Windows

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego pliku w kodowaniu cp1250 z Windows
tr -d '\r' < eksport-windows.csv > eksport.unix
iconv -f cp1250 -t utf-8 eksport.unix > eksport.utf8
```

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Polskie litery zamienione na śmieci | polska litera w zbiorze `tr` | `sed`, `iconv`, Python |
| `ZAżółć` zamiast `ZAŻÓŁĆ` | zakres `a-z` tylko ASCII | `sed 's/.*/\U&/'` |
| Błąd po podaniu nazwy pliku | `tr` czyta tylko stdin | `tr ... < plik` |
| Plik opróżniony po `tr ... < p > p` | odczyt i zapis tego samego pliku | zapis do nowego pliku |
| `^M` na końcach linii | CRLF z Windows | `tr -d '\r'` |
| Ostatnia kolumna ma niewidoczny znak | CR nie usunięte | usuń CR przed `cut` lub `awk` |
| Przecinek na końcu po zamianie `\n` | zamiana każdego `\n` | `paste -sd,` |
| Zła długość tekstu | `wc -c` zamiast `wc -m` | `wc -m` dla znaków |
| CSV po zamianie ma uszkodzone pola | separator w cudzysłowach | `mlr`, `qsv`, `duckdb` |
| Wielkie litery tylko dla części tekstu | `tr 'a-z' 'A-Z'` | `sed` |

## 11. Weryfikacja wyniku

1. Liczba wierszy przed i po jest równa (`wc -l`), chyba że zamiana celowo ją zmienia.
2. Po usunięciu CR: `tr -cd '\r' < plik | wc -c` daje 0.
3. Polskie litery w wyniku są nietknięte (porównaj próbkę przed i po).
4. Plik wynikowy jest nowym plikiem; oryginał pozostał niezmieniony.
5. Przy CSV z cudzysłowami wynik sprawdzony programem do CSV.
6. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Usuń znaki CR z pliku z Windows” | `tr -d '\r' < plik > nowy`, potem `wykryj-crlf.sh` |
| „Zamień średnik na tabulator” | `tr ';' '\t'` po usunięciu CR |
| „Ściśnij spacje” | `tr -s ' '` |
| „Zamień na wielkie litery” | ASCII: `tr 'a-z' 'A-Z'`; polski tekst: `sed 's/.*/\U&/'` |
| „Usuń ogonki” | `iconv -f utf-8 -t ascii//TRANSLIT`, nie `tr` |
| „Po tr zniknęły polskie litery” | odtwórz plik z oryginału, użyj `sed` lub `iconv` |
| „Zamień cp1250 na UTF-8” | `iconv`, nie `tr` |
| „Połącz linie w jedną” | `tr '\n' ' '` albo `paste -sd' '` |

## 13. Raport z użycia

Raport dla właściciela zawiera: polecenie z `tr`, plik wejściowy i wyjściowy, liczbę wierszy przed i
po, liczbę znaków CR przed i po, informację, czy w danych były polskie litery, oraz zastrzeżenia
(CSV z cudzysłowami, zniszczone znaki).

## 14. Wzorce użycia

| Chcę | Zapis |
|---|---|
| usunąć CR | `tr -d '\r' < we > wy` |
| policzyć CR | `tr -cd '\r' < plik \| wc -c` |
| średnik na tabulator | `tr ';' '\t'` |
| tabulator na średnik | `tr '\t' ';'` |
| przecinek na tabulator | `tr ',' '\t'` |
| ściskać spacje | `tr -s ' '` |
| ściskać puste wiersze | `tr -s '\n'` |
| usunąć cyfry | `tr -d '0-9'` |
| usunąć nowe linie | `tr -d '\n'` |
| nowe linie na spacje | `tr '\n' ' '` |
| wielkie litery ASCII | `tr 'a-z' 'A-Z'` |
| małe litery ASCII | `tr 'A-Z' 'a-z'` |
| kreska na podkreślenie w identyfikatorze | `tr '-' '_'` |
| usunąć tabulatory | `tr -d '\t'` |
| wielkie litery w tekście polskim | `sed 's/.*/\U&/'` |
| usunąć ogonki | `iconv -f utf-8 -t ascii//TRANSLIT` |

## 15. Praca w potokach

`tr` bywa jednym z kroków potoku, więc stosuj zasady potoków:

1. Ustaw `set -o pipefail` w skryptach, żeby błąd wcześniejszego kroku nie zginął.
2. Dla przetwarzania maszynowego ustaw `LC_ALL=C`, jeśli kolejne kroki (np. `sort`, `join`) mają
   działać deterministycznie.
3. Nie zapisuj wyniku do pliku, z którego czytasz; używaj nowego pliku.
4. Po usunięciu CR dopiero uruchamiaj `cut`, `awk`, `sort` i `join`, bo CR zostaje w ostatniej
   kolumnie i psuje porównania.
5. Wynik sprawdzaj liczbą wierszy i próbką wyrywkową.

Przykład potoku importu pliku z Windows na TSV:

```
tr -d '\r' < eksport-windows.csv | tr ';' '\t' > eksport.tsv
wc -l eksport-windows.csv eksport.tsv
```

Dwie liczby wierszy muszą być równe, bo `tr` nie zmienia liczby linii (poza zamianą `\n`).

## 16. Pytania i odpowiedzi

**Czy `tr` obsługuje polskie litery?** Nie. Działa bajtowo, więc polskie litery w zbiorach psują UTF-8,
a zakres `a-z` ich nie obejmuje (sekcja 6).

**Dlaczego `tr` nie przyjmuje nazwy pliku?** Czyta wyłącznie standardowe wejście. Użyj
`tr ... < plik`.

**Czy `tr` zmienia ciągi znaków?** Nie. Zamienia pojedyncze znaki. Do zamiany słów i wzorców służy
`sed` lub `sd`.

**Dlaczego po zamianie `\n` na przecinek jest przecinek na końcu?** Każda nowa linia, także ostatnia,
została zamieniona. Użyj `paste -sd,`.

**Czy mogę zapisać wynik do tego samego pliku?** Nie. `tr ... < plik > plik` opróżnia plik. Zapisz do
nowego pliku.

**Czy `tr` poradzi sobie z CSV w cudzysłowach?** Nie. Zamieni znak także wewnątrz pól. Użyj `mlr`,
`qsv` albo `duckdb`.

**Jak zmienić kodowanie pliku?** `iconv`, nie `tr`.

**Jak policzyć znaki CR?** `tr -cd '\r' < plik | wc -c` albo `scripts/wykryj-crlf.sh`.

## 17. Scenariusze krok po kroku

### 17.1. Import eksportu z Windows

1. Podejrzyj końce linii: `cat -A plik | head -3`.
2. Policz CR i zapisz wersję bez nich: `bash $SKILL_DIR/scripts/wykryj-crlf.sh plik plik.unix`.
3. Sprawdź kodowanie: `file plik.unix`.
4. Zamień cp1250 na UTF-8, jeśli potrzeba: `iconv -f cp1250 -t utf-8 plik.unix > plik.utf8`.
5. Zamień separator: `tr ';' '\t' < plik.utf8 > plik.tsv`.
6. Porównaj liczby wierszy plików.

### 17.2. Slug z nazwy z polskimi literami

1. Nie używaj `tr`.
2. Usuń ogonki: `iconv -f utf-8 -t ascii//TRANSLIT`.
3. Zamień spacje na kreski: `tr ' ' '-'` (po usunięciu ogonków tekst jest już ASCII).
4. Zamień na małe litery ASCII: `tr 'A-Z' 'a-z'`.

### 17.3. Sprzątanie wyjścia programu z wyrównanymi kolumnami

1. Ściśnij spacje: `tr -s ' '`.
2. Wytnij pole: `cut -d' ' -f2`.
3. Sprawdź kilka wierszy ręcznie.

### 17.4. Diagnoza „po tr zniknęły litery”

1. Odtwórz plik z oryginału; uszkodzony tekst nie wraca.
2. Sprawdź, czy w zbiorach `tr` były polskie litery.
3. Zastąp `tr` przez `sed`, `sd` lub `iconv`.
4. Porównaj próbkę przed i po.

## 18. Lista kontrolna przed oddaniem wyniku

1. W zbiorach `tr` są tylko znaki ASCII.
2. Czytam ze standardowego wejścia; zapisuję do nowego pliku.
3. Liczba wierszy przed i po jest zgodna z oczekiwaniem.
4. Po usunięciu CR liczba CR wynosi 0.
5. Polskie litery w próbce są nietknięte.
6. CSV z cudzysłowami przetworzono programem do CSV.
7. Oryginał zachowano, wynik jest w katalogu projektu lub w `$TMPDIR`.

## 19. Wersja uutils i wersja GNU

Na serwerze `tr` to uutils coreutils 0.10. Obok jest wersja GNU 9.7 z przedrostkiem `gnu`: `gnutr`.
Sięgnij po `gnutr`, gdy zachowanie uutils różni się od dokumentacji GNU albo gdy skrypt musi
zachowywać się jak na innych dystrybucjach. W typowych zastosowaniach z tego skilla (CR, separatory,
ściskanie) obie wersje dają ten sam wynik. Zasada bajtowego działania dotyczy obu.

## 20. Czego nie robić

- Nie zamieniaj polskich liter przez `tr`, nawet jednej.
- Nie używaj `tr` do przetwarzania CSV z cudzysłowami.
- Nie zapisuj wyniku do pliku wejściowego.
- Nie zakładaj, że `tr` przyjmie nazwę pliku.
- Nie oceniaj długości tekstu przez `wc -c`, gdy chodzi o liczbę znaków.
- Nie nadpisuj oryginału przed sprawdzeniem wyniku.
- Nie zostawiaj plików pośrednich po pracy; usuń je przez `rm`.

## 21. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| pliki wejściowe | tam, gdzie leżą (tylko odczyt) |
| pliki wynikowe i pośrednie | katalog projektu albo `$TMPDIR` |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 22. Licencja programu

- `tr` z uutils coreutils: licencja MIT; wersja GNU (`gnutr`) na licencji GPL-3.0-lub-nowszej.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/bajty-i-polskie-znaki.md](references/bajty-i-polskie-znaki.md) | gdy tekst ma polskie litery, po `tr` są uszkodzone znaki albo zmieniasz wielkość liter |
| [references/koniec-linii-i-separatory.md](references/koniec-linii-i-separatory.md) | gdy importujesz plik z Windows, zamieniasz separator albo ściskasz spacje |
| [references/skladnia-zbiorow-znakow.md](references/skladnia-zbiorow-znakow.md) | gdy potrzebujesz pełnej składni zbiorów, zakresów i opcji `tr` |
| [scripts/sprawdz-tr.sh](scripts/sprawdz-tr.sh) | gdy chcesz zobaczyć poprawne i niebezpieczne użycia `tr` jednym poleceniem |
| [scripts/wykryj-crlf.sh](scripts/wykryj-crlf.sh) | gdy liczysz CR w pliku i zapisujesz wersję z LF |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tr` · danaco-id-0226 · plik `SKILL.md`
