# skill: python-api-pl
# danaco-id: danaco-id-0105
# program: python-api-pl
# plik: scripts/sprawdz-biblioteki.py
import argparse
import importlib
import importlib.metadata as metadane
import sys

BIBLIOTEKI = (
    ("ksef_client", "ksef-client"),
    ("ksef2", "ksef2"),
    ("RegonAPI", "RegonAPI"),
    ("zeep", "zeep"),
    ("httpx", "httpx"),
    ("przelewy24", "przelewy24-python"),
    ("signxml", "signxml"),
    ("xmlsec", "xmlsec"),
    ("pydantic", "pydantic"),
    ("xsdata", "xsdata"),
)


def odczytaj_wersje(pakiet):
    try:
        return metadane.version(pakiet)
    except metadane.PackageNotFoundError:
        return "wersja nieznana"


def sprawdz_modul(modul, pakiet):
    try:
        importlib.import_module(modul)
    except ImportError:
        return f"{modul} BRAK", False
    return f"{modul} OK {odczytaj_wersje(pakiet)}", True


def main():
    parser = argparse.ArgumentParser(description="Sprawdza biblioteki środowiska python-api-pl")
    parser.add_argument("--wymagaj", action="store_true", help="kod wyjścia 1, gdy brakuje któregoś modułu")
    argumenty = parser.parse_args()
    brakujace = 0
    for modul, pakiet in BIBLIOTEKI:
        wiersz, dostepny = sprawdz_modul(modul, pakiet)
        print(wiersz)
        brakujace += 0 if dostepny else 1
    print(f"brakujące: {brakujace}")
    if argumenty.wymagaj and brakujace:
        sys.exit(1)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-api-pl` · danaco-id-0105 · plik `scripts/sprawdz-biblioteki.py`
