---
name: datasette
description: Paczka datasette (publikuje bazę SQLite jako przeglądarkę danych i JSON API, bez pisania kodu) i sqlite-utils (import CSV/JSON do SQLite, zapytania, transformacje tabel, indeksy) — te same autor/projekt, zaprojektowane do wspólnej pracy. Sięgaj po ten skill przy "zaimportuj ten CSV do bazy i pozwól go przeszukiwać", "udostępnij dane jako API JSON bez pisania backendu", "zmień strukturę tabeli SQLite z wiersza poleceń", "wykonaj zapytanie SQL na danych bez uruchamiania serwera". sqlite-utils przygotowuje dane, datasette je udostępnia — razem dają kompletne rozwiązanie "dane → przeglądarka/API" bez pisania własnego kodu serwera.
---

# datasette + sqlite-utils — baza SQLite jako przeglądarka danych i JSON API

## 1. Do czego służą i kiedy sięgać

Dwa narzędzia tego samego projektu (Simon Willison), zaprojektowane do współpracy w jednym
przepływie „surowe dane → przeszukiwalna baza → API/przeglądarka":

- **sqlite-utils** — scyzoryk do SQLite z wiersza poleceń: import CSV/JSON/TSV bezpośrednio do
  tabeli (z automatycznym wykryciem typów kolumn), zapytania SQL zwracające JSON, tworzenie
  indeksów, **transformacja** istniejącej tabeli (zmiana nazwy/typu kolumny, dodanie kolumny) bez
  ręcznego pisania `ALTER TABLE`.
- **datasette** — serwer/generator udostępniający dowolną bazę SQLite jako: (1) przeglądarkę
  danych w przeglądarce (tabele, filtrowanie, sortowanie, wykresy z pluginami), (2) **JSON API**
  bez pisania jakiegokolwiek kodu backendu — każda tabela i dowolne zapytanie SQL automatycznie
  dostępne pod adresem zwracającym JSON.

**Mocne strony:**
- `sqlite-utils insert plik.db tabela dane.csv --csv` — **jedna komenda** zamienia płaski plik CSV
  w tabelę SQLite z automatycznie wywnioskowanymi typami kolumn (`INTEGER`/`TEXT`), bez pisania
  `CREATE TABLE`.
- `datasette PLIK.db --get ŚCIEŻKA` — **symulacja żądania HTTP bez uruchamiania serwera** (potwierdzone
  testem) — natychmiastowy JSON, idealne do skryptowego użycia przez agenta bez zarządzania
  procesem serwera/portem.
- Prawdziwy serwer (`datasette PLIK.db`) daje **od razu** przeglądarkę danych z filtrowaniem i
  API JSON pod każdym adresem tabeli/zapytania — zero kodu własnego backendu.
- `sqlite-utils transform` zmienia strukturę **istniejącej, wypełnionej** tabeli (np. zmiana nazwy
  kolumny) bez ręcznego przepisywania danych — sqlite-utils robi to bezpiecznie pod spodem.

**Kiedy NIE używać i czym zastąpić:**
- Jednorazowa analiza pojedynczego pliku CSV bez potrzeby trwałej bazy → `qsv` (skill `qsv`) jest
  szybsze do zadania „policz/przefiltruj raz i zapomnij" — `sqlite-utils`/`datasette` mają sens,
  gdy dane mają być **przeszukiwane wielokrotnie** albo **udostępnione** dalej jako API.
- Produkcyjny serwer bazy danych z wieloma równoczesnymi zapisami → PostgreSQL (`psql`/`pg_*` w
  rejestrze serwera) — SQLite (i tym samym datasette) nie jest zaprojektowane do dużego ruchu
  zapisowego wielu równoczesnych klientów.
- Trwały serwer WWW działający 24/7 → w piaskownicy agenta `datasette` realnie działa jako
  **instancja tymczasowa na czas wywołania** (patrz sekcja 2) — do trwałego udostępnienia danych
  klientowi potrzebna osobna infrastruktura hostingowa poza zakresem tego zadania.

