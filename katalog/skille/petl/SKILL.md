---
name: petl
description: "Przekształca tabele CSV, JSON i inne jednym wyrażeniem Pythona z funkcjami petl 1.7 (polecenie petl): fromcsv z dowolnym separatorem, convert, select, cut, sort, join i leftjoin po kluczu, aggregate, nrows, zapis tocsv i tojson; bez zapisu pokazuje podgląd pierwszych wierszy jako tabelę tekstową. Sięgaj po ten skill, gdy trzeba szybko przefiltrować, połączyć albo przeliczyć CSV od klienta z logiką w Pythonie (polskie liczby z przecinkiem, daty dd.mm.rrrr) bez pisania skryptu. Te same operacje bez Pythona robi mlr, SQL na plikach i duże dane duckdb, statystyki qsv."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0161
  program: petl
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.7.27"
---

# petl

`petl "WYRAŻENIE"` wykonuje wyrażenie Pythona przez `eval` z zaimportowanymi funkcjami petl 1.7.27
(środowisko `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`, petl jest tam zależnością
frictionless). Tabele są leniwe: dane czyta dopiero wydruk albo zapis, więc duże pliki płyną strumieniem.

## Kiedy petl, a kiedy inny program

| Zadanie | Program |
|---|---|
| filtr, przeliczenie, złączenie CSV z logiką w Pythonie (lambda) | `petl` |
| te same operacje bez Pythona, potoki | `mlr`, `qsv` |
| SQL, złączenia wielu plików, setki MB i więcej | `duckdb` |
| walidacja według reguł | `frictionless validate` |
| tabela do raportu w Markdown | `tabulate` |

## Zasady

- `fromcsv` czyta wszystko jako tekst — liczby konwertuj (`convert('kwota', float)`), polski przecinek
  zamieniaj na kropkę w lambdzie.
- Wynik bez zapisu to podgląd tylko 5 wierszy zakończony `...`; całość zapisuj `.tocsv('plik.csv')`
  albo `.tocsv()` na stdout.
- `tocsv` pisze końce wierszy CRLF — dla narzędzi uniksowych dodaj `lineterminator='\n'`.
- `tojson` daje `Ł` — dodaj `ensure_ascii=False`.
- `sort` porządkuje po kodach znaków: `Łódź` ląduje za `Zabrze`. Polskie sortowanie: klucz `locale.strxfrm`
  w dodatkowej kolumnie (`--sortuj` skryptu `normalizuj-csv.py`, `references/polskie-dane.md`).
- Wyrażenie idzie przez `eval` — nigdy nie wklejaj do niego tekstu od klienta ani z pliku.

## Przepisy

### Polskie kwoty: konwersja, filtr, sortowanie

```bash przepis
printf 'id;produkt;kwota\n1;Śruba;12,50\n2;Łożysko;99,90\n3;Nakrętka;1,20\n' > s.csv
petl "fromcsv('s.csv', delimiter=';').convert('kwota', lambda v: float(v.replace(',', '.'))).select(lambda r: r.kwota > 10).sort('kwota', reverse=True).tocsv(lineterminator='\n')"
# oczekiwane: 2,Łożysko,99.9
# oczekiwane: 1,Śruba,12.5
```

### Złączenie po kluczu i liczba wierszy

```bash przepis
printf 'id,produkt\n1,Śruba\n2,Łożysko\n3,Nakrętka\n' > p.csv
printf 'id,dzial\n1,IT\n2,HR\n4,Księgowość\n' > d.csv
petl "join(fromcsv('p.csv'), fromcsv('d.csv'), key='id').cut('produkt', 'dzial').tocsv(lineterminator='\n')"
petl "leftjoin(fromcsv('p.csv'), fromcsv('d.csv'), key='id').nrows()"
# oczekiwane: Łożysko,HR
# oczekiwane: 3
```

`join` zostawia tylko pasujące klucze (2 wiersze), `leftjoin` wszystkie z lewej (3, `dzial` = `None`).

### Agregacja, JSON i końce wierszy

