# Skill pyinstrument · danaco-id-0830 · plik assets/raport.py
import hashlib
import json
import re
import time


def wczytaj(n):
    return [{"id": i, "opis": f"  Pozycja   {i}  ", "kwota": i * 1.23} for i in range(n)]


def normalizuj(opis):
    return re.sub(r"\s+", " ", opis).strip().lower()


def podpis(rek):
    return hashlib.sha256(json.dumps(rek, sort_keys=True).encode()).hexdigest()


def czekaj_na_api():
    time.sleep(0.3)


def main():
    dane = wczytaj(60000)
    for r in dane:
        r["opis"] = normalizuj(r["opis"])
    podpisy = [podpis(r) for r in dane]
    czekaj_na_api()
    print(len(podpisy))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
