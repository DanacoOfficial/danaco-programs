#!/bin/bash
# skill: bramka
# danaco-id: danaco-id-0643
# program: bramka
# plik: scripts/projekt-probny.sh
# Tworzy repozytorium próbne Pythona: zatwierdzony moduł z testem i niezatwierdzoną zmianę
# (funkcja rabat_progowy) z testem słabym albo dobrym — do sprawdzenia trybów bramki.
# Użycie: projekt-probny.sh KATALOG [slaby|dobry]
set -euo pipefail
katalog=${1:?podaj katalog}
wariant=${2:-slaby}
mkdir -p "$katalog/sklep" "$katalog/tests"
cd "$katalog"
git init -q
git config user.email bramka@przyklad.invalid
git config user.name bramka
printf '[project]\nname = "sklep"\nversion = "0.1.0"\n\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n' > pyproject.toml
: > sklep/__init__.py
printf 'def cena_brutto(netto, stawka):\n    return round(netto * (1 + stawka), 2)\n' > sklep/rabaty.py
printf 'from sklep import rabaty\n\n\ndef test_cena_brutto():\n    assert rabaty.cena_brutto(100, 0.23) == 123.0\n' > tests/test_rabaty.py
git add -A
git commit -qm "Moduł cen"
cat >> sklep/rabaty.py <<'KOD'


def rabat_progowy(kwota):
    if kwota >= 100:
        return round(kwota * 0.9, 2)
    return kwota
KOD
if [ "$wariant" = dobry ]; then
  cat > tests/test_rabat_progowy.py <<'KOD'
import pytest
from sklep import rabaty


@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [(0, 0), (99.99, 99.99), (100, 90.0), (123.45, 111.11)],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana
KOD
else
  cat > tests/test_rabat_progowy.py <<'KOD'
from sklep import rabaty


def test_rabat_progowy_dziala():
    rabaty.rabat_progowy(150)


def test_rabat_duzy():
    assert rabaty.rabat_progowy(200) == 180.0
KOD
fi
echo "projekt próbny ($wariant): $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bramka` · danaco-id-0643 · plik `scripts/projekt-probny.sh`
