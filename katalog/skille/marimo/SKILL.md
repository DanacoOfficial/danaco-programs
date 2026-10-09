---
name: marimo
description: "marimo 0.25 — reaktywne notatniki Pythona zapisywane jako zwykłe pliki `.py`: zasady grafu zależności (jedna definicja nazwy, mutacje niewidoczne dla reaktywności, widżety `mo.ui`), kontrola `marimo check` (kod 1 przy błędach krytycznych, `--strict`, `--fix`), wykonanie jako skrypt, eksport HTML (kod 1, gdy komórki zawiodą), Markdown, skrypt i WASM, aplikacja `marimo run` na 127.0.0.1 ze zrzutem ekranu. Środowisko marimo NIE ma pandas ani numpy — sprawdzone podpięcie bibliotek `python-dane` przez PYTHONPATH. Sięgaj, gdy pada: marimo, notatnik reaktywny, notatnik jako plik py, aplikacja z notatnika, alternatywa dla Jupytera."
license: "marimo — Apache-2.0."
---

# marimo — reaktywne notatniki jako pliki `.py`

## 1. Do czego służy i kiedy sięgać

Notatnik marimo to moduł Pythona: każda komórka jest funkcją `@app.cell`, która deklaruje, czego
potrzebuje (argumenty) i co udostępnia (`return`). marimo buduje z tego graf i wykonuje komórki
w kolejności zależności; zmiana wartości odświeża wszystkie komórki zależne. Skutki: brak
ukrytego stanu, czytelne diffy w git, notatnik da się uruchomić jak skrypt albo jako aplikację WWW.

| Zadanie | Wybór |
|---|---|
| nowa analiza z narracją, która ma być powtarzalna i w git | **marimo** |
| istniejący `.ipynb` od klienta, raport wsadowy z parametrami | `python-notatniki` (papermill) |
| aplikacja z filtrami dla klienta | marimo (`run`) albo Streamlit (`python-analiza`) |
| raport statyczny bez Pythona po stronie odbiorcy | `marimo export html` / `html-wasm` |
| skrypt bez narracji | zwykły `.py` w `python-dane` |

## 2. Na serwerze (sprawdzone 02.10.2026)

- `marimo --version` → `0.25.0`; nakładka → `/danaco-nexus/danaco-programs/kod/marimo/srodowisko/bin/marimo`,
  Python 3.13.15.
- **Środowisko nie ma bibliotek danych**: pandas, polars, numpy, matplotlib, altair, duckdb,
  plotly, nbformat — brak. Notatnik z `import pandas` kończy się `ModuleNotFoundError`. Sprawdzone
  obejście (ten sam Python 3.13): biblioteki z `python-dane` przez `PYTHONPATH`:

```bash
export PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages
marimo export html analiza.py -o analiza.html       # pandas 3.0.5, polars, duckdb, matplotlib dostępne
```

- `marimo edit` wymaga przeglądarki u użytkownika — na serwerze pracuj na pliku `.py` i używaj
  `check`, `export`, `run`. Opcje globalne (`-y`, `-q`, `-d`) przed podkomendą: `marimo -y run …`.

## 3. Zasady reaktywności — co odróżnia działający notatnik

1. **Każda nazwa globalna definiowana w dokładnie jednej komórce.** Dwie komórki z `x = …`:
   `marimo check` → `critical[multiple-definitions]: Variable 'x' is defined in multiple cells`
   (kod 1), wykonanie → `MultipleDefinitionError … can't be run`. Zmienne robocze nazywaj z
   podkreśleniem (`_tmp`) — są lokalne dla komórki.
2. **Mutacje nie są śledzone.** `df["nowa"] = …` w innej komórce niż utworzenie `df` nie
   uruchomi ponownie komórek zależnych od `df`, a kolejność wykonania wobec innych komórek
   czytających `df` nie jest gwarantowana. Twórz nowe obiekty (`df2 = df.assign(nowa=…)`) albo
   mutuj w tej samej komórce, w której obiekt powstał.
3. **Widżety** (`mo.ui.slider`, `dropdown`, `table`, `text`) zwracaj z komórki i czytaj `.value`
   w innej komórce — zmiana widżetu przelicza tylko zależne komórki.
4. **Ciężkie obliczenia**: `@mo.cache` / `mo.persistent_cache`, a warunkowe zatrzymanie
   dalszych komórek: `mo.stop(warunek, mo.md("…"))`.
5. **Ostatnie wyrażenie komórki jest jej wynikiem** (tabela, wykres, `mo.md`) — jak w Jupyterze.

Szkielet (sprawdzony; uruchomiony jako aplikacja pokazał suwak „Próg kwoty” i tabelę 2 wierszy):

```python
import marimo
__generated_with = "0.25.0"
app = marimo.App(width="medium")

@app.cell
def _():
    import marimo as mo
    import pandas as pd
    return mo, pd

@app.cell
def _(mo):
    prog = mo.ui.slider(0, 100, value=20, label="Próg kwoty")
    prog
    return (prog,)

@app.cell
def _(pd):
    df = pd.DataFrame({"miasto": ["Łódź", "Kraków", "Gdańsk"], "kwota": [10, 50, 90]})
    return (df,)

@app.cell
def _(df, prog):
    wynik = df[df.kwota >= prog.value]
    wynik
    return (wynik,)

if __name__ == "__main__":
    app.run()
```

