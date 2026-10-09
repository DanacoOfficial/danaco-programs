---
name: python-notatniki
description: "Notatniki Jupyter bez okna (`jupyter`, `papermill`, `python-notatniki`: nbconvert 7.17, nbformat 5.11, papermill 2.7, JupyterLab 4.6, IPython 9.17): wykonanie notatnika od zera, parametryzacja i raporty wsadowe, konwersja do HTML (z kodem, bez kodu, bez komórek technicznych po tagach), PDF przez weasyprint, czyszczenie wyników przed commitem. Uczy powtarzalności (kontrola kolejności wykonania, ukryty stan), obsługi błędów i limitów czasu papermill (plik wynikowy z zaznaczoną komórką błędu, kod 1) oraz podpięcia jądra z bibliotekami `python-dane` (pandas, polars, duckdb) — samo środowisko notatników nie ma pandas. Sięgaj, gdy pada: notatnik Jupyter, ipynb, papermill, nbconvert, raport z notatnika, wykonaj notatnik, parametry notatnika."
license: "Jupyter (nbconvert, nbformat, jupyter_core, ipykernel, JupyterLab) — BSD-3-Clause; papermill — BSD-3-Clause."
---

# python-notatniki — Jupyter i papermill bez okna

## 1. Do czego służy i kiedy sięgać

| Zadanie | Wybór |
|---|---|
| wykonać istniejący `.ipynb` (np. od klienta) i oddać wynik | `papermill` / `jupyter nbconvert --execute` |
| ten sam raport dla wielu wariantów (miasto, miesiąc, klient) | `papermill -p …` w pętli |
| raport HTML/PDF z notatnika | `nbconvert --to html [--no-input]`, potem `weasyprint` |
| nowy materiał analityczny tworzony przez agenta | zwykły skrypt `python-dane` albo `marimo` (notatnik jako plik `.py`, reaktywny) |
| aplikacja interaktywna | `python-analiza` (Streamlit) |

Notatnik jest dobry jako **dokument z wynikami** (kod + wykresy + komentarz). Słaby jako
program: ukryty stan, kolejność wykonania, trudne przeglądy różnic. Logikę wielokrotnego użytku
trzymaj w modułach `.py`, notatnik niech ją wywołuje.

## 2. Na serwerze (sprawdzone 02.10.2026)

- `jupyter --version`: jupyter_core 5.9.1, nbconvert 7.17.1, nbformat 5.11.1, IPython 9.17.1,
  JupyterLab 4.6.4; `papermill --version` 2.7.0 (nbclient 0.11.0); Python 3.13.15.
- Jedno jądro: `python3` → `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko`. **To środowisko
  nie ma pandas, numpy, matplotlib** (`ModuleNotFoundError: No module named 'pandas'`), a
  `python-dane` nie ma `ipykernel` — notatnik analityczny potrzebuje jądra z §4.1.
- `--to pdf` nie działa (`OSError: xelatex not found on PATH`), `--to webpdf` też nie
  (`Playwright is not installed`) — PDF przez HTML + `weasyprint` (§4.5).

## 3. Co odróżnia wiarygodny notatnik

1. **Wykonany od zera, w kolejności**: liczniki wykonania `1, 2, 3…` bez luk i powtórzeń. Wynik
   z ręcznie klikanego notatnika z licznikami `[7, 3, 3]` może zależeć od komórek, które już nie
   istnieją (ukryty stan).
2. **Parametry w jednej komórce z tagiem `parameters`**, żadnych ścieżek i wartości zaszytych
   w dalszych komórkach.
3. **Deterministyczny**: ziarno losowania, stałe dane wejściowe (ścieżka w parametrze), wersje
   bibliotek wypisane w pierwszej komórce.
4. **Raport dla odbiorcy bez kodu technicznego** (`--no-input` albo usuwanie komórek po tagach),
   z tekstem interpretacji w komórkach Markdown.
5. **W repozytorium bez wyników** (`--clear-output`) — wyniki to artefakt wykonania, nie źródło.

## 4. Przepisy (sprawdzone 02.10.2026)

Notatnik próbny `raport.ipynb`: komórka `parameters` (`miasto = 'Łódź'`, `prog = 100`),
obliczenie, komórka techniczna z tagiem `ukryj` (dzieli przez zero, gdy `prog < 0`),
`time.sleep(prog/1000)`.

