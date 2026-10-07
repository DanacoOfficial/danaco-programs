---
skill: tr
danaco-id: danaco-id-0226
program: tr
plik: references/skladnia-zbiorow-znakow.md
temat: "Składnia tr: zbiory znaków, zakresy, sekwencje specjalne, opcje -d, -s i -c, długość zbiorów, wejście ze stdin"
---

# Składnia tr: zbiory znaków i opcje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz wywołanie `tr` i chcesz mieć pewność co do znaczenia zbiorów, zakresów
i opcji, albo gdy `tr` wypisuje błąd lub zwraca nieoczekiwany wynik.

## Spis treści

1. Postać wywołania
2. Zbiory znaków i zakresy
3. Sekwencje specjalne
4. Opcje
5. Długość zbiorów przy zamianie
6. Wejście
7. Przykłady
8. Typowe błędy

## 1. Postać wywołania

```
tr [OPCJE] ZBIÓR1 [ZBIÓR2]
```

Bez opcji `tr` zamienia kolejne znaki ze `ZBIÓR1` na odpowiadające im znaki ze `ZBIÓR2`. Z opcją `-d`
usuwa znaki ze `ZBIÓR1` (drugiego zbioru nie podaje się). Z opcją `-s` zastępuje powtórzenia znaków
jednym wystąpieniem. Dane czyta ze standardowego wejścia i pisze na standardowe wyjście.

## 2. Zbiory znaków i zakresy

| Zapis | Znaczenie |
|---|---|
| `abc` | trzy znaki: a, b, c |
| `a-z` | litery ASCII od a do z (bez polskich liter z ogonkami) |
| `A-Z` | wielkie litery ASCII |
| `0-9` | cyfry ASCII |

Zbiory ujmuj w apostrofy, żeby powłoka nie interpretowała znaków specjalnych: `tr 'a-z' 'A-Z'`.

## 3. Sekwencje specjalne

| Zapis | Znak |
|---|---|
| `\n` | nowa linia (LF) |
| `\r` | powrót karetki (CR) |
| `\t` | tabulator |
| `\\` | ukośnik wsteczny |

W apostrofach przekazujesz `\r` do `tr` bez zmian, a `tr` sam je interpretuje: `tr -d '\r'`. W
przykładach z rejestru programów: `tr -d '\r' < eksport-windows.csv | tr ';' '\t' > eksport.tsv`.

## 4. Opcje

| Opcja | Znaczenie |
|---|---|
| `-d` | usuń znaki ze zbioru |
| `-s` | zastąp powtórzenia znaku jednym |
| `-c` | użyj dopełnienia zbioru (wszystkie znaki poza wskazanymi) |

Opcja `-c` pozwala na przykład policzyć znaki danego rodzaju: `tr -cd '\r' < plik | wc -c` zostawia
tylko CR i liczy je. Skrypt `$SKILL_DIR/scripts/wykryj-crlf.sh` używa tej techniki. Opcja `-c` nie była
sprawdzana dla polskich liter; zachowanie dopełnienia dla znaków wielobajtowych jest bajtowe.

## 5. Długość zbiorów przy zamianie

Przy zamianie znaki odpowiadają sobie pozycyjnie: pierwszy ze `ZBIÓR1` na pierwszy ze `ZBIÓR2` itd.
Gdy `ZBIÓR2` jest krótszy, jego ostatni znak jest powtarzany dla pozostałych znaków `ZBIÓR1`.
Przykład: `tr 'abc' 'x'` zamienia a, b i c na x. Dlatego zawsze sprawdzaj długości zbiorów, a przy
zamianach wielu znaków na wiele podaj zbiory równej długości.

## 6. Wejście

`tr` czyta wyłącznie standardowe wejście. Nazwa pliku jako argument nie jest akceptowana. Zamiast
`tr -d '\r' plik` użyj `tr -d '\r' < plik` albo `cat plik | tr -d '\r'`. Zapis do tego samego pliku, z
którego czytasz (`tr ... < plik > plik`), opróżnia plik; zapisuj do nowego pliku i dopiero potem
podmień.

## 7. Przykłady

| Zadanie | Wywołanie | Wynik |
|---|---|---|
| separator | `echo 'a;b' \| tr ';' ','` | `a,b` |
| separator na tabulator | `printf 'a;b;c\n' \| tr ';' '\t'` | `a<TAB>b<TAB>c` |
| ściśnięcie spacji | `printf 'a   b\n' \| tr -s ' '` | `a b` |
| wielkie litery ASCII | `echo ala \| tr 'a-z' 'A-Z'` | `ALA` |
| usunięcie cyfr | `echo 'a1b2' \| tr -d '0-9'` | `ab` |
| nowe linie na przecinki | `printf 'a\nb\n' \| tr '\n' ','` | `a,b,` |
| liczba CR w pliku | `tr -cd '\r' < plik \| wc -c` | liczba |

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik opróżniony po `tr ... < plik > plik` | czytanie i zapis tego samego pliku | zapis do nowego pliku |
| nieoczekiwana zamiana wielu znaków na jeden | krótszy `ZBIÓR2` | zbiory równej długości |
| powłoka rozwija `*` lub `[` w zbiorze | brak apostrofów | `'...'` wokół zbiorów |
| polskie litery zniekształcone | zbiór z literami nie-ASCII | `sed`, `iconv` (zob. `references/bajty-i-polskie-znaki.md`) |
| `\r` nie usuwa CR | zbiór w cudzysłowach z podwójnym zapisem | `'\r'` w apostrofach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tr` · danaco-id-0226 · plik `references/skladnia-zbiorow-znakow.md`
