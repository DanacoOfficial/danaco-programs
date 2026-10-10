---
name: pytest
description: "Uruchamia testy jednostkowe i integracyjne Pythona: wykrywanie testów, fixtures, parametryzacja, oznaczenia, równoległość przez pytest-xdist (-n), pokrycie przez pytest-cov (--cov) oraz testy właściwościowe przez hypothesis (pytest 9.1.1, Python 3.13). Czytelne raporty z asercji. Używaj, gdy pada: uruchom testy projektu Pythona, napisz test jednostkowy, testy równolegle z pokryciem, testy właściwościowe. Testy JS/TS uruchamia vitest, Rust cargo-nextest, Go gotestsum, a siłę testów ocenia mutmut."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pytest; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1049
  program: pytest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "9.1.1"
---

# pytest — testy jednostkowe i integracyjne Pythona

`pytest` wykrywa pliki `test_*.py` i funkcje `test_*`, uruchamia je i pokazuje czytelny raport z
asercji (z rzeczywistymi wartościami przy niepowodzeniu). W środowisku narzędzia (Python 3.13) ma
`pytest-cov` (pokrycie), `pytest-xdist` (równoległość) i `hypothesis` (testy właściwościowe).

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| testy Pythona | `pytest` |
| testy JavaScript/TypeScript | `vitest` |
| testy Rust | `cargo-nextest` |
| testy Go | `gotestsum` |
| ocena siły testów (mutacje) | `mutmut` |
| samo pokrycie bez uruchamiania przez pytest | `coverage` |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-q` | krótki raport |
| `-k WYRAŻENIE` | wybór testów po nazwie |
| `-m ZNACZNIK` | wybór po oznaczeniu (`@pytest.mark`) |
| `-x` | przerwij po pierwszym niepowodzeniu |
| `-n LICZBA` | równolegle (pytest-xdist); na serwerze ogranicz do `-n 4` |
| `--cov=PAKIET --cov-report=term-missing` | pokrycie (pytest-cov) |
| `--lf` / `--ff` | tylko ostatnio nieudane / najpierw nieudane |

## 3. Zasady pracy

- Działa w środowisku narzędzia (Python 3.13); zależności projektu muszą być w nim albo w
  `PYTHONPATH`. Projekt z własnym venv uruchamiaj jego `python -m pytest`.
- Moduły z katalogu głównego projektu udostępnij testom przez `pythonpath = ["."]` w sekcji
  `[tool.pytest.ini_options]`, inaczej `ModuleNotFoundError`.
- `-n auto` zająłby wszystkie rdzenie współdzielonego serwera — podawaj `-n 4`.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
pytest --version 2>&1 | head -1
# oczekiwane: pytest 9.1.1
```

### Przepis 2: test przechodzący

```bash przepis
cat > test_dodaj.py <<'EOF'
def test_dodaj():
    assert 1 + 1 == 2
EOF
pytest -q > rap.txt 2>&1
grep -q '1 passed' rap.txt && echo przeszedl
# oczekiwane: przeszedl
```

### Przepis 3: wykrycie testu nieudanego

```bash przepis
cat > test_zly.py <<'EOF'
def test_zly():
    assert 2 + 2 == 5
EOF
pytest -q > rap.txt 2>&1 || true
grep -q '1 failed' rap.txt && echo wykryto-blad
# oczekiwane: wykryto-blad
```

### Przepis 4: parametryzacja

```bash przepis
cat > test_param.py <<'EOF'
import pytest


@pytest.mark.parametrize("a,b,s", [(1, 1, 2), (2, 3, 5), (0, 0, 0)])
def test_suma(a, b, s):
    assert a + b == s
EOF
pytest -q > rap.txt 2>&1
grep -q '3 passed' rap.txt && echo trzy-przeszly
# oczekiwane: trzy-przeszly
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` dla modułu projektu | brak katalogu na ścieżce importu | `pythonpath = ["."]` w `[tool.pytest.ini_options]` |
| testy nie są znajdowane | złe nazwy plików/funkcji | pliki `test_*.py`, funkcje `test_*` |
| `-n auto` obciąża serwer | xdist bierze wszystkie rdzenie | `-n 4` |
| inny zestaw zależności niż w projekcie | uruchomiony z globalnego środowiska | `python -m pytest` z venv projektu |

## 6. Weryfikacja wyniku

1. `pytest --version` wypisuje 9.1.1.
2. Przebieg kończy się podsumowaniem `N passed` / `N failed`; kod wyjścia 0 tylko przy wszystkich
   przechodzących.
3. Nieudany test pokazuje rzeczywiste wartości asercji — sprawdzaj je, nie tylko liczbę testów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pytest` · danaco-id-1049 · plik `SKILL.md`
