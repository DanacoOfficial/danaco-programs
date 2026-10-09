---
name: python-analiza
description: "Środowisko `python-analiza` (Python 3.13, pandas 2.3, data_profiling 4.20, Streamlit 1.64, seaborn, altair, statsmodels): automatyczny profil zbioru danych (EDA) w HTML/JSON i proste aplikacje danych w Streamlit. Uczy czytać alerty profilu i zamieniać je na decyzje (stała kolumna, duplikaty, korelacja 1:1, braki, nadmiar zer, niezrównoważenie), budować aplikację z cache i filtrami, testować ją bez przeglądarki (AppTest), robić prawdziwy zrzut ekranu (WebdriverIO, nie chrome --screenshot) i bezpiecznie ją uruchamiać. Sięgaj, gdy pada: profil danych, EDA, raport eksploracyjny, ydata-profiling, pandas-profiling, Streamlit, dashboard w Pythonie, aplikacja z danymi dla klienta."
license: "data_profiling (fg-data-profiling) — MIT; Streamlit — Apache-2.0; pandas, seaborn, statsmodels — BSD-3-Clause; altair — BSD-3-Clause."
---

# python-analiza — profil danych (EDA) i aplikacje Streamlit

## 1. Do czego służy i kiedy sięgać

| Zadanie | Wybór |
|---|---|
| pierwsze rozpoznanie nieznanego zbioru: typy, braki, rozkłady, korelacje, duplikaty | **`data_profiling`** (ten skill) |
| interaktywna aplikacja z filtrami dla klienta, prosty dashboard | **Streamlit** (ten skill) |
| raport statyczny WWW z SQL i Markdown | `raporty-danych-statyczne` (Evidence, Observable) |
| analiza i raporty xlsx/PNG w kodzie | `python-dane` (pandas 3, polars, duckdb) |
| pulpity BI dla wielu użytkowników bez kodu | `metabase` |
| wnioskowanie statystyczne | `rscript` |

## 2. Na serwerze (sprawdzone 02.10.2026)

```bash
python-analiza skrypt.py      # /danaco-nexus/danaco-programs/kod/python-analiza/srodowisko/bin/python
streamlit run app.py …        # ten sam interpreter
python-analiza -c "import data_profiling, pandas, streamlit; print(data_profiling.__version__, pandas.__version__, streamlit.__version__)"
# 4.20.0 2.3.3 1.64.0
```

- Środowisko jest zamknięte: brak `pip` (`No module named pip`); dostępne m.in. pandas **2.3.3**
  (nie 3.x jak w `python-dane` — inny dtype tekstu i zachowanie przypisań), numpy, matplotlib,
  seaborn, altair, scipy, statsmodels, pydeck; **brak plotly**.
- `import data_profiling` (nowa nazwa); `import ydata_profiling` działa, ale wypisuje
  `DeprecationWarning`. Pełna lista pakietów i API: `references/pakiety-i-api.md`.
- Gotowce: `scripts/profil_csv.py` (raport z CSV), `scripts/app_demo.py` (aplikacja).

## 3. Profil danych: od alertów do decyzji

### 3.1 Generowanie

```python
import json, pandas as pd
from data_profiling import ProfileReport
df = pd.read_csv('sklep.csv')                       # 20 300 wierszy, 10 kolumn z celowymi wadami
p = ProfileReport(df, title='Sklep — profil', minimal=False, progress_bar=False)
p.to_file('profil.html')
j = json.loads(p.to_json())
print(*j['alerts'], sep='\n')
print(j['table']['n_duplicates'], j['table']['p_cells_missing'])
```

| Wariant (20 300 × 10) | Czas | Plik HTML |
|---|---|---|
| `minimal=True` | 1,7 s | 1,18 MB |
| pełny | 3,6 s | 3,13 MB |

`progress_bar=False` nie wycisza całego `tqdm` — kilka linii postępu i tak trafia na stderr;
w skryptach przekieruj stderr do pliku. Do PDF: `weasyprint profil.html profil.pdf` (ostrzeżenia
CSS są kosmetyczne; sprawdź rozmiar wyniku). Dla zbiorów > 100 tys. wierszy lub > 50 kolumn
zacznij od `minimal=True` albo próbki `df.sample(50_000, random_state=1)` — raport jest wskazówką,
nie ostatecznym wynikiem.

### 3.2 Alerty i co z nimi zrobić (sprawdzone na danych z celowymi wadami)

