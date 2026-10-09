---
name: python-dane
description: "Środowisko Pythona „dane” (`python-dane`): pandas 3.0, polars 1.44, duckdb 1.5, pyarrow, numpy, scipy, matplotlib, openpyxl — analiza danych tabelarycznych i raporty bez okna. Uczy wczytywać polskie pliki z Excela (CP1250, średnik, przecinek dziesiętny, daty dd.mm.rrrr — bez date_format pandas czyta 05.03 jako 3 maja), unikać cichych błędów pandas 3 (przypisanie łańcuchowe nic nie zmienia, groupby gubi NaN, merge mnoży wiersze, float w kwotach), robić raport .xlsx z formatami liczb, zamrożonym nagłówkiem i filtrem oraz czytelny wykres z polskimi etykietami; dobór pandas/polars/duckdb z pomiarami. Sięgaj, gdy pada: pandas, polars, analiza CSV lub Excela w Pythonie, raport xlsx, wykres matplotlib, Parquet, czyszczenie danych."
license: "pandas, numpy — BSD-3-Clause; polars, duckdb, openpyxl — MIT; pyarrow — Apache-2.0; scipy — BSD; matplotlib — licencja PSF-pochodna. Wszystkie dopuszczają użycie komercyjne."
---

# python-dane — pandas, polars, duckdb, raporty

## 1. Do czego służy i kiedy sięgać

`python-dane` to interpreter Pythona 3.13 ze stosem do danych tabelarycznych. Typowe zadanie:
klient przysyła CSV/Excel, trzeba policzyć sumy, trendy, zestawienia i oddać `.xlsx` lub wykres.

| Zadanie | Wybór |
|---|---|
| jednorazowa agregacja/złączenie plików (także GB) | `duckdb.sql(...)` w Pythonie lub CLI `duckdb` |
| wieloetapowe czyszczenie z logiką w kodzie | pandas (powszechny) lub polars (szybszy, ścisłe typy) |
| raport `.xlsx` z formatowaniem | pandas + openpyxl (§5.3) |
| wykres statyczny PNG/SVG | matplotlib (`Agg`) (§5.4) |
| testy statystyczne z interpretacją | `rscript` (pełny zestaw testów) lub `scipy.stats` |
| profil EDA, aplikacja WWW | `python-analiza` (data_profiling, streamlit) |
| notatnik wykonywany wsadowo | `python-notatniki`, `marimo` |
| ML, embeddingi | `python-wiedza` (tu nie ma torch) |

## 2. Na serwerze (sprawdzone 02.10.2026)

```bash
python-dane skrypt.py          # = /danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python
python-dane -c "import pandas, polars; print(pandas.__version__, polars.__version__)"   # 3.0.5 1.44.2
```

Wersje: Python 3.13.15, pandas **3.0.5**, polars 1.44.2, duckdb 1.5.5, pyarrow 25.0.1,
numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, openpyxl 3.1.5. Środowisko zawiera też fontTools
(skill `dane`). Do pracy bez okna: `matplotlib.use("Agg")` **przed** `import matplotlib.pyplot`.

## 3. Co odróżnia rzetelną analizę od przypadkowej

1. **Typy po wczytaniu sprawdzone** (`df.dtypes`, `df.isna().sum()`): daty jako daty, kwoty jako
   liczby, braki policzone i opisane.
2. **Liczność kontrolowana**: liczba wierszy przed i po każdym `merge`, filtrze, `dropna`,
   `drop_duplicates` — każda zmiana wyjaśniona.
3. **Sumy kontrolne**: suma po grupach = suma całości (z grupą „brak” włącznie).
4. **Kwoty bez błędów zaokrągleń**: grosze jako liczby całkowite albo `Decimal` przy
   rozliczeniach; zaokrąglanie raz, na końcu, regułą uzgodnioną z klientem.
5. **Wynik dla człowieka**: polskie formaty liczb i dat, jednostki, tytuł z okresem, źródło danych.
6. **Powtarzalność**: skrypt w pliku, dane wejściowe nienadpisane, wersje bibliotek w raporcie.