## 2. Uruchamianie na serwerze Nexusa

```
$ sqlite-utils --version
sqlite-utils, version 4.2.1
$ datasette --version
datasette, version 0.65.5
```

Oba to programy Python (`/danaco-nexus/danaco-programs/bin/sqlite-utils`, `/danaco-nexus/danaco-programs/bin/datasette`),
praca bezokienna, wyłącznie CPU. **`datasette plugins` na tej instalacji zwraca pustą listę `[]`**
(potwierdzone testem) — żadne dodatkowe wtyczki (np. do wykresów `datasette-vega`, eksportu
`datasette-export-notebook`) nie są zainstalowane; dostępna jest wyłącznie funkcjonalność
wbudowana (przeglądarka tabel, API JSON, podstawowe filtrowanie/sortowanie).

**Warunki pracy agenta — `datasette` jako trwały serwer**: w piaskownicy zadania `datasette
plik.db` (bez `--get`) startuje prawdziwy serwer HTTP nasłuchujący na porcie — do jednorazowego
zapytania **znacznie wygodniejszy jest tryb `--get`** (przepis 3), symulujący żądanie i kończący
proces natychmiast po zwróceniu odpowiedzi, bez zarządzania cyklem życia procesu serwera/portem w
ograniczonym środowisku wykonania `run_program`. Jeśli zadanie faktycznie wymaga żywego serwera
(np. do interakcji przez przeglądarkę), uruchom w tle z jawnym `timeout`, jak w przepisie 9.

## 3. Przegląd opcji istotnych w praktyce

### sqlite-utils

| Polecenie | Znaczenie |
|---|---|
| `insert PLIK.db TABELA DANE.csv --csv` | import CSV (`--tsv`/`--json` dla innych formatów) z automatycznym wykryciem typów kolumn |
| `tables PLIK.db` | lista tabel w bazie (JSON) |
| `schema PLIK.db [TABELA]` | wypisz `CREATE TABLE` (i indeksy) — struktura bazy/tabeli |
| `query PLIK.db "SQL"` | dowolne zapytanie SQL, wynik jako JSON |
| `create-index PLIK.db TABELA KOLUMNA` | indeks na kolumnie (przyspiesza filtrowanie/sortowanie w datasette) |
| `indexes PLIK.db` | lista istniejących indeksów |
| `transform TABELA --rename STARA NOWA` | zmiana nazwy kolumny w istniejącej tabeli (też `--type`, `--drop`, `--add-column`) |
| `rows PLIK.db TABELA` | zrzut wierszy tabeli (domyślnie tablica JSON; `--nl` – JSON Lines, jeden obiekt na wiersz; `--csv`) |
| `convert PLIK.db TABELA KOLUMNA 'KOD_PYTHON'` | transformacja wartości kolumny dowolnym wyrażeniem Python |

### datasette

| Opcja | Znaczenie |
|---|---|
| `datasette PLIK.db --get ŚCIEŻKA` | symuluje żądanie HTTP do wskazanej ścieżki **bez** uruchamiania serwera — wynik na stdout, proces kończy się natychmiast |
| `datasette PLIK.db -p PORT -h ADRES` | uruchom prawdziwy serwer HTTP |
| `datasette inspect PLIK.db` | metadane bazy (rozmiar, hash, liczba wierszy per tabela) bez uruchamiania serwera |
| `datasette plugins` | lista zainstalowanych wtyczek rozszerzających funkcjonalność |
| `/BAZA/TABELA.json` (ścieżka URL/`--get`) | JSON API tabeli — automatyczne dla **każdej** tabeli, zero konfiguracji |
| `/-/versions.json` | metadane wersji samego datasette/Pythona/SQLite — przydatne do diagnostyki środowiska |
| `?sql=...` (parametr zapytania) | wykonanie dowolnego zapytania SQL przez URL, wynik jako JSON/HTML zależnie od rozszerzenia ścieżki |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `datasette/proby/`, plik `klienci.csv` (3 wiersze).

