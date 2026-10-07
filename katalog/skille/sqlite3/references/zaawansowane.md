# sqlite3 — materiały zaawansowane

Uzupełnienie do `SKILL.md`. Czytaj, gdy zadanie wymaga indeksów, funkcji okienkowych,
zapytań rekurencyjnych, strojenia wydajności albo migracji schematu. Wszystkie przykłady
przetestowane w `../proby/` na `baza.db` z tabelą `klienci(id, nazwa, kraj)`.

## Spis treści

1. Indeksy i plan zapytania (`EXPLAIN QUERY PLAN`)
2. Funkcje okienkowe (window functions)
3. UPSERT (`INSERT ... ON CONFLICT`)
4. Zapytania rekurencyjne (CTE)
5. Strojenie wydajności masowego zapisu
6. Migracja schematu bez przestoju
7. Typowe błędy i ich naprawa
8. Bezpieczeństwo: wstrzyknięcia SQL i uprawnienia plikowe

## 1. Indeksy i plan zapytania

```bash
sqlite3 baza.db "CREATE INDEX idx_kraj ON klienci(kraj);"
sqlite3 baza.db "EXPLAIN QUERY PLAN SELECT * FROM klienci WHERE kraj='PL';"
```
Wynik: `SEARCH klienci USING INDEX idx_kraj (kraj=?)` — potwierdza, że silnik użył indeksu,
a nie pełnego skanu tabeli (`SCAN klienci`). Zasada praktyczna: indeksuj kolumny używane
w `WHERE`, `JOIN ... ON` i `ORDER BY` w tabelach powyżej kilku tysięcy wierszy; na
mniejszych tabelach indeks zwykle nic nie daje (SQLite i tak skanuje całość szybciej niż
narzut na utrzymanie indeksu). Indeks częściowy (`CREATE INDEX ... WHERE warunek`) ma sens,
gdy zapytania zawsze filtrują po tym samym warunku (np. `WHERE status='aktywny'`).

## 2. Funkcje okienkowe