## 4. Wczytywanie i czyszczenie (pułapki sprawdzone 02.10.2026)

### 4.1 Polski CSV z Excela

Plik w CP1250: `Data;Klient;Kwota`, `05.03.2026;Żabka;1 234,50`, `01.04.2026;Ruch;b.d.`

```python
pd.read_csv('excel.csv')
# UnicodeDecodeError: 'utf-8' codec can't decode byte 0xaf …
d = pd.read_csv('excel.csv', sep=';', encoding='cp1250', decimal=',', thousands=' ',
                na_values=['b.d.'], parse_dates=['Data'], date_format='%d.%m.%Y')
# Data datetime64, Klient str, Kwota float64: 2026-03-05 | Żabka | 1234.50 ; Ruch → NaN
pd.read_csv('excel.csv', sep=';', encoding='cp1250', parse_dates=['Data'])['Data'][:2]
# 2026-05-03, 2026-12-03  ← BEZ date_format pandas przyjął miesiąc/dzień (amerykański)!
```

Zawsze `date_format` (lub `dayfirst=True` i kontrola zakresu dat). Separator tysięcy bywa
twardą spacją (`\xa0`) — wtedy `thousands='\xa0'` albo czyszczenie `str.replace`. Excel
z polskimi ustawieniami zapisuje CSV w CP1250 albo UTF-8 z BOM (`encoding='utf-8-sig'`).

### 4.2 pandas 3: przypisanie łańcuchowe nic nie zmienia

```python
df[df['status'] == 'anul']['kwota'] = 0          # ChainedAssignmentError (ostrzeżenie), dane BEZ ZMIAN
df.loc[df['status'] == 'anul', 'kwota'] = 0      # poprawnie
```

Od pandas 3 obowiązuje Copy-on-Write: wynik indeksowania to zawsze nowa ramka. Kod z
internetu pisany pod pandas 1.x/2.x, który „działał”, tu po cichu nic nie robi — szukaj
`ChainedAssignmentError` w logu i stosuj `.loc`. Kolumny tekstowe mają dtype `str`
(nie `object`): sprawdzaj `pd.api.types.is_string_dtype(s)`.

### 4.3 `groupby` pomija braki

```python
df.groupby('miasto')['kwota'].sum()                 # {'Kraków': 20, 'Łódź': 10}   (suma całości 60!)
df.groupby('miasto', dropna=False)['kwota'].sum()   # {'Kraków': 20, 'Łódź': 10, nan: 30}
```

Domyślne `dropna=True` wyrzuca wiersze z pustym kluczem — zestawienie nie sumuje się do całości.
W raportach `dropna=False` i jawna etykieta („brak miasta”), albo uzupełnienie przed grupowaniem.

### 4.4 `merge` mnoży wiersze

```python
op = pd.DataFrame({'miasto': ['Łódź', 'Łódź', 'Kraków'], 'opiekun': ['A', 'B', 'C']})
len(df), len(df.merge(op, on='miasto', how='left'))          # 4 → 6
df.merge(op, on='miasto', how='left', validate='many_to_one')
# MergeError: Merge keys are not unique in right dataset; not a many-to-one merge
df.merge(op.drop_duplicates('miasto'), on='miasto', how='left', indicator=True)['_merge'].value_counts()
# both 3, left_only 1 — jeden wiersz bez dopasowania
```

Każdy `merge` ze słownikiem: `validate='many_to_one'` (wybucha, zamiast mnożyć) i `indicator=True`
(widać niedopasowane). W raporcie podaj liczbę `left_only`.

### 4.5 Kwoty i zaokrąglenia

```python
0.1 + 0.2                    # 0.30000000000000004
round(2.675, 2)              # 2.67  (float 2.675 to naprawdę 2.67499…; do tego zaokrąglenie „do parzystej”)
Decimal('2.675').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)   # 2.68
```

