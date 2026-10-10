---
name: pg-createsubscriber
description: "Zamienia zatrzymaną replikę fizyczną PostgreSQL 18.6 (standby z pg_basebackup -R) w subskrybenta replikacji logicznej bez kopiowania danych: zakłada na serwerze głównym publikacje i sloty logiczne, na replice subskrypcje, nadaje jej nowy identyfikator systemu; -d wybiera bazy (albo -a wszystkie), -n pokazuje plan na sucho. Wymaga wal_level=logical na serwerze głównym. Używaj zawsze, gdy zlecenie brzmi: przejdź z replikacji fizycznej na logiczną, przygotuj replikę logiczną do aktualizacji wersji z krótkim przestojem, odłącz kopię bazy jako niezależny serwer z bieżącymi zmianami, albo gdy pg_createsubscriber zgłasza standby server is running lub publisher requires wal_level. Replikę fizyczną buduje pg_basebackup, zmiany wierszy pokazuje pg_recvlogical, jednorazowe przeniesienie robią pg_dump i pg_restore."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0169
  program: pg_createsubscriber
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_createsubscriber

`pg_createsubscriber` (PostgreSQL 18.6) przekształca replikę fizyczną w samodzielny serwer, który dalej
otrzymuje zmiany wybranych baz przez replikację logiczną. Zamiast kopiować dane na nowo (jak przy zwykłym
`CREATE SUBSCRIPTION`), wykorzystuje to, że replika ma już identyczne dane: dogania serwer główny do pozycji
slotu logicznego i od niej włącza subskrypcję. Zmiana jest nieodwracalna — replika nie wróci do roli standby.

## Kiedy pg_createsubscriber, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| replika fizyczna → logiczna bez kopiowania danych (np. przed aktualizacją wersji) | `pg_createsubscriber` |
| nowa replika fizyczna | `pg_basebackup -R` |
| replikacja logiczna od zera (dane kopiowane przy subskrypcji) | `CREATE PUBLICATION` i `CREATE SUBSCRIPTION` w `psql` |
| podgląd zmian wierszy | `pg_recvlogical` |
| jednorazowe przeniesienie bazy | `pg_dump` i `pg_restore` |

## Składnia

```bash
pg_createsubscriber -n -v -D KATALOG_REPLIKI -P "host=GNIAZDO_GŁÓWNEGO port=PORT user=admin dbname=BAZA" \
  -d BAZA -p PORT_TYMCZASOWY -s KATALOG_GNIAZDA_TYMCZASOWEGO -U admin
```

| Opcja | Znaczenie |
|---|---|
| `-D` | katalog danych zatrzymanej repliki |
| `-P` | połączenie z serwerem głównym (wydawcą) |
| `-d BAZA` (wielokrotnie) / `-a` | bazy objęte subskrypcją / wszystkie bazy z połączeniami |
| `-p`, `-s`, `-U` | port, katalog gniazda i rola, na których program sam uruchamia replikę na czas pracy |
| `-n`, `-v` | plan na sucho / szczegółowe komunikaty |
| `--publication`, `--subscription`, `--replication-slot` | własne nazwy obiektów (domyślnie `pg_createsubscriber_<oid>_<los>`) |
| `--clean=publications` | usuń na subskrybencie publikacje skopiowane z serwera głównego |
| `-t S` | limit czekania na dogonienie serwera głównego |

## Zasady i pułapki

- Replika musi być zatrzymana (`standby server is running` przy działającej); program sam ją uruchamia na
  porcie `-p` i gnieździe `-s` — podaj wolny port i krótki katalog, bo domyślne to 50432 i bieżący katalog.
- Serwer główny musi mieć `wal_level = logical` (zmiana wymaga restartu) i wolne sloty replikacji;
  inaczej `publisher requires "wal_level" >= "logical"`.
- Zawsze najpierw `-n -v`: sprawdza połączenia, identyfikatory systemu i ustawienia obu stron, nie zmieniając
  danych (uruchamia jedynie replikę na chwilę i zatrzymuje ją).
- Po konwersji subskrybent dostaje nowy identyfikator systemu (wewnętrznie `pg_resetwal`) i traci
  `standby.signal`; nie da się go z powrotem podłączyć jako repliki fizycznej.
- Replikacja logiczna nie przenosi DDL, sekwencji ani dużych obiektów: zmiany schematu wykonuj na obu
  serwerach, sekwencje ustaw przed przełączeniem aplikacji.
- Po nieudanej próbie sprawdź na serwerze głównym osierocone sloty i publikacje (`pg_replication_slots`,
  `pg_publication`) i usuń je — slot blokuje usuwanie WAL.

## Przepisy

Przepisy zakładają serwer główny i zatrzymaną replikę skryptem `scripts/glowny-i-replika.sh` (gniazda
w katalogach `a` i `b`, superużytkownik `admin`, baza `sklep` z tabelą `t`) i zatrzymują je pułapką `trap`.

Konwersja z planem na sucho, start subskrybenta i dopływ nowego wiersza z serwera głównego:

