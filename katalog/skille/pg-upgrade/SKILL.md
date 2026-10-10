---
name: pg-upgrade
description: "Przenosi klaster PostgreSQL na nową wersję główną (tu docelowo 18.6) bez zrzutu i odtwarzania danych: kopiuje (--copy, domyślnie), linkuje (-k), klonuje (--clone) albo przenosi (--swap) pliki do nowego klastra założonego initdb; tryb -c tylko sprawdza zgodność. Używaj zawsze, gdy zlecenie brzmi: zaktualizuj klaster PostgreSQL 16 lub 17 do 18, sprawdź gotowość klastra do aktualizacji, szybka aktualizacja dużej bazy bez pg_dump, albo gdy pg_upgrade kończy się Failure, exiting. Na serwerze są tylko binaria 18 — starszą wersję trzeba dostarczyć. Mała baza lub brak starych binariów: pg_dumpall i psql do nowego klastra."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0181
  program: pg_upgrade
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_upgrade

`pg_upgrade` (PostgreSQL 18.6) zrzuca sam schemat starego klastra, odtwarza go w nowym, a pliki danych
przenosi bez przepisywania — dlatego duży klaster aktualizuje się w minutach. Obydwa klastry muszą być
zatrzymane; program sam uruchamia je na czas pracy na portach `-p`/`-P` z gniazdem w bieżącym katalogu.

## Kiedy pg_upgrade, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| aktualizacja wersji głównej dużego klastra | `pg_upgrade` (najpierw `-c`) |
| mała baza, zmiana kodowania lub kolacji, brak starych binariów | `pg_dumpall` / `pg_dump` i odtworzenie w nowym klastrze |
| aktualizacja wersji pomocniczej (18.5 → 18.6) | tylko wymiana binariów i restart |
| statystyki po aktualizacji | `vacuumdb --all --analyze-in-stages --missing-stats-only` |

Na serwerze jest wyłącznie PostgreSQL 18 (`pg_config --bindir` = `/danaco-nexus/danaco-programs/serwery/postgresql/usr/lib/postgresql/18/bin`);
aktualizacja ze starszej wersji wymaga dostarczenia jej binariów do `-b`.

## Składnia

```bash
pg_upgrade -b STARY_BIN -B NOWY_BIN -d STARY_KATALOG -D NOWY_KATALOG -p PORT_STARY -P PORT_NOWY -U SUPERUŻYTKOWNIK \
  [-c] [--copy | -k | --clone | --swap] [-j N]
```

| Opcja | Znaczenie |
|---|---|
| `-c` | tylko kontrole zgodności, bez zmian w danych |
| `--copy` / `-k` / `--clone` / `--swap` | kopiuj (bezpiecznie, wolno) / twarde linki / klonowanie CoW / przeniesienie katalogów |
| `-j N` | równoległe kopiowanie i odtwarzanie schematów baz |
| `-p`, `-P` | porty starego i nowego klastra (domyślnie oba 50432 — podaj własne) |
| `-s KATALOG` | katalog gniazda (domyślnie bieżący; ścieżka do ok. 85 znaków) |
| `-r` | zostaw dzienniki `pg_upgrade_output.d` także po sukcesie |
| `--no-statistics` | nie przenoś statystyk planisty |

## Zasady i pułapki

- Nowy klaster zakładaj `initdb` z tymi samymi ustawieniami co stary: superużytkownik, kodowanie, kolacja,
  sumy kontrolne (`pg_controldata` starego). Rozbieżność kończy kontrolę błędem, np. `old cluster uses data
  checksums but the new one does not`.
- Zawsze najpierw `-c` — wykrywa niezgodności, nie dotykając danych. Przyczyna błędu jest w
  `NOWY_KATALOG/pg_upgrade_output.d/…/log`.
- Po `-k` i `--swap` stary klaster nie nadaje się do startu po uruchomieniu nowego (pliki są wspólne
  lub przeniesione; `pg_control` starego dostaje sufiks `.old`). Kopia przed aktualizacją jest obowiązkowa.
