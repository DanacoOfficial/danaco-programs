# python-analiza — pełna lista pakietów, ściąga Streamlit, parametry ProfileReport

Materiał uzupełniający do `SKILL.md`. Zweryfikowane na ns341156 28.09.2026 (Python 3.13.15).

## Pełna lista pakietów zainstalowanych w środowisku (wersje z `*.dist-info`)

```
altair 6.3.0                 jinja2 3.1.6                  pydantic 2.13.5
annotated_types 0.8.0        joblib 1.6.0                  pydantic_core 2.46.5
anyio 4.15.1                 jsonschema 4.26.0             pydeck 0.9.3
attrs 26.1.0                 jsonschema_specifications      pyparsing 3.3.3
certifi 2026.7.22            kiwisolver 1.5.1              python_dateutil 2.9.0
charset_normalizer 3.5.1     llvmlite 0.45.1               python_multipart 0.0.32
click 8.5.0                  markupsafe 3.0.3              pytz 2026.4
cloudpickle 3.1.2            matplotlib 3.10.0             pywavelets 1.10.0
contourpy 1.4.0              minify_html 0.18.1            pyyaml 6.0.3
cycler 0.12.1                multimethod 1.12              referencing 0.37.0
dacite 1.9.2                 narwhals 2.26.0               requests 2.34.2
fg_data_profiling 4.20.0     networkx 3.7                  rpds_py 2026.6.3
filetype 1.2.0               numba 0.62.1                  scipy 1.16.3
fonttools 4.66.0             numpy 2.3.5                   seaborn 0.13.2
formulaic 1.2.2              packaging 26.3                shapely 2.1.2
h11 0.16.0                   pandas 2.3.3                  six 1.17.0
httptools 0.8.0              patsy 1.0.3                   starlette 1.7.0
idna 3.20                    phik 0.12.5                   statsmodels 0.15.0
ImageHash 4.3.2               pillow 12.3.0                 streamlit 1.64.0
interface_meta 2.0.1         protobuf 7.36.2               toml 0.10.2
                              puremagic 2.2.0                tqdm 4.70.1
                                                              typeguard 4.6.0
                                                              typing_extensions 4.16.0
                                                              typing_inspection 0.4.4
                                                              tzdata 2026.4
                                                              urllib3 2.8.0
                                                              uvicorn 0.54.0
                                                              visions 0.8.1
                                                              watchdog 6.0.0
                                                              websockets 16.1.1
                                                              wordcloud 1.9.6
                                                              wrapt 2.5.0
                                                              ydata_profiling 4.18.4 (alias przestarzały)
```

**Czego tu NIE MA** (typowe pytanie przy planowaniu zadania): `plotly`, `dash`, `bokeh`, `pip`,
`scikit-learn`, `torch`/`tensorflow`, `duckdb`, `openpyxl` (do `.xlsx` użyj `pandas.read_excel`, które
wymaga silnika — sprawdź dostępność przed założeniem, że wczytanie XLSX zadziała; CSV jest bezpiecznym
wyborem formatu wejściowego w tym środowisku).

## Rozszerzona ściąga komponentów Streamlit

| Komponent | Działanie |
|---|---|
| `st.set_page_config(page_title=, layout="wide"/"centered")` | ustawienia strony — wywołaj jako pierwsze polecenie skryptu |
| `st.title(tekst)` / `st.header` / `st.subheader` | nagłówki różnej wielkości |
| `st.write(cokolwiek)` | uniwersalne wyświetlenie (tekst, DataFrame, wykres — rozpoznaje typ) |
| `st.dataframe(df)` | interaktywna tabela (sortowanie, przewijanie) |
| `st.table(df)` | statyczna tabela (bez interakcji) |
| `st.bar_chart(df)` / `st.line_chart(df)` / `st.area_chart(df)` | wykresy wbudowane na silniku `altair`, indeks `DataFrame` jako oś X |
| `st.pyplot(fig)` | dowolny wykres `matplotlib`/`seaborn` — pełna kontrola, gdy wbudowane wykresy nie wystarczą |
| `st.metric(etykieta, wartosc, delta=None)` | pojedyncza duża liczba z opcjonalną zmianą względem poprzedniej |
| `st.selectbox`/`st.multiselect`/`st.slider`/`st.text_input` | kontrolki wejścia użytkownika (wymagają żywej sesji przeglądarki, żeby coś zrobić) |
| `st.columns(n)` | układ w kolumnach obok siebie |
| `st.sidebar` | panel boczny na filtry/nawigację |
| `st.cache_data` (dekorator) | pamięć podręczna wyniku funkcji (np. wczytania dużego CSV) między przeładowaniami |

## Pełniejszy przegląd parametrów `ProfileReport`

```python
from data_profiling import ProfileReport

profil = ProfileReport(
    df,
    title="Nazwa raportu",
    minimal=False,              # True = pomija cięższe analizy, patrz SKILL.md przepis 4
    explorative=True,           # pełny zestaw analiz (domyślnie True dla minimal=False)
    progress_bar=False,         # WYŁĄCZ w zadaniach agenta — patrz SKILL.md sekcja 6
    samples={"head": 5, "tail": 5},   # ile przykładowych wierszy pokazać (None = pomiń sekcję)
    correlations={
        "pearson": {"calculate": True},
        "spearman": {"calculate": False},
    },
    missing_diagrams={"bar": True, "matrix": True, "heatmap": False},
    duplicates={"head": 10},    # None = wyłącz wykrywanie duplikatów
    interactions={"continuous": True},  # wykresy punktowe par zmiennych liczbowych
)
profil.to_file("raport.html")
# albo:
dane_json = profil.to_json()      # string JSON z pełną treścią raportu do dalszego przetwarzania
```

Dla kolumn tekstowych o wysokiej kardynalności (np. adresy e-mail, identyfikatory losowe) rozważ
jawne oznaczenie typu jako `visions`-owy `Unsupported`/`Text`, żeby raport nie próbował liczyć dla
nich korelacji/rozkładów, które i tak nic nie wniosą — w praktyce prostsze jest po prostu usunięcie
takich kolumn z `df` przed profilowaniem, jeśli nie są analitycznie istotne.

## Zweryfikowane liczby z testów (16 wierszy, 6 kolumn: tekst/kategoria/liczba/data/ocena z brakami)

| Wariant | Czas | Rozmiar pliku HTML |
|---|---|---|
| `explorative=True` (pełny) | 4 s | 863 741 znaków |
| `minimal=True` | 3 s | 931 629 znaków (większy — boilerplate dominuje przy tak małej próbce) |

Na realnych zbiorach klienta (setki/tysiące wierszy, kilkanaście+ kolumn) spodziewaj się odwrotnej
zależności rozmiaru (pełny > minimalny) oraz zauważalnie większej różnicy czasu, bo koszt korelacji i
interakcji rośnie z kwadratem liczby kolumn liczbowych.