### Przepis 1 — sqlite-utils: import CSV do nowej bazy

```
sqlite-utils insert dane.db klienci klienci.csv --csv
sqlite-utils tables dane.db
sqlite-utils schema dane.db
```
**Wynik potwierdzony testem:** `[{"table": "klienci"}]`, schemat `CREATE TABLE "klienci" ("id"
INTEGER, "imie" TEXT, "miasto" TEXT)` — typy kolumn **automatycznie wywnioskowane** z zawartości
CSV (kolumna `id` rozpoznana jako `INTEGER`), bez ręcznego definiowania struktury tabeli.

### Przepis 2 — sqlite-utils: zapytanie SQL z agregacją

```
sqlite-utils query dane.db "select miasto, count(*) as ile from klienci group by miasto"
```
**Wynik potwierdzony testem:** `[{"miasto": "Krakow", "ile": 1}, {"miasto": "Warszawa", "ile":
2}]` — pełne SQL (tu: `GROUP BY`) na zaimportowanych danych, wynik od razu jako JSON gotowy do
dalszego przetwarzania programowego.

### Przepis 3 — sqlite-utils: indeks i transformacja struktury istniejącej tabeli

```
sqlite-utils create-index dane.db klienci miasto
sqlite-utils indexes dane.db
sqlite-utils transform dane.db klienci --rename miasto lokalizacja
sqlite-utils schema dane.db
```
**Wynik potwierdzony testem:** indeks `idx_klienci_miasto` utworzony i potwierdzony w `indexes`;
po `transform --rename` schemat pokazuje kolumnę już jako `lokalizacja` (z indeksem
automatycznie zaktualizowanym do nowej nazwy) — zmiana struktury **wypełnionej** tabeli bez utraty
danych ani ręcznego przepisywania `ALTER TABLE`/migracji danych.

### Przepis 4 — datasette: symulacja żądania bez uruchamiania serwera (`--get`)

```
datasette dane.db --get '/dane/klienci.json'
```
**Wynik potwierdzony testem:** pełny JSON z wierszami tabeli, kolumnami, zapytaniem SQL
źródłowym (`{"database": "dane", "table": "klienci", "rows": [[1,1,"Jan","Warszawa"],...],
"columns": [...], "query": {"sql": "select rowid, ... limit 101", ...}}`) — proces uruchomił się,
zwrócił odpowiedź i zakończył natychmiast, **bez** otwierania żadnego portu — najwygodniejszy
sposób jednorazowego zapytania przez agenta w piaskownicy zadania.

### Przepis 5 — datasette: metadane bazy bez serwera (`inspect`)

```
datasette inspect dane.db
```
**Wynik potwierdzony testem:** `{"dane": {"hash": "62fb...", "size": 16384, "tables": {"klienci":
{"count": 3}}}}` — szybka diagnoza „ile tabel/wierszy ma ta baza i jaki ma rozmiar" bez
uruchamiania serwera ani pisania zapytania SQL.

### Przepis 6 — datasette: lista zainstalowanych wtyczek

```
datasette plugins
```
**Wynik potwierdzony testem:** `[]` — na tej instalacji **brak** dodatkowych wtyczek; dostępna
tylko funkcjonalność wbudowana w rdzeń `datasette` (bez np. wizualizacji wykresów przez
`datasette-vega`, które trzeba by doinstalować osobno, gdyby były potrzebne).

### Przepis 7 — datasette: prawdziwy serwer HTTP z zapytaniem przez curl

```
timeout 6 datasette dane.db --port 8798 -h 127.0.0.1 &
sleep 2
curl -s http://127.0.0.1:8798/dane/klienci.json
curl -s http://127.0.0.1:8798/-/versions.json
kill %1
```
**Wynik potwierdzony testem:** serwer wystartował (`Uvicorn running on http://127.0.0.1:8798`),
oba zapytania `curl` zwróciły poprawny JSON (dane tabeli i wersje: Python 3.13.15, datasette
0.65.5, SQLite), serwer poprawnie zamknięty po `kill`. `timeout` jako zabezpieczenie na wypadek,
gdyby proces serwera nie został poprawnie zatrzymany.

