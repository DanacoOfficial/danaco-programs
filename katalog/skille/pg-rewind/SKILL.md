---
name: pg-rewind
description: "Cofa rozbieżny klaster PostgreSQL 18.6 (najczęściej dawny serwer główny po przełączeniu awaryjnym) do historii nowego serwera głównego, kopiując tylko bloki zmienione od punktu rozejścia, zamiast pełnej kopii; źródło działające (--source-server) albo zatrzymane (--source-pgdata), -n na sucho, -R zapisuje konfigurację repliki. Wymaga czysto zatrzymanego celu, sum kontrolnych stron albo wal_log_hints=on i WAL celu od punktu rozejścia. Używaj zawsze, gdy zlecenie brzmi: przywróć stary serwer główny jako replikę po failoverze, zsynchronizuj replikę bez pełnej kopii, sprawdź rozbieżność klastrów, albo gdy pg_rewind zgłasza target server must be shut down cleanly lub could not find previous WAL record. Pełną nową replikę buduje pg_basebackup, start i promocję robi pg_ctl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0178
  program: pg_rewind
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_rewind

`pg_rewind` (PostgreSQL 18.6) porównuje historię osi czasu klastra docelowego (`-D`, zatrzymany) i źródła,
znajduje punkt rozejścia, z WAL celu ustala bloki zmienione później i nadpisuje je blokami ze źródła; pozostałe
pliki (konfiguracja, nowe relacje) kopiuje w całości. Po starcie cel odtwarza WAL źródła i staje się jego
repliką. Przy dużej bazie i małej rozbieżności trwa sekundy zamiast godzin pełnej kopii.

## Kiedy pg_rewind, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| dawny serwer główny po przełączeniu ma wrócić jako replika | `pg_rewind -R`, potem `pg_ctl start` |
| replika rozjechała się z serwerem głównym | `pg_rewind` |
| brak WAL celu od punktu rozejścia, duża rozbieżność, brak źródła | nowa replika `pg_basebackup -R` |
| promocja repliki na serwer główny | `pg_ctl promote` |
| oś czasu i stan zamknięcia klastra | `pg_controldata` |

## Składnia

```bash
pg_rewind -n -D KATALOG_CELU --source-server="host=KATALOG_GNIAZDA port=PORT user=admin dbname=postgres"
pg_rewind -D KATALOG_CELU --source-server="host=KATALOG_GNIAZDA port=PORT user=admin dbname=postgres" -R -P
pg_rewind -D KATALOG_CELU --source-pgdata=KATALOG_ŹRÓDŁA      # źródło zatrzymane
```

| Opcja | Znaczenie |
|---|---|
| `-D` | katalog danych celu (czysto zatrzymany) |
| `--source-server` / `--source-pgdata` | źródło działające (połączenie) / zatrzymane (katalog) |
| `-n` | na sucho: znajdź punkt rozejścia, niczego nie zmieniaj |
| `-R` | zapisz `standby.signal` i `primary_conninfo` (tylko z `--source-server`) |
| `-c` | brakujący WAL celu pobierz przez `restore_command` z jego konfiguracji |
| `-P` | postęp |

## Zasady i pułapki

- Cel musi być zatrzymany czysto; działający albo z kopii kończy się `target server must be shut down cleanly`.
  Po awarii program sam uruchamia cel w trybie jednoużytkownikowym, żeby go domknąć (wyłącza to
  `--no-ensure-shutdown`).
- Potrzebne są sumy kontrolne stron (domyślnie włączone przez `initdb` 18) albo `wal_log_hints = on` w celu —
  bez tego program odmawia, bo nie widzi wszystkich zmienionych bloków.
- Cel musi mieć WAL od ostatniego wspólnego punktu kontrolnego. Gdy serwer go już usunął, błąd
  `could not find previous WAL record`: ustaw na serwerach głównych `wal_keep_size` (albo slot replikacji),
  pobierz WAL z archiwum (`-c`), a w ostateczności zbuduj replikę od zera `pg_basebackup`.
