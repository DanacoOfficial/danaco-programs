---
skill: tr
danaco-id: danaco-id-0226
program: tr
plik: references/koniec-linii-i-separatory.md
temat: "Praktyczne zastosowania tr: CRLF na LF, separatory CSV i TSV, ściskanie spacji, usuwanie znaków, import plików z Windows"
---

# Końce linii i separatory z tr

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dostajesz plik z Windows (końce linii CRLF), zamieniasz separator pól,
sprzątasz powtórzone spacje albo przygotowujesz dane do dalszego przetwarzania w potoku.

## Spis treści

1. Końce linii CRLF i LF
2. Wykrywanie i usuwanie CR skryptem
3. Separatory pól
4. Ściskanie powtórzeń
5. Usuwanie znaków
6. Zamiana nowych linii
7. Import pliku z Windows krok po kroku
8. Typowe błędy

## 1. Końce linii CRLF i LF

Pliki z Windows kończą wiersze dwoma bajtami: CR (`\r`) i LF (`\n`). Pliki z Linuksa używają samego LF.
Pozostałe CR psują porównania (`diff` widzi różnicę), wyświetlanie (`^M` na końcach wierszy)
i dalsze przetwarzanie (CR trafia do ostatniej kolumny). Usunięcie CR:

```
tr -d '\r' < eksport-windows.csv > eksport.csv
```

`tr` czyta wyłącznie standardowe wejście i nie przyjmuje nazwy pliku jako argumentu, więc plik
podajesz przekierowaniem `<`.

Podgląd: `cat -A plik` pokazuje końce linii (`linia^M$` dla CRLF, `linia$` dla LF) i tabulatory
(`^I`).

## 2. Wykrywanie i usuwanie CR skryptem

```
bash $SKILL_DIR/scripts/wykryj-crlf.sh eksport-windows.csv eksport.csv
```

Skrypt liczy znaki CR (`tr -cd '\r' < plik | wc -c`), wypisuje wiersz
`znaków CR w <plik>: <liczba>` i, gdy podano drugi argument, zapisuje wersję bez CR, po czym
wypisuje liczbę CR w wyniku (powinno być 0). Plik nieczytelny kończy się kodem 1.

## 3. Separatory pól

Przykłady z rejestru programów:

```
tr -d '\r' < eksport-windows.csv | tr ';' '\t' > eksport.tsv
```

| Potrzeba | Zapis |
|---|---|
| średnik na tabulator | `tr ';' '\t'` |
| przecinek na tabulator | `tr ',' '\t'` |
| tabulator na średnik | `tr '\t' ';'` |
| kreska na podkreślenie | `tr '-' '_'` |

Ograniczenie: zamiana działa na wszystkich wystąpieniach znaku, także tych w cudzysłowach. CSV z
polami w cudzysłowach (`"Kowalski, Jan",Kraków`) przetwarzaj programem do CSV (`mlr`, `qsv`,
`duckdb`), a nie `tr` ani `cut`.

## 4. Ściskanie powtórzeń

```
printf 'a   b    c\n' | tr -s ' '        # a b c
```

Opcja `-s` zastępuje ciąg powtórzonych znaków jednym. Przydaje się do wyjścia programów
wyrównujących kolumny spacjami, zanim wytniesz pole (`cut -d' '`).

## 5. Usuwanie znaków

```
echo 'a1b2c3' | tr -d '0-9'            # abc
tr -d '\r' < plik                      # CR
```

Opcja `-d` usuwa wszystkie wystąpienia wskazanych znaków. Zakres `0-9` oznacza cyfry ASCII.

## 6. Zamiana nowych linii

```
printf 'a\nb\nc\n' | tr '\n' ','       # a,b,c,
tr -d '\n' < plik                      # wszystko w jednym wierszu
```

Zamiana `\n` na przecinek pozostawia przecinek po ostatnim elemencie. Do łączenia listy bez
końcowego separatora użyj `paste -sd,` lub `sed`.

## 7. Import pliku z Windows krok po kroku

```
cat -A plik.txt | head -3                         # linia1^M$ : końce CRLF
tr -d '\r' < plik.txt > plik.unix
file plik.txt                                     # wskazuje też kodowanie
iconv -f cp1250 -t utf-8 plik.unix > plik.utf8    # polskie znaki z Windows-1250
```

Kolejność: najpierw CR, potem kodowanie. Konwersja kodowania to zadanie `iconv`, nie `tr`.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `tr: ...` po podaniu nazwy pliku | `tr` czyta tylko stdin | `tr -d '\r' < plik` |
| `^M` na końcach linii | CRLF z Windows | `tr -d '\r'` |
| ostatnia kolumna ma niewidoczny znak | zostało CR | usuń CR przed `cut` lub `awk` |
| przecinek na końcu po zamianie `\n` | zamiana każdego `\n` | `paste -sd,` |
| polskie litery zniekształcone po imporcie | kodowanie cp1250 | `iconv -f cp1250 -t utf-8` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tr` · danaco-id-0226 · plik `references/koniec-linii-i-separatory.md`
