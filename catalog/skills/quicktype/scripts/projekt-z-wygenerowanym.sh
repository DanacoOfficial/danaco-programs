#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/projekt-z-wygenerowanym.sh
# Tworzy repozytorium próbne w Pythonie: zatwierdzony moduł bazowy oraz niezatwierdzone zmiany, czyli
# model wygenerowany przez quicktype (faktura_gen.py), kod rozliczeń, który go używa, i jego testy.
# Użycie: projekt-z-wygenerowanym.sh KATALOG [slaby|dobry]
#   slaby: testy rozliczeń sprawdzają kwotę tylko dla liczb, które nie wykrywają błędu zaokrąglenia
#   dobry: dochodzi przypadek z zaokrągleniem, który zabija pozostałe mutanty
set -euo pipefail
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
katalog=${1:?podaj katalog}
wariant=${2:-slaby}
case "$wariant" in slaby | dobry) ;; *) echo "nieznany wariant: $wariant" >&2; exit 2 ;; esac

mkdir -p "$katalog/faktury" "$katalog/tests" "$katalog/probki"
cd "$katalog"
git init -q
git config user.email kontrola@przyklad.invalid
git config user.name kontrola
printf '[project]\nname = "faktury"\nversion = "0.1.0"\n\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n' > pyproject.toml
: > faktury/__init__.py
printf 'def zero():\n    return 0\n' > faktury/baza.py
printf 'from faktury import baza\n\n\ndef test_zero():\n    assert baza.zero() == 0\n' > tests/test_baza.py
git add -A
git commit -qm "Moduł bazowy"

python3 -I "$skrypty/generuj-probki.py" probki -n 12 > /dev/null
quicktype probki/*.json -l python --top-level Faktura --no-enums --no-date-times --quiet -o faktury/faktura_gen.py
rm -r probki

cat > faktury/rozliczenie.py <<'KOD'
from faktury.faktura_gen import faktura_from_dict


def suma_netto(dane):
    faktura = faktura_from_dict(dane)
    return round(sum(p.ilosc * p.cena_netto for p in faktura.pozycje), 2)


def rabat_kwotowy(dane):
    faktura = faktura_from_dict(dane)
    if faktura.rabat_procent is None:
        return 0.0
    return round(suma_netto(dane) * faktura.rabat_procent / 100, 2)
KOD

cat > tests/faktura.json <<'JSON'
{"id": 1, "numer": "FV/2026/0001", "status": "nowa", "data_wystawienia": "2026-07-12",
 "sprzedawca": {"nazwa": "Alfa Sp. z o.o.", "adres": {"ulica": "ul. Polna 1", "kod": "00-001", "miasto": "Warszawa"}, "nip": "1234567890"},
 "nabywca": {"nazwa": "Beta Sp. z o.o.", "adres": {"ulica": "ul. Polna 2", "kod": "00-001", "miasto": "Warszawa"}, "nip": null},
 "pozycje": [{"lp": 1, "nazwa": "A", "ilosc": 2, "cena_netto": 10, "vat": "23"},
             {"lp": 2, "nazwa": "B", "ilosc": 2.5, "cena_netto": 10, "vat": "23"}],
 "kwota_brutto": 55.35, "uwagi": null, "tagi": [], "metadane": {"zrodlo": "api"}}
JSON

cat > tests/test_rozliczenie.py <<'KOD'
import json
from pathlib import Path

import pytest

from faktury import rozliczenie

PROBKA = json.loads(Path(__file__).with_name("faktura.json").read_text(encoding="utf-8"))


def test_suma_netto():
    assert rozliczenie.suma_netto(PROBKA) == 45.0


def test_rabat_kwotowy_bez_rabatu():
    assert rozliczenie.rabat_kwotowy(PROBKA) == 0.0


@pytest.mark.parametrize(("procent", "oczekiwany"), [(10, 4.5), (12.5, 5.62)])
def test_rabat_kwotowy(procent, oczekiwany):
    assert rozliczenie.rabat_kwotowy({**PROBKA, "rabat_procent": procent}) == oczekiwany
KOD

if [ "$wariant" = dobry ]; then
  cat >> tests/test_rozliczenie.py <<'KOD'


def test_suma_netto_zaokragla_do_groszy():
    dane = {**PROBKA, "pozycje": [{"lp": 1, "nazwa": "C", "ilosc": 3, "cena_netto": 1.2345, "vat": "23"}]}
    assert rozliczenie.suma_netto(dane) == 3.7
KOD
fi
ruff check --fix -q tests faktury/rozliczenie.py || true
echo "projekt w $katalog: $(wc -l < faktury/faktura_gen.py) wierszy wygenerowanych, $(wc -l < faktury/rozliczenie.py) napisanych ręcznie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/projekt-z-wygenerowanym.sh`