### Przepis 8 — łańcuch: import → indeks → zapytanie → udostępnienie jako API

```
sqlite-utils insert produkty.db produkty produkty.csv --csv
sqlite-utils create-index produkty.db produkty kategoria
datasette produkty.db --get '/produkty/produkty.json?kategoria=elektronika'
```
Pełny, typowy przepływ: import surowych danych → indeks na kolumnie używanej do filtrowania →
natychmiastowe API JSON z filtrem przez parametr URL (`?kategoria=...`), automatycznie dostępny
bez pisania jakiegokolwiek kodu warstwy API.

### Przepis 9 — sqlite-utils: zrzut wierszy jako lista obiektów JSON

```
sqlite-utils rows dane.db klienci
```
**Wynik potwierdzony testem:** domyślnie tablica obiektów JSON (`[{"id": 1, ...},
 ...]`);
z `--nl` – JSON Lines, po jednym obiekcie na wiersz, gotowe do potoku
(`sqlite-utils rows dane.db klienci --nl | jq -c 'select(.miasto=="Warszawa")'`).
**Pułapka potwierdzona testem:** flaga `--json` **nie istnieje** dla tego podpolecenia
(`Error: No such option '--json'`, sugestia: `--json-cols`/`--nl`).

### Przepis 10 — datasette: wersja jako pierwszy krok diagnostyczny środowiska

```
curl -s http://127.0.0.1:PORT/-/versions.json
```
(Wymaga działającego serwera z przepisu 7.) Zwraca dokładne wersje Pythona, datasette, silnika
ASGI (Uvicorn) i SQLite działające pod spodem — przydatne przy zgłaszaniu problemu/różnicy w
zachowaniu między środowiskami, bez potrzeby osobnego sprawdzania każdej z tych wersji z osobna.

### Przepis 11 — sqlite-utils: transformacja wartości dowolnym wyrażeniem Python (`convert`)

```
sqlite-utils convert dane.db klienci imie "value.upper()"
sqlite-utils query dane.db "select * from klienci"
```
**Wynik potwierdzony testem:** `[{"id": 1, "imie": "JAN", ...}, {"id": 2, "imie": "ANNA", ...},
{"id": 3, "imie": "PIOTR", ...}]` — wszystkie wartości kolumny `imie` zamienione na wielkie litery
**wprost w bazie** (nie tylko w wyniku zapytania) przez dowolne wyrażenie Python (`value` to
zmienna reprezentująca bieżącą wartość komórki) — dużo bardziej elastyczne niż wbudowane funkcje
SQL `UPPER()`, bo dopuszcza **dowolną** logikę Pythona (regex, biblioteki zewnętrzne, warunki).

### Przepis 12 — datasette: dowolne zapytanie SQL przez parametr URL (`?sql=`)

```
datasette dane.db --get "/dane.json?sql=select+lokalizacja,count(*)+as+n+from+klienci+group+by+lokalizacja"
```
**Wynik potwierdzony testem:** `{"ok": true, "rows": [["Krakow", 1], ["Warszawa", 2]], "columns":
["lokalizacja", "n"], "query_ms": 0.84, ...}` — dowolne zapytanie SQL (tu z `GROUP BY`) wykonane
przez sam parametr URL `?sql=...`, bez potrzeby predefiniowania go jako „zapisanego zapytania" w
konfiguracji — API SQL ad-hoc dostępne od razu dla każdej bazy podłączonej do `datasette`, przydatne
gdy agent chce zbudować URL z dynamicznie generowanym zapytaniem zamiast wywoływać osobno
`sqlite-utils query`.