| Alert z raportu | Znaczenie | Decyzja |
|---|---|---|
| `[kraj] has a constant value` | kolumna nie niesie informacji | usuń z analizy; sprawdź, czy filtr eksportu nie obciął danych |
| `Dataset has 300 (1.5%) duplicate rows` | zdublowane wiersze (np. dwa eksporty) | ustal klucz; `drop_duplicates()` i podaj liczbę w raporcie |
| `[cena] is highly overall correlated with [cena_brutto]` | jedna kolumna wylicza drugą | zostaw jedną; w modelach regresji obie naraz = współliniowość |
| `[wiek] 3085 (15.2%) missing values` | braki | sprawdź, czy losowe (porównaj grupy z brakiem i bez), opisz; nie uzupełniaj średnią bez uzasadnienia |
| `[rabat] has 18359 (90.4%) zeros` | zera dominują | to raczej „brak rabatu” niż wartość ciągła — analizuj osobno udział i wysokość rabatu |
| `[ilosc] has 2742 (13.5%) zeros` | zamówienia z zerową ilością | błąd danych czy anulacje? — wyjaśnij przed sumowaniem |
| `[zwrot] is highly imbalanced (0.80)` | klasa rzadka (3%) | do modeli: miary dla klasy rzadkiej, nie sama dokładność |
| `[id] is uniformly distributed` | identyfikator | wyklucz z analizy statystycznej |

Alerty, których profil **nie** zgłosi, a trzeba je sprawdzić: daty w przyszłości/sprzed startu
firmy, ujemne ceny, waluty pomieszane w jednej kolumnie, kody pocztowe jako liczby (utrata zera
wiodącego), wartości „b.d.”/„-” jako tekst w kolumnie liczbowej.

Wynik profilu dla klienta: krótkie streszczenie (5–10 punktów: co jest w danych, jakie wady, co
z nimi zrobiono) + plik HTML jako załącznik, nie sam HTML.

## 4. Streamlit: aplikacja danych

### 4.1 Szkielet dobrej aplikacji

```python
import pandas as pd, streamlit as st
st.set_page_config(page_title='Sprzedaż', layout='wide')

@st.cache_data                       # bez tego CSV czytany przy KAŻDEJ zmianie widżetu
def wczytaj(sciezka: str) -> pd.DataFrame:
    return pd.read_csv(sciezka)

df = wczytaj('sklep.csv').drop_duplicates()
miasta = st.multiselect('Miasta', sorted(df['miasto'].unique()), default=['Warszawa', 'Kraków'])
min_cena = st.slider('Cena minimalna', 0, 500, 0)
f = df[df['miasto'].isin(miasta) & (df['cena'] >= min_cena)]
c1, c2 = st.columns(2)
c1.metric('Zamówień', f'{len(f):,}'.replace(',', ' '))
c2.metric('Przychód netto', f'{(f.cena * f.ilosc).sum():,.0f} zł'.replace(',', ' '))
st.bar_chart(f.groupby('miasto')['cena'].sum())
if f.empty:
    st.warning('Brak danych dla wybranych filtrów')
```

Model działania: **cały skrypt wykonuje się od nowa przy każdej zmianie widżetu**. Stąd:
`@st.cache_data` na wczytywaniu i ciężkich obliczeniach (wynik kopiowany — bezpieczny),
`@st.cache_resource` na połączeniach i modelach (współdzielone), `st.session_state` na stan
między przebiegami, `st.form` gdy kilka pól ma zatwierdzać się jednym przyciskiem. Puste wyniki
filtrów obsłuż komunikatem — inaczej wykres i metryki pokazują mylące zera.

`st.bar_chart` formatuje osie po angielsku (`800,000`) — w aplikacji dla klienta użyj
`st.altair_chart` z `alt.Axis(format=…)` albo `st.pyplot` z formatowaniem z `python-dane` §5.4.

### 4.2 Test aplikacji bez przeglądarki (AppTest)

```python
from streamlit.testing.v1 import AppTest
at = AppTest.from_file('app.py', default_timeout=30).run()
assert not at.exception
print([(m.label, m.value) for m in at.metric])        # Zamówień 15 977 | Przychód netto 2 394 531 zł
at.slider[0].set_value(400).run()                     # Zamówień 95 | 107 998 zł
at.multiselect[0].set_value([]).run()
print([w.value for w in at.warning])                  # ['Brak danych dla wybranych filtrów']
```

Cały test: 0,96 s. To najpewniejszy sposób sprawdzenia logiki aplikacji (filtry, przypadki
brzegowe, wyjątki) — nie wymaga serwera ani portu. Uruchamiaj go przy każdej zmianie `app.py`.

### 4.3 Uruchomienie i zrzut ekranu

```bash
nohup streamlit run app.py --server.port 17070 --server.address 127.0.0.1 --server.headless true \
  --browser.gatherUsageStats false --server.fileWatcherType none > st.log 2>&1 &
curl -s http://127.0.0.1:17070/_stcore/health          # ok (po ok. 1 s)
```

