---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: błędy i dziwne wyniki duckdb przy plikach, kodowaniu, pamięci i złączeniach"
---

# Diagnoza: objaw, przyczyna, naprawa

## Kiedy czytać ten plik

Gdy `duckdb` wypisuje błąd albo wynik wygląda źle. Najpierw komunikat (pierwsza linia i fragment `LINE n`),
potem tabela. Kod wyjścia 1 oznacza błąd SQL lub pliku.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Conversion Error: CSV Error on Line: N` | tekst w kolumnie wykrytej jako liczba lub data | `types=` dla kolumny albo `all_varchar=true` i `try_cast`; linia N to numer w pliku |
| `The CSV Reader does not support the encoding: "windows-1250"` | błędna nazwa | `encoding='CP1250'` |
| `File is not latin-1 encoded` | plik jest CP1250 | `encoding='CP1250'` |
| litery `Za¿ó³æ`, `Ĺ` | złe kodowanie bez błędu | właściwe `encoding=`; kontrola wierszy z `ł`, `ó`, `ź` |
| `Could not parse string "brak" according to format specifier` | `strptime` na złej dacie | `try_strptime` i rozliczenie NULL |
| `not possible to automatically detect the CSV parsing dialect` | wiersze o różnej liczbie pól | `delim`, `quote`, `header` jawnie; `strict_mode=false`; `ignore_errors` |
| jedna kolumna w wyniku, liczby jako tekst | polski CSV | `delim=';'`, `decimal_separator=','` |
| NIP bez zera na początku | wykryty jako liczba | `types={'NIP':'VARCHAR'}` |
| wynik `count(*)` jest za duży względem poprawnego | `JOIN` na niejednoznacznym kluczu | `scripts/kontrola-joinu.sql`, unikalność klucza |
| `NOT IN` nic nie zwraca | NULL na liście | `ANTI JOIN` lub `NOT EXISTS` |
| `"suma":"12000"` w JSON | `HUGEINT` | `::BIGINT` albo `::DECIMAL(18,2)` |
| wykres z lukami w osi czasu | miesiące bez danych | `scripts/szereg-czasowy.sql` |
| `Out of Memory Error` | duże `DISTINCT`, okno lub złączenie bez limitu | `memory_limit`, `temp_directory`, mniej kolumn, partie |
| zapytanie wolne na CSV | każde zapytanie parsuje cały plik | `COPY` do Parquet raz |
| `IO Error: Could not set lock on file` | drugi proces pisze do `.duckdb` | `-readonly` dla czytelników |
| `Catalog Error: Copy Function with name xlsx does not exist` | rozszerzenie `excel` nie załadowane | `LOAD excel;` przed `COPY` |
| `Extension ... could not be loaded`/`INSTALL` błąd | brak sieci lub zamknięty katalog domowy | nakładka ustawia katalog w pamięci podręcznej; `INSTALL` wymaga sieci |
| `\xC5\xBB` w kolumnie z SQLite | kolumna bez typu jako BLOB | `SET sqlite_all_varchar=true` przed `ATTACH` |
| kody `^[[90m` w pliku | tryb tabelaryczny | `-csv`, `-json`, `-markdown` |
| `Parser Error: syntax error at or near "SELECT"` po kilku poleceniach | brak średnika między poleceniami | `;` między instrukcjami w `-c` |
| `Binder Error: column ... must appear in the GROUP BY` | kolumna niezagregowana | `GROUP BY ALL` |
| `Catalog Error: Table ... does not exist` | literówka lub inny katalog | podpowiedź „Did you mean” w komunikacie; `pwd` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/diagnoza.md`
