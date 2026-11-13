---
name: evidence-nowy
description: "Evidence 40, raport dla klienta lub zarządu z zapytań SQL na DuckDB, CSV albo PostgreSQL, zbudowany do statycznej strony (polecenie evidence-nowy zakłada projekt z szablonu serwera). Uczy struktury raportu (wniosek najpierw, potem dowód), komponentów (tabele, wykresy, wartości w tekście, filtr), polskich formatów liczb, kwot i miesięcy (fmt w Evidence daje angielski zapis), pułapek zmierzonych na zbudowanej stronie (sort osi, comparison w BigValue, ciche błędy zapytań przy kodzie 0 budowy) oraz oceny wyglądu zrzutem w 375 i 1280 px. Sięgaj, gdy zlecenie brzmi: raport sprzedaży jako strona, raport z SQL dla klienta, pulpit danych bez serwera, strona z wykresami z CSV, Evidence. Raport z liczbami w zdaniach i SQL to evidence-nowy; pulpit z własnymi wykresami w JavaScripcie (Plot, D3) to observable; przygotowanie danych to duckdb; pulpit z logowaniem to metabase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie evidence-nowy, budowa przez npm w katalogu projektu; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0131
  program: evidence-nowy
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "40.1.8"
---

# evidence-nowy — statyczne raporty danych w SQL i Markdown

## 1. Do czego służy i kiedy go użyć

`evidence-nowy` zakłada nowy projekt raportu Evidence 40.1.8 z szablonu serwera
(`/danaco-nexus/danaco-programs/code/evidence/program/szablon`). Raport to pliki Markdown z blokami SQL i komponentami; budowa daje
statyczną stronę (HTML, JavaScript, dane w Parquet), którą wystarczy wystawić na dowolnym serwerze plików. Odbiorca nie
potrzebuje konta ani serwera aplikacji.

Użyj `evidence-nowy`, gdy:

- trzeba zrobić raport sprzedaży jako stronę WWW;
- potrzebny jest pulpit danych z SQL i typowymi wykresami, tabelą i filtrem rozwijanym;
- raport ma trafić do klienta jako statyczny katalog;
- autor zna SQL, a źródłem są CSV, DuckDB albo PostgreSQL.

Dane są w paczce, więc są jawne dla każdego z dostępem do strony. Raport nie zawiera danych osobowych ani poufnych
kolumn: używaj agregatów zamiast surowych rekordów.

## 2. Kiedy innego programu

| Potrzeba | Program |
|---|---|
| raport tekstowy: wniosek i liczby w zdaniach, zapytania SQL, typowe wykresy i tabele, filtr rozwijany | `evidence-nowy` |
| pulpit z własnymi wykresami, nietypowa wizualizacja, pełna kontrola w JS (Plot, D3), dane z ładowarek | `observable` (paczka wiodąca dziedziny `dane`: dobór formy, paleta, układ, zrzut) |
| przygotowanie, czyszczenie i agregacja danych przed raportem | `duckdb` (nie powtarzaj jego wiedzy: SQL, okna, CSV, Parquet, polskie dane) |
| pulpit z logowaniem, uprawnieniami, dane na żywo z bazy | `metabase` |
| aplikacja z interakcją w Pythonie | `python-analiza` (Streamlit), `marimo` |
| jednorazowy wykres do dokumentu | `python-dane` (matplotlib) |
| raport z tekstem i kodem w formacie dokumentu | `quarto` |

Reguła rozstrzygająca: czy odbiorca ma przeczytać zdania z liczbami (Evidence), czy oglądać wykresy, które wymagają
własnego układu i interakcji (`observable`)? Mieszanka: dane agreguj w `duckdb`, wnioski i tabele zrób w Evidence, a
zaawansowany wykres w osobnym raporcie `observable`. Zasady koloru, doboru formy wykresu i ocenę zrzutu w pełnej wersji masz w
`observable/references/` (`kolor-i-dostepnosc.md`, `dobor-formy-wykresu.md`); tu są tylko te elementy, które zmierzono w Evidence.

## 2a. Jak myśleć o zadaniu i pętla pracy

Model zwykle zaczyna od zapytań i tabeli, a wniosek dopisuje na końcu; angielskie `fmt` zostawia bez sprawdzenia, ufa kodowi 0
budowy i nie ogląda wyniku. Pętla w tej paczce:

