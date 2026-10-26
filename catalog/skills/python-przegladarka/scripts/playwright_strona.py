# skill: python-przegladarka
# danaco-id: danaco-id-0201
# program: python-przegladarka
# plik: scripts/playwright_strona.py
"""Tytuł strony i liczba elementów selektora po renderowaniu w Chromium."""
import argparse

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description="Otwiera adres w bezgłowym Chromium i liczy elementy selektora CSS.")
parser.add_argument("adres", help="https://…, http://127.0.0.1:PORT/… albo file:///ścieżka.html")
parser.add_argument("selektor", help="selektor CSS liczonych elementów, np. li.produkt")
parser.add_argument("--zrzut", help="plik PNG na zrzut całej strony")
parser.add_argument("--czekaj-na", dest="czekaj", help="selektor, na który czekać przed liczeniem")
parser.add_argument("--limit-ms", type=int, default=30000, help="limit czasu wczytania w milisekundach")
args = parser.parse_args()

with sync_playwright() as p:
    przegladarka = p.chromium.launch()
    try:
        strona = przegladarka.new_page()
        odpowiedz = strona.goto(args.adres, wait_until="networkidle", timeout=args.limit_ms)
        if args.czekaj:
            strona.wait_for_selector(args.czekaj, timeout=args.limit_ms)
        status = odpowiedz.status if odpowiedz else "brak"
        print(f"status={status} tytul={strona.title()} elementow={strona.locator(args.selektor).count()}")
        if args.zrzut:
            strona.screenshot(path=args.zrzut, full_page=True)
    finally:
        przegladarka.close()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-przegladarka` · danaco-id-0201 · plik `scripts/playwright_strona.py`
