---
name: datasette
description: "Publikuje bazę SQLite jako przeglądarkę danych w WWW i JSON API bez pisania backendu (Datasette 0.65.5): każda tabela pod adresem .json i .csv, filtry kolumn (kwota__gt, __contains), fasety, sortowanie, stronicowanie, wyszukiwanie pełnotekstowe (_search), SQL ad-hoc (?sql=), zapisane zapytania z parametrami w metadata.yml, tryb --get bez uruchamiania serwera, inspect. Używaj zawsze, gdy trzeba udostępnić dane z SQLite klientowi do przeglądania, zrobić szybkie API JSON z bazy, sprawdzić odpowiedź API w skrypcie albo zabezpieczyć publikację (wyłączony SQL, tylko odczyt, limity). Import i przekształcanie tabel robi sqlite-utils, jednorazowe zapytanie sqlite3 lub duckdb, pulpity z wykresami metabase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie datasette; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0126
  program: datasette
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.65.5"
---

# datasette

Datasette 0.65.5 (Python 3.13, SQLite 3.53.1, bez wtyczek: `datasette plugins` daje `[]`) wystawia
pliki SQLite jako strony WWW i JSON API. Agent najczęściej używa trybu `--get`: symulowane żądanie
HTTP, odpowiedź na wyjściu, bez portu i bez procesu w tle.

## Kiedy datasette, a kiedy inny program

| Zadanie | Program |
|---|---|
| przeglądarka danych lub JSON API z bazy SQLite | `datasette` |
| import CSV i JSON do SQLite, zmiana struktury tabel, FTS | `sqlite-utils` |
| jednorazowe zapytanie bez API | `sqlite3`, `sqlite-utils query`, `duckdb` |
| pulpit z wykresami dla klienta | `metabase`, statyczny raport `evidence-nowy` |
| baza z wieloma zapisującymi klientami | PostgreSQL (`psql`) i `postgrest` |

## Wywołanie

```bash
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
datasette baza.db --get '/baza/tabela.json?_shape=array'      # odpowiedź bez serwera
datasette serve -i baza.db -h 127.0.0.1 -p 17431               # serwer na czas pracy
datasette inspect baza.db                                       # tabele i liczby wierszy
```

Adresy: `/BAZA/TABELA.json` (i `.csv`), `/BAZA.json?sql=…`, `/BAZA/ZAPYTANIE.json` (zapisane
zapytanie), `/-/versions.json`, `/-/databases.json`. Nazwa bazy to nazwa pliku bez rozszerzenia.

| Parametr | Działanie |
|---|---|
| `kolumna=wartość`, `kolumna__gt=50`, `__contains`, `__startswith`, `__in=a,b`, `__isnull=1` | filtry |
| `_sort=kol`, `_sort_desc=kol` | sortowanie |
| `_facet=kol` | zliczenia wartości (`facet_results`) |
| `_search=słowo`, `_searchmode=raw` | wyszukiwanie FTS; tryb surowy pozwala na `księgow*` |
| `_shape=array`, `_col=kol`, `_size=N`, `_next=TOKEN` | kształt, kolumny, stronicowanie |

## Zasady i pułapki

1. **Do skryptów `--get`, nie serwer.** Nie trzeba pilnować portu ani zabijać procesu. Serwer
   (`serve`) uruchamiaj tylko na czas pracy człowieka, na `127.0.0.1`, i zatrzymuj po PID.
2. **`-i` dla danych tylko do oglądania.** Bez niego plik otwierany jest do zapisu i może blokować
   inne procesy; z `-i` liczby wierszy idą z pamięci podręcznej.
3. **JSON koduje polskie litery jako `\uXXXX`.** Wynik czytaj parserem (`jq`, `python3`), wtedy
   „Kraków” wraca poprawnie.
4. **Wyszukiwanie po polsku nie zna fleksji.** `_search=księgowe` nie znajdzie „księgowa”; użyj
   `_search=księgow*` z `_searchmode=raw` (bez trybu surowego gwiazdka jest cytowana i wynik jest pusty).
   Indeks FTS zakłada `sqlite-utils enable-fts … --create-triggers`.
5. **`?sql=` przyjmuje tylko SELECT, ale czyta wszystko.** Dla klienta wyłącz go (`allow_sql: false`
   w metadanych) i wystaw zapisane zapytania z parametrami `:nazwa` — wartości są wiązane, nie
   doklejane.
6. **Token `next` przepisuj dokładnie** (`Z~2F2` to zakodowane `Z/2`); ręczne `_next=2` przy kluczu
   tekstowym po cichu zwraca stronę od początku.
7. **`--get` kończy się kodem 1, gdy odpowiedź ma status 400 lub wyższy** (błąd SQL, brak tabeli,
   „Forbidden”); treść błędu i tak trafia na wyjście. W skryptach z `set -e` sprawdzaj kod jawnie.
8. Zapętlone zapytanie przerywa `--setting sql_time_limit_ms` (domyślnie 1000 ms) komunikatem
   „SQL query took too long”. Opcji `--setting allow_sql` nie ma — jest `default_allow_sql off`.

## Przepisy

Dane próbne tworzy `scripts/dane-zamowienia.sh` (tabela `zam`: 4 zamówienia z Warszawy, Krakowa
i Łodzi, klucz `nr`, indeks FTS kolumny `opis`).

