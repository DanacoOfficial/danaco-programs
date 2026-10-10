---
name: python-dane
description: "Python 3.13 środowiska dane (`python-dane`): pandas 3, polars, duckdb, pyarrow, raporty Excel (xlsxwriter z formatowaniem, openpyxl, odczyt fastexcel), wykresy plotly z eksportem PNG/SVG przez kaleido i matplotlib, tabele great_tables do HTML, walidacja ramek pandera, modele statsmodels i scikit-learn, seaborn, altair i Streamlit. Używaj zawsze, gdy trzeba w Pythonie wczytać, oczyścić, połączyć albo podsumować CSV, Excel lub Parquet, oddać klientowi sformatowany plik .xlsx, wykres albo tabelę HTML, sprawdzić dane schematem, policzyć regresję lub prosty model — także gdy użytkownik mówi tylko „przeanalizuj ten plik” albo „zrób zestawienie w Excelu”. Uczy pułapek pandas 3 i polskich plików z Excela (CP1250, średnik, przecinek dziesiętny, daty dd.mm.rrrr)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (python-dane); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom. Eksport plotly do PNG/SVG wymaga Chrome z PATH (/danaco-nexus/danaco-programs/bin/chrome)"
metadata:
  danaco-id: danaco-id-0198
  program: python-dane
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, pandas 3.0.6"
---

# python-dane

Interpreter Pythona 3.13 ze stosem do danych tabelarycznych i raportów. Typowe zlecenie: klient
przysyła CSV albo Excel, trzeba policzyć zestawienia i oddać sformatowany `.xlsx`, wykres lub
tabelę HTML. Skrypty z tej paczki są gotowymi, sprawdzonymi wzorcami takich raportów.

## 1. Kiedy python-dane, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| czyszczenie, złączenia, agregacje w kodzie | `python-dane` (pandas albo polars) |
| jedno zapytanie SQL na dużym CSV lub Parquet bez Pythona | `duckdb` (to samo duckdb jest tu jako moduł) |
| raport Excel z formatowaniem, wykres PNG/SVG, tabela HTML | `python-dane` + `scripts/` tej paczki |
| automatyczny profil zbioru w HTML (alerty, korelacje) | `python-analiza` (data_profiling wymaga pandas 2) |
| aplikacja WWW z filtrami | `streamlit` (działa na tym samym środowisku) |
| notatnik `.ipynb` | `papermill` / `jupyter` z jądrem wskazującym to środowisko |
| wnioskowanie statystyczne z pełną diagnostyką | `Rscript` albo `statsmodels` tutaj |
| embeddingi, torch, modele językowe | `python-wiedza` |

## 2. Na serwerze (sprawdzone 10.10.2026)

`python-dane` to nakładka na `/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python`
(Python 3.13.15). Środowisko nie ma `pip`; pakiety doinstalowuje administrator przez `uv pip`.

| Grupa | Pakiety i wersje |
|---|---|
| ramki i SQL | pandas 3.0.6, polars 1.44.2, duckdb 1.5.5, pyarrow 25.0.1, numpy 2.5.3 |
| Excel | xlsxwriter 3.2.9 (zapis z formatowaniem), openpyxl 3.1.5 (odczyt i edycja), fastexcel 0.21.0 (szybki odczyt, silnik `calamine` w `polars.read_excel`) |
| wykresy i tabele | plotly 7.1.0 + kaleido 1.5.0, matplotlib 3.11.2, seaborn 0.13.2, altair 6.3.0, great_tables 1.0.0 |
| statystyka i modele | scipy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1 |
| walidacja i aplikacje | pandera 0.34.1, streamlit 1.65.0 |

kaleido 1.x rysuje przez przeglądarkę: znajduje `chrome` w `PATH`. Bez `/danaco-nexus/danaco-programs/bin`
w `PATH` (np. w usłudze systemd) `write_image` zawodzi — wtedy ustaw `PATH` albo użyj matplotlib
(`scripts/wykres.py` robi to sam).

## 3. Zasady rzetelnej analizy

1. Po wczytaniu sprawdź typy i braki (`df.dtypes`, `df.isna().sum()`): kwota ma być liczbą, data
   datą. Błędny typ wykryty na końcu oznacza powtórkę całej pracy.
2. Licz wiersze przed i po każdym `merge`, filtrze i `drop_duplicates`; każdą różnicę wyjaśnij.
3. Suma po grupach musi równać się sumie całości (`groupby(..., dropna=False)`), inaczej wiersze
   z pustym kluczem znikają z raportu bez śladu.
4. Kwoty zapisuj do Excela jako liczby z formatem, nie jako tekst „1 234,50 zł” — klient musi móc
   je sumować.
