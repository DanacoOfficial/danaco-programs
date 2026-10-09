---
name: raporty-danych-statyczne
description: "Statyczne raporty i pulpity danych z Markdown: Evidence 40 (SQL na DuckDB + komponenty BarChart, LineChart, DataTable, Value, Dropdown) i Observable Framework 1.13 (Markdown + JavaScript, Plot/D3, ładowarki danych w Pythonie). Wynik to katalog HTML do hostowania bez serwera aplikacji. Zawiera naprawę z 02.10.2026: Evidence nie ładował danych (DuckDB-WASM pisał rozszerzenia do zamkniętego katalogu domowego — każda kwerenda „Table … does not exist”); szablon ustawia teraz HOME w skryptach npm. Uczy wykrywać ciche błędy zapytań (build i build:strict kończą się kodem 0), kontrolować wynik w przeglądarce, formatować liczby po polsku. Sięgaj, gdy pada: raport statyczny, pulpit z wykresami z CSV, Evidence, Observable Framework, strona z danymi bez serwera."
license: "Evidence — MIT; Observable Framework — ISC; DuckDB-WASM — MIT; Observable Plot, D3 — ISC."
---

# raporty-danych-statyczne — Evidence i Observable Framework

## 1. Do czego służy i kiedy sięgać

Oba narzędzia budują z plików Markdown + zapytań/kodu **statyczną stronę** (HTML, JS, dane w
Parquet/CSV), którą wystarczy wystawić na dowolnym serwerze plików. Odbiorca nie potrzebuje
konta ani serwera aplikacji; dane są w paczce (więc są jawne dla każdego z dostępem do strony).

| Potrzeba | Wybór |
|---|---|
| raport z SQL, typowe wykresy i tabele, filtr rozwijany, autor zna SQL | **Evidence** |
| nietypowe wizualizacje, pełna kontrola w JS (Plot, D3), dane przygotowane skryptem | **Observable Framework** |
| pulpit z logowaniem, uprawnieniami, dane na żywo z bazy | `metabase` |
| aplikacja z interakcją w Pythonie | `python-analiza` (Streamlit), `marimo` |
| jednorazowy wykres do dokumentu | `python-dane` (matplotlib) |

## 2. Na serwerze (sprawdzone 02.10.2026)

- `evidence-nowy KATALOG` — kopiuje szablon `/danaco-nexus/danaco-programs/kod/evidence/program/szablon`
  (Evidence 40.1, core-components 5.4, przykładowe źródło CSV `faktury`) i robi `npm ci`:
  **5,6 s, 708 MB** (`node_modules` lokalnie). Nie ma `--version` — każde wywołanie tworzy projekt.
- **Naprawa 02.10.2026**: `npm run sources`/`build` kończyły się `EACCES: permission denied, mkdir
  '/danaco-nexus/danaco-user/<konto>/.duckdb/extensions/…'` i `Extension Autoloading Error … parquet`,
  więc **żadna tabela nie trafiała do raportu** — każda strona pokazywała
  `Catalog Error: Table with name … does not exist!` (także przykład z szablonu), a `npm run build`
  i tak kończył się kodem 0. Szablon ma teraz w skryptach npm
  `HOME="${XDG_CACHE_HOME:-$HOME/.cache}/evidence-dom" evidence …` (sprawdzone na kontach admin
  i agent). **Projekty utworzone przed 02.10.2026**: uruchamiaj
  `HOME=$XDG_CACHE_HOME/evidence-dom npm run sources` albo przenieś poprawione skrypty z szablonu.
- `observable` — nakładka na `/danaco-nexus/danaco-programs/web/observable-framework/srodowisko`
  (Framework **1.13.4**); działa bez `npm install` w projekcie. Przy budowie pobiera moduły
  `npm:` z sieci do `.observablehq/cache`.

## 3. Co odróżnia dobry raport statyczny

1. **Każda kwerenda sprawdzona** — w logu budowy brak `Error in Query!`, w przeglądarce brak
   czerwonych ramek (§4.3). Kod wyjścia nie wystarcza.