### Przepis 1: filtr, sortowanie i kolumny przez --get

```bash przepis
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
sh $SKILL_DIR/scripts/dane-zamowienia.sh
datasette z.db --get '/z/zam.json?kwota__gt=50&_sort_desc=kwota&_col=kwota&_shape=array'
datasette inspect z.db | python3 -c 'import json,sys; print("wiersze:", json.load(sys.stdin)["z"]["tables"]["zam"]["count"])'
# oczekiwane: [{"nr": "Z/3", "kwota": 300.0}, {"nr": "Z/1", "kwota": 120.5}, {"nr": "Z/2", "kwota": 95.0}]
# oczekiwane: wiersze: 4
```

### Przepis 2: fasety i SQL ad-hoc z polskimi literami

```bash przepis
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
sh $SKILL_DIR/scripts/dane-zamowienia.sh
datasette z.db --get '/z/zam.json?_facet=miasto&_size=0' \
  | python3 -c 'import json,sys; print([(r["value"], r["count"]) for r in json.load(sys.stdin)["facet_results"]["miasto"]["results"]])'
datasette z.db --get '/z.json?sql=select+miasto,sum(kwota)+as+s+from+zam+group+by+miasto+order+by+s&_shape=array' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["miasto"])'
datasette z.db --get '/z.json?sql=delete+from+zam' || echo "kod=$?"
# oczekiwane: [('Warszawa', 2), ('Kraków', 1), ('Łódź', 1)]
# oczekiwane: Łódź
# oczekiwane: Statement must be a SELECT
# oczekiwane: kod=1
```

### Przepis 3: wyszukiwanie pełnotekstowe bez fleksji i z gwiazdką

```bash przepis
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
sh $SKILL_DIR/scripts/dane-zamowienia.sh
datasette z.db --get '/z/zam.json?_search=księgowe&_shape=array&_col=nr' | python3 -c 'import json,sys; print("zwykle:", [r["nr"] for r in json.load(sys.stdin)])'
datasette z.db --get '/z/zam.json?_search=ksi%C4%99gow%2A&_searchmode=raw&_shape=array&_col=nr' | python3 -c 'import json,sys; print("surowe:", [r["nr"] for r in json.load(sys.stdin)])'
# oczekiwane: zwykle: ['Z/1']
# oczekiwane: surowe: ['Z/1', 'Z/4']
```

### Przepis 4: publikacja z metadanymi — zapisane zapytanie, wyłączony SQL

```bash przepis
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
sh $SKILL_DIR/scripts/dane-zamowienia.sh
cp "$SKILL_DIR/assets/metadata.yml" metadata.yml
datasette -i z.db -m metadata.yml --get '/z/wg_klienta.json?klient=Jan+Kowalski&_shape=array'
{ datasette -i z.db -m metadata.yml --get '/z.json?sql=select+1' || true; } | grep -o '<title>Forbidden</title>'
# oczekiwane: [{"nr": "Z/3", "kwota": 300.0}, {"nr": "Z/1", "kwota": 120.5}]
# oczekiwane: <title>Forbidden</title>
```

### Przepis 5: stronicowanie i limit czasu zapytania

```bash przepis
# opcja-spoza-pomocy: --get — opcja polecenia datasette serve (datasette serve --help)
# opcja-spoza-pomocy: --setting — opcja polecenia datasette serve (datasette serve --help)
sh $SKILL_DIR/scripts/dane-zamowienia.sh
datasette z.db --get '/z/zam.json?_size=2' | python3 -c 'import json,sys; print("next:", json.load(sys.stdin)["next"])'
datasette -i z.db --setting sql_time_limit_ms 50 \
  --get '/z.json?sql=with+recursive+c(x)+as(select+1+union+all+select+x%2B1+from+c)+select+count(*)+from+c' > limit.json || echo "kod=$?"
grep -o 'SQL query took too long' limit.json
# oczekiwane: next: Z~2F2
# oczekiwane: kod=1
# oczekiwane: SQL query took too long
```

### Przepis 6: serwer na czas pracy

```bash przepis
sh $SKILL_DIR/scripts/dane-zamowienia.sh
datasette serve -i z.db -h 127.0.0.1 -p 17431 > serwer.log 2>&1 &
P=$!
trap 'kill $P 2> /dev/null' EXIT
python3 -c '
import time, urllib.request
for _ in range(40):
    try:
        print(urllib.request.urlopen("http://127.0.0.1:17431/z/zam.json?_shape=array&_col=kwota&_size=1").read().decode()); break
    except OSError: time.sleep(0.25)'
# oczekiwane: [{"nr": "Z/1", "kwota": 120.5}]
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-zamowienia.sh` | gdy potrzebujesz bazy próbnej z polskimi znakami i indeksem FTS (wszystkie przepisy) |
| `assets/metadata.yml` | gdy publikujesz bazę: wzór metadanych z wyłączonym SQL i zapisanym zapytaniem |
| `references/publikacja.md` | gdy baza ma oglądać ktoś inny: serwer, ustawienia bezpieczeństwa, wiele baz i `--crossdb`, kształty odpowiedzi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `datasette` · danaco-id-0126 · plik `SKILL.md`
