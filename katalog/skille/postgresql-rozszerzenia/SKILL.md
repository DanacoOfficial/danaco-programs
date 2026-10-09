---
name: postgresql-rozszerzenia
description: "Rozszerzenia PostgreSQL 18 dostarczane jako osobne pakiety poza główną instalacją — pgvector (wektory, wyszukiwanie semantyczne KNN, indeksy HNSW/IVFFlat) i PostGIS (geometrie, odległości geograficzne, indeksy przestrzenne GIST), włączane przez ustawienie klastra `extension_control_path`, nie przez standardową ścieżkę systemową. Sięgaj po ten skill, gdy trzeba dodać wyszukiwanie semantyczne (embeddingi) albo dane przestrzenne DO ISTNIEJĄCEJ bazy PostgreSQL zamiast trzymać je w osobnym silniku (Qdrant dla wektorów, plik SHP dla geometrii) — jedna baza, jedno źródło prawdy, zapytania SQL łączące dane biznesowe z wektorami/geometrią w jednym `SELECT`."
license: "pgvector — licencja PostgreSQL License (permisywna, zbliżona do MIT/BSD). PostGIS — licencja GNU GPLv2 (silnik), z komponentami na licencjach pochodnych (GEOS: LGPL, PROJ: MIT). Oba wolne, bez ograniczeń komercyjnych typowych dla użycia jako rozszerzenie bazy danych klienta."
---

# postgresql-rozszerzenia — pgvector i PostGIS w PostgreSQL 18

## 1. Do czego służy ta paczka i kiedy sięgać (pgvector, postgis)

Dwa rozszerzenia PostgreSQL zainstalowane na tym serwerze jako **osobne pakiety POZA** główną
instalacją silnika (`/danaco-nexus/danaco-programs/serwery/pgvector/`, `/danaco-nexus/danaco-programs/serwery/postgis/`),
włączane w klastrze przez ustawienie `extension_control_path` (funkcja PostgreSQL 18) zamiast
standardowej ścieżki systemowej `$system` — dokładnie ten sam mechanizm, którego używa skill
`postgresql` do własnej instalacji silnika, rozszerzony tutaj o dodatkowe ścieżki.

- **pgvector** — nowy typ danych `vector` plus indeksy `HNSW`/`IVFFlat` do wyszukiwania najbliższych
  sąsiadów (KNN) po podobieństwie wektorowym — dokładnie ta sama funkcja co `qdrant` (skill osobny),
  ale WEWNĄTRZ PostgreSQL, jedną bazą danych z resztą danych biznesowych.
- **PostGIS** — typy `geometry`/`geography`, funkcje przestrzenne (`ST_Distance`, `ST_Contains`,
  `ST_AsText`...), indeksy `GIST` — pełny GIS wewnątrz relacyjnej bazy, bez eksportu do plików SHP/
  GeoJSON dla samych obliczeń.

**Mocne strony:**
- **Jedna baza, jedno zapytanie SQL łączące dane biznesowe z wektorami/geometrią** — potwierdzone
  testem (przepis 8): filtr po zwykłej kolumnie tekstowej (`jezyk='pl'`) połączony z sortowaniem po
  odległości wektorowej (`ORDER BY embedding <=> zapytanie`) w JEDNYM `SELECT`, bez łączenia dwóch
  osobnych systemów.
- **Wynik geograficzny spójny z niezależnym obliczeniem** — potwierdzone testem (przepis 7):
  `ST_Distance` na tych samych współrzędnych dało **3388,0 m**, praktycznie identyczne z
  niezależnym obliczeniem `geopandas`/`pyproj` w skillu `dane-przestrzenne` (3386,4 m dla analogicznych
  punktów) — potwierdzona spójność metodologii między silnikami.
