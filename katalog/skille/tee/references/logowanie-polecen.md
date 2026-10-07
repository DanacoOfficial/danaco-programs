---
skill: tee
danaco-id: danaco-id-0224
program: tee
plik: references/logowanie-polecen.md
temat: "Zapis logu polecenia z podglądem na ekranie: tee -a, stderr, kilka przebiegów, skrypt uruchom-z-logiem.sh"
---

# Logowanie poleceń przez tee

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zapisać wynik długiego polecenia (budowa, migracja, import) do logu i
jednocześnie widzieć go na ekranie, gdy log z kilku przebiegów ma się kumulować albo gdy w logu brakuje
komunikatów błędów.

## Spis treści

1. Podstawowy wzorzec
2. Nadpisanie a dopisywanie
3. Błędy w logu: kolejność przekierowań
4. Wiele przebiegów w jednym logu
5. Skrypt uruchom-z-logiem.sh
6. Miejsce i nazwy logów
7. Kiedy tee nie jest potrzebne
8. Typowe błędy

## 1. Podstawowy wzorzec

```
npm run build 2>&1 | tee -a logi/build.log
```

`tee` czyta standardowe wejście, przekazuje je dalej na standardowe wyjście (ekran albo następny
element potoku) i jednocześnie zapisuje do wskazanego pliku. Dzięki temu log powstaje bez utraty
podglądu na żywo.

## 2. Nadpisanie a dopisywanie

| Wywołanie | Skutek dla istniejącego pliku |
|---|---|
| `tee plik` | nadpisuje plik przy każdym uruchomieniu |
| `tee -a plik` | dopisuje na końcu |

Zmierzone: `printf 'x' | tee -a te.txt`, a potem `printf 'y' | tee te.txt` zostawia w pliku
tylko `y`. Log z kilku przebiegów wymaga zatem `-a`. Dla pierwszego przebiegu `tee -a` tworzy plik,
jeśli go nie ma.

## 3. Błędy w logu: kolejność przekierowań

`tee` przechwytuje wyłącznie standardowe wyjście. Komunikaty błędów (stderr) trafiają do pliku dopiero,
gdy przekierujesz je do stdout przed potokiem:

```
polecenie 2>&1 | tee -a log.txt
```

Kolejność ma znaczenie: `2>&1` stoi przed `|`. Zapis `polecenie | tee -a log.txt 2>&1` przekierowuje
stderr samego `tee`, a nie polecenia, więc komunikaty błędów polecenia nie wejdą do pliku. Skrypt
`$SKILL_DIR/scripts/sprawdz-tee.sh` pokazuje różnicę: bez `2>&1` w pliku jest jeden wiersz,
z `2>&1` dwa.

## 4. Wiele przebiegów w jednym logu

1. Użyj `tee -a`, żeby kolejne przebiegi dopisywały się do jednego pliku.
2. Przed każdym przebiegiem wypisz nagłówek z datą, żeby w logu było widać granice:
   `date -Iseconds | tee -a log.txt`.
3. Po przebiegu zapisz kod wyjścia polecenia (zob. `references/kody-wyjscia-i-pipefail.md`).
4. Nie czyść logu poleceniem `> log.txt` bez potrzeby; stary log bywa dowodem.

## 5. Skrypt uruchom-z-logiem.sh

```
bash $SKILL_DIR/scripts/uruchom-z-logiem.sh logi/build.log npm run build
```

Skrypt uruchamia polecenie z argumentami, łączy stdout i stderr, dopisuje wynik do logu przez
`tee -a`, wypisuje wiersz `kod polecenia: <liczba>` (również do logu) i kończy się kodem polecenia.
Katalog logu jest tworzony, jeśli nie istnieje. Brak polecenia kończy się kodem 2.

## 6. Miejsce i nazwy logów

- Logi zapisuj w katalogu projektu (`logi/`) albo w `$TMPDIR`, nie w katalogu domowym konta.
- Nazwa logu mówi, czego dotyczy: `build.log`, `migracja-2026-10-07.log`.
- Logi zawierające sekrety (tokeny w poleceniach, hasła w komunikatach) traktuj jak sekrety: prawa
  0600 i brak w repozytorium.
- Duże logi z bardzo gadatliwych poleceń ogranicz przy źródle (poziom logowania programu), a nie
  filtrem po fakcie.

## 7. Kiedy tee nie jest potrzebne

| Potrzeba | Narzędzie |
|---|---|
| zapis wyniku do pliku bez podglądu | przekierowanie `>` albo `>>` |
| zapis całej sesji terminala | `script` |
| podgląd końca rosnącego logu | `tail -f` |
| wyszukiwanie w logu | `grep` |

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| log z poprzedniego przebiegu zniknął | `tee` bez `-a` nadpisał plik | `tee -a` |
| w logu nie ma błędów kompilatora | stderr nie trafił do `tee` | `2>&1` przed `\|` |
| skrypt kończy się sukcesem mimo błędu polecenia | kod wyjścia potoku to kod `tee` | `set -o pipefail` albo `PIPESTATUS` |
| plik logu nie powstaje | brak katalogu | `mkdir -p` (robi to skrypt paczki) |
| ekran zalany, a log pusty | zły argument pliku | sprawdź ścieżkę i prawa zapisu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tee` · danaco-id-0224 · plik `references/logowanie-polecen.md`
