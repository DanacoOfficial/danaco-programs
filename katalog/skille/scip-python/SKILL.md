---
name: scip-python
description: "Buduje indeks SCIP projektu Pythona na silniku Pyright: definicje, odwołania rozwiązane typami, dokumentacja i sygnatury symboli zapisane w index.scip do odczytu poleceniem scip albo przez Sourcegraph; zakres analizy z [tool.pyright] w pyproject.toml, ograniczenie do pliku (--target-only), nazwa i wersja projektu w symbolach. Używaj zawsze, gdy pada „zbuduj indeks kodu Pythona”, „gdzie jest używana ta funkcja w całym projekcie Pythona”, „mapa odwołań między modułami przed refaktoryzacją”, także przy zasilaniu narzędzi analizy kodu. Sprawdzanie typów i nawigacja na żywo to basedpyright i pyright, odczyt indeksu scip, szukanie tekstu rg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip-python, Node.js), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0873
  program: scip-python
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.6.6"
---

# scip-python

Uruchamia analizator Pyright na plikach projektu i zapisuje każde wystąpienie symbolu, które
Pyright rozwiązał typami. Symbole mają postać
`scip-python python <projekt> <wersja> <moduł w odwrotnych apostrofach>/funkcja().`, więc nazwa i wersja projektu są częścią identyfikatora.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | scip-python 0.6.6 |
| interpreter | Python 3.13 środowiska `narzedzia` („Python version 3.13 from interpreter is unsupported” — ostrzeżenie, analiza działa) |
| czas | mały projekt 2–13 s (pierwsze uruchomienie wczytuje pakiety środowiska) |

Kiedy co innego: sprawdzanie typów i nawigacja na żywo — `basedpyright`, `pyright`; odczyt
i zapytania do indeksu — `scip`; wzorce składni — `ast-grep`; tekst — `rg`.

## Zasady uruchamiania

- Zawsze `--project-name` i `--project-version`: poza repozytorium git bez wersji indeksowanie
  kończy się „Fatal Error … TypeError: Cannot read properties of undefined”.
- Trzymaj `pyproject.toml` z sekcją `[tool.pyright]` w katalogu projektu. Bez niego scip-python
  szuka pliku w katalogach nadrzędnych, a znaleziony obcy plik zmienia ścieżki modułów w symbolach
  (np. `k2.sc.sklep.ceny` zamiast `sklep.ceny`).
- `include`/`exclude` w `[tool.pyright]` wyznaczają zakres indeksu (np. bez testów).
- Ostrzeżenia „Could not find package information for: …” dotyczą pakietów środowiska, nie
  projektu; o sukcesie świadczy „Sucessfully wrote SCIP index” i plik wynikowy.

## Przepisy

Projekt próbny tworzy `scripts/projekt-probny.sh` (pakiet `sklep`, katalog `testy/` poza zakresem).

### Indeks projektu i odwołania między modułami

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
scip-python index . --project-name sklep --project-version 1.0 --output index.scip > log 2>&1
grep -o 'Sucessfully wrote SCIP index to index.scip' log
scip stats --from index.scip 2>/dev/null | grep '"documents"'
scip snapshot --from index.scip --to ../podglad --strict=false >/dev/null 2>&1
grep -m1 -o 'reference scip-python python sklep 1.0 `sklep.ceny`/cena_brutto()\.' ../podglad/sklep/main.py
# oczekiwane: Sucessfully wrote SCIP index to index.scip
# oczekiwane: "documents": 3
# oczekiwane: reference scip-python python sklep 1.0 `sklep.ceny`/cena_brutto().
```

Trzy dokumenty to `__init__.py`, `ceny.py` i `main.py` — `testy/` wyłączył `include` z
`pyproject.toml`.

### Jeden plik zamiast całego projektu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
scip-python index . --project-name sklep --project-version 1.0 --target-only sklep/ceny.py --output ceny.scip > log 2>&1
scip stats --from ceny.scip 2>/dev/null | grep '"documents"'
# oczekiwane: "documents": 1
```

`--target-only` przyspiesza odświeżenie indeksu po zmianie jednego modułu; analiza typów nadal
widzi resztę projektu.

### Brak wersji poza repozytorium git

```bash przepis
mkdir -p p/pakiet && cd p && printf 'def f():\n    return 1\n' > pakiet/m.py
printf '[tool.pyright]\n' > pyproject.toml
scip-python index . --project-name p --output x.scip > log 2>&1 || echo "bez wersji kod=$?"
grep -m1 -o 'TypeError: Cannot read properties of undefined' log
# oczekiwane: bez wersji kod=1
# oczekiwane: TypeError: Cannot read properties of undefined
```

## Jak czytać indeks Pythona

Pyright wiąże wywołanie z definicją tylko wtedy, gdy zna typ odbiorcy. `obj.metoda()` na
parametrze bez adnotacji nie trafi do odwołań `Klasa#metoda()`. Lista odwołań jest więc dolną
granicą: przed zmianą publicznego API uzupełnij ją `ast-grep` (`$O.metoda($$$)`) albo `rg -nw`.
Dodanie adnotacji typów parametrów od razu zwiększa kompletność indeksu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TypeError: Cannot read properties of undefined`, kod 1 | brak `--project-version` poza gitem | podaj `--project-version` |
| dziwne ścieżki modułów w symbolach | `pyproject.toml` znaleziony w katalogu nadrzędnym | własny `pyproject.toml` w katalogu projektu |
| w indeksie testy, `venv`, kod wygenerowany | brak `include`/`exclude` | `[tool.pyright]` z `include = ["pakiet"]` |
| mało odwołań w porównaniu z `rg` | kod bez adnotacji typów | traktuj jako dolną granicę, uzupełnij `ast-grep` |
| setki ostrzeżeń o pakietach | metadane środowiska Pythona | ignoruj, sprawdź komunikat sukcesu |

## Pliki paczki

- `scripts/projekt-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz projektu do prób
  (pakiet z dwoma modułami, testy wyłączone przez `pyproject.toml`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip-python` · danaco-id-0873 · plik `SKILL.md`