## 4. Przepisy (sprawdzone 02.10.2026)

### 4.1 Kontrola przed oddaniem

```bash
marimo check notatnik.py              # kod 1 przy błędach krytycznych (np. multiple-definitions)
marimo check --strict notatnik.py     # kod 1 także przy ostrzeżeniach
marimo check --fix notatnik.py        # poprawia formatowanie (np. brak __generated_with)
marimo check --format json notatnik.py
```

Sprawdzone: plik bez `__generated_with` → `warning[general-formatting]`, kod 0, ze `--strict` →
kod 1, po `--fix` czysto. W CI: `--strict`.

### 4.2 Wykonanie i raport HTML

```bash
python notatnik.py                    # interpreter środowiska marimo (+ PYTHONPATH z §2): wykonuje graf, kod 0/1
marimo export html notatnik.py -o raport.html          # wykonuje i zapisuje wyniki (26 KB)
marimo export html --no-include-code notatnik.py -o raport.html   # raport bez kodu dla odbiorcy
```

Sprawdzone: gdy komórka zawiedzie (brak pandas), eksport wypisuje `MarimoExceptionRaisedError: An
ancestor raised an exception (ModuleNotFoundError)` i `Error: Export was successful, but some cells
failed to execute.` — **kod wyjścia 1, ale plik HTML powstaje** (z błędami w treści). Zawsze
sprawdzaj kod wyjścia, nie samą obecność pliku. Polskie znaki są w HTML zapisane jako `ó`
(dane osadzone w JSON) — szukając tekstu w pliku, nie licz na dosłowne `Kraków`.

### 4.3 Inne formaty

```bash
marimo export script notatnik.py -o plaski.py      # komórki jako bloki "# %%" (format Jupytext)
marimo export md notatnik.py -o notatnik.md        # Markdown z blokami ```python {.marimo}
marimo convert notatnik.md -o odtworzony.py        # z powrotem do marimo (także z .ipynb i .py)
marimo export html-wasm notatnik.py -o katalog     # statyczna strona z Pythonem w przeglądarce (Pyodide)
marimo export session notatnik.py                  # zrzut wyników do __marimo__/session/ (bez -o)
marimo export ipynb notatnik.py -o n.ipynb         # NIE działa: „nbformat is required”
```

`html-wasm` nie potrzebuje serwera Pythona, ale pakiety muszą być dostępne w Pyodide (pandas tak,
biblioteki z rozszerzeniami C spoza Pyodide — nie); pierwsze ładowanie pobiera środowisko
w przeglądarce odbiorcy. `.ipynb` potrzebny klientowi: `export md` + `jupytext`/ręcznie, albo
pracuj od początku w `python-notatniki`.

### 4.4 Aplikacja i zrzut ekranu

```bash
PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages \
  nohup marimo run notatnik.py --headless --host 127.0.0.1 --port 17080 > run.log 2>&1 &
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:17080/      # 200
```

`run` pokazuje wyniki i widżety bez kodu. Zrzut: WebdriverIO `remote()` jak w skillu
`python-analiza` §4.3 — ale treść marimo leży w Shadow DOM, więc warunek
`document.body.innerText.includes('…')` nigdy się nie spełnia (sprawdzone: przekroczenie 30 s).
Czekaj na element selektorem `>>>` (przebija Shadow DOM): `await b.$('>>>td').waitForExist()` —
sprawdzone: komórki tabeli `Kraków | 50 | Gdańsk | 90` po 1,6 s; zrzut pokazał suwak i tabelę
„2 rows, 2 columns”. Zatrzymanie: PID z `ss -ltnp | /usr/bin/grep :17080`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandas'` | środowisko marimo bez bibliotek danych | `PYTHONPATH` z §2 |
| `MultipleDefinitionError` / `critical[multiple-definitions]` | ta sama nazwa w dwóch komórkach | jedna definicja; zmienne robocze `_nazwa` |
| komórki nie przeliczają się po zmianie danych | mutacja obiektu w innej komórce | nowy obiekt zamiast mutacji |
| eksport „udany”, a w HTML tracebacki | komórki zawiodły, kod 1 | sprawdzaj kod wyjścia |
| `error: unexpected argument '-y' found` | opcja globalna po podkomendzie | `marimo -y run …` |
| `nbformat is required to convert … to ipynb` | brak pakietu | `export md`/`script` |
| `export session -o …` → nieznany argument | składnia pozycyjna | `marimo export session plik.py` |
| zrzut aplikacji pusty / czekanie w nieskończoność | Shadow DOM | selektor `>>>` lub stały czas |

## 6. Weryfikacja przed oddaniem

- [ ] `marimo check --strict` → kod 0.
- [ ] `marimo export html` → kod 0; raport obejrzany (bez tracebacków).
- [ ] Brak mutacji obiektów między komórkami; widżety mają sensowne wartości domyślne.
- [ ] Wymagane biblioteki opisane (PYTHONPATH albo docelowe środowisko odbiorcy).
- [ ] Proces `marimo run` zatrzymany.

## 7. Łączenie z innymi programami

- `python-dane` — biblioteki (§2) i logika wydzielona do modułów.
- `python-notatniki` — gdy wymagany jest format `.ipynb` i papermill.
- `python-analiza` — Streamlit jako alternatywa aplikacji; wzorzec zrzutu ekranu.
- `weasyprint` — PDF z raportu HTML (`--no-include-code`).
