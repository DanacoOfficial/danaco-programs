---
skill: datasette
danaco-id: danaco-id-0126
program: datasette
plik: references/publikacja.md
temat: "Publikacja bazy dla klienta: serwer, metadane, uprawnienia, limity, wiele baz"
---

# Publikacja bazy przez datasette

## Kiedy czytać ten plik

Gdy baza ma być oglądana przez kogoś innego niż agent: działający serwer, zapisane zapytania zamiast
`?sql=`, wyłączenie pobierania pliku, limity czasu, kilka baz w jednym interfejsie.

## Serwer na czas pracy

```bash
# opcja-spoza-pomocy: --setting — opcja polecenia datasette serve (datasette serve --help)
datasette serve -i baza.db -h 127.0.0.1 -p 17431 -m metadata.yml \
  --setting allow_download off --setting sql_time_limit_ms 500 > serwer.log 2>&1 &
echo $! > datasette.pid
# ... praca ...
kill "$(cat datasette.pid)"
```

- `-i` (immutable) otwiera plik tylko do odczytu i pozwala liczyć wiersze z pamięci podręcznej;
  plik bazy w trybie zapisu (`datasette baza.db`) trzyma połączenie i może blokować zapisy innych
  procesów.
- Nasłuch wyłącznie na `127.0.0.1` i porcie spoza zakresów usług; dostęp z zewnątrz tylko przez odwrotne
  proxy z uwierzytelnieniem (Caddy), nigdy `-h 0.0.0.0`.
- Zatrzymuj po PID. Stałą publikację (usługa systemd, domena) zleca właściciel.

## Ustawienia bezpieczeństwa

| Ustawienie | Działanie |
|---|---|
| `allow_sql: false` w metadanych bazy | `?sql=` zwraca stronę „Forbidden”, tabele i zapisane zapytania działają |
| `--setting default_allow_sql off` | to samo dla wszystkich baz (opcji `allow_sql off` nie ma) |
| `--setting allow_download off` | wyłącza pobieranie całego pliku `.db` |
| `--setting sql_time_limit_ms N` | przerywa zapytanie po N ms (domyślnie 1000) |
| `--setting max_returned_rows N` | górna granica wierszy w odpowiedzi (domyślnie 1000) |
| zapisane zapytanie z `:parametr` | wartość jest wiązana, nie doklejana do SQL |

`?sql=` przyjmuje wyłącznie `SELECT` (inne polecenia: `Statement must be a SELECT`), ale nadal
pozwala czytać każdą tabelę — dla danych klienta wyłączaj go i wystawiaj zapisane zapytania.

## Wiele baz i złączenia między nimi

```bash
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
# opcja-spoza-pomocy: --crossdb — opcja polecenia datasette serve (datasette serve --help)
datasette sprzedaz.db klienci.db --get '/-/databases.json'
datasette sprzedaz.db klienci.db --crossdb --get '/_memory.json?sql=select+count(*)+from+sprzedaz.zam+join+klienci.k+using(nr)'
```

Każdy plik to osobna ścieżka (`/sprzedaz/…`, `/klienci/…`); `--crossdb` dołącza bazy do wspólnej
bazy `_memory`, w której można je łączyć z prefiksem nazwy pliku.

## Kształty i formaty odpowiedzi

| Parametr | Wynik |
|---|---|
| `_shape=array` | lista obiektów (najwygodniejsza dla `jq`) |
| `_shape=objects` | obiekt z `rows` jako lista obiektów i metadanymi |
| `_shape=arrayfirst` | lista pierwszych wartości wierszy |
| `.csv` zamiast `.json` | CSV; `_labels=on` dodaje etykiety kluczy obcych |
| `_col`, `_nocol` | wybór kolumn (klucz główny zostaje) |
| `_size`, `_next` | rozmiar strony i token następnej strony z pola `next` |

Odpowiedź JSON koduje polskie litery jako `\u0142`; czytaj ją parserem JSON (`jq`, `python3 -c json`),
a nie wyrażeniem regularnym na tekście.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `datasette` · danaco-id-0126 · plik `references/publikacja.md`