`--server.headless true` wyłącza pytanie o e-mail przy pierwszym uruchomieniu (inaczej proces
czeka); `--server.address 127.0.0.1` — tylko lokalnie. Zatrzymanie: PID z
`ss -ltnp | /usr/bin/grep :17070` → `kill PID` (nie `pkill -f`).

**Zrzut ekranu**: `chrome --headless=new --screenshot --virtual-time-budget=8000 …` kończy się
(1,8 s), ale zapisuje **szkielet ładowania** (szare prostokąty) — Streamlit dociąga treść przez
WebSocket. Działa przeglądarka sterowana z czekaniem na element (sprawdzone):

```js
// zrzut.js — uruchom: env -u DISPLAY NODE_PATH=/danaco-nexus/danaco-programs/web/webdriverio/srodowisko/node_modules node zrzut.js URL PLIK
const { remote } = require('webdriverio');
const CHROME = require('child_process').execSync('readlink -f /danaco-nexus/danaco-programs/bin/chrome').toString().trim();
(async () => {
  const b = await remote({ logLevel: 'warn', capabilities: { browserName: 'chrome',
    'goog:chromeOptions': { binary: CHROME, args: ['--headless=new', '--no-sandbox', '--window-size=1280,900'] },
    'wdio:chromedriverOptions': { binary: '/danaco-nexus/danaco-programs/web/webdriverio/program/chromedriver' } } });
  try {
    await b.url(process.argv[2]);
    await b.$('[data-testid="stMetricValue"]').waitForDisplayed({ timeout: 20000 });
    await b.pause(500);                                  // dorysowanie wykresu
    await b.saveScreenshot(process.argv[3]);
  } finally { await b.deleteSession(); }
})();
```

Wynik: zrzut po 1,7 s z metrykami `15 977` i `2 394 531 zł`, filtrami i wykresem. Czekaj na
element, który pojawia się na końcu renderowania (metryka, tabela `stDataFrame`), nie na stały czas.

### 4.4 Wdrożenie dla klienta

- Dostawa: `app.py` + `requirements.txt` (wersje z `python-analiza -m pip` niedostępne — wypisz
  `streamlit==1.64.0`, `pandas==2.3.3` ręcznie) + instrukcja `streamlit run app.py`.
- Stała usługa: za `caddy` (HTTPS), `--server.address 127.0.0.1`, `--server.enableXsrfProtection
  true` (domyślnie), uwierzytelnienie przed aplikacją (Streamlit sam nie ma logowania), dane
  wrażliwe nie w repozytorium (`st.secrets` z pliku `.streamlit/secrets.toml` poza kontrolą wersji).
- Duże dane: agregacja w `duckdb` przed wysłaniem do przeglądarki — `st.dataframe` z milionem
  wierszy zawiesza kartę.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No module named pip` / brak biblioteki (plotly) | środowisko zamknięte | wykresy altair/matplotlib; inne środowisko |
| `DeprecationWarning: import ydata_profiling is deprecated` | stara nazwa modułu | `import data_profiling` |
| linie `0%| …` w logu mimo `progress_bar=False` | `tqdm` w częściach renderowania | stderr do pliku |
| raport bardzo wolny / ogromny | dużo kolumn, korelacje | `minimal=True`, próbka, `correlations=None` |
| `streamlit run` wisi przy pierwszym starcie | pytanie o e-mail | `--server.headless true` |
| aplikacja wolna przy każdym kliknięciu | brak cache, ponowne wczytywanie | `@st.cache_data` |
| zrzut ekranu pokazuje szare prostokąty | treść przychodzi po WebSocket | WebdriverIO z czekaniem (§4.3) |
| liczby na osiach po angielsku | format Vega w `st.bar_chart` | altair z formatem / matplotlib |
| metryki „0” bez komentarza | filtr wyciął wszystko | obsługa `f.empty` |
| port widoczny z sieci | brak `--server.address` | `127.0.0.1` |

## 6. Weryfikacja przed oddaniem

- [ ] Profil: alerty przeczytane, każda decyzja (usunięcie, deduplikacja, opis braków) zapisana.
- [ ] Aplikacja: test AppTest przechodzi (start, filtr skrajny, pusty wynik), brak `at.exception`.
- [ ] Zrzut ekranu obejrzany; polskie formaty liczb; brak danych wrażliwych na ekranie.
- [ ] Proces Streamlit zatrzymany, port wolny.

## 7. Łączenie z innymi programami

- `python-dane` / `duckdb` — przygotowanie i agregacja danych przed profilem i aplikacją.
- `wdio` — zrzuty i testy klikane aplikacji (§4.3); `regresja-wizualna-obrazow` — porównanie zrzutów wersji.
- `weasyprint` — PDF z raportu profilu; `caddy` — HTTPS przed aplikacją.
- `rscript` — testy statystyczne hipotez, które profil podsunął (np. różnica między miastami).