```bash przepis
sh "$SKILL_DIR/scripts/glowny-i-replika.sh" start "$PWD" 17531 -c wal_level=logical
trap 'sh "$SKILL_DIR/scripts/glowny-i-replika.sh" stop "$PWD"' EXIT
GLOWNY="host=$PWD/a port=17531 user=admin dbname=sklep"
pg_createsubscriber -n -v -D b/dane -P "$GLOWNY" -d sklep -p 17533 -s "$PWD/b" -U admin 2>&1 | grep -o 'dry-run: would create subscription' | head -1
pg_createsubscriber -D b/dane -P "$GLOWNY" -d sklep -p 17533 -s "$PWD/b" -U admin > konwersja.log 2>&1 && echo "konwersja: kod 0"
test ! -e b/dane/standby.signal && echo "nie jest juz replika"
pg_ctl -D b/dane -l b/serwer.log -o "-p 17532 -k $PWD/b -h ''" -w start > /dev/null
psql -X -q -h "$PWD/a" -p 17531 -U admin -d sklep -c "INSERT INTO t VALUES (2)"
sleep 2
psql -X -h "$PWD/b" -p 17532 -U admin -d sklep -Atc "SELECT pg_is_in_recovery() || '|' || string_agg(id::text, ',' ORDER BY id) FROM t"
# limit: 300
# oczekiwane: dry-run: would create subscription
# oczekiwane: konwersja: kod 0
# oczekiwane: nie jest juz replika
# oczekiwane: false|1,2
```

Działająca replika i serwer główny bez `wal_level = logical` — obie sytuacje odrzucone przed zmianami:

```bash przepis
sh "$SKILL_DIR/scripts/glowny-i-replika.sh" start "$PWD" 17534
trap 'sh "$SKILL_DIR/scripts/glowny-i-replika.sh" stop "$PWD"' EXIT
GLOWNY="host=$PWD/a port=17534 user=admin dbname=sklep"
pg_ctl -D b/dane -l b/serwer.log -o "-p 17535 -k $PWD/b -h ''" -w start > /dev/null
{ pg_createsubscriber -n -D b/dane -P "$GLOWNY" -d sklep -p 17536 -s "$PWD/b" -U admin 2>&1 || true; } | grep -o 'standby server is running'
pg_ctl -D b/dane -m fast -w stop > /dev/null
{ pg_createsubscriber -n -D b/dane -P "$GLOWNY" -d sklep -p 17536 -s "$PWD/b" -U admin 2>&1 || true; } | grep -o 'publisher requires "wal_level" >= "logical"'
ls b/dane/standby.signal
# limit: 300
# oczekiwane: standby server is running
# oczekiwane: publisher requires "wal_level" >= "logical"
# oczekiwane: b/dane/standby.signal
```

Obiekty po konwersji: publikacja i slot logiczny na serwerze głównym, włączona subskrypcja u subskrybenta:

```bash przepis
sh "$SKILL_DIR/scripts/glowny-i-replika.sh" start "$PWD" 17537 -c wal_level=logical
trap 'sh "$SKILL_DIR/scripts/glowny-i-replika.sh" stop "$PWD"' EXIT
pg_createsubscriber -D b/dane -P "host=$PWD/a port=17537 user=admin dbname=sklep" -d sklep --subscription=sklep_sub \
  --publication=sklep_pub --replication-slot=sklep_slot -p 17539 -s "$PWD/b" -U admin > konwersja.log 2>&1
pg_ctl -D b/dane -l b/serwer.log -o "-p 17538 -k $PWD/b -h ''" -w start > /dev/null
psql -X -h "$PWD/a" -p 17537 -U admin -d sklep -Atc "SELECT 'publikacja=' || pubname FROM pg_publication"
psql -X -h "$PWD/a" -p 17537 -U admin -d sklep -Atc "SELECT 'slot=' || slot_name || ' ' || slot_type FROM pg_replication_slots"
psql -X -h "$PWD/b" -p 17538 -U admin -d sklep -Atc "SELECT 'subskrypcja=' || subname || ' ' || subenabled FROM pg_subscription"
# limit: 300
# oczekiwane: publikacja=sklep_pub
# oczekiwane: slot=sklep_slot logical
# oczekiwane: subskrypcja=sklep_sub true
```

Plan konwersji repliki projektu (ilustracja, wartości ze zlecenia):

```bash
pg_createsubscriber -n -v -D /danaco-nexus/danaco-projects/sklep/pg-replika/dane \
  -P 'host=/danaco-nexus/danaco-projects/sklep/pg port=55432 user=admin dbname=sklep' -d sklep \
  -p 55440 -s /danaco-nexus/danaco-projects/sklep/pg-replika -U admin
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/glowny-i-replika.sh` | gdy potrzebna jest para do próby: `start KATALOG PORT_A [OPCJE_INITDB]` (np. `-c wal_level=logical`), `stop KATALOG`; serwer główny `a` działa, replika `b/dane` zatrzymana |
| `scripts/klaster-probny.sh` | klaster próbny używany przez skrypt pary: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-createsubscriber` · danaco-id-0169 · plik `SKILL.md`
