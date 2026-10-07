---
skill: tr
danaco-id: danaco-id-0226
program: tr
plik: references/bajty-i-polskie-znaki.md
temat: "tr działa bajtowo: skutki dla polskich liter w UTF-8, tabela pomiarów, poprawne narzędzia do wielkości liter i transliteracji"
---

# tr a UTF-8 i polskie znaki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tekst do przetworzenia zawiera polskie litery, gdy po `tr` pojawiają się
uszkodzone znaki albo gdy chcesz zmienić wielkość liter, usunąć ogonki lub policzyć znaki i bajty.

## Spis treści

1. Zasada: tr mapuje bajty
2. Pomiary
3. Dlaczego a-z nie obejmuje polskich liter
4. Poprawne narzędzia
5. Znaki, bajty i długość
6. Bezpieczny zakres użycia tr
7. Typowe błędy

## 1. Zasada: tr mapuje bajty

Polecenie `tr` zamienia, usuwa albo ściska pojedyncze znaki, ale działa na bajtach. W UTF-8 polskie
litery (ą, ć, ę, ł, ń, ó, ś, ź, ż) zajmują po dwa bajty. Zbiór `'ż'` w `tr` oznacza więc dwa bajty
traktowane jako dwa osobne znaki, a każda zamiana dotyka też innych liter, które mają te same
bajty. Wynik to uszkodzony tekst.

## 2. Pomiary

Sprawdzone na serwerze (uutils coreutils 0.10, locale `pl_PL.UTF-8`):

| Polecenie | Wynik | Ocena |
|---|---|---|
| `echo 'zażółć' \| tr 'ż' 'z'` | `zazzóz�ć` | uszkodzony UTF-8 |
| `echo 'Zażółć gęślą jaźń' \| tr 'a-z' 'A-Z'` | `ZAżółć GęśLą JAźń` | polskie litery pominięte |
| `echo 'Zażółć gęślą jaźń' \| tr 'ąćęłńóśźż' 'acelnoszz'` | `Zazzzzzznl gnozzlnc jazzzz` | tekst zniszczony |
| `echo 'Zażółć gęślą jaźń' \| sed 's/.*/\U&/'` | `ZAŻÓŁĆ GĘŚLĄ JAŹŃ` | poprawnie |
| `echo 'Zażółć gęślą jaźń' \| iconv -f utf-8 -t ascii//TRANSLIT` | `Zazolc gesla jazn` | poprawna transliteracja |
| `echo 'Zażółć' \| wc -c -m` | 11 bajtów, 7 znaków | `-c` bajty, `-m` znaki |

Skrypt `$SKILL_DIR/scripts/sprawdz-tr.sh` powtarza wybrane pomiary jednym poleceniem.

## 3. Dlaczego a-z nie obejmuje polskich liter

Zakres `a-z` to litery ASCII od `a` do `z`. Polskie litery z ogonkami nie należą do tego zakresu, więc
`tr 'a-z' 'A-Z'` zostawia je małymi: `Zażółć` daje `ZAżółć`. To nie jest błąd narzędzia, tylko definicja
zakresu. Wielkie litery w tekście polskim ustawia `sed`, a nie `tr`.

## 4. Poprawne narzędzia

| Potrzeba | Narzędzie | Przykład |
|---|---|---|
| wielkie litery w tekście polskim | `sed` | `sed 's/.*/\U&/'` |
| małe litery w tekście polskim | `sed` | `sed 's/.*/\L&/'` |
| usunięcie ogonków (slug, nazwa pliku) | `iconv` | `iconv -f utf-8 -t ascii//TRANSLIT` |
| zamiana słów i wzorców | `sed`, `sd` | `sd 'stare' 'nowe'` |
| zamiana kodowania (cp1250 na UTF-8) | `iconv` | `iconv -f cp1250 -t utf-8` |
| złożona transformacja | Python | skrypt z modułem `unicodedata` |

## 5. Znaki, bajty i długość

| Potrzeba | Polecenie |
|---|---|
| liczba bajtów (limit rozmiaru pliku) | `wc -c` |
| liczba znaków (limit tekstu dla człowieka) | `wc -m` |
| pierwsze znaki tekstu | `cut -c1-4` (uutils liczy znaki, GNU liczy bajty) |

Limit „N znaków” mierz przez `wc -m`, limit rozmiaru pliku przez `wc -c`. Przycinanie tekstu
z polskimi literami po bajtach (`head -c`) może przeciąć znak wielobajtowy.

## 6. Bezpieczny zakres użycia tr

`tr` jest bezpieczny dla znaków ASCII:

- usuwanie znaków sterujących (`tr -d '\r'`),
- zamiana separatorów (`tr ';' '\t'`, `tr ',' '\t'`),
- ściskanie powtórzeń (`tr -s ' '`),
- zamiana znaków nowej linii (`tr '\n' ','`),
- usuwanie cyfr lub znaków pojedynczych (`tr -d '0-9'`).

Nawet w tych przypadkach upewnij się, że w zbiorach nie ma polskich liter i że przetwarzany tekst
nie ma bajtów wielobajtowych w miejscach, które chcesz zmienić.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polskie litery zamienione na śmieci | polska litera w zbiorze `tr` | `sed`, `iconv`, Python |
| `ZAżółć` zamiast `ZAŻÓŁĆ` | zakres `a-z` tylko ASCII | `sed 's/.*/\U&/'` |
| uszkodzony UTF-8 w pliku wynikowym | `tr` na bajtach wielobajtowych | odtwórz z oryginału, przetwórz `sed` |
| zła długość tekstu | `wc -c` zamiast `wc -m` | `wc -m` dla znaków |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tr` · danaco-id-0226 · plik `references/bajty-i-polskie-znaki.md`