5. Wynik dla człowieka: polskie formaty liczb i dat, jednostka i okres w tytule, źródło danych.

Pułapki pandas 3 (copy-on-write, typ `str`, `groupby`, `merge`, zaokrąglenia) z dowodami:
`references/pandas3-i-polskie-pliki.md`.

## 4. Przepisy

### Przepis 1: wersje pakietów

```bash przepis
python-dane -c 'import pandas, polars, duckdb, xlsxwriter, plotly, sklearn, statsmodels, pandera, great_tables; print("pandas", pandas.__version__, "polars", polars.__version__, "sklearn", sklearn.__version__)'
# oczekiwane: pandas 3.0
```

### Przepis 2: polski CSV z Excela (CP1250, średnik, przecinek, daty)

Bez `date_format` pandas czyta `05.03.2026` jako 3 maja. Zawsze podawaj format daty.

```bash przepis
printf 'Data;Klient;Kwota\n05.03.2026;Żabka;1 234,50\n01.04.2026;Ruch;b.d.\n' | iconv -f utf-8 -t cp1250 > excel.csv
python-dane -c "
import pandas as pd
d = pd.read_csv('excel.csv', sep=';', encoding='cp1250', decimal=',', thousands=' ',
                na_values=['b.d.'], parse_dates=['Data'], date_format='%d.%m.%Y')
print(d['Data'].dt.strftime('%Y-%m-%d').tolist(), d['Kwota'].sum(), int(d['Kwota'].isna().sum()))"
# oczekiwane: ['2026-03-05', '2026-04-01'] 1234.5 1
```

### Przepis 3: raport Excel z formatowaniem (xlsxwriter) i odczyt kontrolny (fastexcel)

`scripts/raport-excel.py` zapisuje arkusz z nagłówkiem, formatem `#,##0.00 "zł"` i `0.0%`,
szerokościami kolumn, zamrożonym wierszem, filtrem, paskami danych i czerwonym wyróżnieniem ujemnej
marży, a potem czyta plik przez `polars.read_excel` i porównuje sumy ze źródłem.

```bash przepis
python-dane "$SKILL_DIR/scripts/raport-excel.py" raport.xlsx
python-dane -c "
import openpyxl; ws = openpyxl.load_workbook('raport.xlsx')['Sprzedaż']
print(ws['C2'].number_format, ws['D2'].number_format, ws.freeze_panes, ws.auto_filter.ref)"
# oczekiwane: zgodna_ze_zrodlem=True
# oczekiwane: #,##0.00 "zł" 0.0% A2 A1:D6
```

Własne dane: `python-dane raport-excel.py wynik.xlsx dane.csv` (kolumny `miasto`, `produkt`,
`kwota`, `marza`). Do edycji istniejącego pliku klienta używaj openpyxl — xlsxwriter tylko tworzy
nowe pliki.

### Przepis 4: wykres PNG i SVG (plotly + kaleido, zapas matplotlib)

```bash przepis
python-dane "$SKILL_DIR/scripts/wykres.py" sprzedaz
file sprzedaz.png | grep -o '1200 x 675'
grep -c '<svg' sprzedaz.svg
# oczekiwane: silnik=plotly+kaleido
# oczekiwane: 1200 x 675
# limit: 240
```

Pierwszy eksport trwa 3–6 s (start Chrome). Przy wielu wykresach eksportuj w jednym procesie —
każdy nowy proces płaci ten koszt od nowa. `separators=", "` w `update_layout` daje przecinek
dziesiętny i spację tysięcy na osiach.

### Przepis 5: tabela great_tables do HTML

```bash przepis
python-dane "$SKILL_DIR/scripts/tabela-html.py" tabela.html
grep -o '4 210 500,50 zł' tabela.html
grep -o '+15,3%' tabela.html
# oczekiwane: 4 210 500,50 zł
# oczekiwane: +15,3%
```

`fmt_currency(currency="PLN", locale="pl")` stawia „zł” przed liczbą, dlatego skrypt używa
`fmt_number(..., pattern="{x} zł")`. `as_raw_html(inline_css=True)` wymaga brakującego pakietu
`css-inline`; zwykłe `as_raw_html()` daje samodzielny plik ze znacznikiem `<style>`.

### Przepis 6: walidacja ramki schematem pandera

```bash przepis
python-dane -c "
import pandas as pd, pandera.pandas as pa
s = pa.DataFrameSchema({'nip': pa.Column(str, pa.Check.str_matches(r'^\d{10}$')),
                        'kwota': pa.Column(float, pa.Check.ge(0))})
df = pd.DataFrame({'nip': ['5250001009', '12-34'], 'kwota': [100.0, -5.0]})
try:
    s.validate(df, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases[['column', 'failure_case']].to_string(index=False))"
# oczekiwane: 12-34
# oczekiwane: -5.0
```

