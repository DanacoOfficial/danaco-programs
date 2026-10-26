---
skill: faker
danaco-id: danaco-id-0133
program: faker
plik: references/jakosc-danych-i-skrypty.md
temat: "Jakość danych testowych z biblioteki Faker: sumy kontrolne, unikalność, PESEL z datą i płcią, rekordy powiązane w skryptach, łączenie z duckdb i qsv"
---

# Jakość danych testowych i skrypty z biblioteką

**Kiedy czytać ten plik.** Sięgnij po niego, gdy dane mają być spójne w obrębie rekordu (ta sama osoba z imieniem, PESEL-em i adresem), unikalne (klucze, NIP, e-mail), gdy trzeba udowodnić poprawność sum kontrolnych albo gdy generujesz więcej niż kilkaset rekordów. Pomiary wykonano 02.10.2026, Faker 40.39.0, 10 000 wartości każdego typu, `Faker.seed(7)`.

## Dlaczego skrypt, a nie wiele wywołań CLI

- Każde wywołanie `faker` tworzy niezależny obiekt, więc kolejne wywołania `faker name` i `faker nip` nie dotyczą tej samej osoby.
- Rekord z wieloma powiązanymi polami wymaga biblioteki w skrypcie Pythona.
- Interpreter z zainstalowaną biblioteką: `/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python3`.

## Skrypty w paczce

| Skrypt | Wynik |
|---|---|
| `scripts/generuj-klientow.py` | `klienci.json`: pięć rekordów firm (nazwa, NIP, REGON, adres, e-mail, telefon, osoba kontaktowa), napis `zapisano 5 klientow` |
| `scripts/generuj-zamowienia.py` | `zamowienia.csv`: siedem wierszy z kwotą i datą, napis `zapisano zamowienia.csv` |
| `scripts/sprawdz-nip.py` | sprawdza sumę kontrolną NIP czytanych ze standardowego wejścia |

Plik `zamowienia.csv` wczytuje `duckdb` bez konfiguracji typów: `read_csv_auto` rozpoznało `kwota` jako liczbę, a `data` jako datę. Próba dała 7 wierszy i sumę kwot 4146,61 dla ziarna 99.

## Wyniki sprawdzeń jakości

| Sprawdzenie | Wynik |
|---|---|
| suma kontrolna NIP (wagi 6, 5, 7, 2, 3, 4, 5, 6, 7; modulo 11) | 10 000 z 10 000 poprawnych |
| suma kontrolna PESEL | 10 000 z 10 000 |
| suma kontrolna REGON 9-cyfrowy (wagi 8, 9, 2, 3, 4, 5, 6, 7) | 10 000 z 10 000 |
| IBAN PL (modulo 97 równe 1) | 10 000 z 10 000 |
| unikalność `f.nip()` w 10 000 wywołań | 9 999 unikalnych, duplikat już przy 10 tys. |
| `f.unique.nip()` w 20 000 wywołań | 20 000 unikalnych |
| `f.pesel(date_of_birth=date(2003,5,17), sex='F')` | `03251745823`: miesiąc 25 (rok 2000 i dalej), parzysta cyfra płci, suma poprawna |
| `f.name()` | 1229 z 5000 z tytułem „pan” lub „pani” |
| powtarzalność `Faker.seed(7)` w tej samej wersji | identyczne wartości |

## Wnioski praktyczne

### Unikalność

- Klucze i pola unikalne w bazie (NIP, e-mail, login) generuj przez `f.unique.<metoda>()`.
- Zwykłe wywołania kolidują, a import kończy się błędem `UNIQUE` albo `duplicate key`.

### Imiona i nazwiska

- Do kolumn „imię” i „nazwisko” używaj `f.first_name()` i `f.last_name()`.
- Dla płci: `first_name_female`, `last_name_female`, bo polskie nazwiska odmieniają się według płci.
- `f.name()` dokłada tytuły.

### PESEL spójny z rekordem

- Użyj `f.pesel(date_of_birth=…, sex='F')` albo `'M'`.
- Wiek i datę urodzenia w rekordzie wylicz z tej samej daty.

### Ziarno i wersja biblioteki

- Ziarno daje powtarzalność tylko w tej samej wersji biblioteki.
- Po aktualizacji dane mogą się zmienić.
- Do testów z oczekiwanymi wartościami zapisz wygenerowany zbiór do pliku (JSON lub CSV) zamiast generować go przy każdym uruchomieniu.

### Dane fikcyjne

- NIP, PESEL i REGON przechodzą sumę kontrolną, ale nie wskazują istniejącego podmiotu.
- Nie sprawdzaj ich w usługach zewnętrznych (GUS, biała lista VAT).
- Nie wysyłaj ich klientom jako przykładów prawdziwych osób.

### Pola specyficzne dla lokalizacji

- Nie każde pole istnieje w każdej lokalizacji; część bez tłumaczenia spada po cichu na domyślne `en_US`.
- Pola `nip`, `pesel`, `regon` istnieją dla `pl_PL`.
- Dla krytycznych pól sprawdź wynik ręcznie przed użyciem w dużej partii.

## Łączenie z innymi programami

| Program | Zastosowanie |
|---|---|
| `duckdb` | `read_csv_auto` i `read_json_auto` do szybkiej weryfikacji typów i agregacji |
| `sqlite-utils` | `sqlite-utils insert` do bazy SQLite z danymi testowymi |
| `qsv` | `qsv stats zamowienia.csv` daje statystyki kolumn (min, max, rozkład) |
| `mlr` | przetwarzanie wygenerowanych CSV w potoku |
| `jq` | filtrowanie wygenerowanych JSON |
| `datasette` | przeglądarka danych nad wygenerowanym SQLite |

## Weryfikacja wygenerowanych plików

- JSON: `python3 -m json.tool < klienci.json > /dev/null` kończy się kodem 0, gdy plik jest poprawny.
- CSV: `duckdb -c "SELECT count(*) FROM read_csv_auto('zamowienia.csv');"` zwraca liczbę wierszy.
- NIP: `faker -l pl_PL -r 20 -s '' nip | python3 scripts/sprawdz-nip.py` wypisuje `poprawne: 20 z 20`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faker` · danaco-id-0133 · plik `references/jakosc-danych-i-skrypty.md`
