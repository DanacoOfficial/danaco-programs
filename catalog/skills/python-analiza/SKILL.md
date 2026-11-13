---
name: python-analiza
description: "Python 3.13 środowiska analiza (`python-analiza`) z data_profiling 4.20 (następca ydata-profiling) na pandas 2.3: automatyczny profil zbioru danych w HTML i JSON — typy, braki, rozkłady, korelacje, duplikaty i alerty. Używaj, gdy trzeba szybko rozpoznać nieznany plik CSV od klienta przed analizą, gdy pada „profil danych”, „EDA”, „raport eksploracyjny”, „ydata-profiling”, „pandas-profiling”, „sprawdź jakość danych”. Uczy zamieniać alerty profilu na decyzje (stała kolumna, duplikaty, korelacja 1:1, braki, nadmiar zer, rzadka klasa). Do zwykłej analizy, raportów Excel, wykresów i Streamlit używaj python-dane — to samo i więcej na pandas 3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (python-analiza); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0197
  program: python-analiza
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, data_profiling 4.20.0, pandas 2.3.3"
---

# python-analiza

Osobne środowisko Pythona istniejące z jednego powodu: `data_profiling` (pakiet
`fg-data-profiling`, następca `ydata-profiling`) wymaga `pandas<3`, a główne środowisko
`python-dane` ma pandas 3. Do wszystkiego poza profilem zbioru używaj `python-dane`.

## 1. Kiedy python-analiza, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| pierwsze rozpoznanie nieznanego zbioru: typy, braki, rozkłady, korelacje, duplikaty | `python-analiza` (ten skill) |
| czyszczenie, złączenia, raporty Excel, wykresy, modele | `python-dane` |
| aplikacja z filtrami | `streamlit` (działa na środowisku python-dane) |
| statystyka z interpretacją (testy, przedziały ufności) | `Rscript` albo statsmodels w `python-dane` |
| szybkie statystyki kolumn CSV w powłoce | `qsv stats` |

## 2. Na serwerze (sprawdzone 10.10.2026)

- Nakładka `python-analiza` → `/danaco-nexus/danaco-programs/code/python-analiza/srodowisko/bin/python`, Python 3.13.15.
- Pakiety: data_profiling 4.20.0, pandas **2.3.3**, numpy 2.3.5, scipy 1.16.3, matplotlib 3.10.0,
  seaborn 0.13.2, altair 6.3.0, statsmodels 0.15.0, phik 0.12.5, numba 0.62.1, Streamlit 1.64.0.
  Brak `pip`, plotly, scikit-learn, duckdb, openpyxl i xlsxwriter (są w `python-dane`).
- `import data_profiling` to nazwa aktualna; `import ydata_profiling` działa, ale wypisuje
  `DeprecationWarning` i nie dostaje poprawek.
- Polecenie `streamlit` od 10.10.2026 działa na środowisku `python-dane`; Streamlit w tym
  środowisku zostaje tylko jako zależność.

## 3. Różnice pandas 2.3 wobec python-dane

Kod przenoszony między środowiskami zachowuje się inaczej:

| Zachowanie | python-analiza (pandas 2.3) | python-dane (pandas 3) |
|---|---|---|
| dtype kolumny tekstowej | `object` | `str` |
| `df[warunek]['kol'] = x` | `SettingWithCopyWarning`, dane bez zmian | `ChainedAssignmentError`, dane bez zmian |
| copy-on-write | wyłączone | zawsze włączone |

Przygotowanie danych rób w `python-dane`, zapisuj Parquet albo CSV, a tu tylko profiluj.

## 4. Profil: od alertów do decyzji

Profil to wskazówka, nie wynik. Każdy alert zamień na decyzję zapisaną w raporcie:

| Alert | Znaczenie | Decyzja |
|---|---|---|
| `[kraj] has a constant value` | kolumna nie niesie informacji | usuń z analizy; sprawdź, czy eksport nie obciął danych |
| `Dataset has 300 (1.5%) duplicate rows` | zdublowane wiersze, np. dwa eksporty | ustal klucz, `drop_duplicates()`, podaj liczbę |
| `[cena] is highly overall correlated with [cena_brutto]` | jedna kolumna wylicza drugą | zostaw jedną; obie w regresji to współliniowość |
| `[wiek] 3005 (14.8%) missing values` | braki | sprawdź, czy losowe; opisz; nie uzupełniaj średnią bez uzasadnienia |
| `[rabat] has 18279 (90.0%) zeros` | zero znaczy „brak rabatu” | analizuj osobno udział i wysokość rabatu |
| `[ilosc] has 4656 (22.9%) zeros` | zamówienia z zerową ilością | błąd danych czy anulacje? wyjaśnij przed sumowaniem |
| `[zwrot] is highly imbalanced (0.80…)` | klasa rzadka | w modelach miary dla klasy rzadkiej, nie sama dokładność |
| `[id] is uniformly distributed` | identyfikator | wyklucz ze statystyk |

