---
name: qsv
description: "qsv 23.0.1: bardzo szybkie operacje na plikach CSV i TSV (76 podpoleceń, silnik Rust z jemalloc i Polars): statystyki i typy kolumn (stats), tabele częstości (frequency), filtrowanie wyrażeniem regularnym (search), wybór kolumn (select), sortowanie i deduplikacja (sort, dedup), łączenie (join, joinp), SQL na CSV (sqlp), walidacja RFC4180 i JSON Schema (validate, schema), konwersje do Excela, Parquet, SQLite i JSON. Sięgaj po qsv przy „policz, przefiltruj, zsumuj kolumny CSV”, „statystyki zbioru”, „połącz dwa pliki CSV po kluczu”, „SQL na CSV”, „sprawdź poprawność CSV”. Złożone złączenia na wielu plikach to duckdb, strumień rekordów mlr, analiza w kodzie python-dane."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program qsv: MIT lub Unlicense (do wyboru)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0204
  program: qsv
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "23.0.1"
---

# qsv — szybkie operacje na CSV

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Podpolecenia i opcje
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

`qsv` to zestaw 76 podpoleceń do pracy z plikami CSV i TSV w wierszu poleceń.
Obejmuje liczenie wierszy i statystyki, filtrowanie i łączenie, SQL oraz walidację.

Jak jest zbudowany:

- napisany w Rust z alokatorem jemalloc;
- przetwarza pliki strumieniowo, więc radzi sobie z plikami większymi niż pamięć;
- ma silnik Polars (`sqlp`, `joinp`, `pivotp`);
- podpolecenia łączy się potokiem (`|`), z `-` jako oznaczeniem standardowego wejścia.

### Mocne strony na tym serwerze

- Szybkość: statystyki 500 000 wierszy policzone w 0,26 s.
- Kompletność: statystyki, częstości, filtry, łączenie, SQL, walidacja i konwersje w jednym narzędziu.
- SQL na plikach CSV przez Polars (`sqlp`).
- Konwersje do Excela, Parquet, SQLite i JSON.

### Kiedy użyć `qsv`

- statystyki dużego CSV;
- połączenie albo odfiltrowanie plików CSV;
- zapytanie SQL do CSV;
- sprawdzenie poprawności i schematu pliku CSV;
- konwersja CSV do Excela, Parquet lub SQLite.

### Kiedy nie używać

- Złożone złączenia i agregacje na wielu plikach: `duckdb`.
- Przekształcenia rekordów w strumieniu: `mlr`.
- Analiza w kodzie, wykresy, modele: `python-dane`.
- Dane w JSON: `jq`.
- Arkusz z formułami i stylami: narzędzia Excela.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| złożone złączenia i agregacje na wielu plikach | `duckdb` | SQL analityczny na plikach |
| przekształcenia rekordów w strumieniu | `mlr` | alternatywa dla potoku `qsv` |
| analiza w kodzie, wykresy | `python-dane` | pandas lub polars |
| trwała baza z wieloma tabelami | `sqlite-utils`, `datasette` | import raz, potem zapytania |
| struktura JSON | `jq` | `qsv` robi tylko konwersję |
| mały plik do zerknięcia | `column -s, -t`, `less` | `qsv` opłaca się przy operacjach |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/qsv` |
| Program | `/danaco-nexus/danaco-programs/kod/qsv/program/qsv` (skrypt uruchamiający `exec …/qsv "$@"`) |
| Wersja | 23.0.1 (`qsv --version`) |
| Lista podpoleceń | `qsv --list` |
| Opis w rejestrze | `danaco-id-0204`, dział `dane` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dane`.
- Praca bez okna; część podpoleceń wykorzystuje wiele rdzeni.
- Pomocnicze pliki (indeksy, cache statystyk) powstają obok danych; próby kieruj do `$TMPDIR`.

## 4. Podpolecenia i opcje

