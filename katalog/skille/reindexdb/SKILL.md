---
name: reindexdb
description: "Przebudowa indeksów PostgreSQL 18.6 z wiersza poleceń: cała baza, wszystkie bazy (-a), schemat (-S), tabela (-t), pojedynczy indeks (-i) albo katalogi systemowe (-s); --concurrently bez blokowania zapisów, -j równolegle, -e pokazuje wysyłane REINDEX. Używaj, gdy indeks jest rozdęty po masowych UPDATE lub DELETE i zajmuje kilka razy więcej niż powinien, gdy pg_amcheck zgłosił uszkodzony indeks, po aktualizacji ICU lub glibc zmieniającej sortowanie, przy konserwacji bazy klienta w oknie serwisowym. Martwe wiersze i statystyki to vacuumdb, wykrycie uszkodzeń pg_amcheck, porządek tabeli po indeksie clusterdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0209
  program: reindexdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# reindexdb

`reindexdb` (PostgreSQL 18.6) wysyła do serwera polecenia `REINDEX` dla wskazanego zakresu i buduje indeksy od
nowa z danych tabel. Połączenie z klastrem (gniazdo, port, `PGHOST`) działa jak w `psql` (skill psql).

## Kiedy reindexdb, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| indeks rozdęty po masowych zmianach | `reindexdb --concurrently -i indeks` |
| uszkodzony indeks zgłoszony przez `pg_amcheck` | `reindexdb -i indeks` |
| po aktualizacji ICU lub glibc (indeksy tekstowe) | `reindexdb -d baza --concurrently` |
| wykrycie uszkodzeń | `pg_amcheck` |
| martwe wiersze tabel, statystyki planisty | `vacuumdb` |
| fizyczny porządek tabeli po indeksie | `clusterdb` |

## Składnia

```bash
reindexdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -t zamowienia --concurrently -v
reindexdb -d sklep -i zamowienia_klient_idx --concurrently
reindexdb -d sklep -j 4 --concurrently
```

| Opcja | Znaczenie |
|---|---|
| `-d BAZA`, `-a` | baza albo wszystkie bazy |
| `-S SCHEMAT`, `-t TABELA`, `-i INDEKS` | zakres; opcje można powtarzać |
| `-s` | tylko katalogi systemowe (bez `--concurrently`) |
| `--concurrently` | `REINDEX CONCURRENTLY`: zapisy do tabeli działają w trakcie |
| `-j N` | N połączeń równolegle (różne tabele) |
| `--tablespace=NAZWA` | przebudowa w innej przestrzeni tabel |
| `-e`, `-v`, `-q` | pokaż wysyłane polecenia, szczegóły, cisza |

## Zasady i pułapki

1. **Bez `--concurrently` `REINDEX` blokuje zapisy do tabeli** (i odczyty używające indeksu) na cały czas
   budowy. Na bazie z ruchem zawsze `--concurrently`; trwa dłużej i potrzebuje miejsca na drugą kopię indeksu.
2. **Katalogów systemowych nie przebudujesz współbieżnie.** `-s --concurrently` kończy się błędem, a cała baza
   z `--concurrently` pomija je z ostrzeżeniem (przepis 3). Katalogi przebuduj osobno `-s` w oknie serwisowym.
3. **Przerwane `--concurrently` zostawia indeks nieważny** z końcówką `_ccnew` (albo `_ccold`). Znajdź je
   zapytaniem `select indexrelid::regclass from pg_index where not indisvalid`, usuń `DROP INDEX CONCURRENTLY`
   i powtórz.
4. **`-j` otwiera N połączeń**; sprawdź wolne `max_connections`. Równoległość działa między tabelami, nie w
   obrębie jednej.
5. **Rozdęcie mierz przed decyzją**: `pg_relation_size('indeks')` przed i po; zwykły `VACUUM` nie zmniejsza
   pliku indeksu, tylko odzyskuje w nim miejsce do ponownego użycia.
6. Bez `-h KATALOG_GNIAZDA -p PORT` łączy się z `/var/run/postgresql`, a nie z klastrem projektu.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`),
`trap` zatrzymuje go na końcu. `scripts/rozdety-indeks.sql` tworzy tabelę `t` (100 000 wierszy) z indeksem
`t_v`, dwukrotnie aktualizuje całą kolumnę i wykonuje `VACUUM`, co zostawia rozdęty indeks.

### Przepis 1: odchudzenie rozdętego indeksu bez blokady zapisów

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17320
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17320 PGUSER=admin
createdb sklep
psql -X -q -v ON_ERROR_STOP=1 -d sklep -f $SKILL_DIR/scripts/rozdety-indeks.sql
przed=$(psql -X -At -d sklep -c "select pg_relation_size('t_v')")
reindexdb -d sklep -i t_v --concurrently
po=$(psql -X -At -d sklep -c "select pg_relation_size('t_v')")
echo "przed=$przed po=$po"; [ "$po" -lt "$przed" ] && echo indeks-mniejszy
# limit: 300
# oczekiwane: indeks-mniejszy
```

Sprawdzone 2026-10-10: indeks `t_v` zmalał z 6 758 400 do 2 260 992 bajtów.

### Przepis 2: wszystkie indeksy tabeli i wysyłane polecenie

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17321
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17321 PGUSER=admin
createdb sklep
psql -X -q -v ON_ERROR_STOP=1 -d sklep -f $SKILL_DIR/scripts/rozdety-indeks.sql
reindexdb -e -d sklep -t t --concurrently
psql -X -At -d sklep -c "select 'nieważnych: ' || count(*) from pg_index where not indisvalid"
# limit: 300
# oczekiwane: REINDEX TABLE CONCURRENTLY public.t;
# oczekiwane: nieważnych: 0
```

### Przepis 3: katalogi systemowe nie przechodzą współbieżnie

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17322
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17322 PGUSER=admin
createdb sklep
reindexdb -d sklep -s --concurrently 2>&1 || echo kod=$?
reindexdb -d sklep -s && echo katalogi-przebudowane
# limit: 300
# oczekiwane: cannot reindex system catalogs concurrently
# oczekiwane: kod=1
# oczekiwane: katalogi-przebudowane
```

### Przepis 4: cała baza projektu równolegle

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu /danaco-nexus/danaco-projects/sklep/pg i okna serwisowego; obciąża dysk
reindexdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -j 2 --concurrently -v
```

## Weryfikacja

- Kod wyjścia 0.
- Brak indeksów nieważnych: `select indexrelid::regclass from pg_index where not indisvalid` zwraca pusto.
- Rozmiar indeksu przed i po (`pg_relation_size`), a przy naprawie uszkodzenia ponowny `pg_amcheck`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–3); `stop KATALOG` go zatrzymuje |
| `scripts/rozdety-indeks.sql` | gdy potrzebujesz tabeli z rozdętym indeksem do próby (przepisy 1–2) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reindexdb` · danaco-id-0209 · plik `SKILL.md`