### 4.1 Jądro z bibliotekami danych

```bash
NB=/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko/bin/python
mkdir -p jp/kernels/dane
cat > jp/kernels/dane/kernel.json <<EOF
{"argv": ["$NB", "-m", "ipykernel_launcher", "-f", "{connection_file}"],
 "display_name": "Python 3 (dane: pandas, polars, duckdb)", "language": "python",
 "env": {"PYTHONPATH": "/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages"}}
EOF
export JUPYTER_PATH=$PWD/jp
jupyter kernelspec list                   # dane …/jp/kernels/dane ; python3 …
papermill -k dane analiza.ipynb wynik.ipynb
```

Sprawdzone: komórka `import pandas, polars, duckdb` wypisała `3.0.5 1.44.2 1.5.5` (2,4 s). Działa,
bo oba środowiska mają ten sam Python 3.13.15. Notatnik może też wskazać jądro w metadanych
(`"kernelspec": {"name": "dane"}`) — wtedy `-k` niepotrzebne. Kernelspec trzymaj w katalogu
roboczym (`JUPYTER_PATH`), nie w domu konta.

### 4.2 Wykonanie z parametrami

```bash
papermill raport.ipynb ok.ipynb -p miasto Kraków -p prog 100     # Kraków: 4950
papermill raport.ipynb wynik.ipynb -f parametry.yaml              # wiele parametrów z pliku
for m in Warszawa Kraków Gdańsk; do papermill raport.ipynb "raport_$m.ipynb" -p miasto "$m"; done
```

papermill dopisuje po komórce `parameters` komórkę `injected-parameters` z użytymi wartościami
(ślad audytowy w pliku wynikowym), wejściowego pliku nie zmienia, a typ wartości `-p` zgaduje
(`-p prog 100` → int; tekst wymuszony: `-r nazwa wartość`). Czas małego notatnika: 2–4 s, głównie
start jądra — przy setkach wariantów rozważ jeden notatnik z pętlą lub skrypt.

### 4.3 Błąd i limit czasu

```bash
papermill raport.ipynb blad.ipynb -p prog -1           # kod wyjścia 1, ZeroDivisionError
papermill raport.ipynb wolny.ipynb -p prog 3000 --execution-timeout 2   # kod 1, CellTimeoutError
```

Sprawdzone: **plik wynikowy powstaje mimo błędu** (6 015 B): na górze komórka Markdown z tagiem
`papermill-error-cell-tag` i odnośnikiem, komórka z błędem ma `metadata.papermill.status =
"failed"` i wyjście `ZeroDivisionError`, kolejne — `pending`. To odróżnia papermill od
`jupyter nbconvert --execute`, które przy wyjątku kończy się kodem 1 **bez** pliku wynikowego
(sprawdzone: brak `ae3.ipynb`), a z `--allow-errors` wykonuje do końca i kończy się **kodem 0**
mimo `ZeroDivisionError` i `ValueError` w wynikach — błąd łatwo przeoczyć. `papermill --prepare-only`
wstawia parametry bez wykonywania (do przeglądu lub wykonania innym narzędziem).
W automatyzacji: papermill, sprawdzaj kod wyjścia, a przy porażce oddaj plik wynikowy do diagnozy.

### 4.4 Raport HTML dla odbiorcy

```bash
jupyter nbconvert --to html ok.ipynb --output pelny.html          # 282 KB, kod widoczny
jupyter nbconvert --to html --no-input ok.ipynb --output bez_kodu.html   # 278 KB, tylko wyniki i Markdown
jupyter nbconvert --to html ok.ipynb --output bez_tech.html \
  --TagRemovePreprocessor.enabled=True \
  --TagRemovePreprocessor.remove_cell_tags ukryj \
  --TagRemovePreprocessor.remove_cell_tags injected-parameters        # wybrane komórki usunięte
```

Sprawdzone `grep`: w `bez_kodu.html` brak kodu `suma = sum…` i komentarza technicznego; w
`bez_tech.html` kod obliczenia jest, komórki `ukryj` nie ma. Inne tagi: `remove_input_tags`
(ukryj kod, zostaw wynik), `remove_all_outputs_tags`. Obrazy są osadzone w HTML (plik
samowystarczalny). Konwersja bez `--execute` używa wyników zapisanych w pliku — konwertuj plik
wynikowy papermill, nie źródło.

