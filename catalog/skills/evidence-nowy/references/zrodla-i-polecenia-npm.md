---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: references/zrodla-i-polecenia-npm.md
temat: "Źródła danych Evidence, polecenia npm szablonu, wersje pakietów, naprawa katalogu HOME dla DuckDB, hostowanie i ścieżka bazowa"
---

# Źródła, polecenia npm i hostowanie

## Kiedy czytać ten plik

Czytaj go, gdy dodajesz źródło danych (CSV, DuckDB, PostgreSQL), nie wiesz, który skrypt `npm run` zrobić, projekt
sprzed 2 października 2026 nie ładuje danych (`EACCES`, `Extension Autoloading Error`), albo gdy raport ma trafić na
serwer statyczny pod podkatalogiem. Zawartość `package.json` potwierdzono odczytem wygenerowanego projektu.

## Spis treści

1. Skrypty npm szablonu
2. Wersje pakietów
3. Źródła danych
4. Naprawa katalogu HOME dla DuckDB
5. Podgląd na żywo
6. Hostowanie i ścieżka bazowa
7. Aktualizacja danych

## 1. Skrypty npm szablonu

Szablon (`evidence-szablon-danaco`) ma w `package.json` skrypty:

| Skrypt | Polecenie | Uwaga |
|---|---|---|
| `build` | `evidence build` | buduje statyczną stronę do `build/` |
| `build:strict` | `evidence build:strict` | na tym szablonie nie przerywa przy błędzie zapytania (kod 0, 29,6 s) |
| `dev` | `evidence dev --open /` | podgląd na żywo; `--open /` próbuje otworzyć przeglądarkę |
| `test` | `evidence build` | to samo co `build` |
| `sources` | `evidence sources` | wykonuje zapytania źródłowe i zapisuje dane do Parquet |
| `sources:strict` | `evidence sources --strict` | nie testowany osobno; zweryfikuj przed użyciem jako kontroli w CI |
| `preview` | `evidence preview` | serwer z gotowego `build/` |

Skoro `build:strict` nie zaostrza kontroli błędów zapytań SQL, nie zakładaj, że `sources:strict` zachowa się inaczej
wobec tej samej klasy błędów. Sprawdź to na docelowym projekcie, zanim zaczniesz na nim polegać.

## 2. Wersje pakietów

Rdzeń: `@evidence-dev/evidence` `^40.1.8`, `@evidence-dev/core-components` `^5.4.2`. Konektory źródeł:
`@evidence-dev/csv` `^1.0.16`, `@evidence-dev/duckdb` `^2.0.1`, `@evidence-dev/postgres` `^1.0.10`,
`@evidence-dev/sqlite` `^2.0.9`. Wszystkie zainstalowano automatycznie przy zakładaniu projektu (942 pakiety), więc
cztery najpopularniejsze typy źródeł działają bez dodatkowej instalacji. Projekt zajmuje około 700 MB
(`node_modules`); zakładaj go w katalogu projektu klienta, nie w `$TMPDIR`.

## 3. Źródła danych

Każde źródło to katalog `sources/<nazwa>/`:

- `connection.yaml` określa typ źródła: `csv`, `duckdb`, `postgres`, `sqlite` i inne;
- w źródle CSV każdy plik `.csv` w katalogu jest tabelą `<nazwa>.<plik>`;
- zapytania źródłowe `.sql` obok pliku `connection.yaml` wykonują się w `npm run sources` i zapisują wyniki jako
  Parquet do `.evidence/template/static/data/`.

Szablon ma przykładowe źródło CSV `faktury`. Plik `sources/faktury/sprzedaz.csv` staje się tabelą `faktury.sprzedaz`.
Po każdej zmianie danych uruchom `npm run sources` przed `npm run build`. Przykładowy wynik:
`zamowienia Finished, wrote 3000 rows.` w 1,2 s.

## 4. Naprawa katalogu HOME dla DuckDB

DuckDB-WASM zapisywał rozszerzenia w zamkniętym katalogu domowym. Skutki przed 2 października 2026:
`EACCES: permission denied, mkdir '/danaco-nexus/danaco-cache/accounts/<konto>/.duckdb/extensions/…'` i
`Extension Autoloading Error … parquet`. Żadna tabela nie trafiała do raportu, a każda strona pokazywała
`Catalog Error: Table with name … does not exist!`, choć `npm run build` kończył się kodem 0.

Szablon ma teraz w skryptach npm `HOME="${XDG_CACHE_HOME:-$HOME/.cache}/evidence-dom" evidence …` (sprawdzone na
koncie `danaco-official`). Dla projektów utworzonych wcześniej:

```bash
HOME=$XDG_CACHE_HOME/evidence-dom npm run sources
```

albo przenieś poprawione skrypty z szablonu `/danaco-nexus/danaco-programs/code/evidence/program/szablon`.

## 5. Podgląd na żywo

Skrypt `dev` uruchamia serwer z przeładowaniem przy zmianie plików. Na serwerze bezokiennym flaga `--open /` jest
nieszkodliwa: próba otwarcia przeglądarki jej nie znajdzie, a sam serwer HTTP wystartuje. Alternatywna ścieżka
startowa z README szablonu (rozszerzenie VS Code `Evidence.evidence-vscode`) wymaga graficznego edytora i jest poza
zakresem pracy bezokiennej. Serwer podglądu uruchamiaj w tle na wolnym porcie powyżej 20000 i zatrzymuj po pracy.

## 6. Hostowanie i ścieżka bazowa

- Katalog `build/` (około 87 MB z zasobami) wystaw na dowolnym serwerze statycznym (`caddy file-server`, hosting
  plików). Lokalny podgląd: `python3 -m http.server PORT --bind 127.0.0.1` w tym katalogu; zatrzymanie po PID.
- Przy ścieżce bazowej innej niż `/` (na przykład `/raporty/`) ustaw w `evidence.config.yaml` sekcję `deployment:` z
  `basePath: /raporty`. Bez tego linki i dane się nie załadują.
- Wszystko, co trafia do `build/`, może pobrać każdy odbiorca strony: bez danych osobowych i poufnych kolumn;
  agregaty zamiast surowych rekordów.

## 7. Aktualizacja danych

Odświeżenie raportu to `npm run sources` i `npm run build` w harmonogramie, a potem atomowa podmiana katalogu:
nowy katalog z budową i przełączenie dowiązania. Dla trybu bez nadzoru zapisuj log budowy i przepuszczaj go przez
`scripts/sprawdz-log-budowy.sh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `references/zrodla-i-polecenia-npm.md`
