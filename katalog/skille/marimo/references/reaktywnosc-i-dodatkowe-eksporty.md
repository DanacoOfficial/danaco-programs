# Dowód reaktywności (DAG, nie kolejność w pliku) i pozostałe formaty eksportu

Uzupełnienie do `marimo/SKILL.md`. Testy w `marimo/proby/`.

## Dowód: marimo wykonuje komórki wg grafu zależności, nie wg kolejności w pliku

Plik testowy z **celowo odwróconą** kolejnością — komórka zależna zapisana **przed** komórką, od
której zależy:

```python
import marimo
app = marimo.App()

@app.cell
def __(suma):
    wynik_koncowy = suma * 2
    print("Wynik koncowy (komorka NAPISANA JAKO PIERWSZA w pliku):", wynik_koncowy)
    return (wynik_koncowy,)

@app.cell
def __():
    x = 5
    y = 10
    suma = x + y
    print("Suma (komorka NAPISANA JAKO DRUGA w pliku):", suma)
    return (suma, x, y)

if __name__ == "__main__":
    app.run()
```

```
$ marimo export html odwrocona_kolejnosc.py -o odwrocona.html
```

**Wynik potwierdzony testem:** raport wykonania osadzony w HTML pokazuje **poprawne wartości**:
`Suma (komorka NAPISANA JAKO DRUGA w pliku): 15` i `Wynik koncowy (komorka NAPISANA JAKO PIERWSZA
w pliku): 30`. To jest rozstrzygający dowód reaktywności oparty na **poprawności wyniku**, nie na
kolejności logów (kolejność w surowym JSON-ie raportu odzwierciedla kolejność deklaracji komórek w
pliku, nie kolejność faktycznego wykonania — nie należy jej mylić z dowodem czasowym): gdyby marimo
wykonywało komórki liniowo, w kolejności zapisu w pliku, pierwsza komórka (`wynik_koncowy = suma *
2`) rzuciłaby błąd `NameError: name 'suma' is not defined`, bo `suma` powstaje dopiero w drugiej,
niżej położonej komórce. Skoro wynik `30` (`= 15 * 2`) obliczył się poprawnie, `marimo`
**musiało** najpierw wykonać komórkę definiującą `suma`, mimo że w pliku jest zapisana niżej —
kolejność wykonania wynika z **grafu zależności zadeklarowanego argumentami funkcji** (`def
__(suma):`), nie z położenia tekstu w pliku.

**Praktyczna konsekwencja:** w notatniku marimo kolejność komórek w pliku (i w edytorze) jest
kwestią **czytelności dla człowieka**, nie kolejnością wykonania — dwóch autorów może swobodnie
przestawiać komórki wizualnie bez ryzyka zmiany wyniku, dopóki deklaracje zależności (argumenty
funkcji) pozostają spójne z faktycznym użyciem zmiennych w ciele komórki.

## Uruchamianie pliku notatnika bezpośrednio przez `python3` (bez `marimo`)

```
$ python3 odwrocona_kolejnosc.py
Traceback (most recent call last):
  File "odwrocona_kolejnosc.py", line 1, in <module>
    import marimo
ModuleNotFoundError: No module named 'marimo'
```
**Potwierdzona testem pułapka:** mimo że plik notatnika to "zwykły Python" (sekcja 1 głównego
skilla) i zawiera `if __name__ == "__main__": app.run()`, uruchomienie go **systemowym** `python3`
(bez pakietu `marimo` zainstalowanego w tym interpreterze) kończy się `ModuleNotFoundError` — plik
jest importowalny/uruchamialny jako zwykły skrypt Pythona **tylko** w interpreterze, który ma
zainstalowany pakiet `marimo` (czyli tym z `/danaco-nexus/danaco-programs/bin/marimo`, albo dowolnym innym
środowiskiem, do którego `marimo` zostało dodane jako zależność projektu). Nie zakładaj, że
„notatnik to zwykły plik .py" oznacza brak zależności w ogóle — oznacza brak **formatu** JSON,
zależność od samego pakietu `marimo` pozostaje.

## `export thumbnail` i `export pdf`: ten sam wzorzec pozycyjny co `export session`

```
$ marimo export thumbnail notatnik.py -o miniatura.png
error: unexpected argument '-o' found
Usage: marimo export thumbnail [OPTIONS] NAME [ARGS]...
```
**Potwierdzona testem pułapka, ten sam wzorzec co `export session` (SKILL.md, przepis 9):**
`export thumbnail` **też** przyjmuje nazwę wyjściową jako argument **pozycyjny** `NAME`, nie flagę
`-o` — spójny, powtarzalny wzorzec w tej wersji CLI: podkomendy `export`, które **wykonują**
notatnik i generują artefakt poboczny (sesja, miniatura), różnią się składnią od podkomend, które
tylko **transformują tekst** (`script`, `md`, `html`, `html-wasm` — wszystkie poprawnie przyjmują
`-o`).

```
$ marimo export pdf notatnik.py -o notatnik.pdf
Error: nbformat is required...
  Tip: Install with:
    python -m pip install nbformat nbconvert
  Tip: Alternative:
    marimo export pdf notatnik.py --output notatnik.pdf --sandbox
  Requires uv.
```
**Potwierdzona testem pułapka:** `export pdf` dzieli tę samą zależność brakującą co `export ipynb`
(SKILL.md, przepis 7) — wymaga **dodatkowo** `nbconvert` obok `nbformat`, obu nieobecnych w tym
środowisku. Narzędzie samo sugeruje obejście: `--sandbox` (uruchomienie w izolowanym środowisku
`uv` z automatycznie doinstalowanymi zależnościami z metadanych notatnika) — nie testowane w tej
partii (wymagałoby dostępu do sieci/rejestru pakietów PyPI dla `uv`, poza zakresem weryfikacji
offline tego środowiska serwerowego). W praktyce na tym serwerze: generuj `export html` (SKILL.md
przepis 5) i konwertuj do PDF przez `weasyprint`/`libreoffice --headless --convert-to pdf`
(inne skille tego rejestru) jako potwierdzony działający łańcuch zamienny.

## Zbiorcze zestawienie: co wymaga dodatkowych pakietów w tym środowisku

| Podkomenda | Status w tym środowisku | Brakująca zależność |
|---|---|---|
| `export script` | działa | — |
| `export md` | działa | — |
| `export html` | działa | — |
| `export html-wasm` | działa | — |
| `export session` | działa (składnia pozycyjna) | — |
| `export ipynb` | **nie działa** | `nbformat` |
| `export pdf` | **nie działa** | `nbformat` + `nbconvert` (albo `--sandbox`+`uv`+sieć) |
| `export thumbnail` | składnia potwierdzona (pozycyjna), pełne wykonanie nie testowane dalej | — |
| `convert` (z `.md`) | działa | — |
| `convert` (z `.ipynb`) | zależne pośrednio od `nbformat` przy tworzeniu źródła | `nbformat` |
| `check` | działa | — |
| `run --headless` | działa | — |
| `env` | działa | — |