```bash
sqlite3 baza.db "SELECT nazwa, kraj, row_number() OVER (PARTITION BY kraj ORDER BY nazwa) AS poz FROM klienci;"
```
Dostępne od SQLite 3.25+ (ten serwer ma 3.53, więc pełne wsparcie): `row_number()`, `rank()`,
`dense_rank()`, `lag()`, `lead()`, `sum() OVER (...)` jako suma narastająca. Przydatne przy
raportach rankingowych („top N w grupie") bez pisania kodu po stronie klienta.

## 3. UPSERT — wstaw albo zaktualizuj

```bash
sqlite3 baza.db "INSERT INTO klienci(id,nazwa,kraj) VALUES (1,'Acme SA','PL')
  ON CONFLICT(id) DO UPDATE SET nazwa=excluded.nazwa;"
```
`excluded.kolumna` odnosi się do wartości, która spowodowała konflikt. Zastępuje wzorzec
„sprawdź czy istnieje, potem UPDATE albo INSERT" jedną atomową instrukcją — ważne przy
imporcie danych z zewnętrznego źródła, gdzie te same rekordy mogą się powtarzać między
uruchomieniami.

## 4. Zapytania rekurencyjne (CTE)

```bash
sqlite3 baza.db "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x<5) SELECT * FROM cnt;"
```
Podstawa do: generowania sekwencji dat/liczb bez tabeli pomocniczej, przechodzenia struktur
drzewiastych (kategorie z rodzicem, struktura katalogów zapisana w tabeli), list rozwiniętych
rekurencyjnie. Warunek stopu (`WHERE x<5`) jest obowiązkowy — bez niego zapytanie nie
zakończy się.

## 5. Strojenie wydajności masowego zapisu

Domyślnie każdy `INSERT` poza jawną transakcją to osobne potwierdzenie na dysku (fsync).
Dla importu tysięcy wierszy przez skrypt (nie przez `.import`, który sam grupuje operacje):

```sql
PRAGMA synchronous = NORMAL;   -- bezpieczne przy WAL, szybsze niż FULL
BEGIN TRANSACTION;
-- tysiące INSERT
COMMIT;
```

Rząd wielkości: pojedyncze `INSERT`y poza transakcją potrafią ograniczać się do
dziesiątek-setek operacji/s (dysk fsync), w transakcji — dziesiątki tysięcy/s. Dodatkowo
`PRAGMA journal_mode=WAL;` na początku sesji zmniejsza rywalizację odczyt/zapis. Nie zostawiaj
`synchronous=OFF` na danych, na których zależy trwałość — przy awarii zasilania baza może się
uszkodzić.

## 6. Migracja schematu bez przestoju

SQLite nie ma pełnego `ALTER TABLE` (np. nie usunie kolumny wprost w starszych wersjach,
choć 3.35+ na tym serwerze obsługuje `ALTER TABLE ... DROP COLUMN`). Bezpieczny wzorzec na
zmiany strukturalne:

```sql
BEGIN;
ALTER TABLE klienci RENAME TO klienci_stara;
CREATE TABLE klienci(id INTEGER PRIMARY KEY, nazwa TEXT, kraj TEXT, nip TEXT);
INSERT INTO klienci(id,nazwa,kraj) SELECT id,nazwa,kraj FROM klienci_stara;
DROP TABLE klienci_stara;
COMMIT;
```
Cała operacja w jednej transakcji — albo się powiedzie w całości, albo baza wraca do stanu
sprzed migracji przy błędzie.

## 7. Typowe błędy i ich naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `database is locked` | inny proces trzyma zapis (brak WAL albo długa transakcja) | włącz `PRAGMA journal_mode=WAL;`, skróć transakcje, sprawdź `lsof plik.db` |
| `.import` wstawił wiersz nagłówka jako dane | tabela już istniała przed importem | usuń ten wiersz albo importuj do nowej tabeli, żeby nagłówek stał się definicją kolumn |
| Sortowanie polskich liter nie po kolei | domyślne porównanie binarne (bajtowe) | `ORDER BY kolumna COLLATE NOCASE` (tylko ASCII) albo zbuduj kolumnę klucza sortowania po stronie aplikacji |
| Plik `.db` rośnie mimo `DELETE` danych | strony po usunięciu nie są automatycznie zwalniane | `VACUUM;` albo `PRAGMA auto_vacuum=INCREMENTAL;` ustawione przed pierwszym zapisem |
| `disk I/O error` przy zapisie na współdzielonym katalogu sieciowym | SQLite wymaga poprawnego blokowania plików (`flock`), którego część systemów plików sieciowych nie gwarantuje | trzymaj bazy robocze na lokalnym dysku katalogu roboczego zadania, nie na zasobie sieciowym |
| Baza „uszkodzona" po twardym wyłączeniu procesu w trakcie zapisu | brak `COMMIT`/przerwana transakcja | `PRAGMA integrity_check;`; jeśli źle — `.recover`: `sqlite3 zla.db ".recover" \| sqlite3 nowa.db` |

## 8. Bezpieczeństwo: wstrzyknięcia SQL i uprawnienia plikowe

- W wierszu poleceń SQL trafia do bazy dosłownie — jeśli budujesz zapytanie ze zmiennej
  pochodzącej od użytkownika (np. wpisany przez klienta tekst wyszukiwania), **nie** wklejaj
  go bezpośrednio w cudzysłów powłoki. Preferuj sterownik języka programowania z parametrami
  wiązanymi (`?` w Pythonie/`sqlite3`, Node/`better-sqlite3`) zamiast budowania SQL-a jako
  tekstu w skrypcie powłoki, gdy dane wejściowe pochodzą spoza kontrolowanego środowiska.
- Plik `.db` dziedziczy zwykłe uprawnienia systemu plików — jeśli zawiera dane wrażliwe,
  ustaw `chmod 600` i trzymaj go w katalogu roboczym zadania (poza zasięgiem innych zadań
  w piaskownicy), ewentualnie zaszyfruj `gpg -c` przed przeniesieniem poza sesję.
- `ATTACH DATABASE` pozwala dołączyć dowolny plik wskazany ścieżką — w środowisku
  wieloużytkownikowym waliduj ścieżkę przed użyciem w `ATTACH`, żeby zadanie nie dołączyło
  przypadkiem cudzej bazy.