```bash przepis
printf 'm,k\nA,2\nB,5\nA,3\n' > g.csv
petl "aggregate(fromcsv('g.csv').convert('k', int), 'm', sum, 'k').tojson('suma.json', ensure_ascii=False)"
cat suma.json; echo
petl "fromcsv('g.csv').tocsv('crlf.csv')"; od -c crlf.csv | head -1 | grep -c '\\r'
# oczekiwane: [{"m": "A", "value": 5}, {"m": "B", "value": 5}]
# oczekiwane: 1
```

### Data dd.mm.rrrr do ISO

```bash przepis
printf 'nr;data\nFV/1;31.12.2026\nFV/2;01.02.2026\n' > f.csv
petl "fromcsv('f.csv', delimiter=';').convert('data', lambda v: '-'.join(reversed(v.split('.')))).tocsv(lineterminator='\n')"
# oczekiwane: FV/1,2026-12-31
```

Konwersja tekstowa nie sprawdza daty (`01.13.2026` przejdzie jako `2026-13-01`); po normalizacji
zwaliduj plik ze schematem (`frictionless validate`).

### Normalizacja pliku z Excela jednym skryptem

```bash przepis
printf 'id;klient;kwota;data\n1;Śląsk;1 299,90;31.12.2026\n2;Łódź;12,50;01.02.2026\n3;Alfa;;15.03.2026\n' | iconv -f utf-8 -t cp1250 > excel.csv
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python "$SKILL_DIR/scripts/normalizuj-csv.py" excel.csv czysty.csv --kwoty kwota --daty data --sortuj klient
cat czysty.csv
# oczekiwane: kodowanie=cp1250 separator=';' wiersze=3 wiersze_z_bledem=0
# oczekiwane: 3,Alfa,,2026-03-15
# oczekiwane: 2,Łódź,12.5,2026-02-01
# oczekiwane: 1,Śląsk,1299.9,2026-12-31
```

## Pliki paczki

- `references/przeksztalcenia.md` — duplikaty, kolumny, agregacja, pivot, formaty odczytu i zapisu, ciche błędy konwersji; sięgnij, gdy przepisy z tego pliku nie wystarczają.
- `references/polskie-dane.md` — CP1250, BOM, kwoty i daty, sortowanie po polsku; sięgnij przy każdym pliku od polskiego klienta.
- `references/zlecenia-typowe.md` — porównanie dwóch eksportów, łączenie plików, kontrola reguł (`assertion`, nie `test`), SQLite, XLSX, statystyki kolumny; sięgnij przy zleceniach uzgadniania i kontroli danych.
- `scripts/normalizuj-csv.py` — wykrywa kodowanie i separator, zamienia kwoty i daty, sortuje po polsku, zapisuje UTF-8.

### Porównanie eksportów i kontrola reguły

```bash przepis
printf 'id,kwota\n1,10\n2,20\n3,30\n' > a.csv
printf 'id,kwota\n1,10\n2,25\n4,40\n' > b.csv
petl "diff(fromcsv('a.csv'), fromcsv('b.csv'))[1].tocsv(lineterminator='\n')"
petl "fromcsv('a.csv').validate(constraints=[dict(name='x', field='kwota', assertion=lambda v: int(v) <= 20)])"
# oczekiwane: 3,30
# oczekiwane: AssertionError
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik kończy się `...` | podgląd zamiast zapisu | `.tocsv(…)` |
| `'12,50' > 10` błąd typu | wartości to napisy | `convert` z zamianą przecinka |
| `diff`, `comm` widzą różnice w każdym wierszu | CRLF z `tocsv` | `lineterminator='\n'` |
| `Ś` w JSON | domyślne `ensure_ascii` | `ensure_ascii=False` |
| `Łódź` za `Zabrze` | sortowanie po kodach znaków | `--sortuj` w `normalizuj-csv.py` (kolacja `pl_PL.UTF-8`) |
| pole puste po `convert` bez komunikatu | błąd konwersji jest domyślnie cichy (puste pole) | `failonerror=True` albo `errorvalue='BŁĄD'` |
| `ModuleNotFoundError: openpyxl` przy `fromxlsx` | środowisko bez biblioteki (doinstalowano 2026-10-12 openpyxl 3.1.5 w `dzwiek/glos/srodowisko`) | inne środowisko: najpierw XLSX do CSV (`python-biuro`, `soffice`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `petl` · danaco-id-0161 · plik `SKILL.md`