`lazy=True` zbiera wszystkie naruszenia naraz zamiast przerywać na pierwszym, więc klient dostaje
pełną listę błędów w jednym przebiegu. Schematy dla ramek polars: `pandera.polars`.

### Przepis 7: regresja statsmodels i walidacja krzyżowa scikit-learn

```bash przepis
python-dane -c "
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
r = np.random.default_rng(1); x = r.uniform(0, 10, 200)
m = smf.ols('y ~ x', data=pd.DataFrame({'x': x, 'y': 3 + 2*x + r.normal(0, 1, 200)})).fit()
print('nachylenie', round(m.params['x'], 2), 'R2', round(m.rsquared, 3))
X, y = make_classification(n_samples=500, random_state=0)
print('cv', round(cross_val_score(LogisticRegression(max_iter=500), X, y, cv=5).mean(), 3))"
# oczekiwane: nachylenie 1.99 R2 0.974
# oczekiwane: cv 0.798
```

W raporcie podawaj przedział ufności (`m.conf_int()`), nie samo p. Model klasyfikacyjny oceniaj
walidacją krzyżową, nigdy wynikiem na danych uczących.

### Przepis 8: SQL duckdb na ramce i na pliku

```bash przepis
python-dane -c "
import duckdb, pandas as pd
df = pd.DataFrame({'miasto': ['Łódź', 'Kraków', 'Łódź'], 'kwota': [10, 20, 30]})
df.to_parquet('s.parquet')
print(duckdb.sql('SELECT miasto, sum(kwota) AS suma FROM df GROUP BY ALL ORDER BY suma DESC').fetchall())
print(duckdb.sql(\"SELECT count(*) FROM 's.parquet'\").fetchone()[0])"
# oczekiwane: [('Łódź', 40), ('Kraków', 20)]
```

duckdb widzi ramki ze zmiennych bieżącego zasięgu; w funkcji przekaż ramkę jawnie
(`duckdb.from_df(df)`). Na dużych plikach duckdb jest kilkukrotnie szybszy od pandas.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `UnicodeDecodeError: 'utf-8' codec can't decode byte` | plik CP1250 z Excela | `encoding='cp1250'` |
| dzień i miesiąc zamienione | brak `date_format` | `date_format='%d.%m.%Y'` |
| przypisanie nic nie zmienia, `ChainedAssignmentError` | copy-on-write w pandas 3 | `df.loc[warunek, 'kol'] = …` |
| suma grup mniejsza od całości | `groupby` pomija klucz pusty | `dropna=False` |
| więcej wierszy po `merge` | powtórzony klucz po prawej | `validate='many_to_one'` |
| `write_image` zawodzi lub wisi | brak `chrome` w `PATH` albo bardzo długi `TMPDIR` | `PATH` z katalogiem `bin`, krótszy `TMPDIR`; zapas matplotlib |
| `ImportError: css_inline` | `as_raw_html(inline_css=True)` | `as_raw_html()` |
| „krzaki” w CSV otwartym w Excelu | UTF-8 bez BOM | `to_csv(..., encoding='utf-8-sig', sep=';', decimal=',')` |
| matplotlib próbuje otworzyć okno | ustawione `DISPLAY` | `MPLBACKEND=Agg`, `savefig()` zamiast `show()` |
| `No module named 'ydata_profiling'` | profilowanie jest tylko w `python-analiza` | użyj `python-analiza` |

## 6. Weryfikacja przed oddaniem

- Typy i braki po wczytaniu zapisane; liczba wierszy na każdym etapie wyjaśniona.
- Suma kontrolna wyniku równa sumie źródła.
- `.xlsx` przeczytany ponownie (`polars.read_excel` albo openpyxl): liczby są liczbami, formaty ustawione.
- Wykres i tabela obejrzane jako obraz (polskie znaki, jednostki, okres w tytule).

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/raport-excel.py` | gdy trzeba oddać arkusz Excel z formatowaniem liczb, filtrem i formatowaniem warunkowym |
| `scripts/wykres.py` | gdy potrzebny jest wykres PNG/SVG do dokumentu; wzór polskich formatów osi w plotly |
| `scripts/tabela-html.py` | gdy wynik ma być tabelą HTML do maila, strony albo raportu |
| `references/pandas3-i-polskie-pliki.md` | gdy kod z internetu „nie działa” w pandas 3, przy polskich CSV i przy kwotach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-dane` · danaco-id-0198 · plik `SKILL.md`