| Grupa | Podpolecenia |
|---|---|
| podgląd i metadane | `count`, `headers`, `table`, `color`, `flatten`, `sniff`, `slice`, `sample`, `lens` |
| selekcja i filtr | `select`, `search`, `searchset`, `exclude`, `dedup`, `sort`, `sortcheck`, `reverse` |
| statystyka | `stats`, `moarstats`, `frequency`, `pragmastat` |
| łączenie i kształt | `cat`, `join`, `joinp`, `pivotp`, `transpose`, `explode`, `implode`, `split`, `partition` |
| SQL i skrypty | `sqlp`, `luau`, `template`, `apply`, `replace` |
| walidacja i schemat | `validate`, `schema`, `safenames`, `fixlengths` |
| konwersje | `excel`, `json`, `jsonl`, `tojsonl`, `to`, `readstat`, `geoconvert` |
| duże pliki | `index`, `extsort`, `extdedup`, `snappy` |

### Wspólne opcje

| Opcja | Znaczenie |
|---|---|
| `-s`, `--select` | wybór kolumn |
| `-d`, `--delimiter` | separator pól; dla polskich plików często `';'` |
| `--no-headers` | plik bez wiersza nagłówka |
| `-o`, `--output` | plik wyjściowy |
| `-` | standardowe wejście |

`qsv PODPOLECENIE --help` daje pełną listę opcji danego podpolecenia.

### Wzorce wywołań

Liczba rekordów:

```
qsv count dane.csv
```

Statystyki w czytelnej tabeli:

```
qsv stats dane.csv | qsv table
```

Filtr i wybór kolumn:

```
qsv search -s klient Kowalski dane.csv | qsv select id,kwota -
```

Tabela częstości wartości kolumny:

```
qsv frequency -s miasto dane.csv
```

SQL na pliku (tabela `_t_1`):

```
qsv sqlp dane.csv "SELECT miasto, SUM(kwota) AS suma FROM _t_1 GROUP BY miasto"
```

Opis każdej grupy podpoleceń z wynikami prób: `references/statystyki-sql-i-laczenie.md`, `references/walidacja-konwersje-i-wydajnosc.md` i `references/podpolecenia-dodatkowe.md`.

## 5. Zasady pracy

- **Najpierw rozpoznanie.** Plik z nieznanego źródła przejdź przez `qsv sniff` i `qsv validate`, potem `stats` i `frequency`.
- **Nagłówek i separator.** Plik bez nagłówka: `--no-headers`; separator inny niż przecinek: `-d`.
- **Kolejność w potoku.** Filtruj i zawężaj najpierw, sortuj i agreguj później.
- **`dedup` po `sort`.** Deduplikacja wymaga danych posortowanych po kluczu.
- **SQL zamiast długiego łańcucha.** `sqlp` robi agregacje i złączenia w jednym przebiegu.
- **Bramka danych.** Schemat z pliku wzorcowego i `validate` na kolejnych dostawach.
- **Pliki pomocnicze.** `*.idx`, `*.stats.csv` i `*.schema.json` powstają obok danych; pracuj na kopii w `$TMPDIR`.
- **Powtarzalność.** `sample --seed` daje tę samą próbkę.

## 6. Przepisy

Większość przepisów używa pliku próbnego `dane.csv` o kolumnach `id,klient,kwota,miasto` i sumie kwot 5350.
Plik oraz słownik `miasta.csv` tworzy skrypt `scripts/dane-probne.sh`, wywoływany na początku przepisu.

### 6.1. Liczba rekordów

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv count dane.csv
# oczekiwane: 5
```

### 6.2. Suma kolumny przez SQL

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv sqlp dane.csv "SELECT SUM(kwota) AS suma FROM _t_1" 2>/dev/null
# oczekiwane: 5350
```

Komunikat o kształcie wyniku idzie na stderr, więc w potoku czytaj tylko stdout.

### 6.3. Suma kolumny ze statystyk

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv stats dane.csv | qsv select field,sum | qsv search -s field kwota
# oczekiwane: kwota,5350
```

### 6.4. Wybór i wykluczenie kolumn

```bash przepis
printf 'id,klient,kwota\n1,Kowalski,1200\n' > m.csv
qsv select '!id' m.csv | head -1
# oczekiwane: klient,kwota
```

### 6.5. Filtrowanie wyrażeniem regularnym

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv search -s klient Kowalski dane.csv | qsv select id,kwota -
# oczekiwane: 3,2500
```

