---
name: pg-verifybackup
description: "Sprawdza kopię klastra PostgreSQL 18.6 z pg_basebackup według jej backup_manifest: czy są wszystkie pliki i żaden nie jest nadmiarowy, czy rozmiary i sumy kontrolne się zgadzają oraz czy WAL potrzebny do startu da się odczytać; formaty katalog i tar (-F t), WAL z osobnego katalogu (-w) albo bez sprawdzania WAL (-n). Używaj zawsze, gdy zlecenie brzmi: sprawdź kopię bazy przed odtworzeniem, czy kopia jest kompletna i nieuszkodzona, kontrola kopii po przeniesieniu na inny dysk lub serwer, okresowy test kopii, albo gdy pg_verifybackup zgłasza checksum mismatch, WAL parsing failed lub present in the manifest but not on disk. Spójność działającej bazy bada pg_amcheck, kopię logiczną pg_restore -l, kopię tworzy pg_basebackup."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0182
  program: pg_verifybackup
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_verifybackup

`pg_verifybackup` (PostgreSQL 18.6) porównuje kopię z `pg_basebackup` z jej plikiem `backup_manifest`: wykrywa
brakujące, nadmiarowe i zmienione pliki (rozmiar, suma kontrolna) oraz przez `pg_waldump` sprawdza, czy rekordy
WAL od początku do końca kopii są dostępne i poprawne. Nie uruchamia serwera i niczego nie zmienia.

## Kiedy pg_verifybackup, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kopia z `pg_basebackup` (pełna, przyrostowa, złożona) | `pg_verifybackup` |
| spójność tabel i indeksów działającej bazy | `pg_amcheck` |
| sumy kontrolne stron zatrzymanego klastra | `pg_checksums` |
| archiwum `pg_dump -Fc` | `pg_restore -l` i próbne odtworzenie |
| ostateczny dowód, że kopia działa | start kopii przez `pg_ctl` na innym porcie i zapytanie kontrolne |

## Składnia

```bash
pg_verifybackup KATALOG_KOPII
pg_verifybackup -F t KATALOG_KOPII_TAR
pg_verifybackup -w KATALOG_WAL KATALOG_KOPII      # WAL leży osobno (kopia z -X none)
pg_verifybackup -n KATALOG_KOPII                  # bez sprawdzania WAL
```

| Opcja | Znaczenie |
|---|---|
| `-F p` / `-F t` | format kopii: katalog / tar |
| `-n` | nie czytaj WAL (np. kopia przyrostowa przed złożeniem, WAL w archiwum) |
| `-w KATALOG` | gdzie szukać WAL, gdy nie ma go w kopii |
| `-s` | pomiń sumy kontrolne — tylko komplet i rozmiary (szybko) |
| `-e` | zakończ na pierwszym błędzie |
| `-i ŚCIEŻKA`, `-m MANIFEST` | pomiń ścieżkę / manifest z innego miejsca |
| `-q`, `-P` | tylko błędy / postęp |

Kod wyjścia: 0 kopia zgodna, 1 wykryto błąd.

## Zasady i pułapki

- Działa tylko z kopiami mającymi `backup_manifest`; kopia zrobiona `--no-manifest` albo ręcznym kopiowaniem
  plików nie jest sprawdzalna.
- Kopia `pg_basebackup -X none` nie ma WAL: bez `-w` z archiwum albo `-n` kończy się `WAL parsing failed`.
  To nie jest uszkodzenie, tylko brak źródła WAL — ale taka kopia bez archiwum WAL się nie uruchomi.
- Nadmiarowy plik w kopii (np. dopisany po kopii `postgresql.conf.bak`) też jest błędem; pomijaj świadomie `-i`.
- `-s` przyspiesza dużą kopię, ale nie wykryje zmiany treści przy tym samym rozmiarze — do okresowych testów
  używaj pełnego sprawdzenia.
- Zgodność z manifestem nie dowodzi, że dane w źródle były zdrowe: uszkodzenie sprzed kopii przechodzi do niej.
  Okresowo uruchom kopię i wykonaj `pg_amcheck`.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Kopia zgodna, a potem wykrycie zmienionego bajtu i brakującego pliku:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17451
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17451 PGUSER=admin
pg_basebackup -D kopia -c fast
pg_verifybackup kopia
printf 'X' | dd of=kopia/PG_VERSION bs=1 seek=0 conv=notrunc 2> /dev/null
pg_verifybackup kopia 2>&1 || echo "kod=$?"
rm kopia/global/pg_control
{ pg_verifybackup -q kopia 2>&1 || true; } | grep -o 'present in the manifest but not on disk'
# oczekiwane: backup successfully verified
# oczekiwane: checksum mismatch for file "PG_VERSION"
# oczekiwane: kod=1
# oczekiwane: present in the manifest but not on disk
```

Kopia bez WAL (`-X none`): błąd odczytu WAL i sprawdzenie samych plików z `-n`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17452
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17452 PGUSER=admin
pg_basebackup -D bez_wal -c fast -X none 2> /dev/null
{ pg_verifybackup bez_wal 2>&1 || true; } | grep -o 'WAL parsing failed'
pg_verifybackup -n bez_wal
# oczekiwane: WAL parsing failed
# oczekiwane: backup successfully verified
```

Kopia w formacie tar ze skompresowaniem:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17453
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
export PGHOST="$PWD" PGPORT=17453 PGUSER=admin
pg_basebackup -D tar -Ft -Z gzip -X fetch -c fast
ls tar
pg_verifybackup -F t -n tar
# oczekiwane: base.tar.gz
# oczekiwane: backup_manifest
# oczekiwane: backup successfully verified
```

Kontrola kopii klastra projektu (ilustracja, wartości ze zlecenia):

```bash
pg_verifybackup -P /danaco-nexus/danaco-projects/sklep/kopie/fizyczna-2026-10-10
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest klaster próbny do wykonania kopii testowej: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; gniazdo w `KATALOG` (do 85 znaków), bez TCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-verifybackup` · danaco-id-0182 · plik `SKILL.md`