Profil nie zgłosi: dat w przyszłości, ujemnych cen, pomieszanych walut, kodów pocztowych
wczytanych jako liczby (utrata zera wiodącego), „b.d.” jako tekstu w kolumnie liczbowej. Te
sprawdź sam. Klientowi oddaj 5–10 punktów streszczenia z decyzjami i plik HTML jako załącznik.

## 5. Przepisy

### Przepis 1: wersje i nazwa modułu

```bash przepis
python-analiza -c 'import data_profiling, pandas; print("data_profiling", data_profiling.__version__, "pandas", pandas.__version__)'
# oczekiwane: data_profiling 4.20.0 pandas 2.3.3
```

### Przepis 2: pełny profil zbioru z wadami i odczyt alertów

`scripts/dane-z-wadami.py` tworzy powtarzalny zbiór 20 300 × 9 z celowymi wadami,
`scripts/profil-csv.py` zapisuje HTML, JSON i wypisuje alerty.

```bash przepis
python-analiza "$SKILL_DIR/scripts/dane-z-wadami.py" sklep.csv
python-analiza "$SKILL_DIR/scripts/profil-csv.py" sklep.csv profil.html 2>/dev/null
test -s profil.html && test -s profil.json && echo pliki-gotowe
# oczekiwane: duplikaty=300
# oczekiwane: alert: [kraj] has a constant value
# oczekiwane: alert: [cena] is highly overall correlated with [cena_brutto]
# oczekiwane: pliki-gotowe
# limit: 300
```

Czas: około 17 s, z czego większość to import (numba, phik); plik HTML około 2,7 MB.

### Przepis 3: profil minimalny dla dużych zbiorów

```bash przepis
python-analiza "$SKILL_DIR/scripts/dane-z-wadami.py" duzy.csv 50000
python-analiza "$SKILL_DIR/scripts/profil-csv.py" duzy.csv duzy.html --minimalny 2>/dev/null
# opcja-spoza-pomocy: --minimalny — opcja skryptu scripts/profil-csv.py
# oczekiwane: tryb=minimalny
# oczekiwane: duplikaty=nie-liczono
# limit: 300
```

`--minimalny` pomija korelacje, interakcje i liczenie duplikatów (klucz `n_duplicates` znika
z JSON — duplikaty policz wtedy sam: `df.duplicated().sum()`); plik HTML jest około trzy razy mniejszy. Przy ponad
100 tys. wierszy albo 50 kolumnach zacznij od trybu minimalnego albo próbki
`df.sample(50_000, random_state=1)`.

### Przepis 4: alerty z JSON bez otwierania HTML

```bash przepis
python-analiza "$SKILL_DIR/scripts/dane-z-wadami.py" s.csv 3000
python-analiza "$SKILL_DIR/scripts/profil-csv.py" s.csv p.html --minimalny >/dev/null 2>&1
# opcja-spoza-pomocy: --minimalny — opcja skryptu scripts/profil-csv.py
python-analiza -c "
import json; d = json.load(open('p.json'))
print('braki wiek:', d['variables']['wiek']['n_missing'], 'typ ceny:', d['variables']['cena']['type'])"
# oczekiwane: typ ceny: Numeric
# limit: 300
```

JSON ma klucze `table` (cały zbiór), `variables` (kolumny), `alerts`; używaj go, gdy decyzje
podejmuje skrypt albo agent, a HTML zostaw dla człowieka.

### Przepis 5: różnica zachowania pandas 2.3

```bash przepis
python-analiza -c "
import pandas as pd
df = pd.DataFrame({'a': [1, 2], 'b': ['x', 'y']})
print('dtype', df['b'].dtype)" 2>&1
# oczekiwane: dtype object
```

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DeprecationWarning: import ydata_profiling is deprecated` | stara nazwa modułu | `import data_profiling` |
| linie `0%|…` w logu mimo `progress_bar=False` | tqdm w częściach renderowania | stderr do pliku albo `2>/dev/null` |
| profil bardzo wolny, HTML ogromny | dużo kolumn, korelacje | `minimal=True`, próbka |
| `No module named 'plotly'` / `'sklearn'` / `'duckdb'` | to środowisko ma tylko profilowanie | `python-dane` |
| kod działa tu, a w python-dane nie (lub odwrotnie) | pandas 2.3 kontra 3 | tabela w rozdziale „Różnice pandas 2.3 wobec python-dane” |
| `pd.read_excel` zgłasza brak openpyxl | brak silnika Excela | konwersja do CSV w `python-dane` |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/profil-csv.py` | gdy trzeba profilu HTML i JSON z pliku CSV z wypisaniem alertów |
| `scripts/dane-z-wadami.py` | gdy trzeba sprawdzić profil albo pokazać klientowi, co profil wykrywa |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-analiza` · danaco-id-0197 · plik `SKILL.md`
