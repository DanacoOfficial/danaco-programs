# Separatory pól, liczby po polsku i dodatkowe czasowniki

Uzupełnienie SKILL.md — obsługa polskich plików CSV z Excela (średnik jako separator, przecinek jako
separator dziesiętny), dodatkowe czasowniki (`top`, `unsparsify`, `having-fields`) i funkcje tekstowe
języka DSL Millera (`put`/`filter`).

## Pułapka — `--fs` ustawia separator dla WEJŚCIA i WYJŚCIA naraz

```
mlr --icsv --fs semicolon --opprint cat pracownicy_pl.csv
```
Wynik (BŁĘDNY, nieczytelny): `imie;;;dzial;;;;pensja` — `--fs semicolon` nadpisało separator
WYJŚCIOWY formatu PPRINT (domyślnie spacja) na średnik, mieszając się z własnym wyrównaniem PPRINT.

**Poprawka — użyj `--ifs`/`--ofs` osobno, gdy formaty wejścia i wyjścia się różnią:**
```
mlr --icsv --ifs semicolon --opprint cat pracownicy_pl.csv
```
Wynik (poprawny): czytelna tabela PPRINT, separator średnika zastosowany TYLKO przy czytaniu CSV.
Zasada: `--fs` do użycia tylko gdy wejście i wyjście mają być w TYM SAMYM formacie/separatorze (np.
`--csv --fs semicolon` gdy i czytasz, i piszesz CSV ze średnikiem); w innych przypadkach `--ifs`/`--ofs`
osobno.

## Pułapka — polski separator dziesiętny (przecinek) nie jest rozpoznawany jako liczba

Plik z Excela zapisany w polskim formacie regionalnym często ma `6500,50` zamiast `6500.50`:
```
mlr --icsv --ifs semicolon --opprint put '$podwojna = $pensja * 2' pracownicy_pl.csv
```
Wynik: kolumna `podwojna` = `(error)` dla KAŻDEGO wiersza — Miller czyta `"6500,50"` jako zwykły
ciąg tekstowy (przecinek nie jest rozpoznawanym separatorem dziesiętnym), więc mnożenie przez liczbę
się nie udaje.

**Poprawka sprawdzona — zamień przecinek na kropkę PRZED użyciem jako liczby:**
```
mlr --icsv --ifs semicolon --opprint \
  put '$pensja = float(sub($pensja, ",", ".")); $podwojna = $pensja * 2' pracownicy_pl.csv
```
Wynik: `pensja` poprawnie przekonwertowana (`6500.5`), `podwojna` wyliczona poprawnie (`13001`).
`sub(pole, wzorzec, zamiennik)` zamienia PIERWSZE wystąpienie (dla liczb z jednym przecinkiem
dziesiętnym wystarczy), `float(...)` rzutuje wynikowy string na liczbę zmiennoprzecinkową. Zawsze
stosuj tę poprawkę jako PIERWSZY krok `put` przy pliku CSV pochodzącym z polskiego Excela, zanim
wykonasz jakiekolwiek dalsze obliczenia na kolumnach liczbowych.

## Dodatkowe czasowniki — przetestowane

**`top` — N najwyższych wartości pola:**
```
mlr --icsv --opprint top -n 2 -f pensja pracownicy.csv
```
Wynik: `top_idx`/`pensja_top` — 2 najwyższe wartości (9500, 8200) z automatyczną numeracją rankingu.

**`unsparsify` — wyrównanie rekordów o różnych zestawach pól (typowe po złączeniu niejednorodnego
JSON):**
```
echo '[{"a":1,"b":2},{"a":3,"c":4}]' | mlr --ijson --ocsv unsparsify
```
Wynik: `a,b,c` / `1,2,` / `3,,4` — brakujące pola wypełnione pustym ciągiem, wszystkie rekordy mają
TERAZ ten sam zestaw kolumn — niezbędne przed zapisem do CSV (który wymaga jednego stałego zestawu
nagłówków), gdy dane wejściowe (JSON, DKVP) mogą mieć zmienną liczbę pól między rekordami.

**`having-fields --at-least <pole>` — filtrowanie rekordów po TYM, jakie pola posiadają (nie po
wartościach):**
```
mlr --ijson --ocsv having-fields --at-least b niespojne.json
```
Wynik: tylko rekord `{"a":1,"b":2}` (jedyny mający pole `b`) — przydatne przy wstępnym sprzątaniu
niejednorodnych danych źródłowych przed dalszym przetwarzaniem.

## Funkcje języka DSL (`put`/`filter`) — przetestowane

```
mlr --icsv --opprint put '$imie_wielkie = toupper($imie); $dzial_krotki = sub($dzial, "Sprzedaz", "SPRZ")' pracownicy.csv
```
Wynik: `toupper()` poprawnie zamienia na wielkie litery (`ANNA`, `BARTEK`...), `sub()` zamienia
dopasowany fragment tekstu (`Sprzedaz`→`SPRZ`, inne działy bez zmian). Inne przydatne funkcje tekstowe
DSL Millera (z dokumentacji, tej samej rodziny co `sub`/`toupper`): `gsub()` (zamiana WSZYSTKICH
wystąpień, nie tylko pierwszego), `strftime()`/`strptime()` (formatowanie/parsowanie dat), `splitnx()`
(rozbicie stringa na tablicę liczb po separatorze), `fmtnum()` (formatowanie liczby wg wzorca jak
`printf`).

