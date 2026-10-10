---
name: pg-dump
description: "Zrzuca jedną bazę PostgreSQL 18.6 do skryptu SQL (-Fp) albo archiwum do pg_restore (-Fc, katalog -Fd z równoległością -j, -Ft), w całości albo wybiórczo: schematy (-n), tabele (-t), bez danych wybranych tabel (--exclude-table-data), tylko schemat (-s) albo tylko dane (-a). Używaj zawsze, gdy zlecenie brzmi: zrób kopię bazy przed migracją, przenieś bazę na inny serwer lub do nowszej wersji, wyeksportuj schemat do repozytorium, skopiuj jedną tabelę, albo gdy pg_dump zgłasza brak połączenia, blokadę tabeli lub niezgodność wersji. Role i obiekty globalne zrzuca pg_dumpall -g, odtwarza archiwum pg_restore, fizyczną kopię klastra robi pg_basebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0171
  program: pg_dump
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_dump

`pg_dump` (PostgreSQL 18.6) tworzy spójną migawkę jednej bazy w trakcie jej pracy: czyta dane w jednej
transakcji, więc nie blokuje zapisów, a wynik odpowiada jednej chwili. Zrzut logiczny jest przenośny między
wersjami i architekturami, ale nie zawiera ról ani ustawień klastra.

## Kiedy pg_dump, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kopia jednej bazy, przeniesienie, aktualizacja wersji przez zrzut | `pg_dump -Fc` |
| schemat do przeglądu lub repozytorium | `pg_dump -s -Fp` |
| role, hasła, uprawnienia globalne, tablespace'y | `pg_dumpall -g` |
| odtworzenie archiwum `-Fc`/`-Fd`/`-Ft` | `pg_restore` |
| odtworzenie zrzutu SQL (`-Fp`) | `psql -X -v ON_ERROR_STOP=1 -1 -f` |
| fizyczna kopia całego klastra, kopie przyrostowe, odtwarzanie na punkt w czasie | `pg_basebackup` |

## Składnia

```bash
pg_dump -h KATALOG_GNIAZDA -p PORT -U ROLA -d BAZA -Fc -f baza.dump
pg_dump -h KATALOG_GNIAZDA -p PORT -d BAZA -Fd -j 4 -f baza.katalog
pg_dump -h KATALOG_GNIAZDA -p PORT -d BAZA -s -Fp -f schemat.sql
```

| Opcja | Znaczenie |
|---|---|
| `-Fc` | archiwum własne, skompresowane; odtwarzanie wybiórcze i równoległe przez `pg_restore` |
| `-Fd -j N` | katalog z plikiem na tabelę; jedyny format zrzucany równolegle |
| `-Fp` (domyślnie) | skrypt SQL; odtwarzany przez `psql`, bez wyboru obiektów przy odtwarzaniu |
| `-n`, `-N`, `-t`, `-T` | tylko / bez schematów i tabel (wzorce jak w `psql`, np. `'public.zam*'`) |
| `--exclude-table-data=WZORZEC` | struktura tabeli tak, dane nie (logi, sesje, pamięć podręczna) |
| `-s`, `-a` | tylko schemat / tylko dane |
| `-O`, `-x` | bez właścicieli / bez uprawnień (zrzut do innego klastra) |
| `-Z zstd:5` | metoda i poziom kompresji (`gzip`, `lz4`, `zstd`, `none`) |
| `--lock-wait-timeout=10s` | przerwij zamiast czekać w nieskończoność na blokadę tabeli |

## Zasady i pułapki

- Podawaj `-h` i `-p` klastra projektu (albo `PGHOST`, `PGPORT`). Bez nich `pg_dump` łączy się z
  `/var/run/postgresql`, gdzie działają usługi serwera, i zrzuci nie tę bazę albo zgłosi brak połączenia.
- Kopia bazy to `pg_dump -Fc` tej bazy **plus** `pg_dumpall -g` klastra: zrzut bazy nie zawiera ról, a bez nich
  odtworzenie uprawnień kończy się błędami `role "…" does not exist`.
