---
name: oid2name
description: "Tłumaczy numery katalogów i plików z katalogu danych PostgreSQL 18.6 (base/OID_bazy/filenode) na nazwy baz, tabel, indeksów i przestrzeni tabel: lista baz z OID, plik po numerze (-f), tabela po nazwie (-t) albo OID (-o), z indeksami (-i), kolumnami OID, schematu i przestrzeni (-x). Używaj, gdy na dysku rośnie duży plik w katalogu danych i trzeba wiedzieć, do której tabeli należy, gdy log lub komunikat o błędzie podaje ścieżkę base/… albo numer relacji, przy analizie zajętości dysku klastra projektu. Rozmiary tabel czytelniej podaje pg_total_relation_size w psql, uszkodzenia wykrywa pg_amcheck."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0158
  program: oid2name
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# oid2name

`oid2name` (PostgreSQL 18.6, contrib) łączy się z działającym serwerem i odpowiada na pytanie „co to za plik”:
katalog `base/16384` to baza o OID 16384, a plik `base/16384/16393` to relacja o numerze pliku (filenode)
16393 w tej bazie. Połączenie z klastrem (gniazdo, port, `PGHOST`) działa jak w `psql` (skill psql); bazę
wskazuje `-d`.

## Kiedy oid2name, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| do której tabeli należy duży plik w katalogu danych | `oid2name -d baza -f numer` |
| który katalog `base/OID` to która baza | `oid2name` |
| pliki tabel i indeksów bazy na dysku | `oid2name -d baza -i -x` |
| rozmiar tabel i indeksów | `pg_total_relation_size()`, `pg_relation_filepath()` w `psql` |
| uszkodzone strony tabeli | `pg_amcheck` |
| stan klastra bez działającego serwera | `pg_controldata` |

## Składnia

```bash
oid2name -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin            # bazy z OID
oid2name -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -f 16393 -q
```

| Opcja | Znaczenie |
|---|---|
| bez opcji | wszystkie bazy z OID i przestrzenią tabel |
| `-d BAZA` | baza, w której szukać relacji |
| `-f FILENODE` | relacja o podanym numerze pliku |
| `-o OID` | relacja o podanym OID (stały przez cały czas życia tabeli) |
| `-t WZORZEC` | relacja po nazwie |
| `-i`, `-S` | także indeksy i sekwencje, także obiekty systemowe |
| `-x` | dodatkowe kolumny: OID, schemat, przestrzeń tabel |
| `-s` | lista przestrzeni tabel |
| `-q` | bez nagłówków (do skryptów) |

## Zasady i pułapki

1. **Filenode to nie OID.** Numer pliku zmienia się po `VACUUM FULL`, `CLUSTER`, `TRUNCATE` i `REINDEX`;
   OID tabeli zostaje. Stary numer z logu albo z wczorajszego `ls` zwraca pustą listę bez błędu (przepis 3).
2. **Pliki relacji mają końcówki**: `16393.1` (kolejny gigabajt), `16393_fsm` (mapa wolnego miejsca),
   `16393_vm` (mapa widoczności). Do `-f` podawaj sam numer.
3. **Najpierw baza, potem plik.** Numer pliku jest unikalny tylko w obrębie bazy: z katalogu `base/OID`
   ustal nazwę bazy (`oid2name` bez `-d`), a dopiero potem pytaj `-d baza -f numer`.
4. **Wymaga działającego serwera.** Przy zatrzymanym klastrze użyj `pg_controldata` albo uruchom serwer.
5. **`-t` zawęża wynik do relacji o tej nazwie**, więc `-t zamowienia -i` nie pokaże indeksów tabeli. Pliki
   indeksów znajdziesz w `-i -x` całej bazy (przepis 3).
6. Bez `-h KATALOG_GNIAZDA -p PORT` łączy się z `/var/run/postgresql`, a nie z klastrem projektu.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`,
katalog danych `k/dane`), `trap` zatrzymuje go na końcu. `scripts/przygotuj-tabele.sql` tworzy tabelę
`zamowienia` (20 000 wierszy, około 3 MB), największy plik bazy.

### Przepis 1: bazy i ich katalogi base/OID

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17335
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17335 PGUSER=admin
createdb sklep
oid=$(oid2name -q | awk '$2 == "sklep" {print $1}')
ls -d k/dane/base/$oid && echo "katalog bazy sklep: base/$oid"
# limit: 300
# oczekiwane: katalog bazy sklep: base/
```

### Przepis 2: największy plik bazy to tabela zamówień

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17336
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17336 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-tabele.sql
oid=$(oid2name -q | awk '$2 == "sklep" {print $1}')
plik=$(ls -S k/dane/base/$oid | head -1)
oid2name -d sklep -f $plik -q
# limit: 300
# oczekiwane: zamowienia
```

### Przepis 3: po VACUUM FULL stary numer pliku jest pusty

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17337
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17337 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-tabele.sql
stary=$(psql -X -At -d sklep -c "select pg_relation_filenode('zamowienia')")
psql -X -q -d sklep -c "vacuum full zamowienia"
echo "stary numer: [$(oid2name -d sklep -f $stary -q)]"
oid2name -d sklep -i -x | grep zamowienia
# limit: 300
# oczekiwane: stary numer: []
# oczekiwane: zamowienia_pkey
```

`-x` pokazuje obok nowego numeru pliku OID tabeli, który się nie zmienił; w raporcie podawaj nazwę i OID,
nie sam numer pliku.

### Przepis 4: plik z katalogu danych klastra projektu

```bash przepis-bez-uruchomienia
# powód: wymaga działającego klastra projektu /danaco-nexus/danaco-projects/sklep/pg i numeru pliku z jego katalogu danych
oid2name -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -f 16393 -x
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–3); `stop KATALOG` go zatrzymuje |
| `scripts/przygotuj-tabele.sql` | gdy potrzebujesz tabeli, która jest największym plikiem bazy (przepisy 2–3) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oid2name` · danaco-id-0158 · plik `SKILL.md`