- **Transakcyjność PostgreSQL obejmuje też wektory/geometrię** — wstawienie dokumentu z embeddingiem
  i aktualizacja innej tabeli biznesowej w JEDNEJ transakcji, z pełnym `ROLLBACK` w razie błędu —
  czego nie da łatwo osiągnąć przy osobnej bazie wektorowej obok relacyjnej.

**Kiedy NIE używać i czym zastąpić:**
- **Bardzo duża skala wyszukiwania wektorowego** (miliony-miliardy wektorów, potrzeba dedykowanej
  infrastruktury skalowanej poziomo) → `qdrant` (skill osobny) — wyspecjalizowany silnik wektorowy
  skaluje się lepiej niż PostgreSQL przy ekstremalnych wolumenach.
- **Dane przestrzenne jako PLIKI do wymiany z klientem** (SHP, GeoJSON, KML) → `dane-przestrzenne`
  (`ogr2ogr`/`gdalwarp`) — PostGIS trzyma dane W BAZIE, konwersję do/z plików nadal robi `ogr2ogr`
  (który zresztą umie ładować bezpośrednio do PostGIS, patrz sekcja 6).
- **Prosta baza bez potrzeby wektorów/geometrii** → zwykły `postgresql` bez tych rozszerzeń —
  nie każda baza potrzebuje żadnego z nich.

**Zamienniki na serwerze:** `qdrant` (wektory jako osobny, wyspecjalizowany silnik),
`dane-przestrzenne` (geometria jako pliki/Python, bez bazy danych), `postgresql` (sam silnik, bez
tych dwóch rozszerzeń, jeśli zadanie ich nie wymaga).

## 2. Uruchamianie na serwerze Nexusa

```
postgres --version   # PostgreSQL 18.6 (Ubuntu 18.6-0ubuntu0.26.04.1)
cat /danaco-nexus/danaco-programs/serwery/pgvector/program/usr/share/postgresql/18/extension/vector.control
# default_version = '0.8.1', module_pathname = '$libdir/vector'
cat /danaco-nexus/danaco-programs/serwery/postgis/program/usr/share/postgresql/18/extension/postgis-3.control
# default_version = '3.6.2', module_pathname = '$libdir/postgis-3'
```
Pliki `.control`/`.sql` rozszerzeń leżą POZA standardowym katalogiem `share/postgresql/18/extension`
głównej instalacji — trzeba wskazać je jawnie klastrowi przy starcie (sekcja 3). Podobnie pliki
`.so` (kod maszynowy funkcji) leżą w `.../lib/postgresql/18/lib/` każdego pakietu, poza standardowym
`$libdir` głównej instalacji.

**Klaster próbny** (sprawdzone 02.10.2026: pgvector 0.8.1, PostGIS 3.6.2 na PostgreSQL 18.6):
ten sam wzorzec co w skillu `postgresql` — `initdb` w katalogu roboczym, `pg_ctl start` z gniazdem
w tym katalogu i portem z własnego zakresu, `pg_ctl stop -m fast` na końcu. **Jedyna różnica
względem zwykłego `postgresql`: DWA dodatkowe wpisy w `postgresql.conf` PRZED pierwszym startem**
(`extension_control_path`, `dynamic_library_path` — dokładna, przetestowana składnia w sekcji 3) —
bez nich `CREATE EXTENSION vector`/`CREATE EXTENSION postgis` zawiodą z komunikatem „extension is
not available”, mimo że pliki rozszerzenia fizycznie istnieją na dysku.

## 3. Przegląd konfiguracji i poleceń istotnych w praktyce

