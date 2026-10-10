---
name: initdb
description: "Zakłada nowy klaster PostgreSQL 18.6, czyli katalog danych z bazami template0, template1 i postgres, konfiguracją i superużytkownikiem: kodowanie, polskie sortowanie ICU (--locale-provider=icu --icu-locale=pl-PL), metody uwierzytelniania, sumy kontrolne stron (domyślnie włączone), osobny katalog WAL. Używaj zawsze jako pierwszego kroku, gdy projekt potrzebuje własnej bazy PostgreSQL albo klastra do testów, gdy baza ma sortować po polsku, oraz gdy initdb odmawia (katalog niepusty, uruchomienie jako root). Start serwera to pg_ctl, nowa baza w istniejącym klastrze createdb, kopia klastra pg_basebackup, baza w pliku sqlite3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0143
  program: initdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# initdb

`initdb` (PostgreSQL 18.6) tworzy w pustym katalogu kompletny klaster: pliki baz `template0`, `template1`
i `postgres`, `postgresql.conf`, `pg_hba.conf` i rolę superużytkownika. Nie uruchamia serwera — to robi `pg_ctl`.
Trwa około sekundy i pisze wyłącznie do katalogu `-D` (oraz `-X`, jeśli podany).

## Kiedy initdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nowy, osobny serwer bazy (projekt, testy) | `initdb`, potem `pg_ctl start` |
| nowa baza w działającym klastrze | `createdb` — nie zakładaj drugiego klastra |
| kopia istniejącego klastra | `pg_basebackup` |
| zmiana sum kontrolnych istniejącego klastra | `pg_checksums` |
| baza w jednym pliku bez serwera | `sqlite3`, `duckdb` |

## Składnia

```bash
initdb -D KATALOG_DANYCH -U SUPERUŻYTKOWNIK -E UTF8 --locale-provider=icu --icu-locale=pl-PL \
  --auth-local=peer --auth-host=scram-sha-256
```

| Opcja | Znaczenie |
|---|---|
| `-D` | katalog danych (pusty albo nieistniejący) |
| `-U` | nazwa superużytkownika; bez niej — nazwa konta systemowego |
| `-E`, `--locale-provider`, `--icu-locale` | kodowanie i domyślna kolacja nowych baz |
| `-A` / `--auth-local` / `--auth-host` | metody uwierzytelniania wpisane do `pg_hba.conf` |
| `--pwfile=PLIK` | hasło superużytkownika z pliku (zamiast `-W` w terminalu) |
| `--no-data-checksums` | wyłącz sumy kontrolne (w 18 są domyślnie włączone) |
| `-X KATALOG` | WAL w osobnym katalogu (dowiązanie `pg_wal`) |
| `-c NAZWA=WARTOŚĆ` | ustawienie wpisane od razu do `postgresql.conf` |
| `-N` | bez `fsync` — szybciej, tylko dla klastrów jednorazowych |

## Zasady i pułapki

- Katalog `-D` musi być pusty: `initdb` nie nadpisuje danych, żeby nie zniszczyć istniejącego klastra.
- Nie uruchamiaj przez `sudo`: `initdb` odmawia pracy jako root, a pliki muszą należeć do konta, które uruchomi
  serwer (katalog danych ma prawa 0700).
- Wybierz ICU (`--locale-provider=icu --icu-locale=pl-PL`): kolejność sortowania nie zależy wtedy od wersji glibc,
  której zmiana potrafi po cichu unieważnić indeksy tekstowe. Bez ICU kolacja wynika z `LANG` konta.
- `-A trust` tylko dla klastra próbnego z gniazdem w prywatnym katalogu; klaster projektu: `peer` na gnieździe
  i `scram-sha-256` po TCP. Ostrzeżenie `enabling "trust" authentication for local connections` oznacza brak `-A`.
- Komunikat `could not find suitable text search configuration for locale "pl_PL.UTF-8"` jest tylko ostrzeżeniem
  (domyślna konfiguracja wyszukiwania pełnotekstowego to `simple`).
- Klaster projektu zakładaj w katalogu projektu, próbny w `$TMPDIR` lub katalogu przepisu — nie w `~`.

## Przepisy

Klaster z polskim sortowaniem ICU, sumami kontrolnymi i uwierzytelnianiem dla projektu:

```bash przepis
initdb -D dane -U admin -E UTF8 --locale-provider=icu --icu-locale=pl-PL \
  --auth-local=peer --auth-host=scram-sha-256 > initdb.log 2>&1
cat dane/PG_VERSION
grep -E '^(local|host) ' dane/pg_hba.conf | awk '{print $1 "=" $NF}' | sort -u
pg_controldata -D dane | grep 'Data page checksum version'
# oczekiwane: 18
# oczekiwane: host=scram-sha-256
# oczekiwane: local=peer
# oczekiwane: Data page checksum version:           1
```

Odmowy: katalog niepusty i sprawdzenie kolacji po starcie klastra skryptem paczki:

```bash przepis
mkdir zajety && touch zajety/plik
{ initdb -D zajety 2>&1 || true; } | grep -o 'exists but is not empty'
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17110
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17110 PGUSER=admin
psql -X -d postgres -Atc "SELECT string_agg(x, ',' ORDER BY x) FROM unnest(ARRAY['Żaba','Zenon','Łódź','Ala']) x"
psql -X -d postgres -Atc "SELECT string_agg(x, ',' ORDER BY x COLLATE \"C\") FROM unnest(ARRAY['Żaba','Zenon','Łódź','Ala']) x"
# oczekiwane: exists but is not empty
# oczekiwane: Ala,Łódź,Zenon,Żaba
# oczekiwane: Ala,Zenon,Łódź,Żaba
```

Osobny katalog WAL, ustawienie w `postgresql.conf` i klaster bez sum kontrolnych:

```bash przepis
initdb -D dane -X "$PWD/wal" -U admin --no-data-checksums -c shared_buffers=64MB -N > initdb.log 2>&1
readlink dane/pg_wal | grep -o '/wal$'
grep -E '^shared_buffers' dane/postgresql.conf | awk '{print $1 $2 $3}'
pg_controldata -D dane | grep -o 'Data page checksum version: *0'
# oczekiwane: /wal
# oczekiwane: shared_buffers=64MB
# oczekiwane: Data page checksum version:           0
```

Klaster projektu na stałe (ilustracja, wartości ze zlecenia; potem start przez `pg_ctl` i opis w `README.md`):

```bash
initdb -D /danaco-nexus/danaco-projects/sklep/pg/dane -U admin -E UTF8 \
  --locale-provider=icu --icu-locale=pl-PL --auth-local=peer --auth-host=scram-sha-256
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny od razu uruchomiony: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków, limit gniazda 107 bajtów), bez TCP |

Uruchamianie, porty i gniazda: skill `pg-ctl`; bazy i role: skill `createdb` i skill `createuser`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `initdb` · danaco-id-0143 · plik `SKILL.md`
