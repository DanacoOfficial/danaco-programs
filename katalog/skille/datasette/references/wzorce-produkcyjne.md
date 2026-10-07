# Wzorce produkcyjne: datasette + sqlite-utils

## Import JSON zamiast CSV

```
sqlite-utils insert dane.db zdarzenia zdarzenia.json --json
```

`sqlite-utils` obsługuje `--json` analogicznie do `--csv` — dla listy obiektów JSON każdy klucz
najwyższego poziomu staje się kolumną, z automatycznie wywnioskowanym typem (podobnie jak przy
CSV). Dla zagnieżdżonych struktur JSON (obiekt w obiekcie) `sqlite-utils` domyślnie spłaszcza do
kolumny tekstowej z zawartością JSON — do pełnej normalizacji zagnieżdżonych danych do osobnych,
powiązanych tabel potrzebna dodatkowa logika (`sqlite-utils` ma flagi `--flatten` do częściowego
automatycznego spłaszczenia zagnieżdżonych obiektów w osobne kolumny z prefiksem).

## Publikacja wielu baz naraz z jednym poleceniem

```
datasette baza1.db baza2.db --get '/-/databases.json'
```

`datasette` obsługuje wiele plików `.db` jednocześnie — każdy staje się osobną „bazą" widoczną pod
własną ścieżką URL (`/baza1/...`, `/baza2/...`), przydatne przy łączeniu danych z kilku niezależnych
źródeł/eksportów klienta w jeden, spójny interfejs przeglądania bez ich scalania w jeden plik.

## Zapisane zapytania (canned queries) w metadanych

```yaml
# metadata.yml
databases:
  dane:
    queries:
      top-miasta:
        sql: |
          SELECT lokalizacja, COUNT(*) as ile
          FROM klienci
          GROUP BY lokalizacja
          ORDER BY ile DESC
```

```
datasette dane.db --metadata metadata.yml --get '/dane/top-miasta.json'
```

Zapytanie zdefiniowane raz w pliku metadanych staje się dostępne pod **własnym, czytelnym**
adresem URL (`/dane/top-miasta.json`) zamiast długiego `?sql=...` w każdym wywołaniu — lepsze dla
zapytań używanych wielokrotnie/udostępnianych dalej jako stały adres API.

## Ograniczenie zapytań ad-hoc dla bezpieczeństwa (tryb tylko-do-odczytu z ograniczeniami)

```
datasette dane.db --setting default_allow_sql off
```

Wyłącza możliwość wykonywania dowolnego SQL przez parametr `?sql=` (przepis 12 głównego pliku),
zostawiając tylko przeglądanie predefiniowanych tabel/zapytań zapisanych — rozsądne ustawienie,
jeśli baza ma być udostępniona **komuś innemu** niż sam agent/deweloper (np. jako demo dla
klienta), żeby uniknąć ryzyka kosztownych/nieprzewidzianych zapytań ad-hoc.

## Eksport wyniku zapytania od razu do CSV (sqlite-utils, nie tylko JSON)

```
sqlite-utils query dane.db "select * from klienci" --csv > wynik.csv
```

`sqlite-utils query` domyślnie zwraca JSON, ale flaga `--csv` daje wynik od razu w formacie CSV —
przydatne, gdy docelowym odbiorcą wyniku zapytania jest arkusz kalkulacyjny albo dalszy potok
`qsv`, bez pośredniego kroku konwersji JSON→CSV.

## Diagnostyka wolnych zapytań

```
datasette dane.db --get '/dane.json?sql=...' 2>&1 | python3 -c "import json,sys; print(json.load(sys.stdin)['query_ms'])"
```

Pole `query_ms` w odpowiedzi JSON (potwierdzone w przepisie 12 głównego pliku: `0.84` ms dla
prostego `GROUP BY` na małej tabeli) daje dokładny czas wykonania **samego** zapytania SQL, bez
narzutu uruchomienia procesu `datasette` — przydatne przy diagnozowaniu, czy powolna odpowiedź to
wina zapytania SQL (brak indeksu — patrz `create-index` w przepisie 3 głównego pliku) czy czegoś
innego w łańcuchu (np. narzutu sieciowego przy prawdziwym serwerze HTTP).

## Backup/migracja: eksport całej bazy do SQL

```
sqlite3 dane.db .dump > kopia.sql
sqlite3 nowa-baza.db < kopia.sql
```

Standardowe narzędzie `sqlite3` (osobny program w rejestrze serwera, nie część `sqlite-utils`) do
pełnego zrzutu/odtworzenia bazy jako czysty SQL — przydatne do wersjonowania struktury+danych w
git jako czytelny plik tekstowy, albo do migracji bazy między środowiskami bez kopiowania
binarnego pliku `.db` (który może zawierać niezatwierdzone strony WAL, jeśli baza była otwarta
przez proces w trakcie kopiowania).

## Uwaga o trwałości procesu w piaskownicy agenta

Ponieważ katalog roboczy zadania znika po jego zakończeniu (patrz warunki pracy agenta), plik
`.db` utworzony przez `sqlite-utils insert` w jednym wywołaniu `run_program` jest dostępny w
kolejnym wywołaniu **tego samego** zadania (ten sam katalog roboczy), ale nie przetrwa między
zupełnie odrębnymi zadaniami — jeśli baza ma być trwała między sesjami z użytkownikiem, musi
zostać jawnie oddana jako wynik (`zwroc`) i ponownie dostarczona jako plik wejściowy przy kolejnym
wywołaniu, tak jak każdy inny plik roboczy w tej piaskownicy.

## Szybkie porównanie: sqlite-utils query vs datasette --get dla tego samego zapytania

Oba narzędzia mogą wykonać to samo zapytanie SQL i zwrócić JSON — `sqlite-utils query` jest
bezpośrednim, minimalnym wywołaniem silnika SQLite (szybsze uruchomienie, brak narzutu inicjalizacji
serwera ASGI), podczas gdy `datasette --get` uruchamia pełną aplikację serwerową w trybie
symulowanym, więc niesie ze sobą dodatkowe pola odpowiedzi (`query_ms`, `truncated`,
`allow_execute_sql`) przydatne przy dalszej integracji z warstwą API, ale zbędne przy zwykłym,
jednorazowym zapytaniu skryptowym — dla czystej analizy danych bez potrzeby API wybierz
`sqlite-utils query`, dla przygotowania/testowania faktycznego punktu końcowego API wybierz
`datasette --get`.