### Przepis 13 — sqlite-utils: import JSON z kluczem głównym i `upsert` (pułapka wsadu)

```bash
sqlite-utils insert z.db zam zam.json --pk nr          # tablica obiektów JSON; nr TEXT PRIMARY KEY
echo '{"nr":"Z/2","kwota":95}' | sqlite-utils upsert z.db zam - --pk nr
```
Pojedynczy rekord w `upsert` aktualizuje tylko podane kolumny (pozostałe zostają). **Pułapka
potwierdzona testem (sqlite-utils 4.2.1):** gdy we wsadzie są rekordy o RÓŻNYCH zestawach kluczy
(`[{"id":1,"b":"Z"},{"id":3,"a":"n","b":"m"}]`), sqlite-utils wyrównuje je do sumy kolumn i
brakujące wartości wpisuje jako NULL – rekord `id=1` stracił kolumnę `a`. Aktualizacje częściowe
wysyłaj osobno (jeden zestaw kolumn na wsad) albo uzupełnij rekordy pełnymi danymi przed `upsert`.
`--alter` dodaje do tabeli brakujące kolumny zamiast zgłaszać błąd.

### Przepis 14 — normalizacja: `extract` wydziela słownik z klucza obcego

```bash
sqlite-utils extract z.db zam miasto --table miasta --fk-column miasto_id
sqlite-utils schema z.db
```
Wynik: nowa tabela `miasta(id INTEGER PRIMARY KEY, miasto TEXT)` z unikalnym indeksem, a w `zam`
kolumna `miasto_id INTEGER REFERENCES miasta(id)`. datasette sam rozpoznaje klucz obcy: w HTML
pokazuje nazwę miasta zamiast liczby, w CSV/JSON z `?_labels=on` dodaje kolumnę
`miasto_id_label` (sprawdzone: `Z/1,Jan Kowalski,1,Warszawa,120.5,…`).

### Przepis 15 — wyszukiwanie pełnotekstowe (FTS5)

```bash
sqlite-utils enable-fts z.db zam opis --fts5 --create-triggers   # wyzwalacze utrzymują indeks przy zmianach
sqlite-utils search z.db zam księgowe
datasette z.db --get '/z/zam.json?_search=księgowe&_shape=array'
```
Oba zwracają `Z/1` („Faktura za usługi księgowe”), a NIE `Z/4` („Konsultacja księgowa”) – FTS5
w SQLite nie ma polskiej fleksji (tokenizer `unicode61` tylko dzieli na słowa i zdejmuje
wielkość liter). Odmiany – gwiazdka prefiksowa, ALE tylko w trybie surowym: zwykłe
`?_search=księgow*` zwraca `[]` (datasette cytuje znaki specjalne), a
`?_search=ksi%C4%99gow%2A&_searchmode=raw` zwraca oba wiersze (`Z/1`, `Z/4`) – sprawdzone.
W `sqlite-utils search` odwrotnie: wyrażenie trafia do FTS bez cytowania, więc `'księgow*'`
od razu zwraca oba wiersze (`--quote` włącza cytowanie, np. dla fraz z myślnikiem). Bez
`--create-triggers` indeks starzeje się po każdym `insert`/`upsert` – wtedy
`sqlite-utils rebuild-fts z.db zam`.

### Przepis 16 — fasety, filtry kolumn, sortowanie, kształt odpowiedzi

```bash
datasette z.db --get '/z/zam.json?_facet=miasto_id&_shape=objects'                # zliczenia wartości
datasette z.db --get '/z/zam.json?kwota__gt=50&_sort_desc=kwota&_shape=array&_col=kwota'
datasette z.db --get '/z/zam.json?klient__contains=Kow&_shape=array&_col=klient'
datasette z.db --get '/z/zam.csv?_labels=on'                                        # CSV zamiast JSON
```
Sprawdzone: faseta zwraca `{"value":1,"label":"Warszawa","count":2}…`; filtr `kwota__gt=50`
z sortowaniem malejąco daje `Z/3 300.0, Z/1 120.5, Z/2 95.0`. Operatory filtrów: `__exact`,
`__not`, `__contains`, `__startswith`, `__gt/__gte/__lt/__lte`, `__in=a,b`, `__isnull=1`,
`__isblank=1`. `_shape=array` daje czystą listę obiektów (najwygodniejsze dla `jq`), `_col` /
`_nocol` wybiera kolumny (klucz główny zawsze zostaje).