2. **Liczby po polsku i z jednostką** (separator tysięcy spacja, przecinek dziesiętny, „zł”),
   okres w tytule, źródło danych w stopce.
3. **Filtry ograniczone do sensownych wartości** (lista z danych, wartość domyślna), a strony
   ładują się szybko — dane zagregowane przy budowie, nie miliony wierszy do przeglądarki.
4. **Dane jawne**: wszystko, co trafia do `build/`/`dist/`, może pobrać każdy odbiorca strony —
   bez danych osobowych i poufnych kolumn; agregaty zamiast surowych rekordów.

## 4. Evidence (sprawdzone 02.10.2026)

### 4.1 Projekt i źródła

```bash
evidence-nowy raport && cd raport
cp ~/dane/zamowienia.csv sources/faktury/          # źródło CSV: każdy plik = tabela faktury.<nazwa>
npm run sources                                    # 1,2 s; „zamowienia ✔ Finished, wrote 3000 rows.”
npm run build                                      # 21–24 s; wynik w build/ (ok. 87 MB z zasobami)
```

`sources/<nazwa>/connection.yaml` określa typ źródła (`csv`, `duckdb`, `postgres`, …); kwerendy
źródłowe `.sql` obok wykonują się w `npm run sources` i zapisują Parquet do
`.evidence/template/static/data/`. Po zmianie danych zawsze `sources` przed `build`.

### 4.2 Strona z filtrem, wartością, wykresami i tabelą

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

Sprawdzone w przeglądarce (zrzut WebdriverIO): lista „Miasto: Łódź”, „Przychód razem:
775,954.54 zł”, słupki 4 miast, linia miesięczna dla wybranego miasta, tabela z kwotami.
Formaty `fmt` używają separatorów angielskich (`775,954.54`) — dla odbiorcy polskiego formatuj
w SQL — `replace(replace(format('{:,.2f}', przychod), ',', ' '), '.', ',') || ' zł'` daje
`775 954,54 zł` (sprawdzone w DuckDB) — i wyświetl kolumnę tekstową, albo opisz konwencję w raporcie.
Kwerenda zależna od filtra (`${inputs…}`) przy budowie nie ma wartości i loguje
`Parser Error: SELECT clause without selection list` — to oczekiwane; w przeglądarce wykonuje
się po wyborze wartości.

### 4.3 Ciche błędy — jak je wychwycić

Celowo błędna kwerenda `select nieistniejaca_kolumna from faktury.zamowienia`:

| Sprawdzenie | Wynik |
|---|---|
| `npm run build` | **kod 0**, w logu `zly | Error in Query! Binder Error: Referenced column … not found` |
| `npm run build:strict` | **kod 0** (29,6 s) — „strict” nie przerywa na błędzie kwerendy |
| przeglądarka | komponent z błędną kwerendą pokazuje czerwoną ramkę; kwerenda nieużyta — tylko błąd w konsoli |

Bramka po budowie:

```bash
npm run build 2>&1 | tee build.log
grep 'Error in Query' build.log | grep -v 'SELECT clause without selection list'   # puste = OK
```

oraz obejrzenie każdej strony w przeglądarce (zrzut z czekaniem 5–8 s, wzorzec WebdriverIO
w skillu `python-analiza` §4.3) — błędy „Table … does not exist” na wszystkich stronach
oznaczają problem ze źródłami (§2), nie z kwerendą.

## 5. Observable Framework (sprawdzone 02.10.2026)

### 5.1 Projekt bez kreatora

`observable create` jest wyłącznie interaktywny (w potoku i przez `script` kończy się
`unsettled top-level await`). Wystarczy katalog `src/`:

````markdown
<!-- src/index.md -->
---
title: Sprzedaż
---
# Sprzedaż według miast

```js
const dane = FileAttachment("data/miasta.csv").csv({typed: true});
```

```js
Plot.plot({marginLeft: 80, x: {label: "Przychód (zł)"},
  marks: [Plot.barX(dane, {y: "miasto", x: "przychod", sort: {y: "-x"}})]})
```