### 6.6. Tabela częstości

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv frequency -s miasto dane.csv | qsv select value,count | qsv search -s value Krakow
# oczekiwane: Krakow,1
```

### 6.7. Sortowanie i deduplikacja po kluczu

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv sort -s klient dane.csv | qsv dedup -s klient - 2>/dev/null | qsv count -
# oczekiwane: 3
```

### 6.8. Agregacja SQL po grupach

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv sqlp dane.csv "SELECT miasto, SUM(kwota) AS suma FROM _t_1 GROUP BY miasto ORDER BY suma DESC" 2>/dev/null | head -2
# oczekiwane: Krakow,2500
```

### 6.9. Łączenie dwóch plików po kluczu

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv join miasto dane.csv miasto miasta.csv | qsv select klient,miasto,wojewodztwo -
# oczekiwane: malopolskie
```

### 6.10. Wycinek wierszy

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv slice -s 1 -e 3 dane.csv | qsv count -
# oczekiwane: 2
```

### 6.11. Walidacja i schemat

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv validate dane.csv
qsv schema dane.csv
test -s dane.csv.schema.json && echo schemat-utworzony
# oczekiwane: Valid
# oczekiwane: schemat-utworzony
```

### 6.12. Konwersja do Excela i JSON Lines

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv to xlsx wynik.xlsx dane.csv
test -s wynik.xlsx && echo xlsx-gotowy
qsv tojsonl dane.csv | awk 'END {print "wierszy json: " NR}'
# oczekiwane: xlsx-gotowy
# oczekiwane: wierszy json: 5
```

### 6.13. Podmiana i zmiana wielkości liter

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv replace 'Gdansk' 'Gdańsk' -s miasto dane.csv | qsv search -s miasto 'Gdańsk' | qsv count -
qsv apply operations upper miasto dane.csv | qsv search -s miasto WARSZAWA | qsv count -
# oczekiwane: 2
```

### 6.14. Separator średnik i polskie sortowanie bajtowe

```bash przepis
printf 'a;b\n1;2\n' > p.csv
qsv select -d ';' b p.csv | tail -1
printf 'id,m\n1,Łódź\n2,Warszawa\n' | qsv sort -s m | qsv select m | tail -1
# oczekiwane: 2
# oczekiwane: Łódź
```

Sortowanie bajtowe stawia Ł po Z.

### 6.15. Indeks i pamięć podręczna statystyk

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
qsv index dane.csv
test -s dane.csv.idx && echo indeks-gotowy
# oczekiwane: indeks-gotowy
```

### 6.16. Raport jakości pliku

```bash przepis
sh "$SKILL_DIR/scripts/dane-probne.sh"
sh "$SKILL_DIR/scripts/raport-jakosci.sh" dane.csv 2>/dev/null | awk '/Wierszy/'
# oczekiwane: Wierszy oryginalnie: 5, po deduplikacji: 5
```

### 6.17. Statystyki dużego pliku

```bash przepis-bez-uruchomienia
# powód: wymaga dużego pliku CSV klienta; czas zależy od serwera
/usr/bin/time -v qsv stats duzy.csv 2>&1 | awk '/Elapsed/'
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwszy wiersz danych ginie | plik bez nagłówka | `--no-headers` |
| `dedup` zostawia duplikaty | dane nieposortowane po kluczu | `sort -s klucz` przed `dedup` |
| cały wiersz w jednej kolumnie | separator inny niż przecinek | `-d ';'` albo `QSV_DEFAULT_DELIMITER`; `qsv sniff` |
| `sqlp` nie widzi tabeli | zła nazwa tabeli | `_t_1` dla pierwszego pliku, `_t_2` dla drugiego |
| `(1, 1)` w potoku | `sqlp` wypisuje kształt na stderr | czytaj tylko stdout |
| Ł, Ś, Ż na końcu po sortowaniu | `qsv sort` porządkuje bajtowo | polski porządek daje `sort` pod `pl_PL` |
| plik `<nazwa>.stats.csv` obok wejścia | `stats` zapisuje pamięć podręczną | kopiuj CSV do katalogu roboczego |
| wyniki nieaktualne po edycji | stary indeks `.idx` | `qsv clean` albo `qsv index` |
| `to xlsx` bez formuł | qsv przenosi dane, nie formatowanie | narzędzia Excela |
| polskie znaki „krzaczą się” | wejście nie w UTF-8 | przekoduj; `sniff` pokaże kodowanie |

