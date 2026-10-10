#!/usr/bin/env python3
# skill: histoire
# danaco-id: danaco-id-1083
# program: histoire
# plik: scripts/zrzuty-wariantow.py
"""Robi zrzut każdego wariantu z zbudowanego katalogu histoire (histoire.json + __sandbox.html)."""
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
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"http://127.0.0.1:{port}/histoire.json"],
            capture_output=True, text=True,
        )
        if wynik.stdout == "200":
            return
        time.sleep(0.5)
    sys.exit("serwer katalogu nie odpowiada")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", help="katalog .histoire/dist po histoire build")
    parser.add_argument("wyjscie", help="katalog na pliki PNG")
    parser.add_argument("--port", type=int, default=20961)
    parser.add_argument("--szerokosc", type=int, default=400)
    parser.add_argument("--wysokosc", type=int, default=120)
    argumenty = parser.parse_args()

    with open(os.path.join(argumenty.dist, "histoire.json"), encoding="utf-8") as plik:
        historie = json.load(plik)["stories"]
    os.makedirs(argumenty.wyjscie, exist_ok=True)

    serwer = subprocess.Popen(
        ["jwebserver", "-d", os.path.abspath(argumenty.dist), "-p", str(argumenty.port), "-o", "none"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        czekaj_na_serwer(argumenty.port)
        for historia in historie:
            for wariant in historia["variants"]:
                adres = (f"http://127.0.0.1:{argumenty.port}/__sandbox.html"
                         f"?storyId={quote(historia['id'])}&variantId={quote(wariant['id'])}")
                plik_png = os.path.join(argumenty.wyjscie, wariant["id"] + ".png")
                subprocess.run(
                    ["shot-scraper", adres, "-o", plik_png, "--width", str(argumenty.szerokosc),
                     "--height", str(argumenty.wysokosc), "--wait", "2500", "--silent"],
                    check=True,
                )
                print(f'{wariant["id"]}\t{historia["title"]} / {wariant["title"]}\t{plik_png}')
    finally:
        serwer.terminate()
        serwer.wait()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `histoire` · danaco-id-1083 · plik `scripts/zrzuty-wariantow.py`