**Konfiguracja klastra (dopisać do `postgresql.conf` PRZED pierwszym `pg_ctl start`):**
```
extension_control_path = '$system:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/share/postgresql/18:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/share/postgresql/18'
dynamic_library_path = '$libdir:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/lib/postgresql/18/lib:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/lib/postgresql/18/lib'
```
**Pułapka potwierdzona testem, krytyczna dla `extension_control_path`:** ścieżki podaje się do
katalogu `.../18` (BEZ końcowego `/extension`) — PostgreSQL SAM dokleja `/extension` przy
przeszukiwaniu. Podanie ścieżki JUŻ zawierającej `/extension` na końcu (co wydaje się bardziej
intuicyjne, patrząc na strukturę katalogów) daje ciche niepowodzenie: żaden błąd przy starcie
serwera, `SHOW extension_control_path` pokazuje dokładnie to, co wpisano, ale `SELECT * FROM
pg_available_extensions` mimo to nie widzi rozszerzenia — potwierdzone bezpośrednim porównaniem obu
wariantów w tej sesji testowej (przepisy 3–4).

| Polecenie SQL | Działanie |
|---|---|
| `CREATE EXTENSION vector;` | włącza typ `vector(N)` i operatory odległości w bieżącej bazie |
| `<->` / `<=>` / `<#>` | odległość euklidesowa / kosinusowa / iloczyn skalarny (ujemny) między wektorami — używane w `ORDER BY` do KNN |
| `CREATE INDEX ... USING hnsw (kolumna vector_cosine_ops)` | indeks przybliżonego najbliższego sąsiada — szybki przy dużych zbiorach, wymaga wyboru metryki zgodnej z operatorem zapytania |
| `CREATE EXTENSION postgis;` | włącza typy `geometry`/`geography` i funkcje przestrzenne |
| `ST_SetSRID(ST_MakePoint(lon, lat), 4326)` | budowa punktu geograficznego WGS84 |
| `ST_Distance(a::geography, b::geography)` | odległość w METRACH między dwoma punktami (rzutowanie na `geography` — bez niego `ST_Distance` liczy w jednostkach układu współrzędnych, dla WGS84 to stopnie, bez sensu fizycznego) |
| `CREATE INDEX ... USING GIST (kolumna)` | indeks przestrzenny — przyspiesza zapytania `ST_Contains`/`ST_DWithin`/sortowanie po odległości na dużych tabelach |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/postgresql-rozszerzenia/`, klaster z kolacją ICU polską (wzorzec ze
skilla `postgresql`).

**1. Inicjalizacja klastra**
```
initdb -D data --locale-provider=icu --icu-locale=pl-PL --encoding=UTF8 -U admin
```
Wynik potwierdzony testem: `Success` — identyczne z podstawowym skillem `postgresql`.

**2. Dopisanie konfiguracji rozszerzeń PRZED pierwszym startem**
```
cat >> data/postgresql.conf <<'EOF'
extension_control_path = '$system:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/share/postgresql/18:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/share/postgresql/18'
dynamic_library_path = '$libdir:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/lib/postgresql/18/lib:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/lib/postgresql/18/lib'
EOF
```

**3. Pułapka potwierdzona testem: ścieżka Z końcowym `/extension` — ciche niepowodzenie**
Pierwsza próba ze ścieżką `.../pgvector/program/usr/share/postgresql/18/extension` (intuicyjna,
wskazuje wprost na katalog z plikami `.control`): serwer wystartował BEZ ŻADNEGO błędu/ostrzeżenia,
`SHOW extension_control_path` poprawnie pokazał wpisaną wartość, ale
```sql
SELECT * FROM pg_available_extensions WHERE name = 'vector';
```
zwróciło **0 wierszy** — rozszerzenie NIEWIDOCZNE mimo poprawnie skonfigurowanej (jak się wydawało)
ścieżki i fizycznie obecnego pliku `vector.control` (potwierdzone `ls`/uprawnienia odczytu w
porządku).

**4. Naprawa potwierdzona testem: ścieżka BEZ końcowego `/extension`**
```sql
SELECT name, default_version FROM pg_available_extensions WHERE name IN ('vector','postgis');
```
Wynik potwierdzony testem PO poprawce ścieżki (usunięcie `/extension` z końca obu wpisów
`extension_control_path`): `vector 0.8.1`, `postgis 3.6.2` — OBA rozszerzenia poprawnie widoczne.

**5. Start serwera i instalacja rozszerzeń w bazie**
```
pg_ctl -D data -o "-c unix_socket_directories=$(pwd) -c listen_addresses=''" -l log.txt start
createdb -h $(pwd) test_ext
psql -h $(pwd) test_ext -c "CREATE EXTENSION vector; CREATE EXTENSION postgis;"
```
Wynik potwierdzony testem: `CREATE EXTENSION` × 2 bez błędu;
`SELECT extname, extversion FROM pg_extension` potwierdza `vector 0.8.1` i `postgis 3.6.2`
zainstalowane w konkretnej bazie `test_ext`.

**6. pgvector — tabela z wektorami, indeks HNSW, wyszukiwanie KNN**
```sql
CREATE TABLE dokumenty (id serial PRIMARY KEY, tresc text, embedding vector(3));
INSERT INTO dokumenty (tresc, embedding) VALUES
  ('Umowa najmu', '[0.1,0.2,0.3]'), ('Faktura VAT', '[0.9,0.8,0.1]'), ('Aneks do umowy', '[0.15,0.25,0.28]');
