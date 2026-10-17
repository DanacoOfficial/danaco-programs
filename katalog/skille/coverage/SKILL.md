---
name: coverage
description: "Mierzy pokrycie kodu Pythona testami lub uruchomieniem: wiersze i gałęzie (--branch), raport w terminalu z brakującymi liniami, HTML, XML w formacie Cobertura, JSON i LCOV, próg --fail-under dla kontroli jakości (Coverage.py 7.16.1). Używaj, gdy pada: pokrycie testami projektu Pythona, raport pokrycia do CI, próg pokrycia w kontroli. Pokrycie tylko zmienionych wierszy liczy diff-cover; coverage nie zastępuje testów, mierzy tylko, co testy objęły."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie coverage; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1010
  program: coverage
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "7.16.1"
---

# coverage — pokrycie kodu Pythona

Coverage.py rejestruje, które wiersze i gałęzie kodu zostały wykonane podczas testów lub uruchomienia
programu, i pokazuje, co nie zostało objęte. Działa w środowisku narzędzia (Python 3.13). Pokrycie to
miara, co testy wykonały, a nie czy sprawdziły wynik — nie zastępuje dobrych asercji.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| pokrycie kodu Pythona wierszami i gałęziami | `coverage` |
| pokrycie tylko zmienionych wierszy (diff) | `diff-cover` |
| czy testy wykrywają błędy (jakość testów) | `mutmut` (testy mutacyjne) |
| samo uruchomienie testów | `pytest` |

## 2. Typowe polecenia

| Polecenie | Działanie |
|---|---|
| `coverage run --branch -m pytest` | zbierz pokrycie z przebiegu testów (wiersze i gałęzie) |
| `coverage run prog.py` | zbierz pokrycie z uruchomienia skryptu |
| `coverage report -m` | raport w terminalu z brakującymi liniami |
| `coverage html` / `xml` / `json` / `lcov` | raporty w plikach |
| `coverage report --fail-under=80` | niezerowy kod wyjścia, gdy pokrycie poniżej progu |
| `coverage combine` | scal dane z równoległych przebiegów |

## 3. Zasady pracy

- Dane pokrycia trafiają do pliku `.coverage` w katalogu bieżącym; przy równoległych testach
  (`pytest -n`) użyj `pytest-cov` albo `coverage combine`.
- `--fail-under` działa przy `coverage report`, nie przy `coverage run` — próg sprawdzaj w osobnym
  kroku.
- `coverage run -m pytest` widzi pakiety środowiska narzędzia; zależności projektu dodaj przez
  `PYTHONPATH`.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
coverage --version 2>&1 | head -1
# oczekiwane: 7.16.1
```

### Przepis 2: pełne pokrycie prostego skryptu

```bash przepis
cat > prog.py <<'EOF'
def dodaj(a, b):
    return a + b


print(dodaj(2, 3))
EOF
coverage run prog.py >/dev/null
coverage report > rap.txt
grep -q '100%' rap.txt && echo pokrycie-100
# oczekiwane: pokrycie-100
```

### Przepis 3: pokrycie gałęzi i brakujące wiersze

```bash przepis
cat > prog.py <<'EOF'
def kategoria(x):
    if x > 0:
        return "dodatni"
    return "niedodatni"


print(kategoria(5))
EOF
coverage run --branch prog.py >/dev/null
coverage report -m > rap.txt
grep -q 'prog.py' rap.txt && grep -q 'Missing' rap.txt && echo raport-z-brakami
# oczekiwane: raport-z-brakami
```

Gałąź dla `x <= 0` nie została wykonana, więc raport z `-m` i `--branch` pokazuje ją w kolumnie
brakujących.

### Przepis 4: raport JSON i próg pokrycia

```bash przepis
cat > prog.py <<'EOF'
def dodaj(a, b):
    return a + b


print(dodaj(1, 1))
EOF
coverage run prog.py >/dev/null
coverage json >/dev/null
test -f coverage.json && echo json-ok
if coverage report --fail-under=100 >/dev/null 2>&1; then echo prog-przekroczyl; else echo prog-ponizej; fi
# oczekiwane: json-ok
# oczekiwane: prog-przekroczyl
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pokrycie 0% mimo testów | `.coverage` z innego katalogu albo zły start | uruchom `coverage run` z katalogu projektu |
| `--fail-under` nic nie robi przy `run` | próg działa przy `report` | sprawdzaj w osobnym kroku `coverage report --fail-under` |
| rozbite dane z `pytest -n` | równoległe przebiegi | `pytest-cov` albo `coverage combine` |
| brak modułów projektu | inne środowisko Pythona | dodaj zależności przez `PYTHONPATH` |

## 6. Weryfikacja wyniku

1. `coverage --version` wypisuje 7.16.1.
2. Raport pokazuje procent pokrycia i, z `-m`, brakujące wiersze.
3. Próg `--fail-under` zwraca niezerowy kod wyjścia poniżej progu — nadaje się do kontroli w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `coverage` · danaco-id-1010 · plik `SKILL.md`
