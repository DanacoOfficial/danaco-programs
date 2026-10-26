#!/usr/bin/env python3
# skill: geckodriver
# danaco-id: danaco-id-1015
# program: geckodriver
# plik: scripts/sesja-w3c.py
"""Pełna sesja WebDriver W3C wobec działającego geckodrivera, bez Selenium (sam protokół HTTP):
/status, nowa sesja Firefoksa bez okna, nawigacja, tytuł, odczyt elementu, wpisanie tekstu,
zrzut ekranu PNG, usunięcie sesji. Wypisuje kolejne kroki; kod 0 przy powodzeniu.
Użycie: sesja-w3c.py PORT ADRES [PLIK_ZRZUTU]"""
import base64
import json
import os
import sys
import urllib.request

FIREFOX = os.environ.get("FIREFOX_BIN", "/danaco-nexus/danaco-programs/web/playwright/firefox-1543/firefox/firefox")


def zapytanie(port, metoda, sciezka, dane=None):
    tresc = None if dane is None else json.dumps(dane).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}{sciezka}", data=tresc, method=metoda,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as odp:
        return json.load(odp)["value"]


def main():
    port, adres = sys.argv[1], sys.argv[2]
    zrzut = sys.argv[3] if len(sys.argv) > 3 else "zrzut.png"
    print("status ready:", zapytanie(port, "GET", "/status")["ready"])
    caps = {"capabilities": {"alwaysMatch": {"browserName": "firefox", "moz:firefoxOptions": {
        "binary": FIREFOX, "args": ["-headless", "--width=1024", "--height=768"]}}}}
    sesja = zapytanie(port, "POST", "/session", caps)
    sid = sesja["sessionId"]
    print("przegladarka:", sesja["capabilities"]["browserName"], sesja["capabilities"]["browserVersion"])
    try:
        zapytanie(port, "POST", f"/session/{sid}/url", {"url": adres})
        print("tytul:", zapytanie(port, "GET", f"/session/{sid}/title"))
        el = zapytanie(port, "POST", f"/session/{sid}/element", {"using": "css selector", "value": "h1"})
        eid = list(el.values())[0]
        print("h1:", zapytanie(port, "GET", f"/session/{sid}/element/{eid}/text"))
        pole = zapytanie(port, "POST", f"/session/{sid}/element", {"using": "css selector", "value": "#imie"})
        pid = list(pole.values())[0]
        zapytanie(port, "POST", f"/session/{sid}/element/{pid}/value", {"text": "Zażółć"})
        wartosc = zapytanie(port, "POST", f"/session/{sid}/execute/sync",
                            {"script": "return document.querySelector('#imie').value", "args": []})
        print("pole:", wartosc)
        png = base64.b64decode(zapytanie(port, "GET", f"/session/{sid}/screenshot"))
        with open(zrzut, "wb") as f:
            f.write(png)
        print("zrzut:", zrzut, png[:4] == b"\x89PNG")
    finally:
        zapytanie(port, "DELETE", f"/session/{sid}")
        print("sesja usunieta")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `geckodriver` · danaco-id-1015 · plik `scripts/sesja-w3c.py`