### Przepis 17 — stronicowanie (`_size`, `_next`)

```bash
datasette z.db --get '/z/zam.json?_size=2' | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["next"])'
# Z~2F2  → kolejna strona: /z/zam.json?_size=2&_next=Z~2F2
```
Token `next` przepisuj DOKŁADNIE z odpowiedzi (datasette koduje `/` jako `~2F`). Pułapka
sprawdzona: ręczne `_next=2` przy kluczu tekstowym zwraca stronę od początku (`Z/1`, `Z/2`) –
bez błędu. Pętla: dopóki `next` nie jest `null`, pobieraj `next_url`. Domyślny rozmiar strony to
100 wierszy (`--setting default_page_size`), maksimum `max_returned_rows` = 1000.

### Przepis 18 — zapisane zapytania z parametrami (`metadata.yml`)

```yaml
title: Zamówienia testowe
databases:
  z:
    queries:
      wg_klienta:
        title: Zamówienia klienta
        sql: select nr, kwota from zam where klient = :klient order by kwota desc
    tables:
      zam:
        description: Zamówienia klientów biura
        sort_desc: kwota
```
```bash
datasette z.db -m metadata.yml --get '/z/wg_klienta.json?klient=Jan+Kowalski&_shape=array'
# [{"nr": "Z/3", "kwota": 300.0}, {"nr": "Z/1", "kwota": 120.5}]
```
Parametry `:nazwa` są wiązane (nie doklejane do SQL) – to bezpieczny sposób na API dla klienta
zamiast `?sql=` z danymi od użytkownika. `sort_desc` z metadanych ustawia domyślne sortowanie
tabeli.

### Przepis 19 — bezpieczeństwo i limity zapytań ad-hoc

```bash
datasette -i z.db --setting sql_time_limit_ms 50 --get '/z.json?sql=with+recursive+c(x)+as(select+1+union+all+select+x%2B1+from+c)+select+count(*)+from+c'
# {"ok": false, "error": "SQL query took too long. …"}
datasette z.db --get '/z.json?sql=delete+from+zam'
# {"ok": false, "error": "Statement must be a SELECT", "status": 400}
```
- `?sql=` przyjmuje tylko SELECT; zapytanie zapętlone przerywa `sql_time_limit_ms`
  (domyślnie 1000 ms) – nie zawiesi serwera.
- `-i` (immutable) otwiera bazę tylko do odczytu i pozwala datasette liczyć wiersze z
  pamięci podręcznej – używaj dla danych publikowanych, których nikt nie zmienia.
- Wyłączenie SQL ad-hoc dla publikacji: w `metadata.yml` wiersz `allow_sql: false` (sprawdzone:
  `?sql=` zwraca stronę „Forbidden”, tabele i zapisane zapytania działają dalej). Pułapka:
  `--setting allow_sql off` NIE istnieje (błąd „not a valid option”); jest
  `--setting default_allow_sql off`. Pobieranie całego pliku bazy wyłącza
  `--setting allow_download off`. Serwer wystawiaj tylko na `127.0.0.1`; dostęp z zewnątrz – przez
  odwrotne proxy z uwierzytelnieniem, nie przez `-h 0.0.0.0`.

## 5. Jakość, wydajność, limity, typowe błędy

- **`datasette PLIK --get ŚCIEŻKA` jest preferowanym trybem dla agenta w piaskownicy** (sekcja 2,
  przepis 4) — unika zarządzania cyklem życia procesu serwera/portem; sięgaj po prawdziwy serwer
  (przepis 7) tylko, gdy zadanie faktycznie wymaga interaktywnego dostępu przez przeglądarkę albo
  wielu kolejnych zapytań bez ponownego uruchamiania procesu.
