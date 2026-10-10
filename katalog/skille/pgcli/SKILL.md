---
name: pgcli
description: "Interaktywna konsola PostgreSQL dla człowieka (pgcli 4.4): podpowiedzi nazw tabel, kolumn i funkcji, kolorowanie składni, czytelne tabele wyniku, historia, ostrzeżenie przed DELETE i DROP w terminalu, aliasy połączeń; nieinteraktywnie tylko --ping (sprawdzenie połączenia), -l (lista baz) i zapytania z potoku z czystym zapisem w --log-file. Używaj, gdy człowiek ma ręcznie przeglądać bazę projektu, gdy trzeba szybko sprawdzić, czy baza odpowiada, albo pokazać listę baz w czytelnej tabeli. Agent w skryptach używa psql (kod wyjścia, --csv, ON_ERROR_STOP); inne silniki obsługuje usql."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0187
  program: pgcli
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "4.4.0"
---

# pgcli

`pgcli` 4.4 to konsola PostgreSQL w Pythonie (prompt_toolkit) z podpowiedziami nazw i kolorowaniem. Daje
najwięcej, gdy przy klawiaturze siedzi człowiek. Agent korzysta z niej tylko w trzech sytuacjach opisanych
niżej; zapytania ze skryptu wysyła przez `psql` (skill psql).

## Kiedy pgcli, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ręczne przeglądanie bazy z podpowiedziami | `pgcli` |
| czy baza odpowiada i przyjmuje logowanie | `pgcli --ping` albo `psql -c 'select 1'` |
| lista baz w czytelnej tabeli | `pgcli -l` |
| zapytanie lub migracja ze skryptu, wynik do dalszej obróbki | `psql` |
| MySQL, SQLite, SQL Server | `usql`, `sqlite3`, `mariadb` |

## Składnia

```bash
pgcli -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep          # sesja interaktywna
pgcli -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep --ping   # PONG i kod 0
```

| Opcja | Znaczenie |
|---|---|
| `-h`, `-p`, `-U`, `-d` | katalog gniazda, port, rola, baza (także `PGHOST`, `PGPORT`, `PGUSER`) |
| `--ping` | sprawdza połączenie i kończy |
| `-l` | lista baz i koniec |
| `--less-chatty` | bez powitania i pożegnania |
| `--log-file PLIK` | zapis zapytań i wyników do pliku, bez elementów interfejsu |
| `--warn all\|moderate\|off` | pytanie przed zapytaniem niszczącym (tylko w terminalu) |
| `--init-command SQL` | polecenie po połączeniu, np. `set search_path to sklep` |
| `--row-limit N` | próg pytania o wypisanie dużego wyniku (0 wyłącza) |
| `--auto-vertical-output` | układ pionowy, gdy wynik nie mieści się w szerokości |
| `-D ALIAS`, `--list-dsn` | aliasy połączeń z sekcji `[alias_dsn]` pliku konfiguracji |

## Zasady i pułapki

1. **Nie ma trybu jednego zapytania** (`-c`, `-e` nie istnieją). Zapytanie z potoku zostaje wykonane, ale na
   wyjście trafiają też znak zachęty i pasek klawiszy (`[F2] Smart Completion`), a `pgcli` ostrzega
   `Input is not a terminal`. Wynik do dalszej obróbki czytaj z `--log-file` (przepis 3), a najlepiej użyj `psql`.
2. **`--warn` działa tylko w terminalu.** W potoku `DELETE` wykonuje się bez pytania (przepis 4). Nie traktuj
   tej opcji jako zabezpieczenia przed zapytaniami generowanymi automatycznie.
3. **Konfiguracja i historia trafiają do `$XDG_CONFIG_HOME/pgcli`** (domyślnie `~/.config/pgcli`): plik
   `history` zawiera treść wszystkich zapytań, także z danymi osobowymi. W próbach i na cudzym koncie ustaw
   `XDG_CONFIG_HOME` na katalog zadania.
4. **Komunikat `Using local time zone ...`** przy każdym starcie to informacja, nie błąd; wyłącza go
   `use_local_timezone = False` w pliku `config`.
5. **Hasło**: `-W` wymusza pytanie, `PGPASSFILE` działa jak w `psql`. Nie wpisuj hasła w adresie połączenia.
6. Bez `-h KATALOG_GNIAZDA -p PORT` łączy się z `/var/run/postgresql`, a nie z klastrem projektu.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`),
`trap` zatrzymuje go na końcu. Każdy przepis kieruje konfigurację `pgcli` do katalogu przepisu
(`XDG_CONFIG_HOME`), żeby nie zapisywać historii w katalogu domowym.

### Przepis 1: sprawdzenie połączenia

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17340
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17340 PGUSER=admin XDG_CONFIG_HOME=$PWD/cfg
pgcli -d postgres --ping && echo kod=$?
# limit: 300
# oczekiwane: PONG
# oczekiwane: kod=0
```

### Przepis 2: lista baz

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17341
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17341 PGUSER=admin XDG_CONFIG_HOME=$PWD/cfg
createdb sklep
pgcli -d postgres -l | grep -E 'Name|sklep'
# limit: 300
# oczekiwane: | Name
# oczekiwane: | sklep
```

### Przepis 3: zapytanie z potoku i czysty zapis w --log-file

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17342
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17342 PGUSER=admin XDG_CONFIG_HOME=$PWD/cfg
echo "select 2 + 2 as wynik;" | pgcli -d postgres --less-chatty --log-file sesja.log > ekran.txt 2>&1
grep -o 'Input is not a terminal' ekran.txt
cat sesja.log
ls cfg/pgcli
# limit: 300
# oczekiwane: Input is not a terminal
# oczekiwane: | 4     |
# oczekiwane: SELECT 1
# oczekiwane: history
```

Ekran zawiera ostrzeżenie i elementy interfejsu (znak zachęty, zwykle pasek `[F2] Smart Completion`), a `sesja.log` tylko zapytanie, tabelę wyniku i podsumowanie. Historia
powstała w `cfg/pgcli`, nie w katalogu domowym.

### Przepis 4: --warn nie zatrzymuje DELETE z potoku

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17343
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17343 PGUSER=admin XDG_CONFIG_HOME=$PWD/cfg
psql -X -q -d postgres -c "create table produkty (nazwa text)" -c "insert into produkty values ('a'), ('b')"
echo "delete from produkty;" | pgcli -d postgres --less-chatty --warn all > /dev/null 2>&1
psql -X -At -d postgres -c "select 'zostalo: ' || count(*) from produkty"
# limit: 300
# oczekiwane: zostalo: 0
```

### Przepis 5: sesja ręczna na bazie projektu

```bash przepis-bez-uruchomienia
# powód: sesja interaktywna wymaga terminala i człowieka; klaster projektu /danaco-nexus/danaco-projects/sklep/pg
pgcli -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep --warn all --auto-vertical-output
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–4); `stop KATALOG` go zatrzymuje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pgcli` · danaco-id-0187 · plik `SKILL.md`