- Transakcje zapisane tylko na dawnym serwerze głównym po rozejściu (wiersz 99 w przepisach) przepadają —
  przed przewinięciem zapisz je, jeśli są potrzebne (`pg_waldump`, zrzut tabel z kopii katalogu celu).
- Zawsze najpierw `-n`. Po przewinięciu cel nie jest samodzielnym serwerem głównym: z `-R` startuje jako
  replika źródła, bez `-R` trzeba skonfigurować replikację ręcznie.

## Przepisy

Przepisy zakładają parę klastrów skryptem `scripts/para-po-przelaczeniu.sh` (dawny główny `a` zatrzymany,
promowana replika `b` działa; gniazda w katalogach `a` i `b`, superużytkownik `admin`) i zatrzymują je
pułapką `trap` także po błędzie.

Próba na sucho, przewinięcie z konfiguracją repliki i start dawnego serwera głównego jako repliki:

```bash przepis
sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" start "$PWD" 17521 17522
trap 'sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" stop "$PWD"' EXIT
ZRODLO="host=$PWD/b port=17522 user=admin dbname=postgres"
pg_rewind -n -D a/dane --source-server="$ZRODLO" 2>&1 | grep -o 'servers diverged at WAL location'
pg_rewind -D a/dane --source-server="$ZRODLO" -R 2>&1 | grep -o 'Done!'
ls a/dane/standby.signal
pg_ctl -D a/dane -l a/po-przewinieciu.log -o "-p 17521 -k $PWD/a -h ''" -w start > /dev/null
sleep 1
psql -X -h "$PWD/a" -p 17521 -U admin -d postgres -Atc "SELECT pg_is_in_recovery() || '|' || string_agg(id::text, ',' ORDER BY id) FROM t"
# oczekiwane: servers diverged at WAL location
# oczekiwane: Done!
# oczekiwane: a/dane/standby.signal
# oczekiwane: true|1,2
```

Odmowa przy działającym celu:

```bash przepis
sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" start "$PWD" 17523 17524
trap 'sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" stop "$PWD"' EXIT
pg_ctl -D a/dane -l a/ponowny.log -o "-p 17523 -k $PWD/a -h ''" -w start > /dev/null
{ pg_rewind -n -D a/dane --source-server="host=$PWD/b port=17524 user=admin dbname=postgres" 2>&1 || true; } \
  | grep -o 'target server must be shut down cleanly'
# oczekiwane: target server must be shut down cleanly
```

Źródło zatrzymane: przewinięcie według katalogu danych źródła (`--source-pgdata`) i kontrola osi czasu:

```bash przepis
sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" start "$PWD" 17525 17526
trap 'sh "$SKILL_DIR/scripts/para-po-przelaczeniu.sh" stop "$PWD"' EXIT
pg_ctl -D b/dane -m fast -w stop > /dev/null
pg_controldata -D a/dane | grep -E "^Latest checkpoint's TimeLineID" | awk '{print "przed: " $NF}'
pg_rewind -D a/dane --source-pgdata=b/dane 2>&1 | grep -o 'Done!'
pg_controldata -D a/dane | grep -E "^Latest checkpoint's TimeLineID" | awk '{print "po: " $NF}'
pg_controldata -D a/dane | grep -E '^Database cluster state' | grep -o 'in archive recovery'
# oczekiwane: przed: 1
# oczekiwane: Done!
# oczekiwane: po: 2
# oczekiwane: in archive recovery
```

Powrót dawnego serwera głównego projektu jako repliki (ilustracja, wartości ze zlecenia):

```bash
pg_rewind -D /danaco-nexus/danaco-projects/sklep/pg/dane -R -P \
  --source-server='host=/danaco-nexus/danaco-projects/sklep/pg-nowy port=55433 user=admin dbname=postgres'
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/para-po-przelaczeniu.sh` | gdy potrzebna jest gotowa para po przełączeniu awaryjnym: `start KATALOG PORT_A PORT_B`, `stop KATALOG`; `a` zatrzymany z wierszem tylko u siebie, `b` promowany |
| `scripts/klaster-probny.sh` | klaster próbny używany przez skrypt pary: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-rewind` · danaco-id-0178 · plik `SKILL.md`