- **`sqlite-utils rows` nie ma flagi `--json`** (przepis 9) — częsta, ale niepotrzebna pomyłka;
  domyślny format już nadaje się do potokowego przetwarzania.
- **Ta instalacja `datasette` nie ma żadnych wtyczek** (przepis 6) — funkcje zależne od wtyczek
  (wykresy, eksport do innych formatów) nie są tu dostępne bez dodatkowej instalacji, poza zakresem
  zwykłego użycia przez agenta w tej piaskownicy.
- **Typy kolumn wywnioskowane automatycznie przy imporcie CSV mogą wymagać korekty** — dla kolumn
  wyglądających jak liczby, ale semantycznie tekstowych (np. kody pocztowe z wiodącym zerem),
  sprawdź `schema` po imporcie i w razie potrzeby popraw przez `sqlite-utils transform --type`.
- **Wydajność:** wszystkie operacje na małej bazie testowej — pojedyncze dziesiątki-setki
  milisekund; SQLite skaluje się dobrze do baz rzędu gigabajtów przy typowym obciążeniu odczytu
  (dokładnie to, do czego `datasette` jest zaprojektowane — głównie odczyt/przeglądanie, nie
  intensywny, równoczesny zapis wielu klientów).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie danych przed importem**: `qsv validate`/`qsv dedup` (skill `qsv`) na surowym CSV
  → `sqlite-utils insert` → `datasette --get` jako bramka potwierdzająca poprawność importu.
- **Eksport z powrotem do CSV po transformacjach w SQLite**: `sqlite-utils query PLIK.db "SELECT
  ..." --csv` (sqlite-utils potrafi też zwracać CSV, nie tylko JSON, przez flagę `--csv` na
  `query`) → dalsza obróbka przez `qsv`.
- **Weryfikacja wyniku bez GUI:** `sqlite-utils tables PLIK.db` i `datasette inspect PLIK.db` jako
  szybkie bramki „czy baza ma oczekiwaną liczbę tabel/wierszy" po każdej operacji importu/
  transformacji; porównanie `sqlite-utils rows PLIK.db TABELA | wc -l` przed i po operacji jako
  potwierdzenie, że żadne wiersze nie zniknęły niespodziewanie.

## Checklista

- [ ] Po imporcie `sqlite-utils schema` – typy kolumn (kody pocztowe, NIP jako TEXT), klucz główny.
- [ ] Aktualizacje częściowe przez `upsert` – jeden zestaw kolumn na wsad (przepis 13).
- [ ] Indeksy na kolumnach filtrowanych/fasetowanych; FTS z `--create-triggers` dla wyszukiwania.
- [ ] Klient dostaje zapisane zapytania z parametrami, nie `?sql=` składane z jego danych.
- [ ] Publikacja: `-i`, `allow_sql: false` w metadanych, `allow_download off`, nasłuch `127.0.0.1`, serwer zatrzymany po pracy.
- [ ] Weryfikacja: `datasette inspect` (liczby wierszy), `--get` na każdy wystawiany adres.

## Ścieżka nauki

1. Przepisy 1–5 – import, zapytania, `--get`, `inspect`.
2. Przepisy 13–15 – klucze, `upsert`, normalizacja, wyszukiwanie pełnotekstowe.
3. Przepisy 16–17 – API: filtry, fasety, kształty, stronicowanie.
4. Przepisy 18–19 – zapisane zapytania i zabezpieczenia publikacji.

## 7. Licencja

`sqlite-utils` i `datasette`: oba **licencja Apache License 2.0** — wolna, użycie komercyjne bez
ograniczeń, ten sam autor/organizacja (Simon Willison / Datasette project) dla obu narzędzi
zaprojektowanych do wspólnej pracy.