- Zrzut SQL z PostgreSQL 18 zawiera `\restrict <token>` i `\unrestrict`: blokuje meta-polecenia `psql` ukryte
  w zrzucie z niezaufanego źródła. Nie usuwaj tych wierszy; starsze `psql` ich nie rozumieją, więc zrzut
  odtwarzaj `psql` 18.
- Archiwum `-Fc` jest binarne: `psql -f` go nie wczyta. Treść sprawdzisz `pg_restore -l`, a SQL uzyskasz
  `pg_restore -f - archiwum`.
- `pg_dump` trzyma blokadę `ACCESS SHARE` na zrzucanych tabelach; `ALTER TABLE` innej sesji czeka do końca
  zrzutu i blokuje za sobą zwykłe zapytania. Zrzucaj poza migracjami, z `--lock-wait-timeout`.
- Kopia bez próby odtworzenia nie jest kopią: odtwórz ją do bazy testowej i porównaj liczby wierszy.
- Plik zrzutu zawiera dane klientów: zapisuj go w katalogu projektu z prawami 0600, nie w `~` ani w repozytorium.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Archiwum `-Fc`, spis zawartości i próba odtworzenia z porównaniem liczby wierszy:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17411
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17411 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "CREATE TABLE klienci (id int PRIMARY KEY, miasto text)" \
  -c "INSERT INTO klienci SELECT g, (ARRAY['Łódź','Kraków','Gdańsk'])[g % 3 + 1] FROM generate_series(1, 1000) g"
pg_dump -d sklep -Fc -f sklep.dump
pg_restore -l sklep.dump | grep -o 'TABLE DATA public klienci'
createdb odtworzona
pg_restore -d odtworzona sklep.dump
echo "wiersze=$(psql -X -d odtworzona -Atc 'SELECT count(*) FROM klienci')"
# oczekiwane: TABLE DATA public klienci
# oczekiwane: wiersze=1000
```

Skrypt SQL bez danych tabeli logów, z zabezpieczeniem `\restrict`, odtworzony przez `psql`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17412
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17412 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "CREATE TABLE zamowienia AS SELECT generate_series(1, 300) AS id" \
  -c "CREATE TABLE logi AS SELECT generate_series(1, 5000) AS id"
pg_dump -d sklep --exclude-table-data=logi -Fp -f sklep.sql
grep -c '^\\restrict ' sklep.sql
createdb kopia
psql -X -q -v ON_ERROR_STOP=1 -1 -d kopia -f sklep.sql
psql -X -d kopia -Atc "SELECT 'zamowienia=' || (SELECT count(*) FROM zamowienia) || ' logi=' || (SELECT count(*) FROM logi)"
# oczekiwane: 1
# oczekiwane: zamowienia=300 logi=0
```

Zrzut równoległy do katalogu i zrzut jednej tabeli; zła ścieżka gniazda daje błąd połączenia:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17413
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17413 PGUSER=admin
createdb sklep
psql -X -q -d sklep -c "CREATE TABLE a AS SELECT generate_series(1, 100) AS id" \
  -c "CREATE TABLE b AS SELECT generate_series(1, 100) AS id"
pg_dump -d sklep -Fd -j 2 -Z zstd -f katalog
ls katalog | grep -c '\.dat\.zst$'
pg_dump -d sklep -t b -Fp | grep -c '^CREATE TABLE'
{ pg_dump -h /nie/ma/gniazda -d sklep -f x.sql 2>&1 || true; } | grep -o 'connection to server on socket'
# oczekiwane: 2
# oczekiwane: 1
# oczekiwane: connection to server on socket
```

Kopia bazy projektu z rolami klastra (ilustracja, wartości ze zlecenia):

```bash
pg_dump -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -Fc --lock-wait-timeout=10s \
  -f /danaco-nexus/danaco-projects/sklep/kopie/sklep-2026-10-10.dump
pg_dumpall -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -g \
  -f /danaco-nexus/danaco-projects/sklep/kopie/role-2026-10-10.sql
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny do zrzutu i próby odtworzenia: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-dump` · danaco-id-0171 · plik `SKILL.md`