- Uruchamiaj z katalogu roboczego zadania (nie z `~`): powstają tam `delete_old_cluster.sh` i gniazda.
- Po starcie nowego klastra wykonaj polecenia `vacuumdb` wypisane na końcu raportu — część statystyk nie
  jest przenoszona.

## Przepisy

Przepisy przećwiczają procedurę na dwóch klastrach próbnych tej samej wersji 18 → 18 (inne binaria nie są
zainstalowane); kroki i kontrole są takie same jak przy aktualizacji wersji głównej.

Kontrola zgodności:

```bash przepis
B=$(pg_config --bindir)
initdb -D stary -U admin -A trust -N > stary-initdb.log 2>&1
initdb -D nowy -U admin -A trust -N > nowy-initdb.log 2>&1
pg_upgrade -c -b "$B" -B "$B" -d stary -D nowy -p 17130 -P 17131 -U admin
# oczekiwane: Checking cluster versions
# oczekiwane: *Clusters are compatible*
```

Aktualizacja z twardymi linkami i kontrola danych w nowym klastrze:

```bash przepis
B=$(pg_config --bindir)
initdb -D stary -U admin -A trust -N > stary-initdb.log 2>&1
trap 'pg_ctl -D stary -m fast stop > /dev/null 2>&1 || true; pg_ctl -D nowy -m fast stop > /dev/null 2>&1 || true' EXIT
pg_ctl -D stary -l stary.log -o "-p 17132 -k $PWD -h ''" start > /dev/null
psql -X -h "$PWD" -p 17132 -U admin -d postgres -qc "CREATE TABLE t AS SELECT generate_series(1, 1000) AS id"
pg_ctl -D stary -m fast stop > /dev/null
initdb -D nowy -U admin -A trust -N > nowy-initdb.log 2>&1
pg_upgrade -k -b "$B" -B "$B" -d stary -D nowy -p 17132 -P 17133 -U admin > upgrade.log
grep -o 'Upgrade Complete' upgrade.log
pg_ctl -D nowy -l nowy.log -o "-p 17133 -k $PWD -h ''" start > /dev/null
psql -X -h "$PWD" -p 17133 -U admin -d postgres -Atc "SELECT 'wiersze=' || count(*) FROM t"
ls stary/global | grep -x 'pg_control.old'
# oczekiwane: Upgrade Complete
# oczekiwane: wiersze=1000
# oczekiwane: pg_control.old
```

Niezgodne ustawienia klastrów wykrywa już `-c`:

```bash przepis
B=$(pg_config --bindir)
initdb -D stary -U admin -A trust -N > stary-initdb.log 2>&1
initdb -D nowy -U admin -A trust -N --no-data-checksums > nowy-initdb.log 2>&1
pg_upgrade -c -b "$B" -B "$B" -d stary -D nowy -p 17134 -P 17135 -U admin > kontrola.log 2>&1 || echo "kod=$?"
grep -o 'old cluster uses data checksums but the new one does not' kontrola.log
ls nowy/pg_upgrade_output.d | grep -c . | sed 's/^/katalogi dziennikow: /'
# oczekiwane: kod=1
# oczekiwane: old cluster uses data checksums but the new one does not
# oczekiwane: katalogi dziennikow: 1
```

Aktualizacja klastra projektu z wersji 17 (ilustracja; ścieżka starych binariów zależy od ich dostarczenia):

```bash
pg_upgrade -c -b /sciezka/postgresql-17/bin -B "$(pg_config --bindir)" \
  -d /danaco-nexus/danaco-projects/sklep/pg17/dane -D /danaco-nexus/danaco-projects/sklep/pg18/dane \
  -p 17130 -P 17131 -U admin
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny z danymi przed ćwiczeniem aktualizacji: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; dane w `KATALOG/dane` |

Zakładanie nowego klastra: skill `initdb`; parametry starego klastra: skill `pg-controldata`; statystyki po aktualizacji: skill `vacuumdb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-upgrade` · danaco-id-0181 · plik `SKILL.md`
