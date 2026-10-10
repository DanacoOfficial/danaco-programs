---
name: pg-walsummary
description: "Wypisuje zawartość plików podsumowań WAL PostgreSQL 18.6 (KATALOG_DANYCH/pg_wal/summaries, zbieranych przy summarize_wal=on): które bloki których relacji zmieniły się w zakresie LSN pliku, w postaci zakresów (blocks 0..8) albo pojedynczych bloków (-i), z granicą obcięcia relacji (limit). Używaj zawsze, gdy zlecenie brzmi: diagnostyka kopii przyrostowej pg_basebackup -i, dlaczego kopia przyrostowa jest duża, które tabele zmieniły się od ostatniej kopii, czy summarize_wal zbiera podsumowania, albo gdy pg_basebackup -i zgłasza brak podsumowań. Treść rekordów WAL pokazuje pg_waldump, kopię przyrostową wykonuje pg_basebackup, łańcuch składa pg_combinebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0184
  program: pg_walsummary
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_walsummary

`pg_walsummary` (PostgreSQL 18.6) czyta pliki `*.summary`, które proces sumowania WAL (`summarize_wal = on`)
zapisuje w `pg_wal/summaries`. Każdy plik obejmuje zakres LSN zapisany w nazwie
(`OŚ_CZASU` + `LSN_OD` + `LSN_DO`) i wymienia zmienione bloki relacji. Na tej wiedzy opiera się
`pg_basebackup -i`: kopiuje tylko te bloki.

## Kiedy pg_walsummary, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| które bloki których relacji się zmieniły (podstawa kopii przyrostowej) | `pg_walsummary` |
| lista dostępnych podsumowań z zakresami LSN | `SELECT * FROM pg_available_wal_summaries()` w `psql` |
| treść rekordów WAL, transakcje, objętość | `pg_waldump` |
| wykonanie kopii przyrostowej | `pg_basebackup -i` |
| złożenie kopii | `pg_combinebackup` |

## Składnia

```bash
pg_walsummary KATALOG_DANYCH/pg_wal/summaries/*.summary
pg_walsummary -i PLIK.summary          # każdy blok w osobnym wierszu
```

Wiersz wyniku: `TS 1663, DB 5, REL 16384, FORK main: blocks 0..8` — przestrzeń tabel, `oid` bazy,
`relfilenode` relacji, rozwidlenie (`main`, `fsm`, `vm`, `init`) i bloki. `limit N` oznacza, że relacja była
w tym zakresie obcięta lub utworzona od bloku N (przy kopii przyrostowej bloki od N wzwyż kopiuje się w całości).

| Opcja | Znaczenie |
|---|---|
| `-i` | bloki pojedynczo zamiast zakresów |
| `-q` | bez wyniku, tylko kontrola poprawności plików |

## Zasady i pułapki

- Podsumowania powstają tylko przy `summarize_wal = on` (parametr przeładowywany, bez restartu). Bez niego
  katalog `pg_wal/summaries` jest pusty, a `pg_basebackup -i` odmawia.
- Proces sumowania działa w tle z opóźnieniem i zatrzymuje się na końcu przełączonego segmentu, dopóki
  nie pojawi się następny rekord: po `pg_switch_wal()` wykonaj `CHECKPOINT` i poczekaj, aż
  `pg_available_wal_summaries()` obejmie oczekiwany LSN (robi to `scripts/czekaj-na-podsumowanie.sh`).
- Wynik podaje identyfikatory (`DB`, `REL`), nie nazwy: nazwę tabeli znajdziesz w `psql` przez
  `pg_relation_filenode('tabela')` albo `pg_filenode_relation(0, REL)` w bazie o `oid` = `DB`.
- Stare podsumowania usuwa serwer po `wal_summary_keep_time` (domyślnie 10 dni) — kopia przyrostowa względem
  starszej kopii bazowej się wtedy nie uda.
- Pliki leżą w katalogu danych (prawa 0700): uruchamiaj jako właściciel klastra. Wynik bywa długi — filtruj `grep`.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`; dodatkowe parametry trafiają do `initdb -c`) i zatrzymują go
pułapką `trap` także po błędzie.

Zmienione bloki tabeli po wstawieniu danych, zakresami i pojedynczo:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17511 -c summarize_wal=on
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17511 PGUSER=admin
psql -X -q -d postgres -c "CREATE TABLE t (id int, x text)"
psql -X -q -d postgres -c "INSERT INTO t SELECT g, repeat('a', 100) FROM generate_series(1, 500) g"
REL=$(psql -X -d postgres -Atc "SELECT pg_relation_filenode('t')")
KONIEC=$(psql -X -d postgres -Atc "SELECT pg_switch_wal()")
sh "$SKILL_DIR/scripts/czekaj-na-podsumowanie.sh" "$KONIEC"
pg_walsummary dane/pg_wal/summaries/*.summary | grep "REL $REL, FORK main: blocks" | sed 's/.*: //'
echo "bloki=$(pg_walsummary -i dane/pg_wal/summaries/*.summary | grep -c "REL $REL, FORK main: block ")"
echo "strony=$(psql -X -d postgres -Atc "SELECT pg_relation_size('t') / 8192")"
# oczekiwane: blocks 0..8
# oczekiwane: bloki=9
# oczekiwane: strony=9
```

Nazwy plików podsumowań odpowiadają zakresom LSN z `pg_available_wal_summaries()`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17512 -c summarize_wal=on
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17512 PGUSER=admin
KONIEC=$(psql -X -d postgres -Atc "SELECT pg_switch_wal()")
sh "$SKILL_DIR/scripts/czekaj-na-podsumowanie.sh" "$KONIEC"
echo "pliki=$(ls dane/pg_wal/summaries | wc -l) wiersze=$(psql -X -d postgres -Atc 'SELECT count(*) FROM pg_available_wal_summaries()')"
pg_walsummary -q dane/pg_wal/summaries/*.summary && echo "pliki poprawne"
# oczekiwane: pliki poprawne
```

Bez `summarize_wal` katalog podsumowań jest pusty, a włączenie parametru nie wymaga restartu:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17513
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17513 PGUSER=admin
psql -X -q -d postgres -c "SELECT pg_switch_wal()"
echo "przed=$(ls dane/pg_wal/summaries | wc -l)"
psql -X -q -d postgres -c "ALTER SYSTEM SET summarize_wal = on" -c "SELECT pg_reload_conf()"
psql -X -q -d postgres -c "CREATE TABLE t (id int)"
sh "$SKILL_DIR/scripts/czekaj-na-podsumowanie.sh" "$(psql -X -d postgres -Atc 'SELECT pg_switch_wal()')"
echo "po_wlaczeniu=$(ls dane/pg_wal/summaries | wc -l | awk '{print ($1 > 0 ? "sa" : "brak")}')"
# oczekiwane: przed=0
# oczekiwane: po_wlaczeniu=sa
```

Bloki zmienione w klastrze projektu od ostatniej kopii (ilustracja, wartości ze zlecenia):

```bash
pg_walsummary /danaco-nexus/danaco-projects/sklep/pg/dane/pg_wal/summaries/*.summary | grep -v 'FORK vm' | head -50
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/czekaj-na-podsumowanie.sh` | gdy skrypt ma odczytać podsumowanie zaraz po `pg_switch_wal()`: `czekaj-na-podsumowanie.sh LSN [BAZA]`, kod 1 po 30 s bez podsumowania |
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny z sumowaniem WAL: `start KATALOG PORT -c summarize_wal=on`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-walsummary` · danaco-id-0184 · plik `SKILL.md`
