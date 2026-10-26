# skill: python-api-pl
# danaco-id: danaco-id-0105
# program: python-api-pl
# plik: scripts/kurs-do-faktury.py
import argparse
import datetime
import sys

import httpx

ADRES_NBP = "https://api.nbp.pl/api/exchangerates/rates/a"
OKNO_DNI = 10


def pobierz_ostatnie_notowanie(waluta, data):
    koniec = data - datetime.timedelta(days=1)
    poczatek = data - datetime.timedelta(days=OKNO_DNI)
    adres = f"{ADRES_NBP}/{waluta}/{poczatek.isoformat()}/{koniec.isoformat()}/"
    odpowiedz = httpx.get(adres, params={"format": "json"}, timeout=30)
    if odpowiedz.status_code == 404:
        sys.exit(f"BŁĄD: brak notowań {waluta} w {OKNO_DNI} dniach przed {data.isoformat()}")
    odpowiedz.raise_for_status()
    return odpowiedz.json()["rates"][-1]


def main():
    parser = argparse.ArgumentParser(description="Kurs NBP z ostatniego dnia roboczego przed podaną datą")
    parser.add_argument("waluta", help="kod waluty, np. eur")
    parser.add_argument("data", help="dzień powstania obowiązku podatkowego RRRR-MM-DD")
    argumenty = parser.parse_args()
    data = datetime.date.fromisoformat(argumenty.data)
    notowanie = pobierz_ostatnie_notowanie(argumenty.waluta.lower(), data)
    print("tabela:", notowanie["no"])
    print("data_tabeli:", notowanie["effectiveDate"])
    print("kurs:", notowanie["mid"])
    print("podstawa: ostatni dzień roboczy przed", data.isoformat())


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-api-pl` · danaco-id-0105 · plik `scripts/kurs-do-faktury.py`
