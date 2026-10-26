# skill: python-api-pl
# danaco-id: danaco-id-0105
# program: python-api-pl
# plik: scripts/kurs-nbp.py
import argparse
import sys

import httpx

ADRES_NBP = "https://api.nbp.pl/api/exchangerates/rates/a"


def pobierz_kurs(waluta, data):
    sciezka = f"{ADRES_NBP}/{waluta}/{data}/" if data else f"{ADRES_NBP}/{waluta}/"
    odpowiedz = httpx.get(sciezka, params={"format": "json"}, timeout=30)
    if odpowiedz.status_code == 404:
        sys.exit(f"BŁĄD: NBP nie ma notowania {waluta} dla daty {data or 'bieżącej'} (dzień bez tabeli?)")
    odpowiedz.raise_for_status()
    return odpowiedz.json()


def main():
    parser = argparse.ArgumentParser(description="Kurs średni NBP z tabeli A przez httpx")
    parser.add_argument("waluta", help="kod waluty, np. eur")
    parser.add_argument("--data", default=None, help="data notowania RRRR-MM-DD; bez niej kurs bieżący")
    argumenty = parser.parse_args()
    dane = pobierz_kurs(argumenty.waluta.lower(), argumenty.data)
    notowanie = dane["rates"][0]
    print("waluta:", dane["code"])
    print("tabela:", notowanie["no"])
    print("data:", notowanie["effectiveDate"])
    print("kurs:", notowanie["mid"])


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-api-pl` · danaco-id-0105 · plik `scripts/kurs-nbp.py`