### 4.5 PDF

```bash
weasyprint bez_kodu.html raport.pdf          # 0,5 s, 7 KB; pdftotext: „Raport sprzedaży / Kraków: 4950”
```

### 4.6 Powtarzalność: kontrola kolejności wykonania

```python
# kolejnosc.py — kod 0: notatnik wykonany od zera; kod 1: niepewny stan
import sys, nbformat
nb = nbformat.read(sys.argv[1], as_version=4)
n = [c.execution_count for c in nb.cells if c.cell_type == 'code' and c.source.strip()]
ok = n == list(range(1, len(n) + 1))
print('kolejność wykonania:', n, '→', 'OK' if ok else 'NIEPEWNY STAN: wykonaj od nowa')
sys.exit(0 if ok else 1)
```

Sprawdzone: plik z papermill → `[1, 2, 3, 4, 5] OK`; ten sam po ręcznej zmianie liczników →
`[7, 3, 3, 4, 5] NIEPEWNY STAN`, kod 1. Notatnik od klienta z nieciągłymi licznikami najpierw
wykonaj od nowa, dopiero potem ufaj jego wynikom.

### 4.7 Czyszczenie przed zapisem w repozytorium

```bash
jupyter nbconvert --clear-output --inplace analiza.ipynb     # outputs 0, execution_count None
```

Usuwa wyniki i liczniki (5 135 B → 4 696 B na próbce; przy wykresach różnica to megabajty).
Metadane `papermill` zostają — przy potrzebie usuń je w skrypcie `nbformat`
(`nb.metadata.pop('papermill', None)`).

### 4.8 Konwersja do skryptu i Markdown

```bash
jupyter nbconvert --to script analiza.ipynb       # analiza.py — sam kod (Markdown jako komentarze)
jupyter nbconvert --to markdown ok.ipynb          # do dokumentacji; wyniki tekstowe jako bloki
```

Skrypt z notatnika to dobry punkt startu do przeniesienia logiki do modułu.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandas'` w notatniku | jądro `python3` bez bibliotek danych | jądro `dane` (§4.1) |
| `No such kernel named …` | brak kernelspec w `JUPYTER_PATH` | `jupyter kernelspec list`, ustaw `JUPYTER_PATH` |
| `OSError: xelatex not found` | `--to pdf` wymaga LaTeX | HTML + `weasyprint` |
| `Playwright is not installed` | `--to webpdf` | jak wyżej |
| brak pliku wynikowego po błędzie | `nbconvert --execute` bez `--allow-errors` | papermill (zapisuje wynik z błędem) |
| automat „przeszedł”, a w raporcie traceback | `--allow-errors` (kod 0) | papermill, kontrola kodu wyjścia |
| zadanie wisi na jednej komórce | brak limitu | `--execution-timeout N` |
| parametry nie działają | brak tagu `parameters` | otaguj komórkę z przypisaniami |
| inne wyniki niż u klienta | ukryty stan, inna kolejność | §4.6, wykonanie od zera |
| ogromne diffy w git | wyniki i obrazy w `.ipynb` | `--clear-output` przed commitem |

## 6. Weryfikacja przed oddaniem

- [ ] Notatnik wykonany od zera (papermill), `kolejnosc.py` → OK, kod wyjścia 0.
- [ ] Parametry użyte w tym przebiegu widoczne w komórce `injected-parameters`.
- [ ] Raport HTML/PDF bez komórek technicznych, z interpretacją w Markdown; obejrzany.
- [ ] Źródło w repozytorium bez wyników; jądro i wersje bibliotek opisane.

## 7. Łączenie z innymi programami

- `python-dane` — biblioteki dla jądra (§4.1) i skrypty wydzielone z notatnika.
- `marimo` — notatniki reaktywne jako pliki `.py` (bez ukrytego stanu); `marimo convert` z `.ipynb`.
- `weasyprint` — PDF z HTML; `pandoc` — Markdown z notatnika do DOCX.
- `watchexec` — ponowne wykonanie raportu po zmianie danych wejściowych.