1. **Wniosek** (`references/struktura-raportu.md`): odpowiedź na pytanie ze zlecenia w jednym zdaniu z liczbą z danych.
2. **Dane i zapytania:** wskaźniki w jednym wierszu, agregaty w SQL (`duckdb` do przygotowania).
3. **Szkielet:** `bash $SKILL_DIR/scripts/nowy-raport.sh KATALOG [dane.csv]` zakłada projekt ze wzorcem (wniosek, kafelki, wykres, filtr, tabela, paleta Okabe-Ito).
4. **Formaty po polsku** (`references/polskie-formaty.md`): `fmt` jest angielski; używaj `{zl(...)}`, kolumn tekstowych i `echartsOptions`.
5. **Komponenty i pułapki** (`references/komponenty-i-pulpit.md`): sort osi, `comparison`, `swapXY`, margines osi, filtr.
6. **Kontrola i zrzut:** `bash $SKILL_DIR/scripts/zbuduj-i-sprawdz.sh KATALOG`, obejrzyj PNG w 375 i 1280 px (Read), popraw (`references/kryteria-i-bledy.md`).
7. **Oddanie:** `build/` z datą danych; serwery podglądu zatrzymane po PID.

## 3. Instalacja, ścieżki i rozmiar

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/evidence-nowy KATALOG` |
| wersja Evidence | 40.1.8 (core-components 5.4.2) |
| szablon | `/danaco-nexus/danaco-programs/code/evidence/program/szablon`, z przykładowym źródłem CSV `faktury` |
| test działania | `test -d /danaco-nexus/danaco-programs/code/evidence/program/szablon` |
| czas założenia projektu | 4,5–5,6 s (kopiowanie szablonu i `npm ci`) |
| rozmiar projektu | około 708 MB, 942 pakiety w `node_modules` |
| czas budowy | `npm run sources` 1,2 s; `npm run build` 21–26 s |
| rozmiar wyniku | około 87 MB w katalogu `build/` |

Polecenie nie ma opcji `--version`: każde wywołanie zakłada projekt. Katalog docelowy nie może istnieć. Projekt zakładaj
w katalogu projektu klienta, nie w `$TMPDIR`, i nie duplikuj go bez potrzeby: każdy zajmuje około 700 MB.

Podstawowy przebieg:

```bash
evidence-nowy raport && cd raport && npm run sources && npm run build
```

Źródła danych opisuje `sources/`, a po każdej zmianie danych trzeba uruchomić `npm run sources` przed `npm run build`.
Polecenia npm szablonu, wersje pakietów i naprawa katalogu HOME: `references/zrodla-i-polecenia-npm.md`.

### 3.1. Struktura projektu

Po `evidence-nowy raport` powstaje katalog z następującymi elementami (nazwy potwierdzone w opisach szablonu i próbach):

| Element | Rola |
|---|---|
| `pages/` | strony raportu w Markdown; `pages/index.md` to strona główna |
| `sources/<nazwa>/connection.yaml` | opis źródła danych (typ: `csv`, `duckdb`, `postgres`, `sqlite`) |
| `sources/<nazwa>/*.csv` lub `*.sql` | dane źródła CSV albo zapytania źródłowe |
| `evidence.config.yaml` | konfiguracja, w tym `deployment:` i `basePath` |
| `package.json` | skrypty `sources`, `build`, `dev`, `preview` (w tym warianty `:strict`) |
| `.evidence/template/static/data/` | dane źródeł zapisane jako Parquet po `npm run sources` |
| `build/` | statyczna strona po `npm run build` |
| `node_modules/` | około 700 MB zależności |

### 3.2. Procedura pracy od zlecenia do raportu

1. Ustal odbiorcę, okres i pytania, na które raport ma odpowiadać. Z tego wynikają zapytania i wykresy.
2. Przygotuj dane: oczyść i zagreguj je wcześniej w `duckdb` lub `python-dane`, jeśli surowe dane są duże.
3. Załóż projekt w katalogu projektu klienta: `evidence-nowy raport`.
4. Skopiuj dane do `sources/faktury/` albo dodaj nowe źródło z własnym `connection.yaml`.
5. Uruchom `npm run sources` i sprawdź liczbę wczytanych wierszy.
6. Napisz strony w `pages/` (sekcja „Strony raportu”): zapytania, filtr, wykresy, tabela.
7. Zbuduj: `npm run build 2>&1 | tee build.log`, potem `scripts/sprawdz-log-budowy.sh build.log`.
8. Obejrzyj każdą stronę w przeglądarce i popraw błędy.
9. Przekaż klientowi katalog `build/` razem z instrukcją hostowania i datą danych.
10. Zapisz w raporcie z pracy: źródła, okres danych, zapytania i wynik kontroli.

### 3.3. Co odróżnia dobry raport statyczny

1. **Każde zapytanie sprawdzone.** W logu nie ma `Error in Query!`, a w przeglądarce czerwonych ramek. Sam kod
   wyjścia budowy nie wystarcza.
2. **Liczby po polsku i z jednostką.** Separator tysięcy to spacja, dziesiętny to przecinek, jednostka „zł”. Okres
   jest w tytule, a źródło danych w stopce.
3. **Filtry ograniczone do sensownych wartości.** Lista pochodzi z danych, jest wartość domyślna, a strony ładują się
   szybko, bo dane są zagregowane przy budowie.
4. **Dane jawne.** Wszystko w `build/` może pobrać każdy odbiorca strony, więc raport nie zawiera danych osobowych i
   poufnych kolumn.

## 4. Naprawa katalogu HOME dla DuckDB (2 października 2026)

Przed naprawą `npm run sources` i `build` kończyły się `EACCES: permission denied, mkdir
'/danaco-nexus/danaco-cache/accounts/<konto>/.duckdb/extensions/…'` oraz `Extension Autoloading Error … parquet`. Żadna tabela nie
trafiała do raportu: każda strona pokazywała `Catalog Error: Table with name … does not exist!`, mimo że `npm run build`
kończył się kodem 0. Przyczyną był zamknięty katalog domowy, do którego DuckDB-WASM zapisywał rozszerzenia.

Szablon ustawia teraz HOME w skryptach npm: `HOME="${XDG_CACHE_HOME:-$HOME/.cache}/evidence-dom" evidence …`. Dla
projektów utworzonych wcześniej uruchamiaj `HOME=$XDG_CACHE_HOME/evidence-dom npm run sources` albo przenieś poprawione
skrypty z szablonu. Błąd `Table with name … does not exist!` na wszystkich stronach oznacza problem ze źródłami, nie z
jednym zapytaniem.

## 5. Strony raportu

Strona to plik Markdown w `pages/`. Na początku jest blok front matter z tytułem. Dalej:

- bloki SQL z nazwą po języku: ` ```sql miasta ` definiuje zapytanie, do którego odwołują się komponenty przez
  `data={miasta}`;
- komponenty w składni znaczników (`<BarChart …/>`);
- zwykły tekst Markdown.

Zapytania odwołują się do źródeł jako `zrodlo.tabela`, na przykład `faktury.zamowienia` (źródło `faktury`, plik
`zamowienia.csv`).

### 5.1. Pełny przykład

````markdown
---
title: Sprzedaż według miast
---

```sql miasta
select miasto, count(*) as zamowien, sum(kwota) as przychod
from faktury.zamowienia group by miasto order by przychod desc
```

<Dropdown data={miasta} name=wybrane_miasto value=miasto title="Miasto"/>

```sql miesiace
select date_trunc('month', cast(data as date)) as miesiac, sum(kwota) as przychod
from faktury.zamowienia where miasto = '${inputs.wybrane_miasto.value}'
group by 1 order by 1
```

Przychód razem: <Value data={miasta} column=przychod agg=sum fmt='#,##0.00 "zł"'/>

<BarChart data={miasta} x=miasto y=przychod swapXY=true sort=false title="Przychód (zł)"/>
<LineChart data={miesiace} x=miesiac y=przychod title="Przychód miesięczny w wybranym mieście"/>

<DataTable data={miasta}>
  <Column id=miasto title="Miasto"/>
  <Column id=zamowien title="Zamówień"/>
  <Column id=przychod title="Przychód" fmt='#,##0.00 "zł"'/>
</DataTable>
````

W przeglądarce widać: listę „Miasto: Łódź”, „Przychód razem: 775,954.54 zł”, słupki czterech miast, linię miesięczną
dla wybranego miasta i tabelę z kwotami.

### 5.2. Komponenty

| Komponent | Rola | Atrybuty z przykładu |
|---|---|---|
| `Dropdown` | filtr rozwijany; wybrana wartość trafia do `inputs.<name>.value` | `data`, `name`, `value`, `title` |
| `Value` | pojedyncza wartość w tekście | `data`, `column`, `agg` (na przykład `sum`), `fmt` |
| `BarChart` | wykres słupkowy | `data`, `x`, `y`, `swapXY`, `sort`, `title` |
| `LineChart` | wykres liniowy | `data`, `x`, `y`, `title` |
| `DataTable` z `Column` | tabela z kolumnami i formatami | `data`; w `Column`: `id`, `title`, `fmt` |

Zasada doboru: kategorie z długimi nazwami układaj poziomo (`swapXY=true`), szeregi czasowe jako `LineChart`, dokładne
wartości jako `DataTable`, a wartość zagregowaną w tekście jako `Value`. Agregację wykonuj w SQL przy budowie, a nie w
przeglądarce: do strony powinny trafiać dane zagregowane, nie miliony wierszy.

### 5.3. Zapytania zależne od filtra

Zapytanie z `${inputs.wybrane_miasto.value}` przy budowie strony nie ma wartości filtra i loguje
`Parser Error: SELECT clause without selection list`. To oczekiwane; w przeglądarce zapytanie wykonuje się po wyborze
wartości. Filtr powinien mieć ograniczone, sensowne wartości (lista z danych) i wartość domyślną.

### 5.4. Formatowanie po polsku

Atrybut `fmt` używa separatorów angielskich: `#,##0.00 "zł"` daje `775,954.54 zł`. Dla odbiorcy polskiego:

- sformatuj wartość w SQL i wyświetl kolumnę tekstową:
  `replace(replace(format('{:,.2f}', przychod), ',', ' '), '.', ',') || ' zł'` daje `775 954,54 zł` (sprawdzone w
  DuckDB);
- albo opisz konwencję w raporcie (na przykład „kwoty w zł, separator tysięcy przecinek”);
- do wzorca i kontroli wyniku użyj `scripts/format-pl.py`.

Raport ma zawierać okres w tytule, jednostkę przy liczbach i źródło danych w stopce.

## 6. Ciche błędy: jak je wychwycić

Celowo błędne zapytanie `select nieistniejaca_kolumna from faktury.zamowienia` dało:

| Sprawdzenie | Wynik |
|---|---|
| `npm run build` | kod 0; w logu `zly | Error in Query! Binder Error: Referenced column … not found` |
| `npm run build:strict` | kod 0 (29,6 s): „strict” nie przerywa na błędzie zapytania |
| przeglądarka | komponent z błędnym zapytaniem pokazuje czerwoną ramkę; zapytanie nieużyte daje tylko błąd w konsoli |

Kontrola po budowie:

```bash
npm run build 2>&1 | tee build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log
```

Skrypt wypisuje `bledy-zapytan=N brak-tabel=M` i kończy się kodem 1, gdy któraś liczba jest niezerowa; pomija
oczekiwany `SELECT clause without selection list`. Oprócz logu obejrzyj każdą stronę w przeglądarce.

## 7. Przepisy

Przepisy uruchamiane nie wymagają sieci. Jeden z nich zakłada pełny projekt (około 700 MB) i buduje stronę; reszta
sprawdza skrypty i formatowanie.

**Przepis 1. Szablon serwera jest dostępny**

```bash przepis
test -d /danaco-nexus/danaco-programs/code/evidence/program/szablon && echo szablon-jest
# oczekiwane: szablon-jest
```

To test działania z rejestru programu.

**Przepis 2. Kontrola: czysty log (oczekiwany Parser Error pomijany)**

```bash przepis
printf '%s\n' 'miesiace | Error in Query! Parser Error: SELECT clause without selection list' > build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log
# oczekiwane: bledy-zapytan=0 brak-tabel=0
```

**Przepis 3. Kontrola: błędne zapytanie w logu**

```bash przepis
printf '%s\n' 'zly | Error in Query! Binder Error: Referenced column nieistniejaca_kolumna not found' > build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log || echo wykryto-blad
# oczekiwane: bledy-zapytan=1
# oczekiwane: wykryto-blad
```

**Przepis 4. Kontrola: brakujące tabele wskazują problem ze źródłami**

```bash przepis
printf '%s\n' 'Catalog Error: Table with name faktury.a does not exist!' 'Catalog Error: Table with name faktury.b does not exist!' > build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log || echo problem-ze-zrodlami
# oczekiwane: brak-tabel=2
# oczekiwane: problem-ze-zrodlami
```

**Przepis 5. Liczba po polsku**

```bash przepis
python3 $SKILL_DIR/scripts/format-pl.py 775954.54 --jednostka zł
# oczekiwane: 775 954,54 zł
```

**Przepis 6. Kilka liczb ze standardowego wejścia**

```bash przepis
printf '%s\n' 1234.5 0 9876543.219 | python3 $SKILL_DIR/scripts/format-pl.py --jednostka zł
# oczekiwane: 1 234,50 zł
# oczekiwane: 9 876 543,22 zł
```

**Przepis 7. To samo formatowanie w SQL (DuckDB)**

```bash przepis
duckdb -csv -c "select replace(replace(format('{:,.2f}', 775954.54), ',', ' '), '.', ',') || ' zł' as kwota"
# oczekiwane: 775 954,54 zł
```

Wzór z kolumny tekstowej zwraca ten sam zapis co `scripts/format-pl.py`, więc raport może wyświetlać polskie kwoty w
`DataTable` bez formatów angielskich.

**Przepis 8. Kontrola: mieszany log, liczy się tylko prawdziwy błąd**

```bash przepis
printf '%s\n' 'a | Error in Query! Parser Error: SELECT clause without selection list' \
  'b | Error in Query! Binder Error: Referenced column x not found' \
  'c | Error in Query! Binder Error: Referenced column y not found' > build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log || echo wykryto-blad
# oczekiwane: bledy-zapytan=2
# oczekiwane: wykryto-blad
```

Oczekiwany `Parser Error` zapytania zależnego od filtra nie jest liczony, a dwa pozostałe błędy tak.

**Przepis 9. Kontrola: pusty log jest czysty**

```bash przepis
: > build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log && echo log-czysty
# oczekiwane: bledy-zapytan=0 brak-tabel=0
# oczekiwane: log-czysty
```

**Przepis 10. Kontrola: brak pliku logu to błąd narzędzia**

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh nie-ma.log 2>&1 || echo "kod=$?"
# oczekiwane: brak pliku
# oczekiwane: kod=2
```

Kod 2 odróżnia brak logu od wykrytych błędów (kod 1), więc skrypt nadaje się do potoku CI.

**Przepis 11. Liczba bez miejsc po przecinku**

```bash przepis
python3 $SKILL_DIR/scripts/format-pl.py 1234567 --miejsca 0 --jednostka szt.
# oczekiwane: 1 234 567 szt.
```

**Przepis 12. Wejście, które nie jest liczbą**

```bash przepis
python3 $SKILL_DIR/scripts/format-pl.py abc 2>&1 || echo "kod=$?"
# oczekiwane: nie jest liczbą: abc
# oczekiwane: kod=1
```

Błędna wartość nie przerywa przetwarzania pozostałych liczb, ale kod wyjścia 1 sygnalizuje problem.

**Przepis 13. Projekt, źródło CSV i budowa strony**

```bash przepis
evidence-nowy raport-ev
printf '%s\n' 'miesiac,przychod' '2026-07,120000' '2026-08,145000' '2026-09,138500' > raport-ev/sources/faktury/sprzedaz.csv
printf '%s\n' '---' 'title: Sprzedaż Danaco' '---' '' '```sql sprzedaz' 'select * from faktury.sprzedaz' '```' '' \
  '<BarChart data={sprzedaz} x=miesiac y=przychod title="Przychód miesięczny"/>' > raport-ev/pages/index.md
cd raport-ev && npm run sources && npm run build 2>&1 | tee build.log
bash $SKILL_DIR/scripts/sprawdz-log-budowy.sh build.log
test -s build/index.html && echo budowa-ok
# oczekiwane: bledy-zapytan=0
# oczekiwane: budowa-ok
# limit: 600
```

Przebieg odtwarza sprawdzoną ścieżkę: założenie projektu w kilku sekundach, `npm run sources` w około sekundę i
`npm run build` w kilkadziesiąt sekund. Strona zastępuje stronę główną szablonu.

**Przepis 17. Wzorzec raportu: szkielet, budowa, kontrola i zrzuty**

```bash przepis
bash $SKILL_DIR/scripts/nowy-raport.sh wzorzec-ev
bash $SKILL_DIR/scripts/zbuduj-i-sprawdz.sh wzorzec-ev zrzuty
ls wzorzec-ev/zrzuty
# oczekiwane: razem błędów: 0
# oczekiwane: index-1280.png
# limit: 900
```

Dane przykładowe pochodzą z paczki `observable`; skrypt kończy się kodem 1 przy błędzie zapytania, angielskim separatorze
w treści, `NaN`, pustym wykresie albo przewijaniu poziomym. Zrzuty obejrzyj narzędziem Read.

**Przepis 14. Budowa z trybem strict**

```bash przepis-bez-uruchomienia
# powód: wymaga projektu z node_modules (około 700 MB) i około pół minuty pracy; wynik ma kod 0 także przy błędach zapytań
cd raport-ev && npm run build:strict
```

**Przepis 15. Podgląd gotowej strony**

```bash przepis-bez-uruchomienia
# powód: uruchamia serwer HTTP; wymaga katalogu build/ z przepisu 8
cd raport-ev/build && python3 -m http.server 25180 --bind 127.0.0.1
```

Serwer zatrzymaj po PID po zakończeniu pracy.

**Przepis 16. Źródło PostgreSQL**

```bash przepis-bez-uruchomienia
# powód: wymaga działającej bazy PostgreSQL i jej danych dostępowych w connection.yaml
cd raport-ev && npm run sources
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES … .duckdb/extensions`, `Extension Autoloading Error … parquet` | DuckDB-WASM pisze do zamkniętego katalogu domowego | skrypty z szablonu albo `HOME=$XDG_CACHE_HOME/evidence-dom` |
| każda strona: `Table with name … does not exist!` | źródła nie zapisały Parquet | punkt wyżej; `npm run sources` przed `build` |
| build kończy się kodem 0, a w raporcie czerwone ramki | błędy zapytań nie przerywają budowy | `scripts/sprawdz-log-budowy.sh` i przegląd w przeglądarce |
| `SELECT clause without selection list` w logu | zapytanie zależne od filtra | oczekiwane; sprawdź w przeglądarce |
| `(parse-error) Unexpected token` w budowie, strona z kluczem `danaco-id:` w front matter | Evidence zamienia klucze front matter na zmienne JS, a myślnik w nazwie jest błędem | w front matter tylko klucze z liter, cyfr i `_` (`title`, `sidebar`, `hide_toc`) |
| liczby `775,954.54` | format angielski w `fmt` | formatowanie w SQL (`format-pl.py`) |
| katalog docelowy już istnieje | `evidence-nowy` wymaga nieistniejącego katalogu | podaj nową nazwę |
| 700 MB w `$TMPDIR` | projekt założony w katalogu tymczasowym | zakładaj w katalogu projektu |
| po wystawieniu pod podkatalogiem brak danych | ścieżka bazowa | `deployment: basePath:` w `evidence.config.yaml` |

### 8.1. Czego nie robić

- Nie polegaj na kodzie wyjścia `npm run build` ani `build:strict` jako dowodzie poprawności raportu.
- Nie zakładaj projektu w `$TMPDIR`: zajmuje około 700 MB i znika po czyszczeniu.
- Nie kopiuj projektu bez potrzeby; kopiuj `sources/` i `pages/` do nowego projektu z szablonu.
- Nie wystawiaj surowych danych osobowych w paczce `build/`.
- Nie zostawiaj uruchomionego serwera podglądu po zakończeniu pracy.
- Nie opieraj raportu na formatach `fmt` dla odbiorcy polskiego bez sprawdzenia zapisu liczb.
- Nie uruchamiaj `npm run build` bez wcześniejszego `npm run sources`, gdy dane się zmieniły.

### 8.2. Pytania, które padają najczęściej

**Dlaczego wszystkie strony pokazują „Table … does not exist”?**
Źródła nie zapisały danych. W projekcie sprzed 2 października 2026 przyczyną jest zamknięty katalog domowy dla
DuckDB (sekcja „Naprawa katalogu HOME dla DuckDB (2 października 2026)”). Uruchom `npm run sources` z poprawionym HOME i sprawdź komunikaty.

**Czy raport może mieć dane na żywo z bazy?**
Nie w wersji statycznej. Źródło PostgreSQL jest odczytywane przy `npm run sources`, a wynik trafia do paczki.
Dane na żywo to zadanie `metabase`.

**Jak odświeżać raport?**
Harmonogramem: `npm run sources`, `npm run build`, kontrola logu i atomowa podmiana katalogu na serwerze.

**Ile miejsca zajmuje projekt i wynik?**
Projekt około 700 MB, wynik budowy około 87 MB.

**Czemu build kończy się kodem 0 mimo błędów?**
Evidence nie traktuje błędów zapytań jako błędu budowy. Dlatego potrzebna jest kontrola na logu.

**Czy mogę użyć własnego JavaScriptu i Plot?**
Evidence ma gotowe komponenty. Pełną kontrolę w JS daje `observable`.

## 9. Weryfikacja przed oddaniem

1. `npm run sources` bez błędów; liczby wierszy źródeł zgodne z danymi (na przykład `wrote 3000 rows`).
2. Log budowy przepuszczony przez `scripts/sprawdz-log-budowy.sh`: `bledy-zapytan=0 brak-tabel=0`.
3. Każda strona obejrzana w przeglądarce: wykresy, filtry, formaty liczb, brak czerwonych ramek.
4. W paczce `build/` brak danych poufnych; rozmiar katalogu wynikowego sensowny (około 87 MB z zasobami).
5. Liczby po polsku, z jednostką, okres w tytule, źródło danych w stopce.
6. Serwery podglądu zatrzymane.

## 10. Łączenie z innymi programami

- `duckdb`, `python-dane`: przygotowanie i agregacja danych przed raportem.
- `wdio`: zrzuty stron do kontroli i porównań (skille `odiff` i `reg-cli`).
- `metabase`: gdy potrzebne logowanie i dane na żywo.
- `caddy`: hostowanie statyczne z HTTPS.
- `observable`: gdy potrzebna jest pełna kontrola w JavaScripcie.

## 11. Pliki paczki

- `references/struktura-raportu.md` — sięgnij przed pierwszym zapytaniem: układ strony (wniosek, kontekst, wskaźniki, dowód, źródło), decyzje wyglądu.
- `references/polskie-formaty.md` — sięgnij przy każdej liczbie i dacie: pomiar `fmt`, gotowe funkcje, oś czasu i oś liczbowa po polsku.
- `references/komponenty-i-pulpit.md` — sięgnij przy doborze komponentu, filtrze, kolorze i gdy wykres pokazuje co innego niż zapytanie.
- `references/kryteria-i-bledy.md` — sięgnij po budowie i przed oddaniem: progi, lista kontrolna, błędy typowe agenta.
- `references/zrodla-i-polecenia-npm.md` — sięgnij przy dodawaniu źródła danych, wyborze skryptu npm, naprawie katalogu HOME dla DuckDB, hostowaniu i aktualizacji danych.
- `scripts/nowy-raport.sh` — zakłada projekt i nakłada wzorzec raportu z danymi własnymi albo przykładowymi.
- `scripts/zbuduj-i-sprawdz.sh` — jedna kontrola: źródła, budowa, log, `lang="pl"`, zrzuty i pomiar; użyj po każdej edycji stron.
- `scripts/kontrola-raportu.mjs` — zrzuty w 375 i 1280 px i pomiary na zbudowanej stronie (separatory, `NaN`, puste wykresy, przewijanie).
- `scripts/sprawdz-log-budowy.sh` — liczy błędy zapytań i brakujące tabele w logu budowy.
- `scripts/format-pl.py` — formatuje liczby po polsku; użyj do wzorca zapisu kwot i do kontroli wyniku.
- `assets/wzorzec-raportu/pages/index.md` — sięgnij przy pisaniu strony: wniosek z liczbami z danych, kafelki, wykres z filtrem, ranking, tabela po polsku, źródło.
- `assets/wzorzec-raportu/evidence.config.yaml` — sięgnij przy motywie: paleta Okabe-Ito, kolor główny, jasny wariant bez przełącznika.
- `assets/wzorzec-raportu/sources/faktury/connection.yaml` — sięgnij przy nowym źródle CSV: opis źródła, do którego trafia `zamowienia.csv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `SKILL.md`
