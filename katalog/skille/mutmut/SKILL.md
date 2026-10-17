---
name: mutmut
description: "Testy mutacyjne Pythona (mutmut 3.8.0): mutuje kod źródłowy (liczby, operatory, porównania, wartości domyślne), dla każdego mutanta uruchamia pytest i pokazuje, które zmiany testy przeoczyły; mutmut results, show z diffem mutanta, export-cicd-stats z liczbami do CI, konfiguracja [tool.mutmut] w pyproject.toml. Używaj zawsze, gdy pytanie brzmi: czy testy Pythona coś naprawdę sprawdzają, pokrycie wysokie, a błędy przechodzą, przeżyłe mutanty, wzmocnij testy krytycznej logiki (kwoty, rabaty, uprawnienia), także gdy użytkownik nie wymienia mutmut."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie mutmut; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1039
  program: mutmut
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "3.8.0"
---

# mutmut

mutmut kopiuje projekt do katalogu `mutants/`, wstawia do funkcji przełączane mutacje i uruchamia
pytest dla każdej z nich. Mutant **killed** = testy zauważyły zmianę; **survived** = taka pomyłka
przeszłaby niezauważona; **not checked** = żaden test nie wykonał tego kodu (zwykle błąd
konfiguracji).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mutmut` → `/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin/mutmut` |
| wersja | mutmut 3.8.0, pytest 9.1.1, Python 3.13.15 (środowisko `python-jakosc`) |
| zależności projektu | muszą być w tym środowisku albo w `PYTHONPATH`; środowisko jest tylko do odczytu |
| zapis | `mutants/` w katalogu projektu (kopia, wyniki, `mutmut-stats.json`) |
| kod `run` | 0 po przebiegu, także gdy mutanty przeżyły; 1 gdy nic nie zostało sprawdzone |

Postęp `run` jest rysowany emoji i znakami sterującymi — do logu kieruj wyjście, a wyniki czytaj
przez `mutmut results` albo `export-cicd-stats`.

## Konfiguracja (pyproject.toml)

```toml
[tool.mutmut]
source_paths = ["src/"]          # co mutować; zastępuje przestarzałe paths_to_mutate

[tool.pytest.ini_options]
pythonpath = ["src"]             # konfiguracja pytest MUSI być w pyproject.toml
```

mutmut kopiuje do `mutants/` tylko część plików — `pytest.ini` się tam nie dostaje, więc ustawienia
z niego znikają i każdy mutant kończy jako „not checked”.

## Polecenia

| Polecenie | Znaczenie |
|---|---|
| `mutmut run [--max-children N]` | przebieg; N równoległych procesów (na serwerze 4) |
| `mutmut results` | lista przeżyłych (domyślnie bez zabitych) |
| `mutmut show NAZWA` | diff mutanta, np. `kalk.x_rabat__mutmut_5` |
| `mutmut export-cicd-stats` | `mutants/mutmut-cicd-stats.json`: killed, survived, total, no_tests, timeout… |
| `mutmut tests-for-mutant NAZWA` | które testy pokrywają mutanta |
| `mutmut apply NAZWA` | wprowadza mutanta do kodu (tylko w kopii roboczej, do analizy) |
| `mutmut print-time-estimates` | szacunek czasu na mutanta |
| `mutmut browse` | interfejs tekstowy (interaktywny — nie dla agenta) |

## Przepisy

`scripts/projekt-probny.sh` zakłada projekt `src/kalk` z `rabat(kwota_gr, staly)` i słabymi
testami (`> 0`, brak stałego klienta). `--mocne-testy` dodaje dokładne wartości i granice.

### Słabe testy: 8 z 14 mutantów przeżywa

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj > /dev/null && cd proj
nice -n 10 mutmut run --max-children 4 > przebieg.log 2>&1
mutmut export-cicd-stats > /dev/null
python3 -I -c 'import json; d=json.load(open("mutants/mutmut-cicd-stats.json")); print("zabite", d["killed"], "przezyly", d["survived"], "razem", d["total"])'
mutmut results | head -1
# oczekiwane: zabite 6 przezyly 8 razem 14
# oczekiwane: kalk.x_rabat__mutmut_
# limit: 300
```

### Co dokładnie przeżyło

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj > /dev/null && cd proj
nice -n 10 mutmut run --max-children 4 > /dev/null 2>&1
mutmut show kalk.x_rabat__mutmut_5 | grep '^[-+] '
# oczekiwane: -    proc = 5 if kwota_gr >= 100_000 else 0
# oczekiwane: +    proc = 6 if kwota_gr >= 100_000 else 0
# limit: 300
```

5% → 6% przeżyło, bo test sprawdza tylko „> 0”. Dopisz asercję na dokładnej kwocie.

### Dokładne asercje i granice: wszystkie zabite

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj --mocne-testy > /dev/null && cd proj
nice -n 10 mutmut run --max-children 4 > /dev/null 2>&1
mutmut export-cicd-stats > /dev/null
python3 -I -c 'import json; d=json.load(open("mutants/mutmut-cicd-stats.json")); print("zabite", d["killed"], "przezyly", d["survived"])'
# oczekiwane: zabite 14 przezyly 0
# limit: 300
```

Uwaga na `//` → `/`: `200_000 * 5 / 100 == 10_000` także w Pythonie (10000.0 == 10000), więc ten
mutant zabija dopiero kwota niepodzielna, np. `rabat(1_999, staly=True) == 39`.

### Pułapka: konfiguracja pytest w pytest.ini

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj --pytest-ini > /dev/null && cd proj
kod=0; nice -n 10 mutmut run --max-children 4 > przebieg.log 2>&1 || kod=$?
echo "kod=$kod"; mutmut results 2>/dev/null | grep -c 'not checked'
# oczekiwane: kod=1
# oczekiwane: 14
# limit: 300
```

## Jak czytać wynik

1. `not checked` dla wszystkich → konfiguracja (pytest w `pyproject.toml`, `source_paths`).
2. `survived` → `mutmut show`, dopisz test, który rozróżnia oryginał i mutanta.
3. Mutant równoważny (nie da się wskazać wejścia z innym wynikiem) → zostaw z komentarzem w raporcie
   albo przepisz kod, żeby zniknęła dwuznaczność.
4. Kontrola w CI: `export-cicd-stats` i próg na `survived / total` (kod wyjścia `run` progu nie ma).

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| wszystkie „not checked”, kod 1 | `pytest.ini` nie trafia do `mutants/` | konfiguracja pytest w `pyproject.toml` |
| ostrzeżenia o `paths_to_mutate`, `tests_dir` | klucze z wersji 2 | `source_paths` |
| `ModuleNotFoundError` w testach | projekt poza ścieżką | `pythonpath = ["src"]` albo `PYTHONPATH` |
| `ModuleNotFoundError: flask` | środowisko analizy nie ma zależności aplikacji | testy jednostkowe logiki bez frameworka albo osobny venv projektu |
| kod 0 mimo przeżyłych | `run` nie ma progu | próg z `mutmut-cicd-stats.json` |
| `mutants/` w repozytorium | katalog roboczy w projekcie | `.gitignore` |
| przebieg trwa długo | mutanty × czas testów | `--max-children 4`, mniejsze `source_paths`, szybkie testy |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy chcesz sprawdzić środowisko, pokazać słabe i mocne testy albo odtworzyć pułapkę `pytest.ini` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mutmut` · danaco-id-1039 · plik `SKILL.md`