## 8. Weryfikacja wyniku

- Liczba rekordów zgadza się z oczekiwaną (`qsv count`).
- Suma kolumny z `stats` zgadza się z sumą z `sqlp`.
- `qsv validate` potwierdza `Valid` dla pliku wynikowego.
- Wynik `join` ma tyle wierszy, ile spodziewane po rodzaju złączenia.
- Po `dedup` liczba rekordów równa się liczbie unikalnych kluczy.
- Pliki pomocnicze (`*.idx`, `*.stats.csv`) nie trafiły do repozytorium.

## 9. Licencja programu

`qsv` jest udostępniany na licencji MIT lub Unlicense, do wyboru (dziedzictwo `xsv`).

Licencja zezwala na:

- dowolne użycie, w tym komercyjne;
- modyfikację;
- redystrybucję.

Wersja 23.0.1 na tym serwerze zawiera silnik Polars (`sqlp`, `joinp`, `pivotp`), Luau oraz konwersje do Parquet, XLSX, SQLite i PostgreSQL.

## 10. Procedury krok po kroku

### 10.1. Pierwszy kontakt z nowym plikiem CSV

1. Skopiuj plik do katalogu roboczego (`$TMPDIR`), bo `qsv` zapisuje pliki pomocnicze obok danych.
2. Rozpoznaj format: `qsv sniff plik.csv` (separator, kodowanie, typy).
3. Sprawdź poprawność: `qsv validate plik.csv`.
4. Policz rekordy: `qsv count plik.csv`.
5. Zrób obraz zawartości: `qsv stats plik.csv | qsv table`.
6. Dla kolumn kategorycznych: `qsv frequency -s kolumna plik.csv`.

### 10.2. Podsumowanie po grupach

1. Sprawdź nazwy kolumn: `qsv headers plik.csv`.
2. Napisz zapytanie: `qsv sqlp plik.csv "SELECT grupa, SUM(wartosc) FROM _t_1 GROUP BY grupa"`.
3. Czytaj tylko stdout; stderr zawiera kształt wyniku.
4. Zweryfikuj sumę całkowitą ze `stats`.

### 10.3. Dodanie słownika do danych

1. Przygotuj plik słownika z kolumną klucza.
2. Połącz: `qsv join klucz dane.csv klucz slownik.csv`.
3. Dla złączeń zewnętrznych dodaj `--left`, `--right` albo `--full`.
4. Dla dużych zbiorów użyj `joinp`.
5. Porównaj liczbę wierszy przed i po.

### 10.4. Bramka jakości dla powtarzalnej dostawy

1. Na pliku wzorcowym wygeneruj schemat: `qsv schema wzorzec.csv`.
2. Przejrzyj `enum` i zakresy; usuń te, które wynikają z małej próbki.
3. Dla kolejnych dostaw: `qsv validate dostawa.csv wzorzec.csv.schema.json`.
4. Niezgodność kończy się kodem błędu i blokuje dalsze kroki.

### 10.5. Eksport do innych formatów

1. Excel: `qsv to xlsx wynik.xlsx dane.csv`.
2. Parquet: `qsv to parquet dane.parquet dane.csv`.
3. SQLite: najpierw `qsv safenames dane.csv`, potem `qsv to sqlite`.
4. JSON Lines: `qsv tojsonl dane.csv`.

### 10.6. Duży plik

1. Zbuduj indeks: `qsv index duzy.csv`.
2. Do próbki użyj `qsv sample --seed 1 1000 duzy.csv`.
3. Do sortowania i deduplikacji użyj `extsort` i `extdedup`.
4. Pliki tymczasowe kieruj do `$TMPDIR`.

