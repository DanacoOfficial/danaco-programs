#!/usr/bin/env python3
# skill: ladle
# danaco-id: danaco-id-1088
# program: ladle
# plik: scripts/zrzuty-historii.py
"""Robi zrzut każdej historii ze zbudowanego katalogu ladle (meta.json + tryb podglądu)."""
import argparse
import json
import os
import subprocess
import sys
import time
from urllib.parse import quote


def czekaj_na_serwer(port, proby=20):
    for _ in range(proby):
        wynik = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"http://127.0.0.1:{port}/meta.json"],
            capture_output=True, text=True,
        )
        if wynik.stdout == "200":
            return
        time.sleep(0.5)
    sys.exit("serwer katalogu nie odpowiada")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", help="katalog po ladle build (z meta.json)")
    parser.add_argument("wyjscie", help="katalog na pliki PNG")
    parser.add_argument("--port", type=int, default=20981)
    parser.add_argument("--szerokosc", type=int, default=400)
    parser.add_argument("--wysokosc", type=int, default=120)
    parser.add_argument("--motyw", choices=["light", "dark", "auto"], default="light")
    argumenty = parser.parse_args()

    with open(os.path.join(argumenty.build, "meta.json"), encoding="utf-8") as plik:
        historie = json.load(plik)["stories"]
    os.makedirs(argumenty.wyjscie, exist_ok=True)

    serwer = subprocess.Popen(
        ["jwebserver", "-d", os.path.abspath(argumenty.build), "-p", str(argumenty.port), "-o", "none"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        czekaj_na_serwer(argumenty.port)
        for identyfikator, opis in sorted(historie.items()):
            adres = (f"http://127.0.0.1:{argumenty.port}/?story={quote(identyfikator)}"
                     f"&mode=preview&theme={argumenty.motyw}")
            plik_png = os.path.join(argumenty.wyjscie, f"{identyfikator}-{argumenty.motyw}.png")
            subprocess.run(
                ["shot-scraper", adres, "-o", plik_png, "--width", str(argumenty.szerokosc),
                 "--height", str(argumenty.wysokosc), "--wait", "1500", "--silent"],
                check=True,
            )
            print(f'{identyfikator}\t{" / ".join(opis["levels"])} / {opis["name"]}\t{plik_png}')
    finally:
        serwer.terminate()
        serwer.wait()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ladle` · danaco-id-1088 · plik `scripts/zrzuty-historii.py`
