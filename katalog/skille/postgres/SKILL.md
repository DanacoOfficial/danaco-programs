---
name: postgres
description: "Serwer PostgreSQL 18.6 (proces postgres) z rozszerzeniami pgvector 0.8.1 i PostGIS 3.6.2 do włączenia w klastrze projektu: odczyt parametru konfiguracji bez startu (-C), opis wszystkich parametrów (--describe-config), tryb jednoużytkownikowy do naprawy (--single), uruchomienie z parametrami -c, -p, -k. Używaj zawsze, gdy zlecenie brzmi: jaka wartość parametru ma klaster, włącz pgvector albo PostGIS w bazie projektu, wejdź w tryb jednoużytkownikowy, bo serwer nie przyjmuje połączeń (np. ochrona przed zawinięciem XID), albo gdy CREATE EXTENSION zgłasza brak pliku kontrolnego. Zwykły start i stop robi pg_ctl, nowy klaster initdb, zapytania psql."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0191
  program: postgres
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# postgres

`postgres` (PostgreSQL 18.6) to sam proces serwera. W codziennej pracy uruchamia go `pg_ctl`; bezpośrednio
wywołuje się go do odczytu konfiguracji (`-C`, `--describe-config`) i do trybu jednoużytkownikowego
(`--single`). Kopia programów jest niezależna od PostgreSQL usług serwera (porty 5432 i 5433 — nie dotykać).

## Kiedy postgres, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| start, stop, restart, przeładowanie | `pg_ctl` (uruchamia `postgres` w tle z dziennikiem) |
| wartość parametru z plików konfiguracji, bez łączenia się | `postgres -C` |
| lista parametrów z kontekstem i zakresem | `postgres --describe-config` |
| naprawa, gdy serwer odmawia połączeń | `postgres --single` |
| wartość parametru w działającej sesji | `SHOW` w `psql` |
| baza bez serwera | `sqlite3`, `duckdb` |

## Składnia

```bash
postgres -D KATALOG_DANYCH -C PARAMETR
postgres --describe-config
postgres --single -D KATALOG_DANYCH BAZA < polecenia.sql
```

| Opcja | Znaczenie |
|---|---|
| `-D` | katalog danych |
| `-C NAZWA` | wypisz wartość parametru i zakończ |
| `-c NAZWA=WARTOŚĆ`, `--NAZWA=WARTOŚĆ` | ustaw parametr na czas tego uruchomienia |
| `-p`, `-k`, `-h` | port, katalog gniazda, adresy TCP (`''` — bez TCP) |
| `--single` | tryb jednoużytkownikowy (musi być pierwszy) |

## Zasady i pułapki

- Klaster projektu działa na własnym porcie i gnieździe w katalogu projektu; domyślne `/var/run/postgresql`
  i port 5432 należą do usług, a ścieżka gniazda ma limit 107 bajtów.
- pgvector i PostGIS leżą poza katalogiem rozszerzeń serwera. `CREATE EXTENSION vector` zadziała dopiero, gdy
  `postgresql.conf` klastra ma `extension_control_path` i `dynamic_library_path` z katalogami
  `/danaco-nexus/danaco-programs/serwery/pgvector/program/usr/...` i `.../postgis/program/usr/...`
  (wartości w przepisie 2); inaczej błąd `extension "vector" is not available`.
- `--single` nie uruchamia autovacuum ani punktów kontrolnych w tle i nie przyjmuje połączeń: tylko na
  zatrzymanym klastrze i tylko do naprawy (np. `VACUUM` po ostrzeżeniu o zawinięciu XID). Koniec — `Ctrl+D`
  lub koniec wejścia.
- `-C` wypisuje wartość w jednostce bazowej parametru (dla `shared_buffers` — strony 8 kB: 64MB to `8192`);
  z jednostką pokaże ją `SHOW` w `psql`.
- `-C` dla parametrów wyliczanych przy starcie (np. `shared_memory_size`) wymaga zatrzymanego klastra.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (dane w `dane`,
gniazdo w tym katalogu, bez TCP) i zatrzymują go pułapką `trap` także po błędzie.

Odczyt konfiguracji bez łączenia się z serwerem:

```bash przepis
initdb -D dane -U admin -A trust -N -c shared_buffers=64MB > initdb.log 2>&1
postgres --version
echo "shared_buffers=$(postgres -D dane -C shared_buffers)"
postgres --describe-config | awk -F'\t' '$1 == "shared_buffers" {print "kontekst=" $2}'
# oczekiwane: postgres (PostgreSQL) 18.6
# oczekiwane: shared_buffers=8192
# oczekiwane: kontekst=postmaster
```

Klaster z pgvector i PostGIS:

```bash przepis
P=/danaco-nexus/danaco-programs/serwery
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17100 \
  -c "extension_control_path=\$system:$P/pgvector/program/usr/share/postgresql/18:$P/postgis/program/usr/share/postgresql/18" \
  -c "dynamic_library_path=\$libdir:$P/pgvector/program/usr/lib/postgresql/18/lib:$P/postgis/program/usr/lib/postgresql/18/lib"
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17100 PGUSER=admin
psql -X -d postgres -q -c "CREATE EXTENSION vector" -c "CREATE EXTENSION postgis"
psql -X -d postgres -Atc "SELECT '[1,2]'::vector <-> '[1,3]'::vector, ST_Distance('POINT(0 0)'::geometry, 'POINT(3 4)'::geometry)"
# oczekiwane: 1|5
```

Tryb jednoużytkownikowy na zatrzymanym klastrze:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17101
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
psql -X -h "$PWD" -p 17101 -U admin -d postgres -qc "CREATE TABLE t AS SELECT generate_series(1, 250) AS id"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
printf 'VACUUM (FREEZE) t;\nSELECT count(*) AS wiersze FROM t;\n' | postgres --single -D dane postgres 2> single.log
# oczekiwane: wiersze = "250"
```

Uruchomienie klastra projektu przez `pg_ctl` (ilustracja, wartości ze zlecenia):

```bash
pg_ctl -D /danaco-nexus/danaco-projects/sklep/pg/dane -l /danaco-nexus/danaco-projects/sklep/pg/serwer.log \
  -o "-p 55432 -k /danaco-nexus/danaco-projects/sklep/pg -h ''" start
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny klaster do próby: `start KATALOG PORT [OPCJE_INITDB]` (np. `-c parametr=wartość`), `stop KATALOG`; dane w `KATALOG/dane`, gniazdo w `KATALOG` |

Start i stop: skill `pg-ctl`; zakładanie klastra: skill `initdb`; zapytania, indeksy i plany: skill `psql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `postgres` · danaco-id-0191 · plik `SKILL.md`
