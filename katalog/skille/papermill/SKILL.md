---
name: papermill
description: "Wykonuje notatnik Jupyter .ipynb bez okna z parametrami wstrzykniętymi po komórce z tagiem parameters i zapisuje wynik jako nowy notatnik (papermill 2.7.0): -p, -r, -f parametry.yaml, wybór jądra -k, limit czasu komórki, plik wynikowy także po błędzie z zaznaczoną komórką i kodem 1, --prepare-only. Używaj zawsze, gdy ten sam notatnik ma dać raport dla wielu miesięcy, miast albo klientów, gdy trzeba wykonać notatnik od klienta w automacie z kontrolą błędu albo zostawić ślad użytych parametrów. Konwersję do HTML robi jupyter nbconvert, notatniki jako pliki .py marimo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0160
  program: papermill
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "2.7.0"
---

# papermill

Parametryzowane wykonanie notatników. Wejściowy `.ipynb` zostaje nietknięty; wynik to nowy notatnik
z wyjściami i komórką `injected-parameters` — śladem tego, z czym go wykonano.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `papermill` → nakładka na środowisko `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko` |
| wersja | `papermill --version` → `2.7.0` (nbclient 0.11.0, Python 3.13.15) |
| jądra | `python3` (to samo środowisko, **bez pandas, numpy, matplotlib**); jądro z bibliotekami danych zakłada `scripts/jadro-dane.sh` |
| kody wyjścia | 0 wykonano; 1 wyjątek w komórce albo przekroczony limit (plik wynikowy powstaje) |
| czas | 3–5 s na mały notatnik, głównie start jądra |

Kiedy co innego: konwersja do HTML i Markdown, czyszczenie wyników — `jupyter nbconvert`; nowy materiał
analityczny — skrypt `python-dane` albo notatnik `marimo` (plik `.py` bez ukrytego stanu); raport-dokument
z kodem — `quarto`.

## Przepisy

### Parametry i ślad w pliku wynikowym

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
papermill raport.ipynb ok.ipynb -p miasto Kraków -p prog 100 --no-progress-bar 2>/dev/null
grep -o 'Kraków: 4950' ok.ipynb | head -1
grep -c injected-parameters ok.ipynb
# oczekiwane: Kraków: 4950
# oczekiwane: 1
```

Komórka z tagiem `parameters` niesie wartości domyślne; papermill dopisuje za nią `injected-parameters`.
Bez tego tagu parametry trafiają na początek i wartości domyślne je nadpisują.

### Błąd w komórce: plik wynikowy z zaznaczoną komórką i kod 1

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
papermill raport.ipynb blad.ipynb -p prog -1 --no-progress-bar > log.txt 2>&1 || echo "kod=$?"
grep -o 'ZeroDivisionError' log.txt | head -1
grep -c papermill-error-cell-tag blad.ipynb
# oczekiwane: kod=1
# oczekiwane: ZeroDivisionError
# oczekiwane: 1
```

Komórka z błędem ma `metadata.papermill.status = "failed"`, kolejne `pending`. Oddaj ten plik do
diagnozy — `jupyter nbconvert --execute` przy wyjątku nie zapisuje nic.

### Limit czasu komórki

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
papermill raport.ipynb wolny.ipynb -p prog 3000 --execution-timeout 2 --no-progress-bar > log.txt 2>&1 || echo "kod=$?"
grep -o 'CellTimeoutError' log.txt | head -1
# limit: 120
# oczekiwane: kod=1
# oczekiwane: CellTimeoutError
```

### Typ parametru, plik YAML i przygotowanie bez wykonania

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.ipynb
printf 'miasto: Gdańsk\nprog: 10\n' > parametry.yaml
papermill raport.ipynb y.ipynb -f parametry.yaml --no-progress-bar 2>/dev/null && grep -o 'Gdańsk: 45' y.ipynb | head -1
papermill raport.ipynb r.ipynb -r miasto 2026 -p prog 5 --prepare-only 2>/dev/null
grep -o 'miasto = \\"2026\\"' r.ipynb
# oczekiwane: Gdańsk: 45
# oczekiwane: miasto = \"2026\"
```

`-p` zgaduje typ (`-p prog 100` to liczba, `-p miesiac 2026-09` bywa napisem albo liczbą), `-r` zawsze
daje tekst. `--prepare-only` wstawia parametry bez wykonania — do przeglądu.

### Jądro z pandas, polars i duckdb

```bash przepis
. $SKILL_DIR/scripts/jadro-dane.sh
python-notatniki -c 'import nbformat as n; nb=n.v4.new_notebook(); nb.cells=[n.v4.new_code_cell("import pandas, duckdb; print(\"pandas\", pandas.__version__)")]; n.write(nb,"pd.ipynb")'
papermill -k dane pd.ipynb pd-wynik.ipynb --no-progress-bar 2>/dev/null
grep -o 'pandas 3[0-9.]*' pd-wynik.ipynb | head -1
$SKILL_DIR/scripts/kolejnosc.py pd-wynik.ipynb
# oczekiwane: pandas 3
# oczekiwane: OK
```

Jądro `dane` to Python środowiska notatników z `PYTHONPATH` bibliotek `python-dane` (ten sam Python 3.13).
Kernelspec leży w katalogu roboczym (`JUPYTER_PATH`), nie w domu konta.

## Seria raportów

```bash
for m in Warszawa Kraków Gdańsk; do
  papermill raport.ipynb "raport-$m.ipynb" -p miasto "$m" --no-progress-bar || echo "błąd: $m"
done
```

Przy setkach wariantów koszt to start jądra na każdy plik — rozważ jeden notatnik z pętlą albo skrypt.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandas'` | jądro `python3` bez bibliotek danych | `. scripts/jadro-dane.sh` i `-k dane` |
| `No such kernel named …` | kernelspec poza `JUPYTER_PATH` | `jupyter kernelspec list`, ustaw `JUPYTER_PATH` |
| parametry ignorowane | brak tagu `parameters` | otaguj komórkę z przypisaniami |
| zadanie wisi | brak limitu | `--execution-timeout N` |
| ścieżki danych nie działają | ścieżki względne od katalogu bieżącego | `--cwd katalog_danych` |
| pasek postępu w logach | domyślny `--progress-bar` | `--no-progress-bar` |
| inne wyniki niż u klienta | ukryty stan po ręcznym wykonywaniu | wykonaj papermill od zera, sprawdź `scripts/kolejnosc.py` |

## Pliki paczki

- `scripts/notatnik-probny.py` — tworzy notatnik próbny z komórką `parameters` i komórką techniczną; do prób i przepisów.
- `scripts/jadro-dane.sh` — zakłada jądro `dane` z pandas, polars i duckdb; czytaj (`.`), gdy notatnik importuje biblioteki danych.
- `scripts/kolejnosc.py` — sprawdza, czy notatnik wykonano od zera w kolejności; uruchom przed oddaniem wyniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `papermill` · danaco-id-0160 · plik `SKILL.md`
