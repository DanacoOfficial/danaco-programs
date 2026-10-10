---
name: pg-checksums
description: "Sprawdza (-c), włącza (-e) albo wyłącza (-d) sumy kontrolne stron danych w zatrzymanym klastrze PostgreSQL 18.6 i wskazuje uszkodzone bloki (plik i numer bloku). Używaj zawsze, gdy zlecenie brzmi: sprawdź integralność plików bazy po awarii dysku albo zasilania, wykryj uszkodzone strony przed kopią lub aktualizacją, włącz sumy kontrolne w starszym klastrze przed pg_upgrade, sprawdź pojedynczą tabelę (-f filenode). Wymaga zatrzymanego serwera. Logiczną spójność tabel i indeksów na działającej bazie sprawdza pg_amcheck, stan sum odczyta pg_controldata, nowy klaster z sumami zakłada initdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0165
  program: pg_checksums
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_checksums

`pg_checksums` (PostgreSQL 18.6) czyta wszystkie pliki relacji katalogu danych i porównuje sumę kontrolną
w nagłówku każdej strony z sumą wyliczoną. W trybie `-e` przelicza i zapisuje sumy we wszystkich stronach,
a w `-d` tylko zmienia znacznik w pliku kontrolnym. Pracuje wyłącznie na zatrzymanym klastrze.

## Kiedy pg_checksums, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| fizyczne uszkodzenia stron (dysk, zasilanie, kopiowanie plików) | `pg_checksums -c` na zatrzymanym klastrze |
| logiczna spójność tabel i indeksów bez zatrzymywania | `pg_amcheck` |
| odczyt, czy sumy są włączone | `pg_controldata`, `SHOW data_checksums` |
| nowy klaster z sumami | `initdb` (w 18 domyślnie włączone) |

## Składnia

```bash
pg_checksums [-c | -e | -d] [-P] [-v] [-f FILENODE] [-N] -D KATALOG_DANYCH
```

| Opcja | Znaczenie |
|---|---|
| `-c` | sprawdź (domyślnie); kod 1, gdy jest choć jeden zły blok |
| `-e` / `-d` | włącz / wyłącz sumy kontrolne |
| `-f FILENODE` | tylko relacja o tym numerze pliku (`pg_relation_filenode('tabela')`) |
| `-P`, `-v` | postęp / każdy sprawdzany plik |
| `-N` | bez `fsync` po zmianie — tylko dla kopii jednorazowych |

## Zasady i pułapki

- Na działającym klastrze kończy się `cluster must be shut down`: pliki zmieniane w trakcie dałyby fałszywe
  alarmy. Najpierw `pg_ctl stop -m fast` (czyste zamknięcie, nie `immediate`).
- `-e` przepisuje każdą stronę: na dużym klastrze trwa długo i wymaga okna serwisowego. Przerwanie w trakcie
  zostawia sumy wyłączone — trzeba powtórzyć. Rób to na kopii albo z kopią w zatwierdzonym planie.
- Replika fizyczna ma te same pliki co główny: przełączanie sum tylko na wszystkich serwerach naraz, inaczej
  replikacja po zmianie się rozjedzie.
- Zgłoszony zły blok (`checksum verification failed in file ..., block N`) to sygnał do odtworzenia z kopii,
  nie do „naprawy” — sprawdź też dysk.
- Uruchamiaj jako właściciel katalogu danych; przez `sudo` jako root zmienisz właściciela plików i serwer nie wstanie.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (dane w `dane`,
gniazdo w tym katalogu, bez TCP) i zatrzymują go pułapką `trap` także po błędzie.

Sprawdzenie wymaga zatrzymanego serwera:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17125
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
{ pg_checksums -c -D dane 2>&1 || true; } | grep -o 'cluster must be shut down'
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
pg_checksums -c -D dane | grep -E 'Bad checksums|Data checksum version'
# oczekiwane: cluster must be shut down
# oczekiwane: Bad checksums:  0
# oczekiwane: Data checksum version: 1
```

Włączenie sum w klastrze założonym bez nich:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17126 --no-data-checksums
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
export PGHOST="$PWD" PGPORT=17126 PGUSER=admin
psql -X -d postgres -qc "CREATE TABLE t AS SELECT g AS id FROM generate_series(1, 20000) g"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
pg_checksums -e -D dane | grep -E 'Checksums enabled'
pg_ctl -D dane -l serwer.log -o "-p 17126 -k $PWD -h ''" start > /dev/null
psql -X -d postgres -Atc "SELECT 'data_checksums=' || current_setting('data_checksums')"
# oczekiwane: Checksums enabled in cluster
# oczekiwane: data_checksums=on
```

Wykrycie uszkodzonej strony w pliku tabeli (uszkodzenie zrobione celowo w klastrze próbnym):

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17127
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
export PGHOST="$PWD" PGPORT=17127 PGUSER=admin
psql -X -d postgres -qc "CREATE TABLE t AS SELECT g AS id, md5(g::text) AS x FROM generate_series(1, 20000) g"
plik=$(psql -X -d postgres -Atc "SELECT pg_relation_filepath('t')")
nr=$(psql -X -d postgres -Atc "SELECT pg_relation_filenode('t')")
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
printf 'USZKODZENIE' | dd of="dane/$plik" bs=1 seek=8300 conv=notrunc status=none
pg_checksums -c -f "$nr" -D dane > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'block 1: calculated checksum' wynik.txt
grep -E 'Bad checksums' wynik.txt
# oczekiwane: kod=1
# oczekiwane: block 1: calculated checksum
# oczekiwane: Bad checksums:  1
```

Kontrola klastra projektu po zatrzymaniu (ilustracja, wartości ze zlecenia):

```bash
pg_ctl -D /danaco-nexus/danaco-projects/sklep/pg/dane -m fast stop
pg_checksums -c -P -D /danaco-nexus/danaco-projects/sklep/pg/dane
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny: `start KATALOG PORT [OPCJE_INITDB]` (np. `--no-data-checksums`), `stop KATALOG`; dane w `KATALOG/dane`, gniazdo w `KATALOG` |

Stan pliku kontrolnego: skill `pg-controldata`; start i stop: skill `pg-ctl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-checksums` · danaco-id-0165 · plik `SKILL.md`