### 10.7. Dzielenie pliku

1. Na części po N wierszy: `qsv split -s N katalog/ plik.csv`.
2. Według wartości kolumny: `qsv partition kolumna katalog/ plik.csv`.
3. Katalog wyjściowy trzymaj w `$TMPDIR` przy próbach.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| podpolecenie | osobna operacja `qsv`, np. `stats` albo `sqlp` |
| RFC4180 | specyfikacja formatu CSV, którą sprawdza `validate` |
| JSON Schema | opis struktury danych, generowany przez `schema` |
| Polars | silnik zapytań używany przez `sqlp` i `joinp` |
| jemalloc | alokator pamięci przyspieszający przetwarzanie |
| indeks | plik `.idx` umożliwiający swobodny dostęp do wierszy |
| JSON Lines | jeden obiekt JSON w każdym wierszu pliku |
| `_t_1` | nazwa pierwszej tabeli w zapytaniu `sqlp` |
| Parquet | kolumnowy format plików do analityki |

## 12. Najczęstsze pytania

**Jak policzyć rekordy pliku?**
`qsv count plik.csv`; wynik nie zawiera nagłówka.

**Dlaczego `dedup` nie usuwa duplikatów?**
Dane nie są posortowane po kluczu. Wykonaj `qsv sort -s klucz`.

**Jak wczytać plik ze średnikami?**
`-d ';'` albo zmienna `QSV_DEFAULT_DELIMITER`.

**Jak zrobić zapytanie SQL na pliku?**
`qsv sqlp plik.csv "SELECT … FROM _t_1"`.

**Jak sprawdzić, czy plik jest poprawnym CSV?**
`qsv validate plik.csv`.

**Czy `qsv` czyta pliki większe niż pamięć?**
Tak, większość podpoleceń przetwarza strumieniowo; do sortowania użyj `extsort`.

**Skąd pliki `.stats.csv` i `.idx`?**
`stats` i `index` zapisują je obok danych; usuwa je `qsv clean`.

**Czym różni się `join` od `joinp`?**
`joinp` używa silnika Polars i bywa szybszy przy dużych zbiorach.

**Czy `qsv` zachowa formuły Excela?**
Nie. Przenosi dane, nie formatowanie.

## 13. Lista kontrolna przed oddaniem

- [ ] Nagłówek i separator rozpoznane (`sniff`).
- [ ] Plik zwalidowany (`validate`).
- [ ] `dedup` poprzedzony `sort` po tym samym kluczu.
- [ ] Wynik `sqlp` czytany tylko ze stdout.
- [ ] Suma kontrolna ze `stats` zgadza się z wynikiem zapytania.
- [ ] Liczby rekordów przed i po wyjaśnione.
- [ ] Praca na kopii pliku w `$TMPDIR`, pliki pomocnicze usunięte.
- [ ] Wynik konwersji sprawdzony (`test -s`).
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/statystyki-sql-i-laczenie.md](references/statystyki-sql-i-laczenie.md) | gdy liczysz statystyki, częstości, filtrujesz, deduplikujesz, łączysz pliki albo piszesz SQL do CSV |
| [references/walidacja-konwersje-i-wydajnosc.md](references/walidacja-konwersje-i-wydajnosc.md) | gdy budujesz bramkę danych, konwertujesz formaty, dzielisz pliki albo pracujesz na pliku większym niż pamięć |
| [references/podpolecenia-dodatkowe.md](references/podpolecenia-dodatkowe.md) | gdy potrzebujesz `apply`, `select '!kolumna'`, `stats --everything`, `schema`, indeksu albo porównania z innymi narzędziami |
| [scripts/dane-probne.sh](scripts/dane-probne.sh) | gdy trzeba utworzyć plik próbny `dane.csv` i słownik `miasta.csv` używane w przepisach |
| [scripts/raport-jakosci.sh](scripts/raport-jakosci.sh) | gdy trzeba wykonać pełny raport jakości nowego pliku CSV |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qsv` · danaco-id-0204 · plik `SKILL.md`