Razem: ${d3.format(",.2f")(d3.sum(dane, d => d.przychod)).replace(/,/g, " ").replace(".", ",")} zł
````

```python
# src/data/miasta.csv.py — ładowarka danych: wykonywana przy budowie, wynik (stdout) to miasta.csv
import csv, sys
w = csv.writer(sys.stdout); w.writerow(["miasto", "przychod"])
...
```

```bash
observable build          # 4,5 s; dist/index.html + dist/_file/data/miasta.<hash>.csv
observable preview --port 17012 --host 127.0.0.1    # podgląd na żywo
```

Sprawdzone w przeglądarce: słupki 4 miast, „Razem: 800 128,33 zł” (polski format z
`d3.format` + zamiany). Osie Plot mają separatory angielskie (`50,000`) — `tickFormat` z tą samą
funkcją, jeśli ma być spójnie. Ładowarki mogą być w Pythonie, R, SQL (DuckDB), powłoce —
uruchamiane interpreterem z `PATH` (dla pandas użyj `#!/usr/bin/env python-dane` i pliku
wykonywalnego albo przygotuj CSV wcześniej).

## 6. Hostowanie i przekazanie

- Katalog `build/` (Evidence) lub `dist/` (Observable) na dowolny serwer statyczny (`caddy
  file-server`, hosting plików). Lokalny podgląd: `python3 -m http.server PORT --bind 127.0.0.1`
  w tym katalogu; zatrzymanie po PID.
- Ścieżka bazowa inna niż `/` (np. `/raporty/`): Evidence — `deployment:` → `basePath: /raporty` w `evidence.config.yaml`;
  Observable — opcja `base` w `observablehq.config.js`; bez tego linki i dane się nie załadują.
- Aktualizacja danych: `sources` + `build` (Evidence) / `build` (Observable) w harmonogramie
  i podmiana katalogu atomowo (nowy katalog + przełączenie dowiązania).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES … mkdir '…/.duckdb/extensions'`, `Extension Autoloading Error … parquet` | DuckDB-WASM pisze do zamkniętego `~` | skrypty z szablonu (§2) / `HOME=$XDG_CACHE_HOME/evidence-dom` |
| każda strona: `Table with name … does not exist!` | źródła nie zapisały Parquet | jak wyżej; `npm run sources` przed `build` |
| build kod 0, a w raporcie czerwone ramki | błędy kwerend nie przerywają budowy | bramka `grep 'Error in Query'` (§4.3) |
| `SELECT clause without selection list` w logu | kwerenda z `${inputs…}` przy budowie | oczekiwane; sprawdź w przeglądarce |
| liczby `775,954.54` | format angielski | formatowanie w SQL/JS (§4.2, §5.1) |
| `observable create` wisi / `unsettled top-level await` | kreator wymaga terminala | sam katalog `src/` (§5.1) |
| po wystawieniu pod podkatalogiem brak danych | ścieżka bazowa | `basePath` / `base` |

## 8. Weryfikacja przed oddaniem

- [ ] `npm run sources` bez błędów; liczby wierszy źródeł zgodne z danymi.
- [ ] Log budowy bez `Error in Query!` (poza oczekiwanymi z §4.3).
- [ ] Każda strona obejrzana w przeglądarce: wykresy, filtry, formaty liczb.
- [ ] W paczce brak danych poufnych; rozmiar katalogu wynikowego sensowny.
- [ ] Serwery podglądu zatrzymane.

## 9. Łączenie z innymi programami

- `duckdb`, `python-dane` — przygotowanie i agregacja danych przed raportem.
- `wdio` — zrzuty stron do kontroli i porównań (`regresja-wizualna-obrazow`).
- `metabase` — gdy potrzebne logowanie i dane na żywo; `caddy` — hostowanie statyczne z HTTPS.

Dodatkowe polecenia Evidence: `references/dodatkowe-polecenia-evidence.md`.
