---
name: lint-imports
description: "Sprawdza kontrakty architektury importów w projekcie Pythona (import-linter 2.15, polecenie lint-imports): warstwy (layers z containers), zakazane importy (forbidden, także pakietów zewnętrznych), niezależne moduły (independence), z dokładnym łańcuchem importu i numerem wiersza naruszenia oraz kodem wyjścia 1 do kontroli w CI; konfiguracja w .importlinter, setup.cfg albo [tool.importlinter] w pyproject.toml, --contract, --config, --no-cache. Używaj zawsze, gdy trzeba pilnować warstw architektury Pythona, zakazać importu między modułami, odciąć warstwę danych od widoków, sprawdzić kontrakt importów przed scaleniem albo zdiagnozować błąd „Could not find package”, także gdy użytkownik nie wymienia import-linter. Obraz grafu importów rysuje pydeps."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0772
  program: lint-imports
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.15"
---

# lint-imports

Buduje graf importów pakietu i sprawdza go względem kontraktów zapisanych w konfiguracji. Każde
naruszenie pokazuje pełny łańcuch, także pośredni (`widoki → uslugi → dane`), więc nadaje się na
kontrolę w CI pilnującą architektury.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lint-imports` → `kod/python-jakosc/srodowisko/bin/lint-imports` |
| wersja | import-linter 2.15 (środowisko `python-jakosc`) |
| kody wyjścia | 0 wszystkie kontrakty `KEPT`, 1 któryś `BROKEN` albo błąd konfiguracji |
| pamięć podręczna | `.import_linter_cache` w katalogu uruchomienia; `--no-cache` albo `--cache-dir "$TMPDIR/…"` |

## Kiedy lint-imports, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| reguły warstw, zakazane i niezależne moduły jako kontrola | `lint-imports` |
| obraz grafu importów, cykle do obejrzenia | `pydeps` |
| kto importuje plik, szybko w CI | `ruff analyze graph` |
| reguły architektury JS i TS | `depcruise` |
| nieużywane zależności w `pyproject.toml` | `deptry` |

## Zasady pracy

1. Uruchamiaj z katalogu głównego projektu — pakiet musi dać się zaimportować. Z innego katalogu
   ustaw `PYTHONPATH` na katalog projektu, inaczej `Could not find package`.
2. Listy w pliku INI (`root_packages`, `layers`, `modules`) zapisuj w wielu wierszach, także dla
   jednej wartości: `root_packages = sklep` w jednym wierszu jest czytane litera po literze
   (`Could not find package 's'`). W `pyproject.toml` to zwykłe tablice TOML.
3. Kontrakt `layers` dla warstw będących podpakietami wymaga `containers` z pakietem nadrzędnym;
   warstwy wypisuj od najwyższej (wolno importować w dół) do najniższej.
4. Zakaz importu pakietu zewnętrznego (`forbidden` z `requests`, `django`) wymaga
   `include_external_packages = True`.
5. Wyjątki dopuszczaj jawnie (`ignore_imports = sklep.dane.x -> sklep.widoki.y`) z komentarzem,
   zamiast osłabiać kontrakt.

## Przepisy

### Warstwy: kontrakt dotrzymany i złamany

```bash przepis
mkdir -p sklep/widoki sklep/uslugi sklep/dane
for d in sklep sklep/widoki sklep/uslugi sklep/dane; do : > "$d/__init__.py"; done
printf 'from sklep.uslugi import koszyk\n' > sklep/widoki/strona.py
printf 'from sklep.dane import modele\n' > sklep/uslugi/koszyk.py
printf 'X = 1\n' > sklep/dane/modele.py
printf '[importlinter]\nroot_packages =\n    sklep\n\n[importlinter:contract:warstwy]\nname = Warstwy sklepu\ntype = layers\ncontainers =\n    sklep\nlayers =\n    widoki\n    uslugi\n    dane\n' > .importlinter
lint-imports --no-logo --no-cache | grep 'Warstwy sklepu'
printf 'from sklep.widoki import strona\n' >> sklep/dane/modele.py
lint-imports --no-logo --no-cache > wynik.txt || echo "kod=$?"
grep -E 'BROKEN|->' wynik.txt | head -2
# oczekiwane: Warstwy sklepu KEPT
# oczekiwane: kod=1
# oczekiwane: Warstwy sklepu BROKEN
# oczekiwane: - sklep.dane.modele -> sklep.widoki.strona (l.2)
```

### Zakaz pakietu zewnętrznego i moduły niezależne

```bash przepis
mkdir -p sklep/widoki sklep/uslugi sklep/dane
for d in sklep sklep/widoki sklep/uslugi sklep/dane; do : > "$d/__init__.py"; done
printf 'from sklep.uslugi import koszyk\n' > sklep/widoki/strona.py
printf 'from sklep.dane import modele\n' > sklep/uslugi/koszyk.py
printf 'import json\n' > sklep/dane/modele.py
printf '[importlinter]\nroot_packages =\n    sklep\ninclude_external_packages = True\n\n[importlinter:contract:zakaz]\nname = Dane bez json\ntype = forbidden\nsource_modules =\n    sklep.dane\nforbidden_modules =\n    json\n\n[importlinter:contract:niezalezne]\nname = Widoki i dane niezalezne\ntype = independence\nmodules =\n    sklep.widoki\n    sklep.dane\n' > .importlinter
lint-imports --no-logo --no-cache > wynik.txt || echo "kod=$?"
grep -E 'BROKEN|->' wynik.txt
# oczekiwane: Dane bez json BROKEN
# oczekiwane: Widoki i dane niezalezne BROKEN
# oczekiwane: sklep.dane.modele -> json (l.1)
# oczekiwane: sklep.uslugi.koszyk -> sklep.dane.modele (l.1)
```

Kontrakt `independence` łapie też zależność pośrednią: widoki dochodzą do danych przez usługi.

### Konfiguracja w pyproject.toml i uruchomienie spoza projektu

```bash przepis
mkdir -p projekt/sklep/widoki projekt/sklep/dane
for d in projekt/sklep projekt/sklep/widoki projekt/sklep/dane; do : > "$d/__init__.py"; done
printf 'from sklep.dane import modele\n' > projekt/sklep/widoki/strona.py
printf 'X = 1\n' > projekt/sklep/dane/modele.py
printf '[tool.importlinter]\nroot_packages = ["sklep"]\n\n[[tool.importlinter.contracts]]\nname = "Warstwy"\ntype = "layers"\ncontainers = ["sklep"]\nlayers = ["widoki", "dane"]\n' > projekt/pyproject.toml
lint-imports --no-logo --no-cache --config projekt/pyproject.toml 2>&1 | grep -o "Could not find package 'sklep'" || true
PYTHONPATH=projekt lint-imports --no-logo --no-cache --config projekt/pyproject.toml | grep 'Warstwy'
# oczekiwane: Could not find package 'sklep'
# oczekiwane: Warstwy KEPT
```

### Pułapka listy w jednym wierszu

```bash przepis
mkdir -p sklep && : > sklep/__init__.py
printf '[importlinter]\nroot_packages = sklep\n\n[importlinter:contract:z]\nname = Z\ntype = forbidden\nsource_modules =\n    sklep\nforbidden_modules =\n    json\n' > .importlinter
lint-imports --no-logo --no-cache 2>&1 | grep -o "Could not find package 's'" || true
# oczekiwane: Could not find package 's'
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not find package 's'` (jedna litera) | lista INI w jednym wierszu | wartości w osobnych wierszach z wcięciem |
| `Could not find package 'sklep'` | uruchomienie spoza projektu | katalog projektu albo `PYTHONPATH` |
| `Missing layer 'gora': module gora does not exist` | brak `containers` dla warstw-podpakietów | `containers = sklep` |
| zakaz `requests` nie działa | pakiety zewnętrzne pominięte | `include_external_packages = True` |
| `.import_linter_cache` w repozytorium | domyślna pamięć w cwd | `--no-cache` albo wpis w `.gitignore` |
| CI sprawdza tylko część kontraktów | `--contract` w skrypcie | uruchamiaj bez `--contract` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lint-imports` · danaco-id-0772 · plik `SKILL.md`