CREATE INDEX ON dokumenty USING hnsw (embedding vector_cosine_ops);
SELECT tresc, embedding <=> '[0.1,0.2,0.3]' AS odleglosc FROM dokumenty ORDER BY odleglosc LIMIT 2;
```
Wynik potwierdzony testem: `Umowa najmu` (odległość `0.0000` — dopasowanie dokładne) i `Aneks do
umowy` (`0.0149` — bardzo bliski) poprawnie wybrane jako dwa najbliższe, z pominięciem odległej
`Faktura VAT` — DOKŁADNIE ten sam mechanizm KNN co w skillu `qdrant`, tu wewnątrz zwykłego `SELECT`.

**7. PostGIS — geometrie i odległość geograficzna w metrach**
```sql
CREATE TABLE lokalizacje (id serial PRIMARY KEY, nazwa text, geom geometry(Point, 4326));
INSERT INTO lokalizacje (nazwa, geom) VALUES
  ('Biuro Danaco', ST_SetSRID(ST_MakePoint(21.0122, 52.2297), 4326)),
  ('Magazyn', ST_SetSRID(ST_MakePoint(21.05, 52.21), 4326));
SELECT ST_Distance(a.geom::geography, b.geom::geography) FROM lokalizacje a, lokalizacje b WHERE a.id=1 AND b.id=2;
```
Wynik potwierdzony testem: `ST_AsText` poprawnie pokazuje `POINT(21.0122 52.2297)` (format WKT);
odległość **3388,0 metra** — zgodna co do rzędu wielkości i praktycznie identyczna z niezależnym
obliczeniem `pyproj`/`geopandas` (3386,4 m) w skillu `dane-przestrzenne` dla analogicznych punktów —
**rzutowanie na `::geography` jest KLUCZOWE**: bez niego `ST_Distance` liczyłby w stopniach układu
`4326` (WGS84), liczbowo bezsensownie dla odległości fizycznej.

**8. Indeks przestrzenny GIST**
```sql
CREATE INDEX ON lokalizacje USING GIST(geom);
```
Wynik potwierdzony testem: indeks utworzony bez błędu — przyspiesza zapytania przestrzenne
(`ST_Contains`, `ST_DWithin`, sortowanie po odległości) na tabelach z dużą liczbą wierszy.

**9. Zapytanie hybrydowe — metadane SQL + wyszukiwanie wektorowe w jednym `SELECT`**
```sql
ALTER TABLE dokumenty ADD COLUMN jezyk text DEFAULT 'pl';
SELECT tresc FROM dokumenty WHERE jezyk='pl' ORDER BY embedding <=> '[0.1,0.2,0.3]' LIMIT 3;
```
Wynik potwierdzony testem: wszystkie trzy dokumenty (`jezyk='pl'` domyślnie) posortowane po
podobieństwie wektorowym — **filtr atrybutowy i ranking semantyczny w JEDNYM zapytaniu SQL**, bez
łączenia wyników z dwóch osobnych systemów (baza + osobny silnik wektorowy). **Uwaga — na dużej
tabeli z indeksem HNSW i wybiórczym filtrem to zapytanie potrafi zwrócić 0 wierszy** (§4a.2).

**10. `EXPLAIN` — planer NIE zawsze używa świeżo utworzonego indeksu HNSW**
```
EXPLAIN (COSTS OFF) SELECT tresc FROM dokumenty ORDER BY embedding <=> '[0.1,0.2,0.3]' LIMIT 1;
```
Wynik potwierdzony testem: `Seq Scan on dokumenty` (PEŁNE przeszukanie tabeli), NIE użycie indeksu
HNSW z przepisu 6 — na tabeli **3-wierszowej** planer poprawnie ocenia, że narzut indeksu
przewyższa korzyść; na REALNYCH, znacznie większych tabelach (tysiące–miliony wierszy) ten sam
indeks zostałby wykorzystany. **Nie oceniaj poprawności indeksu na małej próbce testowej** —
zweryfikuj `EXPLAIN` na reprezentatywnym rozmiarze danych klienta przed wnioskiem „indeks nie
działa”.

## 4a. Wydajność i jakość wyników (sprawdzone 02.10.2026)

### 4a.1 HNSW: czas, rozmiar, trafność (recall)

50 000 wektorów 384D (skupionych wokół 500 centrów — jak embeddingi zdań), 20 zapytań, wzorzec
= 10 najbliższych bez indeksu (`SET enable_indexscan = off`):

| Pomiar | Wynik |
|---|---|
| budowa `hnsw (emb vector_cosine_ops)`, `maintenance_work_mem='1GB'` | 4,4 s; indeks 98 MB przy tabeli 78 MB |
| zapytanie top-10 bez indeksu / z HNSW | 27,7 ms / 2,2 ms |
| recall@10 przy `hnsw.ef_search` = 10 / 40 / 100 | 0,950 / 0,955 / 0,955 |
| te same pomiary na wektorach czysto losowych (bez struktury) | recall 0,11 / 0,20 / 0,31 przy ef 40/100/200; IVFFlat (`lists=224`) 0,015–0,275 przy `probes` 1–30 |

Wnioski: indeks przybliżony trzeba **zmierzyć na własnych danych** — dane bez struktury (albo źle
dobrany model embeddingów) dają niską trafność niezależnie od parametrów. Pomiar recall:

```sql
SET enable_indexscan = off;
CREATE TABLE dokladne AS SELECT z.id zid, d.id did FROM zap z,
  LATERAL (SELECT id FROM dok ORDER BY dok.emb <=> z.emb LIMIT 10) d;
