---
name: pg-amcheck
description: "Kontrola integralności baz PostgreSQL 18.6 przez rozszerzenie amcheck: sprawdza strony tabel i indeksy B-tree (struktura, --heapallindexed czy każdy wiersz jest w indeksie, --checkunique), równolegle (-j), z postępem (-P), dla jednej bazy, wzorca tabel albo wszystkich baz (-a); --install-missing zakłada brakujące rozszerzenie. Używaj, gdy podejrzewasz uszkodzenie danych po awarii dysku, zaniku zasilania albo błędzie sum kontrolnych w logu, przy okresowej kontroli bazy klienta, po aktualizacji ICU lub glibc (indeksy tekstowe) i przed kopią, której trzeba ufać. Naprawę indeksu robi reindexdb, sumy kontrolne zatrzymanego klastra pg_checksums."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0162
  program: pg_amcheck
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_amcheck

`pg_amcheck` (PostgreSQL 18.6) łączy się z działającym serwerem i wywołuje funkcje rozszerzenia `amcheck`
dla tabel i indeksów B-tree. Wykrywa uszkodzone strony, niespójne indeksy i wiersze, których brakuje w indeksie.
Niczego nie naprawia. Połączenie z klastrem (gniazdo, port, `PGHOST`) działa jak w `psql` (skill psql).

## Kiedy pg_amcheck, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| czy tabele i indeksy działającej bazy są spójne | `pg_amcheck` |
| po aktualizacji ICU lub glibc: czy indeksy tekstowe pasują do nowej kolejności | `pg_amcheck --heapallindexed` |
| przebudowa uszkodzonego indeksu | `reindexdb` |
| sumy kontrolne stron zatrzymanego klastra | `pg_checksums -c` |
| kopia przed naprawą | `pg_dump`, `pg_basebackup` |
| poprawność kopii fizycznej | `pg_verifybackup` |

## Składnia

```bash
pg_amcheck -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep --install-missing --heapallindexed -P
pg_amcheck -a -j 4 --install-missing             # wszystkie bazy, 4 połączenia
pg_amcheck -d sklep -t 'public.zamowienia*'       # tylko wybrane tabele i ich indeksy
```

| Opcja | Znaczenie |
|---|---|
| `-d WZORZEC`, `-a` | baza (wzorzec nazw) albo wszystkie bazy |
| `-t`, `-i`, `-r`, `-s` | wzorzec tabel, indeksów, relacji, schematów; wielkie litery (`-T`, `-I` …) wykluczają |
| `--install-missing` | zakłada `amcheck` w bazach, które go nie mają |
| `--heapallindexed` | sprawdza, czy każdy wiersz tabeli ma wpis w indeksie (czyta całość) |
| `--parent-check`, `--rootdescend` | dokładniejsza kontrola struktury B-tree; blokuje zapisy do indeksu |
| `--checkunique` | sprawdza unikalność w indeksach unikalnych |
| `--on-error-stop` | kończy tabelę na pierwszej uszkodzonej stronie |
| `-j N`, `-P`, `-v` | równoległość, postęp, szczegóły |

Kody wyjścia: 0 brak uszkodzeń, 2 wykryto uszkodzenie, 1 błąd programu (np. nic do sprawdzenia).

## Zasady i pułapki

1. **Baza bez rozszerzenia `amcheck` jest pomijana** z ostrzeżeniem `amcheck is not installed`, a jeśli to
   jedyna baza, kończy się `no relations to check` i kodem 1 (przepis 1). Dodaj `--install-missing` albo
   `CREATE EXTENSION amcheck` w każdej bazie.
2. **`--heapallindexed` czyta całe tabele i indeksy.** Na dużej bazie trwa długo i obciąża dysk; uruchamiaj poza
   godzinami pracy klienta, z `-j` dopasowanym do wolnych połączeń.
