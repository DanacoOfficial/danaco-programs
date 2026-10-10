#!/bin/bash
# skill: serena
# danaco-id: danaco-id-0876
# program: serena
# plik: scripts/projekt-probny.sh
# Tworzy repozytorium próbne Pythona (sklep/ceny.py z funkcją brutto, sklep/koszyk.py z klasą Koszyk,
# test) z jednym commitem i projektem Sereny z indeksem — dane do przepisów skilla.
# Użycie: projekt-probny.sh KATALOG
set -euo pipefail
katalog=${1:?podaj katalog}
mkdir -p "$katalog/sklep"
cd "$katalog"
git init -q
git config user.email serena@przyklad.invalid
git config user.name serena
: > sklep/__init__.py
cat > sklep/ceny.py <<'KOD'
STAWKA_VAT = 0.23


def brutto(netto):
    """Cena brutto z ceny netto."""
    return round(netto * (1 + STAWKA_VAT), 2)
KOD
cat > sklep/koszyk.py <<'KOD'
from sklep.ceny import brutto


class Koszyk:
    def __init__(self):
        self.pozycje = []

    def dodaj(self, netto):
        self.pozycje.append(netto)

    def wartosc(self):
        return sum(brutto(p) for p in self.pozycje)
KOD
cat > test_koszyk.py <<'KOD'
from sklep.koszyk import Koszyk


def test_wartosc():
    k = Koszyk()
    k.dodaj(100)
    assert k.wartosc() == 123.0
KOD
printf '.serena/\n__pycache__/\n' > .gitignore
git add -A
git commit -qm "Sklep"
/danaco-nexus/danaco-programs/bin/serena project create --language python --index --log-level WARNING . < /dev/null > /dev/null 2>&1
echo "projekt próbny Sereny: $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serena` · danaco-id-0876 · plik `scripts/projekt-probny.sh`
