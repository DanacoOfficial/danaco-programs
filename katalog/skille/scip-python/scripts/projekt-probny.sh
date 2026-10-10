#!/usr/bin/env bash
# skill: scip-python
# danaco-id: danaco-id-0873
# program: scip-python
# plik: scripts/projekt-probny.sh
#
# Tworzy w bieżącym katalogu mały projekt Pythona: pakiet sklep (ceny.py z funkcją cena_brutto,
# main.py, który ją wywołuje), katalog testy/ oraz pyproject.toml z sekcją [tool.pyright],
# która ogranicza analizę do pakietu sklep.
# Użycie: projekt-probny.sh
set -euo pipefail

mkdir -p sklep testy
: > sklep/__init__.py
printf 'def cena_brutto(netto: float, vat: float = 0.23) -> float:\n    return round(netto * (1 + vat), 2)\n' > sklep/ceny.py
printf 'from sklep.ceny import cena_brutto\n\nprint(cena_brutto(100))\n' > sklep/main.py
printf 'from sklep.ceny import cena_brutto\n\nassert cena_brutto(10) == 12.3\n' > testy/test_ceny.py
printf '[project]\nname = "sklep"\nversion = "1.0"\n\n[tool.pyright]\ninclude = ["sklep"]\n' > pyproject.toml
echo "projekt próbny: $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip-python` · danaco-id-0873 · plik `scripts/projekt-probny.sh`
