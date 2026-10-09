---
name: clusterdb
description: "clusterdb (PostgreSQL 18.6) wykonuje CLUSTER: fizycznie przepisuje tabele w kolejności indeksu wskazanego wcześniej poleceniem CLUSTER ... USING; blokuje tabelę na czas pracy (ACCESS EXCLUSIVE), potrzebuje miejsca na drugą kopię, a tabel nigdy nieklastrowanych nie rusza. Sięgaj po ten skill przy zleceniach: odśwież kolejność tabel klastrowanych po indeksie, przyspiesz zapytania zakresowe po dużych zmianach danych, konserwacja bazy w oknie serwisowym, napraw brak serwera w /var/run przy łączeniu z klastrem projektu. Odzyskanie miejsca i statystyki to vacuumdb, przebudowa indeksów to reindexdb, pierwsze ustawienie indeksu to CLUSTER w psql."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program clusterdb (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0112
  program: clusterdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# clusterdb

Skill programu `clusterdb`: fizyczne uporządkowanie tabel PostgreSQL według indeksu. Ten plik jest rdzeniem i
mapą paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `clusterdb`

`clusterdb` (PostgreSQL 18.6) łączy się z działającym klastrem i wykonuje polecenie SQL `CLUSTER` dla tabel,
które mają już zapamiętany indeks klastrujący. Fizycznie przepisuje tabelę w kolejności tego indeksu.

Co robi `clusterdb`:

- przepisuje wybraną tabelę (`-t`) albo tabele bazy w kolejności zapamiętanego indeksu,
- wypisuje postęp (`-v`),
- łączy się z klastrem wskazanym przez `-h` (katalog gniazda) i `-p` (port).

Czego `clusterdb` nie robi:

- nie ustawia indeksu klastrującego (to `CLUSTER tabela USING indeks` w `psql`),
- nie rusza tabel, które nigdy nie były klastrowane: pomija je bez błędu,
- nie odzyskuje miejsca ani nie liczy statystyk w sensie `vacuumdb`,
- nie utrzymuje kolejności po kolejnych wstawieniach: po dużych zmianach trzeba go powtórzyć.

Koszt: na czas pracy zakłada blokadę `ACCESS EXCLUSIVE` (tabela niedostępna do odczytu i zapisu) i potrzebuje
miejsca na drugą kopię tabeli.

## 2. Kiedy użyć `clusterdb`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| odśwież kolejność tabel klastrowanych po indeksie | `clusterdb` |
| szybsze zapytania zakresowe po dużych zmianach danych | `clusterdb` w oknie serwisowym |
| konserwacja bazy w oknie serwisowym | `clusterdb`, `vacuumdb`, `reindexdb` |
| zwykłe odzyskanie miejsca i statystyki | `vacuumdb` |
| przebudowa indeksów | `reindexdb` |
| pierwsze ustawienie indeksu klastrującego | `CLUSTER tabela USING indeks` w `psql` |
| przepisanie jednej tabeli | `CLUSTER` w `psql` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `clusterdb` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/clusterdb` |
| wersja | PostgreSQL 18.6 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `clusterdb --version` |
| powiązane programy | `vacuumdb`, `psql`, `pg_ctl`, `reindexdb` |

Gdzie działa:

- na `danaco-nexus` polecenie `clusterdb` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Klastry projektów na serwerze działają na gnieździe w katalogu projektu, na przykład
`/danaco-nexus/danaco-projects/sklep/pg` z portem `55432`. Porty 5432 i 5433 należą do usług serwera.

## 4. Składnia

```bash
clusterdb [opcje] [-d BAZA] [-t TABELA]
clusterdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -t zamowienia -v
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-h KATALOG` | katalog gniazda (lub nazwa komputera) serwera |
| `-p PORT` | port serwera |
| `-d BAZA` | baza do przetworzenia |
| `-t TABELA` | tylko wskazana tabela |
| `-v` | pokazuje postęp |
| `--version` | wersja programu |

Zamiast `-h` i `-p` możesz ustawić `PGHOST` i `PGPORT` (a `PGUSER` wskazuje rolę). Konserwacja tabel,
blokady i okno serwisowe: `references/konserwacja-tabel.md`.

## 5. Zasady działania

1. Tabela bez wcześniejszego `CLUSTER tabela USING indeks` jest pomijana bez błędu. Najpierw ustaw indeks w
   `psql`.
2. Na czas pracy `clusterdb` zakłada blokadę `ACCESS EXCLUSIVE`: ani odczytu, ani zapisu. Uruchamiaj go w
   oknie serwisowym.
3. Potrzebne jest wolne miejsce mniej więcej równe rozmiarowi tabeli (druga kopia).
4. Bez `-h KATALOG_GNIAZDA -p PORT` (albo `PGHOST` i `PGPORT`) `clusterdb` łączy się z `/var/run` i zgłasza
   brak serwera: klastry projektów mają własne gniazdo.
5. Kolejność nie jest utrzymywana po wstawieniach. Po dużych zmianach danych powtórz `clusterdb`.
6. Po pracy `ANALYZE`, żeby statystyki odzwierciedlały nową kolejność.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`klaster-probny.sh start KATALOG PORT` zakłada klaster próbny z gniazdem w `KATALOG/sock` (superużytkownik
`admin`), a `klaster-probny.sh stop KATALOG` zatrzymuje go. Skrypt `przygotuj-tabele.sql` tworzy tabelę `t`
(klastrowaną po kluczu głównym, z wierszami dopisanymi poza kolejnością) i tabelę `u` (bez klastrowania).
Skrypt `zlicz-nieuporzadkowane.sql` wypisuje, ile razy w fizycznej kolejności wierszy wartość `id` maleje.

### Przepis 1: wersja programu

```bash przepis
clusterdb --version
# oczekiwane: clusterdb (PostgreSQL) 18.6
```

### Przepis 2: pomoc opisuje wybór tabeli

```bash przepis
clusterdb --help | grep -q -- '--table' && echo opcja-table
# oczekiwane: opcja-table
```

### Przepis 3: indeks klastrujący zapamiętany

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17130
export PGHOST=$PWD/k/sock PGPORT=17130 PGUSER=admin
createdb sklep
psql -d sklep -q -f $SKILL_DIR/scripts/przygotuj-tabele.sql
psql -d sklep -Atc "select indisclustered from pg_index where indrelid = 't'::regclass and indisprimary"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: t
```

### Przepis 4: clusterdb porządkuje tabelę klastrowaną

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17131
export PGHOST=$PWD/k/sock PGPORT=17131 PGUSER=admin
createdb sklep
psql -d sklep -q -f $SKILL_DIR/scripts/przygotuj-tabele.sql
echo przed: $(psql -d sklep -Atf $SKILL_DIR/scripts/zlicz-nieuporzadkowane.sql | head -1)
clusterdb -d sklep -t t -v
echo po: $(psql -d sklep -Atf $SKILL_DIR/scripts/zlicz-nieuporzadkowane.sql | head -1)
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: po: t=0
```

Przed `clusterdb` wiersze dopisane po `CLUSTER` leżą na końcu tabeli w kolejności malejącej, więc liczba
spadków `id` jest większa od zera. Po `clusterdb` wynosi 0.

### Przepis 5: tabela bez klastrowania jest pomijana

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17132
export PGHOST=$PWD/k/sock PGPORT=17132 PGUSER=admin
createdb sklep
psql -d sklep -q -f $SKILL_DIR/scripts/przygotuj-tabele.sql
clusterdb -d sklep -t u -v
echo kod=$?
psql -d sklep -Atf $SKILL_DIR/scripts/zlicz-nieuporzadkowane.sql | tail -1 | grep -qv '^u=0$' && echo tabela-u-bez-zmian
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: kod=0
# oczekiwane: tabela-u-bez-zmian
```

### Przepis 6: kod wyjścia przy poprawnym przebiegu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17133
export PGHOST=$PWD/k/sock PGPORT=17133 PGUSER=admin
createdb sklep
psql -d sklep -q -f $SKILL_DIR/scripts/przygotuj-tabele.sql
clusterdb -d sklep -t t
echo kod=$?
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: kod=0
```

### Przepis 7: tabela klastra projektu w oknie serwisowym

```bash przepis-bez-uruchomienia
# powód: wymaga klastra projektu /danaco-nexus/danaco-projects/sklep/pg z tabelą wcześniej klastrowaną i okna serwisowego
clusterdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -t zamowienia -v
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak serwera pod `/var/run/postgresql` | bez `-h` i `-p` | `-h KATALOG_GNIAZDA -p PORT` albo `PGHOST` i `PGPORT` |
| tabela się nie zmieniła, kod 0 | tabela nigdy nie była klastrowana | `CLUSTER tabela USING indeks` w `psql` |
| aplikacja przestała odpowiadać | blokada `ACCESS EXCLUSIVE` | okno serwisowe, `lock_timeout` |
| błąd braku miejsca | druga kopia tabeli | sprawdź wolne miejsce przed startem |
| kolejność znów zepsuta po tygodniu | nowe wstawienia trafiają na koniec | powtórz `clusterdb` |
| polecenie czeka | otwarta transakcja korzysta z tabeli | znajdź `idle in transaction` |
| statystyki nieaktualne po pracy | brak `ANALYZE` | `ANALYZE tabela` |
| klaster próbny został po pracy | brak zatrzymania | `pg_ctl -D dane stop -m fast` |

## 8. Weryfikacja wyniku

1. `clusterdb --version` wypisuje PostgreSQL 18.6.
2. Indeks klastrujący zapamiętany: `select indisclustered from pg_index where indrelid = 'tabela'::regclass`.
3. Kolejność fizyczna: liczba spadków wartości klucza w kolejności `ctid` równa 0
   (`scripts/zlicz-nieuporzadkowane.sql`).
4. Kod wyjścia 0.
5. Zakończenie bez sesji blokujących: `pg_stat_activity` bez `idle in transaction` po pracy.
6. Po pracy próbnej: klaster zatrzymany, katalogi usunięte.

## 9. Scenariusze zleceń

### Scenariusz A: odświeżenie kolejności tabeli po dużym imporcie

1. Sprawdź, że tabela ma zapamiętany indeks klastrujący (`indisclustered`).
2. Sprawdź wolne miejsce na dysku i zaplanuj okno serwisowe.
3. `clusterdb -h KATALOG -p PORT -d baza -t tabela -v`.
4. `ANALYZE tabela`.
5. Zapisz czas pracy i wynik kontroli kolejności.

### Scenariusz B: pierwsze klastrowanie tabeli

1. W `psql`: `CLUSTER tabela USING indeks`.
2. Od następnych przebiegów używaj `clusterdb -t tabela`.
3. Zdecyduj o harmonogramie powtórzeń według tempa wstawień.

### Scenariusz C: całe okno serwisowe

1. `vacuumdb` dla odzysku miejsca i statystyk.
2. `clusterdb` dla tabel klastrowanych.
3. `reindexdb` dla indeksów, jeśli to potrzebne.
4. Kontrola rozmiaru tabel i opóźnień zapytań.

### Scenariusz D: klaster próbny

1. `sh scripts/klaster-probny.sh start KATALOG PORT`.
2. Ustaw `PGHOST`, `PGPORT`, `PGUSER`.
3. Przygotuj dane (`przygotuj-tabele.sql`), uruchom `clusterdb`, sprawdź kolejność.
4. `klaster-probny.sh stop KATALOG`.

## 10. Lista kontrolna

Przed uruchomieniem:

- [ ] klaster działa i znane są katalog gniazda oraz port,
- [ ] tabela ma zapamiętany indeks klastrujący,
- [ ] jest wolne miejsce na drugą kopię tabeli,
- [ ] trwa okno serwisowe, a długie transakcje zakończono,
- [ ] ustawiono `lock_timeout`, jeśli polecenie nie może czekać w nieskończoność.

Po uruchomieniu:

- [ ] kod wyjścia 0,
- [ ] kolejność fizyczna sprawdzona,
- [ ] `ANALYZE` wykonane,
- [ ] klaster próbny zatrzymany, a katalog danych usunięty.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| `CLUSTER` | polecenie SQL przepisujące tabelę w kolejności indeksu |
| indeks klastrujący | indeks zapamiętany jako wzorzec kolejności tabeli |
| `ACCESS EXCLUSIVE` | najsilniejsza blokada tabeli |
| `ctid` | fizyczny adres wiersza w tabeli |
| martwa krotka | stara wersja wiersza po `UPDATE` |
| okno serwisowe | zaplanowany czas bez ruchu użytkowników |
| gniazdo | gniazdo uniksowe w katalogu, przez które łączy się klient |

## 12. Mapa: cel i opcja

| Cel | Opcja |
|---|---|
| klaster projektu | `-h KATALOG_GNIAZDA -p PORT` |
| baza | `-d BAZA` |
| jedna tabela | `-t TABELA` |
| postęp | `-v` |
| wersja | `--version` |

## 13. Wzorce wywołań

Jedna tabela z postępem:

```bash
clusterdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d sklep -t zamowienia -v
```

Zmienne połączenia zamiast flag:

```bash
export PGHOST=/danaco-nexus/danaco-projects/sklep/pg PGPORT=55432 PGUSER=admin
clusterdb -d sklep -t zamowienia -v
```

Ustawienie indeksu klastrującego, jednorazowo, w `psql`:

```bash
psql -d sklep -c "CLUSTER zamowienia USING zamowienia_pkey"
```

Kontrola, czy tabela ma zapamiętany indeks:

```bash
psql -d sklep -Atc "select indexrelid::regclass, indisclustered from pg_index where indrelid = 'zamowienia'::regclass"
```

Statystyki po pracy:

```bash
psql -d sklep -c "ANALYZE zamowienia"
```

Ścieżki, porty, nazwy baz i tabel zastąp wartościami klastra ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Brak połączenia.** Sprawdź, że klaster działa i że podano `-h KATALOG_GNIAZDA -p PORT` albo
   `PGHOST` i `PGPORT`.
2. **Kod 0, ale tabela bez zmian.** Sprawdź `indisclustered`; ustaw indeks poleceniem `CLUSTER ... USING`.
3. **Polecenie czeka.** Znajdź transakcje korzystające z tabeli (`pg_stat_activity`, `pg_blocking_pids`).
4. **Brak miejsca.** Zwolnij miejsce albo przeprowadź operację tabela po tabeli.
5. **Aplikacja nie odpowiada.** Blokada wyłączna na czas pracy: zaplanuj okno serwisowe.
6. **Kolejność znów zepsuta.** Nowe wstawienia trafiają na koniec; powtórz `clusterdb`.

## 15. Szablon notatki z konserwacji

Dla każdej tabeli zapisz w tej samej kolejności:

1. Klaster, baza i tabela.
2. Indeks klastrujący.
3. Rozmiar tabeli i wolne miejsce przed pracą.
4. Wywołanie `clusterdb` i czas pracy.
5. Wynik kontroli kolejności.
6. Kolejny termin powtórzenia.

Zasady notatki: liczby podawaj z poleceń kontrolnych, nie zapisuj haseł.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| tabela często czytana zakresami po jednej kolumnie | rozważ klastrowanie po indeksie tej kolumny |
| tabela bez klastrowania | `CLUSTER ... USING` w `psql`, potem `clusterdb` |
| nie ma okna serwisowego | nie uruchamiaj; zaplanuj |
| chodzi tylko o miejsce i statystyki | `vacuumdb` |
| chodzi o indeksy | `reindexdb` |
| mało wolnego miejsca | najpierw zwolnij miejsce |

## 17. Czego nie robić

- Nie uruchamiaj `clusterdb` na produkcji w godzinach pracy.
- Nie zakładaj, że `clusterdb` ustawi indeks klastrujący.
- Nie używaj portów 5432 i 5433 do prób.
- Nie zostawiaj klastra próbnego uruchomionego po pracy.
- Nie przerywaj `clusterdb` bez sprawdzenia skutków na tabeli i miejscu na dysku.

## 18. Pomiary

Sprawdzone 02.10.2026 na klastrze próbnym:

| Element | Wynik |
|---|---|
| `CLUSTER t USING t_pkey`, potem `clusterdb -d sklep -t t -v` | tabela przepisana, kod 0 |
| `initdb` z ICU `pl-PL` | około 0,25 s |
| masowy `UPDATE` 2 mln wierszy | około 39 907 martwych krotek w `n_dead_tup` |

## 19. Łączenie z innymi programami

- `psql`: ustawienie indeksu (`CLUSTER ... USING`), kontrole, `ANALYZE`.
- `vacuumdb`: odzysk miejsca i statystyki bez blokady całej tabeli.
- `reindexdb`: przebudowa indeksów.
- `pg_ctl`, `initdb`: klaster.
- `pg_dump`, `pg_restore`: kopie przed operacjami konserwacyjnymi.

## 19a. Parametry połączenia

| Cel | Flaga | Zmienna |
|---|---|---|
| katalog gniazda lub komputer | `-h` | `PGHOST` |
| port | `-p` | `PGPORT` |
| rola łącząca się | `-U` | `PGUSER` |
| baza | `-d` | `PGDATABASE` |

Flagi mają pierwszeństwo przed zmiennymi środowiskowymi. W skryptach ustaw zmienne raz na początku, żeby
`clusterdb` i `psql` łączyły się z tym samym klastrem.

## 19b. Zapytania kontrolne

| Co sprawdzić | Zapytanie |
|---|---|
| czy tabela ma indeks klastrujący | `select indexrelid::regclass, indisclustered from pg_index where indrelid = 'tabela'::regclass` |
| rozmiar tabeli | `select pg_size_pretty(pg_total_relation_size('tabela'))` |
| martwe krotki | `select n_live_tup, n_dead_tup from pg_stat_user_tables where relname = 'tabela'` |
| sesje blokujące | `select pid, pg_blocking_pids(pid), left(query, 45) from pg_stat_activity` |
| fizyczna kolejność | `scripts/zlicz-nieuporzadkowane.sql` (dla tabel `t` i `u` z próbki) |

## 19c. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Odśwież kolejność tabeli zamówień” | kontrola `indisclustered`, okno serwisowe, `clusterdb -t zamowienia -v`, `ANALYZE` |
| „Przyspiesz zapytania zakresowe” | `CLUSTER ... USING` w `psql`, potem cykliczny `clusterdb` |
| „Zrób konserwację bazy” | `vacuumdb`, `clusterdb`, `reindexdb` w oknie serwisowym |
| „Sprawdź, czy tabela była klastrowana” | zapytanie o `indisclustered` |
| „Próba na kopii danych” | klaster próbny, przywrócona kopia, `clusterdb`, pomiar |

Po każdym zleceniu zapisz w raporcie: klaster (gniazdo i port), bazę, tabelę, indeks, czas pracy i wynik
kontroli. Hasła do raportu nie trafiają.

## 19d. Sprzątanie po pracy próbnej

1. Zatrzymaj klaster próbny: `sh scripts/klaster-probny.sh stop KATALOG`.
2. Sprawdź, że port jest wolny: `ss -ltn | grep ":PORT "` nie zwraca nic.
3. Usuń katalog danych i gniazdo z katalogu zadania.
4. Nie zostawiaj plików `initdb.log`, `pg_ctl.log` i `log.txt` poza katalogiem zadania.

## 19e. Okno serwisowe: kroki

1. Zapowiedz okno i czas jego trwania zainteresowanym.
2. Sprawdź wolne miejsce na dysku względem rozmiaru tabel.
3. Zakończ długie transakcje uzgodnionym sposobem.
4. Uruchom `clusterdb` tabela po tabeli, z `-v`.
5. Po każdej tabeli sprawdź kod wyjścia.
6. `ANALYZE` na przetworzonych tabelach.
7. Zakończ okno i potwierdź, że aplikacja odpowiada.

## 20. Licencja programu

PostgreSQL (w tym `clusterdb`): PostgreSQL License, permisywna, podobna do BSD i MIT.

## 21. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/konserwacja-tabel.md` | gdy wybierasz między `clusterdb`, `vacuumdb` i `reindexdb`, planujesz okno serwisowe albo diagnozujesz blokady |
| `references/klaster-probny.md` | gdy potrzebujesz własnego serwera do próby, `clusterdb` zgłasza brak serwera albo trzeba zatrzymać klaster |
| `scripts/klaster-probny.sh` | gdy trzeba założyć albo zatrzymać klaster próbny (przepisy 3 do 6) |
| `scripts/przygotuj-tabele.sql` | gdy potrzebujesz tabel `t` i `u` do próby kolejności (przepisy 3 do 6) |
| `scripts/zlicz-nieuporzadkowane.sql` | gdy sprawdzasz fizyczną kolejność wierszy tabel `t` i `u` (przepisy 4 i 5) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clusterdb` · danaco-id-0112 · plik `SKILL.md`