Sumy i porównania kwot na float mogą się różnić o grosz od księgowości. Liczenie w groszach
(`int`) albo `Decimal`; do prezentacji formatowanie (`f'{x:,.2f}'.replace(',', ' ').replace('.', ',')`).

### 4.6 Typy mieszane i braki

Kolumna z wartościami `10`, `20.5`, ``, `brak_danych` wczytuje się jako tekst (pandas `str`,
polars `String`). Konwersja z kontrolą: `pd.to_numeric(s, errors='coerce')`, potem
`s.isna().sum()` — ile wartości nie przeszło. polars bez `infer_schema_length=None` zgaduje typ
z pierwszych 100 wierszy; przy błędzie podaj `schema_overrides={...}`.

## 5. Przepisy

### 5.1 Agregacja: pandas, polars, duckdb

```python
agg = df.groupby('miasto', dropna=False)['kwota'].agg(['sum', 'mean', 'count']).sort_values('sum', ascending=False)
aggp = pl.read_csv('sprzedaz.csv').group_by('miasto').agg(pl.col('kwota').sum(), pl.col('kwota').mean().alias('srednia'))
res = duckdb.sql("SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC").df()
duckdb.sql("SELECT produkt, avg(kwota) FROM df GROUP BY ALL").df()     # SQL na ramce pandas z bieżącego zasięgu
```

Pomiary (1 mln wierszy z Parquet, `groupby` sumy): pandas 0,075 s, polars 0,053 s,
**duckdb 0,016 s**; przy 50 tys. wierszy CSV pandas 0,041 s (wczytanie + agregacja), duckdb
0,098 s (narzut startu). Wniosek: małe dane — co wygodniej; duże pliki i SQL — duckdb.

### 5.2 Formaty pośrednie

```python
df.to_parquet('etap1.parquet', compression='zstd')   # 2 027 316 B CSV → 373 014 B (−82%), typy zachowane
ds.write_dataset(table, 'partycje', format='parquet',
                 partitioning=ds.partitioning(pa.schema([('miasto', pa.string())]), flavor='hive'))
```

Partycje „hive” zapisują polskie znaki w nazwach katalogów jako `%C5%81…` (`miasto=Krak%C3%B3w`) —
`pyarrow`/`duckdb` dekodują same, `ls` pokaże zakodowane. CSV dla klienta: `encoding='utf-8-sig'`
(BOM `EF BB BF`, Excel rozpozna UTF-8) i `sep=';'`, `decimal=','` dla polskiego Excela.

### 5.3 Raport `.xlsx`, który nie wymaga poprawek

```python
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
with pd.ExcelWriter('raport.xlsx', engine='openpyxl') as xw:
    df.to_excel(xw, sheet_name='Sprzedaż', index=False)
    ws = xw.sheets['Sprzedaż']
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78')
    for (kol, fmt) in [(2, '#,##0.00 "zł"'), (3, '0.0%')]:
        for (c,) in ws.iter_rows(min_row=2, min_col=kol, max_col=kol):
            c.number_format = fmt
    for i, col in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(i)].width = max(len(col), *(len(f'{v:,.2f}') if isinstance(v, float) else len(str(v)) for v in df[col])) + 4
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
```

Sprawdzone odczytem `load_workbook`: `B2 = 1234567.5` z formatem `#,##0.00 "zł"` (liczba zostaje
liczbą — sumy w Excelu działają; separator tysięcy i przecinek wyświetli Excel według ustawień
regionalnych odbiorcy), `C2` `0.0%`, zamrożony wiersz `A2`, filtr `A1:C5`. Nie zapisuj kwot jako
tekstu `"1 234,50 zł"` — klient nie policzy z nich sumy. Kontrola: `pd.read_excel('raport.xlsx')`
i porównanie sum z danymi źródłowymi.

### 5.4 Wykres do raportu