## Poprawna składnia `--from` (plik podany przed czasownikiem, nie jako ostatni argument)

```
mlr --icsv --opprint --from pracownicy.csv stats1 -a count -f pensja -g dzial
```
Wynik: identyczny jak podanie pliku na końcu polecenia, ale czytelniejsze w dłuższych skryptach/
potokach `then`, gdzie plik wejściowy warto widzieć od razu na początku polecenia, nie dopiero po
całym łańcuchu czasowników. **Pułapka uboczna wykryta przy tym teście:** `stats1 -a count` (bez `-f`)
kończy się błędem `-f option is required` — nawet agregat `count`, który koncepcyjnie nie potrzebuje
konkretnej wartości pola (liczy tylko rekordy), w Millerze wymaga wskazania pola przez `-f` (jego
wartości są ignorowane, liczy się tylko obecność rekordu) — zawsze podawaj `-f <dowolne_istniejące_pole>`
nawet przy czystym zliczaniu.

## Dodatkowe czasowniki — druga runda (przetestowane)

**`nest --explode --values --across-records` — rozbicie pola z listą rozdzieloną separatorem na
osobne rekordy (odwrotność scalania):**
```
mlr --csv nest --explode --values --across-records -f zadania --nested-fs "," projekty.csv
```
Wejście: `Anna,"raport,prezentacja,spotkanie"` (jeden wiersz). Wynik: TRZY osobne wiersze dla Anny
(`Anna,raport` / `Anna,prezentacja` / `Anna,spotkanie`), analogicznie dla Bartka — klasyczna
transformacja „jedna wartość listowa → wiele wierszy", częsta przy imporcie danych z pól
wielowartościowych (tagi, kategorie rozdzielone przecinkiem w jednej komórce Excela).

**`format-values` — jednolite formatowanie liczb wg wzorca `printf` (pułapka: sam `-f` nie wystarcza
dla pól wykrytych jako CAŁKOWITE):**
```
mlr --icsv --opprint format-values -f '%.2f' pracownicy.csv
```
Wynik (BEZ zmian) — `pensja`/`lata_stazu` zostały autodetekowane jako liczby CAŁKOWITE (brak kropki w
źródle), a `-f` ustawia format TYLKO dla pól typu float (`-i` osobno dla integer, domyślnie `%d`).

**Poprawka — dodaj `-n`, żeby wymusić traktowanie też pól całkowitych jako zmiennoprzecinkowych:**
```
mlr --icsv --opprint format-values -n -f "%.2f" pracownicy.csv
```
Wynik: WSZYSTKIE pola liczbowe sformatowane jednolicie (`6500.00`, `3.00` itd.) — właściwe polecenie,
gdy klient chce spójny format liczb (np. przed eksportem do systemu księgowego wymagającego zawsze 2
miejsc po przecinku).

**`strftime` — formatowanie znacznika czasu Unix (funkcja DSL, nie osobny czasownik):**
```
mlr -n put 'end { print strftime(1780000000, "%Y-%m-%d %H:%M:%S") }'
```
Wynik: `2026-05-28 20:26:40` — `mlr -n` (bez pliku wejściowego, tylko blok `end{}`) to wygodny sposób
na szybkie sprawdzenie/przeliczenie pojedynczej wartości bez potrzeby pliku danych.

**`label` — nadanie nazw kolumnom danym bez nagłówka (np. z formatu `--inidx`, kolumny numerowane):**
```
printf "Anna,6500\nBartek,8200\n" | mlr --inidx --ifs comma --ocsv label imie,pensja
```
Wynik: `imie,pensja` / `Anna,6500` / `Bartek,8200` — przydatne przy imporcie danych bez nagłówka
(logi, eksporty starszych systemów), żeby od razu nadać sensowne nazwy kolumn.

**Poprawność parsowania CSV z przecinkiem WEWNĄTRZ wartości chronionej cudzysłowem:**
```
mlr --csv cat cytaty.csv
```
gdzie `cytaty.csv` zawiera `Anna,"Kowalska, dzial IT"` — Miller poprawnie traktuje to jako DWIE
kolumny (`imie`, `opis`), NIE trzy — respektuje standardowe reguły cytowania CSV (RFC 4180), więc
dane eksportowane z Excela z opisami zawierającymi przecinki (typowe dla pól tekstowych po polsku)
parsują się bezpiecznie bez dodatkowej konfiguracji.

## Podsumowanie priorytetów przy pliku od klienta

Kolejność sprawdzenia dla NOWEGO pliku CSV od klienta, zanim zaczniesz właściwą analizę: (1) separator
pól — przecinek czy średnik (`file plik.csv` / podgląd pierwszych linii), (2) separator dziesiętny w
kolumnach liczbowych — kropka czy przecinek (zastosuj poprawkę `float(sub(...))` z góry tej strony,
jeśli przecinek), (3) kodowanie znaków — UTF-8 czy Windows-1250 (typowe dla starszych eksportów
Excela polskiego) — sprawdź `file -i plik.csv`, w razie potrzeby przekoduj `iconv -f WINDOWS-1250 -t
UTF-8` (rejestr serwera) PRZED podaniem pliku do `mlr`, który zakłada UTF-8.