RESET enable_indexscan;
SET hnsw.ef_search = 40;
WITH p AS (SELECT z.id zid, d.id did FROM zap z,
           LATERAL (SELECT id FROM dok ORDER BY dok.emb <=> z.emb LIMIT 10) d)
SELECT round(count(*) FILTER (WHERE (zid, did) IN (SELECT zid, did FROM dokladne))::numeric / count(*), 3) FROM p;
```

Docelowo recall@10 ≥ 0,95 przy akceptowalnym czasie; podnoś `ef_search` (zapytania) lub
`m`/`ef_construction` (budowa), zanim zmienisz model.

### 4a.2 Filtr + HNSW = zgubione wyniki

Kolumna `klient` (100 wartości, 1% wierszy na klienta):

```sql
SELECT count(*) FROM (SELECT id FROM dok WHERE klient = 7
  ORDER BY emb <=> (SELECT emb FROM zap WHERE id = 3) LIMIT 10) s;
-- z HNSW: 0 (!)   bez indeksu: 10
SET hnsw.iterative_scan = relaxed_order;      -- pgvector ≥ 0.8
-- z HNSW: 10 (78 ms)
```

HNSW zwraca `ef_search` kandydatów, a filtr działa po nich — przy wybiórczym filtrze nie zostaje
nic. Rozwiązania: `hnsw.iterative_scan = relaxed_order` (lub `strict_order`), indeks częściowy
per częsty filtr (`… WHERE klient = 7`), partycjonowanie po kliencie, a dla małych grup —
wyszukiwanie dokładne (bez indeksu). W systemach wielu klientów (RAG per klient) to pułapka
numer jeden: „model nic nie znalazł”, choć dokumenty są.

Wymiar musi się zgadzać: `INSERT … '[1,2,3]'` do `vector(384)` → `expected 384 dimensions, not 3`.
Operator musi pasować do klasy indeksu: indeks `vector_cosine_ops` obsługuje tylko `<=>`;
zapytanie z `<->` (L2) przechodzi na pełny skan (`EXPLAIN` bez `Index Scan`).

### 4a.3 PostGIS: jednostki i indeks

```sql
SELECT ST_Distance(ST_SetSRID(ST_MakePoint(21.0122,52.2297),4326), ST_SetSRID(ST_MakePoint(19.9450,50.0647),4326));
-- 2.41374…  (stopnie — bez sensu fizycznego)
SELECT ST_Distance(…::geography, …::geography);            -- 252 162 m (elipsoida)
SELECT ST_Distance(ST_Transform(…,2180), ST_Transform(…,2180));   -- 252 019 m (układ PL-1992)
SELECT ST_Distance(punkt_4326, punkt_2180);
-- ERROR: ST_Distance: Operation on mixed SRID geometries (Point, 4326) != (Point, 2180)
```

200 000 punktów (`geography(Point,4326)`), „sklepy w promieniu 5 km”:

| Zapytanie | Bez indeksu | Z `GIST (geog)` |
|---|---|---|
| `WHERE ST_DWithin(geog, punkt, 5000)` | 125 ms (Seq Scan) | **4,6 ms** (Bitmap Index Scan) — 39 wierszy |
| `WHERE ST_Distance(geog, punkt) < 5000` | 115 ms | **128 ms — indeks nieużyty** |
| `ORDER BY geog <-> punkt LIMIT 3` | — | 5,9 ms (Index Scan, KNN) |

Zasady: filtr promienia zawsze `ST_DWithin` (używa indeksu), nigdy `ST_Distance(…) < r`;
najbliższe obiekty — `ORDER BY geog <-> punkt LIMIT n`; dane w jednym SRID na kolumnę
(`geography(Point,4326)` do odległości na kuli, `geometry(…,2180)` do analiz w Polsce i
powierzchni działek).

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** dla wyszukiwania semantycznego w produkcji zawsze indeks (`hnsw` dla
  najlepszej jakości/szybkości przy nieco większym koszcie budowy, `ivfflat` gdy budowa indeksu musi
  być szybsza kosztem odrobiny jakości) dopasowany do metryki faktycznie używanej w zapytaniach
  (`vector_cosine_ops` dla `<=>`, `vector_l2_ops` dla `<->`) — niezgodność metryki indeksu z
  operatorem zapytania SKUTKUJE brakiem użycia indeksu (jak w przepisie 10, ale z INNEGO powodu niż
  tam — zawsze dopasuj `_ops` do faktycznie używanego operatora).
- **Wydajność:** pomiary na 50 tys. wektorów i 200 tys. punktów — §4a; na kilku wierszach
  planer i tak wybiera pełny skan (przepis 10).
- **Pułapka `extension_control_path` z końcowym `/extension`** (przepisy 3–4) —
  NAJWAŻNIEJSZA, potwierdzona bezpośrednio pułapka tej paczki: cichy brak błędu przy złej ścieżce.
- **Pułapka `ST_Distance` bez rzutowania na `geography`** (przepis 7) — wynik w stopniach zamiast
  metrów, liczbowo bezsensowny, bez żadnego ostrzeżenia/błędu.
- **Filtr + HNSW bez `hnsw.iterative_scan`** może zwrócić 0 wierszy (§4a.2);
  **`ST_Distance(…) < r` zamiast `ST_DWithin`** nie używa indeksu (§4a.3).
- **Limit rozmiaru na dysku** — pełny klaster PostgreSQL z oboma rozszerzeniami zajmował w tej
  sesji testowej dziesiątki MB nawet z minimalną ilością danych — zawsze usuń katalog `-D` po
  zakończeniu zadania.
- **Pułapka niezgodności metryki indeksu i operatora zapytania** — indeks `USING hnsw (embedding
  vector_cosine_ops)` przyspiesza WYŁĄCZNIE zapytania sortujące operatorem `<=>` (odległość
  kosinusowa); to samo zapytanie z operatorem `<->` (euklidesowa) na TYM SAMYM indeksie nie skorzysta
  z niego wcale, mimo że kolumna i tabela są identyczne — indeks jest przypisany do KONKRETNEJ
  metryki (`_ops`), nie do samej kolumny w ogólności. Zawsze buduj indeks z klasą operatorów zgodną
  z tym, czego faktycznie używają zapytania aplikacji, a przy potrzebie obu metryk na tej samej
  kolumnie rozważ dwa osobne indeksy.
- **Pułapka wymiaru wektora ustalonego na stałe w definicji kolumny** — `vector(3)` w przepisie 6
  wymusza DOKŁADNIE trójwymiarowe wektory; próba wstawienia wektora o innym wymiarze (np. prawdziwy
  model embeddera dający 384/768/1536 wymiarów) zakończy się błędem walidacji typu — zawsze ustaw
  wymiar kolumny zgodny z FAKTYCZNYM wymiarem wyjściowym modelu embeddera używanego w projekcie,
  najlepiej jako pierwszy krok przed masowym importem danych, nie po nim.
- **Relacja rozmiaru danych a użycie indeksu** (przepis 10) — powtórz `EXPLAIN` na docelowej skali
  danych klienta (tysiące/miliony wierszy), nie tylko na próbce testowej z tego skilla — zachowanie
  planera zmienia się wraz z rozmiarem tabeli i statystykami zebranymi przez `ANALYZE`.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`postgresql`** (skill podstawowy) — ta paczka ROZSZERZA dokładnie ten sam wzorzec efemerycznej
  instancji o dwa dodatkowe rozszerzenia; wszystkie przepisy podstawowego skilla (kopie zapasowe,
  `pgbench`, kolacja ICU) działają identycznie na klastrze z `pgvector`/`postgis` włączonymi.
- **`dane-przestrzenne`** (`ogr2ogr`) — `ogr2ogr -f "PostgreSQL" PG:"..." plik.geojson` ładuje dane
  wektorowe BEZPOŚREDNIO do tabeli PostGIS jednym poleceniem, bez pośredniego eksportu/importu SQL.
- **`qdrant`** — ten sam wzorzec KNN (wektor zapytania → `N` najbliższych wyników) dostępny albo
  jako wyspecjalizowany silnik (`qdrant`), albo jako rozszerzenie tej samej bazy relacyjnej
  (`pgvector`) — wybór zależy od tego, czy dane wektorowe MAJĄ żyć razem z danymi biznesowymi w
  jednej bazie, czy osobno.
- **Weryfikacja wyniku bez GUI**: `SELECT * FROM pg_available_extensions WHERE name='...'` (bramka:
  czy rozszerzenie w ogóle jest widoczne przed próbą `CREATE EXTENSION`), `SELECT extversion FROM
  pg_extension` (bramka: czy faktycznie zainstalowane w danej bazie, z jaką wersją), `EXPLAIN`
  (bramka: czy indeks jest realnie używany na docelowym rozmiarze danych, przepis 10).

**Łańcuch typowego zadania — wyszukiwarka semantyczna dokumentów zintegrowana z istniejącą bazą
klienta**: klient ma już bazę PostgreSQL z tabelą dokumentów/artykułów → zamiast budować osobną
infrastrukturę wektorową, `CREATE EXTENSION vector` na TEJ SAMEJ bazie (przepis 5) → dodanie kolumny
`embedding vector(N)` do istniejącej tabeli (`ALTER TABLE ... ADD COLUMN`) → wypełnienie jej
embeddingami policzonymi przez model (poza zakresem tego skilla — model embeddera, tak jak w skillu
`qdrant`) → `CREATE INDEX ... USING hnsw` (przepis 6) → zapytania łączące ISTNIEJĄCE kolumny
biznesowe (autor, data, kategoria) z rankingiem semantycznym (przepis 9) bez migracji danych do
innego systemu. Analogicznie dla danych przestrzennych: klient ma tabelę „oddziały”/„klienci” z
adresami → dodanie kolumny `geometry` wypełnionej przez geokodowanie adresów → zapytania „pokaż
oddziały w promieniu 10 km od punktu X” (`ST_DWithin`) bezpośrednio na tej samej bazie.

**Dlaczego warto rozważyć rozszerzenie ISTNIEJĄCEJ bazy zamiast osobnego silnika:** gdy dane
wektorowe/przestrzenne są ściśle powiązane z danymi biznesowymi już żyjącymi w PostgreSQL klienta
(ten sam wiersz potrzebuje JEDNOCZEŚNIE zwykłych kolumn i wektora/geometrii), trzymanie wszystkiego
w jednej bazie eliminuje całą klasę problemów synchronizacji między dwoma systemami (co się dzieje,
gdy rekord usunięto z bazy głównej, ale zapomniano usunąć odpowiadający mu wektor z `qdrant`?) —
transakcyjność PostgreSQL obejmuje WSZYSTKO naraz. Osobny silnik (`qdrant`) ma sens dopiero przy
skali/wymaganiach wydajnościowych przekraczających to, co rozsądnie obsłuży rozszerzona tym sposobem
relacyjna baza danych.

## 7. Licencja

Pełna lista funkcji/operatorów obu rozszerzeń: `\dx+ vector` i `\dx+ postgis` w `psql` (po
`CREATE EXTENSION`) wypisują wszystkie obiekty (typy, funkcje, operatory) dostarczone przez dane
rozszerzenie — przydatne przy zadaniu wymagającym funkcji nieopisanej w sekcji 3 tego skilla, zamiast
zgadywania nazwy z pamięci albo szukania w zewnętrznej dokumentacji za każdym razem od nowa.
`SELECT * FROM pg_extension_update_paths('vector');` pokazuje dostępne ścieżki aktualizacji między
wersjami rozszerzenia, przydatne przy migracji istniejącej bazy klienta na nowszą wersję pgvector
bez utraty już zbudowanych indeksów, zgromadzonych przez lata statystyk planera i wcześniej wprowadzonych, cennych i praktycznie niemożliwych do łatwego odtworzenia danych produkcyjnych klienta.

pgvector: **licencja PostgreSQL** (permisywna, zbliżona do MIT/BSD) — bez ograniczeń komercyjnych.
PostGIS: **GNU GPLv2** (silnik) z zależnościami GEOS (**LGPL**) i PROJ (**MIT**) — używanie jako
rozszerzenie bazy danych klienta (w tym w usłudze komercyjnej) nie podlega ograniczeniom GPL
dotyczącym dystrybucji zmodyfikowanego kodu źródłowego samego PostGIS. Brak modeli AI, brak
zależności od danych objętych osobną licencją.