```python
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)                    # 1200×675 px
ax.barh(df['Miasto'][::-1], df['Sprzedaż'][::-1], color='#1F4E78')     # słupki poziome: długie nazwy czytelne
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x/1e6:.1f} mln zł'.replace('.', ',')))
ax.set_title('Sprzedaż według miast, I kw. 2026')
ax.spines[['top', 'right']].set_visible(False)
for i, v in enumerate(df['Sprzedaż'][::-1]):
    ax.text(v, i, f' {v/1e6:.2f}'.replace('.', ','), va='center')    # wartości przy słupkach
fig.tight_layout(); fig.savefig('wykres.png'); fig.savefig('wykres.svg')
```

Sprawdzone: PNG 1200×675, polskie znaki (Łódź, Gdańsk) poprawne domyślną czcionką DejaVu Sans,
oś w „mln zł” z przecinkiem. Zasady czytelnego wykresu: sortuj kategorie według wartości, oś
słupków od zera, jednostka na osi lub w tytule, okres w tytule, jeden kolor dla jednej serii,
bez efektów 3D; SVG do druku i prezentacji, PNG 150 dpi do dokumentów.

### 5.5 Trend i test

```python
from scipy import stats
r = stats.linregress(x_dni, y_suma)      # nachylenie, R², p; dane losowe: R²=0.011, p=0.34 — brak trendu
```

Przy p > 0,05 raportuj „brak wykrywalnego trendu w tym okresie”, nie „sprzedaż stabilna”.
Pełniejsze wnioskowanie (założenia, efekt, moc) — skill `rscript`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x…` | plik CP1250 | `encoding='cp1250'` |
| daty z zamienionym dniem i miesiącem | brak `date_format` | `date_format='%d.%m.%Y'` (§4.1) |
| kwoty jako tekst | przecinek dziesiętny, spacje tysięcy, „b.d.” | `decimal`, `thousands`, `na_values` |
| przypisanie „nie działa”, `ChainedAssignmentError` | pandas 3 Copy-on-Write | `.loc[warunek, kolumna] = …` |
| suma grup ≠ suma całości | `groupby` pomija NaN | `dropna=False` |
| więcej wierszy po `merge` | powtórzony klucz w słowniku | `validate='many_to_one'`, deduplikacja |
| różnica o grosz z księgowością | float, `round` bankierski | grosze `int` / `Decimal` |
| kod sprawdzający `dtype == object` nie działa | pandas 3: dtype `str` | `is_string_dtype` |
| „krzaki” w CSV otwartym w Excelu | UTF-8 bez BOM | `encoding='utf-8-sig'` |
| pusty lub brak pliku wykresu, błąd backendu | `pyplot` przed `matplotlib.use('Agg')` | kolejność importów |
| `duckdb.sql('… FROM df')` nie widzi ramki | ramka poza zasięgiem wywołania | przekaż jawnie: `duckdb.from_df(df)` |

## 7. Weryfikacja przed oddaniem

- [ ] `dtypes` i liczby braków po wczytaniu zapisane w notatce do wyniku.
- [ ] Liczba wierszy: wejście → po czyszczeniu → po złączeniach; różnice wyjaśnione.
- [ ] Suma kontrolna wyniku = suma źródła (z grupą „brak”).
- [ ] `.xlsx` otwarty ponownie (`read_excel`), liczby są liczbami, formaty ustawione.
- [ ] Wykres obejrzany (plik PNG), polskie znaki i jednostki poprawne.

## 8. Łączenie z innymi programami

- `duckdb` (CLI) — te same zapytania z powłoki; `qsv`/`mlr` — szybki podgląd CSV przed wczytaniem.
- `rscript` — testy statystyczne; `python-analiza` — profil EDA i aplikacja Streamlit.
- `postgresql` — dane do bazy (`\copy` z CSV) lub z bazy (`pd.read_sql` przez sterownik — tu brak
  `psycopg`, eksportuj CSV z `psql`).
- `soffice` (z `timeout -k 3`) — `.xlsx` → PDF do wysyłki.
- `raporty-danych-statyczne` — interaktywny raport WWW zamiast pliku.
