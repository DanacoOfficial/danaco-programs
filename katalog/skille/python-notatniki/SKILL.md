---
name: python-notatniki
description: "Python 3.13.15 środowiska notatników Jupyter (ipykernel 7.3.0, nbformat 5.11.1, nbconvert 7.17.1, nbclient 0.11.0, papermill 2.7.0, JupyterLab 4.6.4, PyYAML) wywoływany poleceniem python-notatniki: budowa i edycja plików .ipynb w kodzie (nbformat), walidacja struktury, wykonanie modułów -m papermill i -m nbconvert, kontrola kolejności wykonania, jądro z bibliotekami danych. Używaj zawsze, gdy trzeba programowo utworzyć, przerobić albo sprawdzić notatnik, dopisać tagi komórek, wydobyć wyniki z .ipynb albo uruchomić narzędzia Jupytera z własnego skryptu. Gotowe polecenia to jupyter i papermill; analizy danych bez notatnika robi python-dane."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0200
  program: python-notatniki
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "Python 3.13.15"
---

# python-notatniki

Interpreter środowiska notatników. Służy do pracy **na plikach** `.ipynb` z kodu: tworzenie, tagowanie,
walidacja, odczyt wyników. Do samego wykonania i konwersji są gotowe polecenia `papermill` i `jupyter`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-notatniki` → `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko/bin/python` (nakładka ustawia `IPYTHONDIR` i `JUPYTER_CONFIG_DIR` w katalogu konta) |
| Python | 3.13.15 |
| pakiety | ipykernel 7.3.0, ipython 9.17.1, jupyterlab 4.6.4, nbclient 0.11.0, nbconvert 7.17.1, nbformat 5.11.1, papermill 2.7.0, pyyaml 6.0.3 (95 pakietów razem) |
| brak | pandas, numpy, matplotlib — `ModuleNotFoundError`; biblioteki danych daje jądro `dane` (`scripts/jadro-dane.sh`) |
| jądro | `python3` to ten sam interpreter |

Kiedy co innego: wykonanie z parametrami — `papermill`; konwersja do HTML, Markdown, czyszczenie —
`jupyter nbconvert`; analiza danych w skrypcie — `python-dane`; notatnik reaktywny jako plik `.py` — `marimo`.

## Przepisy

### Notatnik zbudowany w kodzie i sprawdzony

```bash przepis
# opcja-spoza-pomocy: --no-progress-bar — papermill --help (moduł -m papermill)
python-notatniki - <<'PY'
import nbformat as nbf
nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
kom = nbf.v4.new_code_cell("prog = 10")
kom.metadata["tags"] = ["parameters"]
nb.cells = [nbf.v4.new_markdown_cell("# Raport"), kom, nbf.v4.new_code_cell("print(sum(range(prog)))")]
nbf.validate(nb)
nbf.write(nb, "nowy.ipynb")
print("zapisano", len(nb.cells), "komórki")
PY
python-notatniki -m papermill nowy.ipynb wynik.ipynb -p prog 5 --no-progress-bar 2>/dev/null && grep -c '"10\\n"' wynik.ipynb
# oczekiwane: zapisano 3 komórki
# oczekiwane: 1
```

Bez `kernelspec` w metadanych papermill kończy się błędem `No kernel name found in notebook`, a samo
`-k python3` daje `No language found` — ustaw metadane jak wyżej albo podaj `-k python3 -l python`. `nbformat.v4.new_*_cell` nadaje komórkom pole `id`; ręcznie składany JSON bez `id` daje ostrzeżenie
`MissingIDFieldWarning`, które usuwa `nbformat.validator.normalize`.

### Wyniki wyciągnięte z wykonanego notatnika

```bash przepis
# opcja-spoza-pomocy: --no-progress-bar — papermill --help (moduł -m papermill)
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
python-notatniki -m papermill raport.ipynb ok.ipynb -p miasto Opole --no-progress-bar 2>/dev/null
python-notatniki - <<'PY'
import nbformat
nb = nbformat.read("ok.ipynb", as_version=4)
for c in nb.cells:
    for w in c.get("outputs", []):
        if w.get("output_type") == "stream":
            print(w["text"].strip())
PY
$SKILL_DIR/scripts/kolejnosc.py ok.ipynb
# oczekiwane: Opole: 4950
# oczekiwane: OK
```

### Tag dodany wielu komórkom naraz

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
python-notatniki - <<'PY'
import nbformat
nb = nbformat.read("raport.ipynb", as_version=4)
for c in nb.cells:
    if c.cell_type == "code" and "import time" in c.source:
        c.metadata.setdefault("tags", []).append("ukryj")
nbformat.write(nb, "raport.ipynb")
print(sum("ukryj" in c.metadata.get("tags", []) for c in nb.cells), "komórki z tagiem ukryj")
PY
# oczekiwane: 2 komórki z tagiem ukryj
```

Tagi sterują papermill (`parameters`) i usuwaniem komórek w `jupyter nbconvert` (`TagRemovePreprocessor`).

### Brak pandas i jądro z bibliotekami danych

```bash przepis
python-notatniki -c 'import pandas' 2>&1 | tail -1 || true
. $SKILL_DIR/scripts/jadro-dane.sh
python-notatniki -m jupyter kernelspec list | grep -o '^ *dane'
# oczekiwane: No module named 'pandas'
# oczekiwane: dane
```

Jądro `dane` uruchamia ten sam Python z `PYTHONPATH` bibliotek środowiska `python-dane` (oba mają
Python 3.13), więc notatnik z `import pandas` wykonasz przez `papermill -k dane`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: pandas` w skrypcie | to środowisko nie ma bibliotek danych | analiza w `python-dane`; w notatniku jądro `dane` |
| `No kernel name found in notebook and no override provided` | brak `kernelspec` w metadanych | `nb.metadata["kernelspec"]` albo `-k python3 -l python` |
| `MissingIDFieldWarning` | komórki bez pola `id` | buduj komórki przez `nbformat.v4.new_*_cell` |
| `nbformat.write` niszczy plik klienta | zapis w miejscu | pisz do nowego pliku, oryginał zostaw |
| ostrzeżenie o `~/.ipython` | wywołanie interpretera z pominięciem nakładki | używaj `python-notatniki`, nie pełnej ścieżki do `bin/python` |
| różne wyniki przy kolejnych uruchomieniach | ukryty stan, ręczna kolejność | `scripts/kolejnosc.py`, wykonanie od zera przez `papermill` |

## Pliki paczki

- `scripts/notatnik-probny.py` — tworzy notatnik próbny z komórką `parameters` i komórką techniczną; do prób.
- `scripts/kolejnosc.py` — sprawdza, czy notatnik wykonano od zera w kolejności; uruchom przed oddaniem wyniku.
- `scripts/jadro-dane.sh` — zakłada jądro `dane` z pandas, polars i duckdb; czytaj (`.`), gdy notatnik potrzebuje bibliotek danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-notatniki` · danaco-id-0200 · plik `SKILL.md`
