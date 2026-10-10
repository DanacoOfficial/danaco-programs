---
name: pg-controldata
description: "Odczytuje plik kontrolny klastra PostgreSQL 18.6 (global/pg_control) bez uruchamiania serwera: stan klastra (shut down, in production, in archive recovery), ostatni punkt kontrolny i LSN, plik WAL potrzebny do startu, identyfikator systemu, wersja sum kontrolnych stron, rozmiar segmentu WAL i bloku. Używaj zawsze, gdy zlecenie brzmi: czy klaster został zamknięty czysto, czy ma włączone sumy kontrolne, parametry katalogu danych przed pg_upgrade, pg_rewind albo pg_resetwal, porównaj dwa klastry lub kopię. Dostępność połączeń bada pg_isready, rekordy WAL pg_waldump, proces serwera pg_ctl status."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0168
  program: pg_controldata
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_controldata

`pg_controldata` (PostgreSQL 18.6) wypisuje zawartość pliku `global/pg_control` katalogu danych. Działa tylko
na odczyt, z serwerem uruchomionym albo zatrzymanym, i potrzebuje jedynie prawa odczytu katalogu danych.

## Kiedy pg_controldata, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| czy klaster zamknięto czysto, sumy kontrolne, rozmiar segmentu WAL, identyfikator systemu | `pg_controldata` |
| czy serwer przyjmuje połączenia | `pg_isready` |
| czy proces serwera działa | `pg_ctl status` |
| zawartość rekordów WAL | `pg_waldump` |
| zmiana wartości pliku kontrolnego (ostateczność) | `pg_resetwal` |

## Składnia

```bash
pg_controldata [-D] KATALOG_DANYCH
```

Bez argumentu czyta `PGDATA`. Najważniejsze wiersze:

| Wiersz | Znaczenie |
|---|---|
| `Database cluster state` | `shut down` — czyste zamknięcie; `in production` — serwer działa albo padł; `shut down in recovery` — zatrzymana replika |
| `Latest checkpoint location`, `REDO WAL file` | gdzie zacznie się odtwarzanie; plik WAL, który musi istnieć |
| `Database system identifier` | identyfikator klastra; kopia i replika mają ten sam |
| `Data page checksum version` | 1 — sumy kontrolne włączone, 0 — wyłączone |
| `Bytes per WAL segment` | rozmiar segmentu WAL ustalony w `initdb` |

## Zasady i pułapki

- `in production` nie znaczy, że serwer działa: tak samo wygląda klaster po awarii lub `pg_ctl stop -m immediate`.
  O procesie rozstrzyga `pg_ctl status`, o połączeniach `pg_isready`.
- Przy działającym serwerze wartości są aktualne tylko na chwilę ostatniego punktu kontrolnego.
- Etykiety są po angielsku i zależą od wersji; w skryptach dopasowuj je wyrażeniem (`grep -E '^Database cluster
  state'`), nie numerem wiersza.
- Przed `pg_upgrade`, `pg_rewind` i `pg_resetwal` zapisz wynik do pliku — to punkt odniesienia przy diagnozie.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Czyste zamknięcie i sumy kontrolne:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17115
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
pg_controldata -D dane | grep -E '^Database cluster state'
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
pg_controldata -D dane | grep -E '^(Database cluster state|Data page checksum version)'
# oczekiwane: in production
# oczekiwane: shut down
# oczekiwane: Data page checksum version:           1
```

Zatrzymanie awaryjne zostawia stan `in production`, choć serwer nie działa:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17116
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
pg_ctl -D dane -m immediate stop > /dev/null
pg_controldata -D dane | grep -E '^Database cluster state'
pg_ctl -D dane status > /dev/null || echo "pg_ctl status: kod $?"
# oczekiwane: in production
# oczekiwane: pg_ctl status: kod 3
```

Parametry ustalone przy `initdb` i identyfikator wspólny dla kopii plikowej:

```bash przepis
initdb -D dane -U admin -A trust --wal-segsize=32 --no-data-checksums -N > initdb.log 2>&1
cp -a dane kopia
pg_controldata dane | grep -E '^(Bytes per WAL segment|Data page checksum version)'
a=$(pg_controldata dane | grep -E '^Database system identifier' | awk '{print $NF}')
b=$(pg_controldata kopia | grep -E '^Database system identifier' | awk '{print $NF}')
[ "$a" = "$b" ] && echo "ten sam identyfikator systemu"
# oczekiwane: Bytes per WAL segment:                33554432
# oczekiwane: Data page checksum version:           0
# oczekiwane: ten sam identyfikator systemu
```

Klaster projektu (ilustracja, wartości ze zlecenia):

```bash
pg_controldata -D /danaco-nexus/danaco-projects/sklep/pg/dane > controldata-$(date +%F).txt
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny klaster do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; dane w `KATALOG/dane`, gniazdo w `KATALOG` (ścieżka do 85 znaków) |

Start i stop: skill `pg-ctl`; sumy kontrolne: skill `pg-checksums`; reset WAL: skill `pg-resetwal`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-controldata` · danaco-id-0168 · plik `SKILL.md`
