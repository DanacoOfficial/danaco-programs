---
skill: psql
danaco-id: danaco-id-0194
program: psql
plik: references/rozszerzenia.md
temat: "pgvector 0.8.1 i PostGIS 3.6.2 w klastrze PostgreSQL 18: ścieżki w postgresql.conf, indeksy wektorowe, układy współrzędnych"
---

# pgvector i PostGIS w klastrze projektu

## Kiedy czytać ten plik

Czytaj, gdy `CREATE EXTENSION vector` albo `postgis` kończy się błędem `is not available`, gdy włączasz
wyszukiwanie wektorowe (RAG, podobne produkty) lub zapytania przestrzenne w bazie projektu, albo gdy dobierasz
indeks wektorowy i układ współrzędnych.

## Skąd biorą się rozszerzenia

Serwer PostgreSQL 18.6 na danaco-nexus nie ma pgvector ani PostGIS w katalogach systemowych. Pliki leżą w
szafce programów i klaster musi je wskazać dwoma ustawieniami PostgreSQL 18:

```
extension_control_path = '$system:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/share/postgresql/18:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/share/postgresql/18'
dynamic_library_path = '$libdir:/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/lib/postgresql/18/lib:/danaco-nexus/danaco-programs/serwery/postgis/program/usr/lib/postgresql/18/lib'
```

- Wpisz je w `postgresql.conf` klastra (albo `-c` przy `pg_ctl -o`) i zrestartuj serwer.
- README w `serwery/pgvector` i `serwery/postgis` podaje dawne ścieżki `/danaco/programy/...`; ten katalog
  jest dziś pusty, więc używaj ścieżek `/danaco-nexus/danaco-programs/serwery/...` (sprawdzone 2026-10-10).
- `CREATE EXTENSION` wykonuje się w każdej bazie osobno i wymaga superużytkownika albo właściciela bazy
  (rozszerzenia zaufane).

Wersje sprawdzone na klastrze próbnym 2026-10-10: `vector` 0.8.1, `postgis` 3.6.2.

## pgvector

| Element | Zapis |
|---|---|
| kolumna | `e vector(1024)` (wymiar zgodny z modelem osadzeń) |
| odległość euklidesowa | `<->`, klasa `vector_l2_ops` |
| odległość kosinusowa | `<=>`, klasa `vector_cosine_ops` |
| iloczyn skalarny (ujemny) | `<#>`, klasa `vector_ip_ops` |
| indeks HNSW | `CREATE INDEX ON dok USING hnsw (e vector_cosine_ops)` |
| indeks IVFFlat | `CREATE INDEX ON dok USING ivfflat (e vector_cosine_ops) WITH (lists = 100)` po załadowaniu danych |

Zasady:

- Operator w `ORDER BY` musi pasować do klasy indeksu, inaczej planista czyta całą tabelę.
- Zapytanie z indeksem wymaga `ORDER BY e <=> :'wektor' LIMIT n`; bez `LIMIT` indeks nie jest używany.
- HNSW buduje się wolniej, ale nie wymaga danych przed utworzeniem; IVFFlat zakładaj po imporcie.
- Dokładność kontra szybkość: `SET hnsw.ef_search = 100` (domyślnie 40) w sesji zapytania.
- Wektory z modeli osadzeń normalizuj albo używaj odległości kosinusowej.

## PostGIS

| Zadanie | Zapis |
|---|---|
| punkt z długości i szerokości | `ST_SetSRID(ST_MakePoint(lon, lat), 4326)` |
| odległość w metrach w Polsce | `ST_Distance(ST_Transform(a, 2180), ST_Transform(b, 2180))` |
| odległość na kuli | `ST_Distance(a::geography, b::geography)` |
| obiekty w promieniu | `ST_DWithin(geom_2180, punkt_2180, 5000)` z indeksem GiST |
| indeks | `CREATE INDEX ON punkty USING gist (geom)` |

- Kolejność w `ST_MakePoint` to długość, potem szerokość; odwrotna daje punkty w złym miejscu bez błędu.
- W EPSG:4326 jednostką są stopnie; długości i pola licz w EPSG:2180 (PL-1992) albo na typie `geography`.
- Dodatkowe rozszerzenia z tej samej paczki: `postgis_raster`, `postgis_topology`, `postgis_sfcgal`,
  `address_standardizer`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psql` · danaco-id-0194 · plik `references/rozszerzenia.md`
