---
name: stubgen
description: "Generuje szkic plików deklaracji typów .pyi dla modułu, pakietu albo plików Pythona (stubgen z mypy 2.3.1): z analizy źródła albo przez import i introspekcję (moduły C, rozszerzenia skompilowane mypyc), z docstringami na życzenie. Używaj zawsze, gdy pada „wygeneruj stuby”, „plik .pyi”, „typy dla biblioteki bez adnotacji”, „py.typed”, „stub dla rozszerzenia .so”, „opublikuj typy razem z pakietem”, także gdy użytkownik nie wymienia stubgen."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0892
  program: stubgen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.1"
---

# stubgen

Tworzy pliki `.pyi` z samymi sygnaturami: klasy, funkcje, stałe, adnotacje przepisane ze źródła.
Wynik jest szkicem — typy, których nie ma w kodzie, stają się `Incomplete` albo zostają bez adnotacji
i trzeba je uzupełnić ręcznie.

## 1. Kiedy stubgen, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| pierwszy szkic `.pyi` dla modułu, pakietu, rozszerzenia skompilowanego | `stubgen` |
| sprawdzenie, czy gotowy `.pyi` zgadza się z modułem | `stubtest` |
| kontrola typów kodu korzystającego ze stubów | `mypy`, `basedpyright` |
| propozycja sygnatury jednej funkcji z jej wywołań | `dmypy suggest` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/stubgen` → `kod/python/srodowiska/narzedzia/bin/stubgen` |
| wersja | `stubgen 2.3.1` (pakiet mypy, Python 3.13 środowiska `narzedzia`) |
| katalog wyniku | domyślnie `./out`, zmiana `-o KATALOG` |

## 3. Tryby wejścia

| Wywołanie | Źródło | Uwagi |
|---|---|---|
| `stubgen plik.py -o stubs` | analiza pliku | bez importu, adnotacje ze źródła |
| `stubgen -p pakiet -o stubs` | cały pakiet rekurencyjnie | pakiet musi być osiągalny (`--search-path`, `PYTHONPATH`) |
| `stubgen -m modul -o stubs` | moduł importowany | moduły C i `.so` przez introspekcję |
| `--inspect-mode` | import i introspekcja także dla `.py` | gubi atrybuty instancji, wartości domyślne zamienia na `...` |
| `--no-import` | tylko parsowanie | gdy import modułu ma skutki uboczne |
| `--include-docstrings` | kopiuje docstringi | stub jako dokumentacja API |
| `--include-private` | także nazwy z `_` | domyślnie pomijane w API, ale moduły `_x.py` w pakiecie dostają stub |

## 4. Zasady pracy

1. Zawsze `-o stubs` (albo inny katalog) — domyślne `./out` miesza wynik z kodem.
2. Przed generowaniem dopisz adnotacje atrybutów w `__init__` (`self.x: int = …`), inaczej stub dostaje
   `x: Incomplete`.
3. Nieistniejący moduł w `-m`/`-p` daje tylko `Failed to import, skipping` i kod 0 — sprawdzaj, czy plik
   wyniku powstał.
4. Moduł z `-m`/`-p` importuje Python środowiska `narzedzia`; zależności projektu podaj przez
   `PYTHONPATH` albo generuj z plików (`stubgen src/pakiet/*.py`).
5. Po edycji szkicu sprawdź go `stubtest` (zgodność z modułem) i `mypy` (poprawność samego `.pyi`).
6. Dla pakietu z typami w kodzie nie generuj stubów — wystarczy pusty plik `py.typed` w pakiecie.

## 5. Przepisy

### Przepis 1: stub z pliku i `Incomplete` dla atrybutu bez adnotacji

```bash przepis
cp "$SKILL_DIR/assets/moj_modul.py" .
stubgen moj_modul.py -o stubs
cat stubs/moj_modul.pyi
# oczekiwane: Generated stubs/moj_modul.pyi
# oczekiwane: wartosc: Incomplete
# oczekiwane: def pomnoz(a: int, b: int) -> int: ...
# oczekiwane: def bez_typow(a, b: int = 2): ...
```

Typ `b: int = 2` stubgen wywnioskował z wartości domyślnej; `a` zostaje bez adnotacji.

### Przepis 2: adnotacja atrybutu daje precyzyjny typ

```bash przepis
printf 'class Kalkulator:\n    def __init__(self, start: int = 0) -> None:\n        self.wartosc: int = start\n' > b.py
stubgen -q b.py -o stubs
cat stubs/b.pyi
# oczekiwane: wartosc: int
```

### Przepis 3: cały pakiet i docstringi

```bash przepis
mkdir -p pak/sub
printf 'def a() -> int:\n    """Zwraca jeden."""\n    return 1\n' > pak/__init__.py
printf 'def b(x: str) -> str:\n    return x\n' > pak/sub/__init__.py
stubgen -p pak -o stubs --include-docstrings
find stubs -name '*.pyi' | sort
grep -A1 'def a' stubs/pak/__init__.pyi
# oczekiwane: Processed 2 modules
# oczekiwane: stubs/pak/sub/__init__.pyi
# oczekiwane: """Zwraca jeden."""
```

### Przepis 4: moduł wbudowany przez introspekcję i brak modułu

```bash przepis
stubgen -m math -o stubs
grep -m1 '^def sqrt' stubs/math.pyi
stubgen -m nie_ma_takiego -o stubs && echo "kod=0 mimo braku"
# oczekiwane: Generated stubs/math.pyi
# oczekiwane: def sqrt(
# oczekiwane: nie_ma_takiego: Failed to import, skipping
# oczekiwane: kod=0 mimo braku
```

`-m` działa także dla modułów C i rozszerzeń `.so` (np. wynik `mypyc`), gdzie nie ma czytelnego
źródła; moduł musi się importować.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `x: Incomplete` w stubie | atrybut bez adnotacji w `__init__` | `self.x: int = …` w kodzie albo ręczna poprawka stubu |
| plik `.pyi` nie powstał, kod 0 | `Failed to import, skipping` | `PYTHONPATH`, generowanie z plików |
| wartości domyślne jako `...`, brak atrybutów | `--inspect-mode` dla zwykłego `.py` | tryb domyślny (analiza źródła) |
| wynik w `./out` obok kodu | brak `-o` | `-o stubs` |
| import modułu uruchamia kod (sieć, pliki) | `-m` importuje moduł | `--no-import` albo generowanie z pliku |
| stub mówi co innego niż kod po zmianach | stub się nie aktualizuje sam | `stubtest` w CI |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/moj_modul.py` | moduł próbny z klasą, funkcją z adnotacjami, funkcją bez adnotacji i stałą (przepis 1) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stubgen` · danaco-id-0892 · plik `SKILL.md`
