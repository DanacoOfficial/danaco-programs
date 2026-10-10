---
name: jupyter
description: "Polecenie jupyter środowiska notatników (jupyter_core 5.9.1, nbconvert 7.17.1, nbformat 5.11.1, JupyterLab 4.6.4): konwersja notatnika .ipynb do HTML z kodem albo bez kodu (--no-input), z usunięciem komórek po tagach, do Markdown i skryptu .py, wykonanie bez okna (nbconvert --execute, jupyter execute), czyszczenie wyników przed commitem, lista jąder, JupyterLab na żądanie. Używaj zawsze, gdy z notatnika ma powstać raport HTML dla odbiorcy, gdy trzeba wykonać albo wyczyścić .ipynb lub sprawdzić dostępne jądra. Wykonanie z parametrami i plikiem wynikowym po błędzie to papermill, PDF z HTML robi weasyprint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0147
  program: jupyter
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "jupyter_core 5.9.1, nbconvert 7.17.1, JupyterLab 4.6.4"
---

# jupyter

Konwersja i wykonanie notatników bez okna. `jupyter nbconvert` konwertuje wyniki zapisane w pliku —
żeby raport miał świeże wyniki, konwertuj plik wynikowy `papermill` albo dodaj `--execute`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jupyter` → nakładka na środowisko `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko` |
| wersje | `jupyter --version`: IPython 9.17.1, ipykernel 7.3.0, jupyter_core 5.9.1, nbclient 0.11.0, nbconvert 7.17.1, nbformat 5.11.1, jupyterlab 4.6.4; `notebook` i `ipywidgets` nie są zainstalowane |
| jądra | `python3` (bez pandas, numpy, matplotlib); jądro `dane` z bibliotekami `python-dane` zakłada `scripts/jadro-dane.sh` |
| nie działa | `--to pdf` (brak xelatex), `--to webpdf` (brak Playwright) |
| konfiguracja | nakładka ustawia `IPYTHONDIR` i `JUPYTER_CONFIG_DIR` w katalogu konta, bo dom jest zamknięty do zapisu |

Kiedy co innego: wykonanie z parametrami, seria raportów, plik wynikowy po błędzie — `papermill`;
notatnik jako plik `.py` bez ukrytego stanu — `marimo`; PDF — HTML i `weasyprint`; DOCX — `pandoc`.

## Przepisy

### Raport HTML z kodem i bez kodu

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
jupyter nbconvert --to notebook --execute raport.ipynb --output wynik 2>/dev/null
jupyter nbconvert --to html wynik.ipynb --output pelny 2>/dev/null
jupyter nbconvert --to html --no-input wynik.ipynb --output bez-kodu 2>/dev/null
grep -c 'kontrola techniczna' pelny.html bez-kodu.html
grep -o 'Łódź: 4950' bez-kodu.html | head -1
# oczekiwane: pelny.html:1
# oczekiwane: bez-kodu.html:0
# oczekiwane: Łódź: 4950
```

HTML ma osadzone style i obrazy (około 280 kB, plik samowystarczalny).

### Usunięcie komórek technicznych po tagach

```bash przepis
# opcja-spoza-pomocy: --TagRemovePreprocessor.enabled — jupyter nbconvert --help-all
# opcja-spoza-pomocy: --TagRemovePreprocessor.remove_cell_tags — jupyter nbconvert --help-all
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
jupyter nbconvert --to notebook --execute raport.ipynb --output wynik 2>/dev/null
jupyter nbconvert --to html wynik.ipynb --output bez-tech --TagRemovePreprocessor.enabled=True \
  --TagRemovePreprocessor.remove_cell_tags ukryj 2>/dev/null
grep -c 'kontrola techniczna' bez-tech.html || true
# oczekiwane: 0
```

Inne tagi: `remove_input_tags` (ukryj kod, zostaw wynik), `remove_all_outputs_tags`. Komórkę
`injected-parameters` z `papermill` usuwa się tak samo.

### Wykonanie z błędem: brak pliku albo kod 0

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
sed 's/prog = 100/prog = -1/' raport.ipynb > zly.ipynb
jupyter nbconvert --to notebook --execute zly.ipynb --output a 2>/dev/null || echo "kod=$?"
test -e a.ipynb || echo brak-pliku
jupyter nbconvert --to notebook --execute --allow-errors zly.ipynb --output b 2>/dev/null && echo "kod=0"
grep -c ZeroDivisionError b.ipynb
# oczekiwane: kod=1
# oczekiwane: brak-pliku
# oczekiwane: kod=0
# oczekiwane: 3
```

Bez `--allow-errors` wyjątek kończy się kodem 1 i niczego nie zapisuje; z `--allow-errors` kod jest 0
mimo błędu w wyniku. W automatach używaj `papermill`.

### Czyszczenie wyników, skrypt i Markdown

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
jupyter nbconvert --to notebook --execute raport.ipynb --output wynik 2>/dev/null
cp wynik.ipynb czysty.ipynb
jupyter nbconvert --clear-output --inplace czysty.ipynb 2>/dev/null
grep -c '"execution_count": null' czysty.ipynb
jupyter nbconvert --to script wynik.ipynb 2>/dev/null && head -1 wynik.py
jupyter nbconvert --to markdown wynik.ipynb 2>/dev/null && grep -c 'Łódź: 4950' wynik.md
# oczekiwane: 4
# oczekiwane: #!/usr/bin/env python
# oczekiwane: 1
```

W repozytorium trzymaj notatniki bez wyników — wyniki to artefakt wykonania.

### Jądra i PDF

```bash przepis
. $SKILL_DIR/scripts/jadro-dane.sh
jupyter kernelspec list
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
{ jupyter nbconvert --to pdf raport.ipynb 2>&1 || true; } | grep -o 'xelatex not found' | head -1
# oczekiwane: dane
# oczekiwane: python3
# oczekiwane: xelatex not found
```

## JupyterLab dla użytkownika

```bash
jupyter lab --no-browser --ip=127.0.0.1 --port=24888 > lab.log 2>&1 &
```

Tylko na wyraźne żądanie, w tle, na wolnym porcie powyżej 20000 z adresem 127.0.0.1 (dostęp przez
tunel SSH), z tokenem z dziennika; po pracy zatrzymaj proces.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandas'` | jądro `python3` bez bibliotek danych | `. scripts/jadro-dane.sh`, `--ExecutePreprocessor.kernel_name=dane` |
| raport ze starymi wynikami | konwersja bez wykonania | konwertuj plik wynikowy `papermill` albo `--execute` |
| brak pliku po `--execute` | wyjątek w komórce | `papermill` albo `--allow-errors` z kontrolą treści |
| automat „przeszedł”, a w raporcie traceback | `--allow-errors` daje kod 0 | `papermill`, kod wyjścia |
| `OSError: xelatex not found` | `--to pdf` wymaga LaTeX | HTML i `weasyprint` |
| `Kernel is running over TCP without encryption` przy `jupyter execute` | ostrzeżenie jądra | nieszkodliwe przy pracy lokalnej |
| ogromne różnice w git | wyniki i obrazy w `.ipynb` | `--clear-output --inplace` |

## Pliki paczki

- `scripts/notatnik-probny.py` — tworzy notatnik próbny (parametry, komórka techniczna z tagiem `ukryj`); do prób konwersji.
- `scripts/jadro-dane.sh` — zakłada jądro `dane` z pandas, polars i duckdb i ustawia `JUPYTER_PATH`; czytaj (`.`), gdy notatnik importuje biblioteki danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jupyter` · danaco-id-0147 · plik `SKILL.md`