3. **`--parent-check` zakłada blokadę `ShareLock` na indeksie**, czyli wstrzymuje zapisy do tabeli. Na
   produkcji używaj go tylko w oknie serwisowym.
4. **Wykryte uszkodzenie indeksu** naprawia `reindexdb -i indeks` (przepis 3). Uszkodzenie tabeli wymaga kopii
   i odtworzenia; przed jakąkolwiek naprawą zabezpiecz katalog danych kopią fizyczną, jeśli zlecenie to przewiduje.
5. **Indeksy inne niż B-tree** (GIN, GiST, HNSW) nie są sprawdzane; wynik 0 dotyczy tabel i B-tree.
6. Bez `-h KATALOG_GNIAZDA -p PORT` program łączy się z `/var/run/postgresql`, a nie z klastrem projektu.

## Przepisy

Klaster próbny zakłada `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP, rola `admin`, sumy
kontrolne stron włączone), a `trap` zatrzymuje go na końcu. `scripts/przygotuj-baze.sql` tworzy tabelę `t`
z 10 000 wierszy, kluczem głównym i indeksem `t_v` na kolumnie tekstowej.

### Przepis 1: baza bez amcheck jest pomijana

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17315
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17315 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-baze.sql
pg_amcheck -d sklep 2>&1 || echo kod=$?
# limit: 300
# oczekiwane: amcheck is not installed
# oczekiwane: kod=1
```

### Przepis 2: pełna kontrola z --heapallindexed

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17316
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17316 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-baze.sql
pg_amcheck -d sklep --install-missing --heapallindexed --checkunique -v 2>&1 | grep -c 'checking btree index'
pg_amcheck -d sklep --heapallindexed; echo kod=$?
# limit: 300
# oczekiwane: kod=0
```

### Przepis 3: wykrycie uszkodzonej strony indeksu i naprawa

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17317
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17317 PGUSER=admin
createdb sklep
psql -X -q -d sklep -f $SKILL_DIR/scripts/przygotuj-baze.sql -c "create extension amcheck"
plik=$PWD/k/dane/$(psql -X -At -d sklep -c "select pg_relation_filepath('t_v')")
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k && printf '%064d' 0 | dd of="$plik" bs=1 seek=16584 conv=notrunc 2>/dev/null
pg_ctl -D $PWD/k/dane -l $PWD/k/log.txt -o "-p 17317 -k $PWD/k/sock -h ''" -w start > /dev/null
pg_amcheck -d sklep -i t_v 2>&1 || echo kod=$?
reindexdb -d sklep -i t_v && pg_amcheck -d sklep -i t_v && echo po-naprawie: kod=0
# limit: 300
# oczekiwane: invalid page in block 2
# oczekiwane: kod=2
# oczekiwane: po-naprawie: kod=0
```

Zapis zer w środku trzeciej strony (blok 2) pliku indeksu na zatrzymanym klastrze psuje sumę kontrolną strony.
`pg_amcheck` zgłasza ją z kodem 2, a `reindexdb` buduje indeks od nowa z danych tabeli.

### Przepis 4: okresowa kontrola klastra projektu

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu /danaco-nexus/danaco-projects/sklep/pg; czyta wszystkie bazy w całości
pg_amcheck -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -a -j 2 --install-missing --heapallindexed -P
```

## Weryfikacja i raport

- Kod 0 i brak wierszy z `ERROR` lub `corrupt` na wyjściu.
- Przy kodzie 2 zapisz nazwę relacji, blok i komunikat; sprawdź, czy dotyczy indeksu (naprawa `reindexdb`), czy
  tabeli (odtworzenie z kopii).
- Po naprawie uruchom `pg_amcheck` ponownie dla tej samej relacji.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (przepisy 1–3); `stop KATALOG` go zatrzymuje |
| `scripts/przygotuj-baze.sql` | gdy potrzebujesz tabeli z indeksami do kontroli (przepisy 1–3) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-amcheck` · danaco-id-0162 · plik `SKILL.md`
