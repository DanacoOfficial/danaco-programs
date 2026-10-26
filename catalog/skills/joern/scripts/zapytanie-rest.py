# skill: joern
# danaco-id: danaco-id-0066
# program: joern
# plik: scripts/zapytanie-rest.py
import argparse
import json
import sys
import time
import urllib.error
import urllib.request


def wyslij_zapytanie(adres, zapytanie, limit_sekund):
    """Serwer Joern startuje kilkadziesiąt sekund, więc odmowę połączenia ponawiamy do limitu czasu."""
    tresc = json.dumps({"query": zapytanie}).encode("utf-8")
    koniec = time.monotonic() + limit_sekund
    while True:
        zadanie = urllib.request.Request(f"{adres}/query", data=tresc, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(zadanie, timeout=30) as odpowiedz:
                return json.load(odpowiedz)["uuid"]
        except (urllib.error.URLError, ConnectionError):
            if time.monotonic() >= koniec:
                raise
            time.sleep(1)


def pobierz_wynik(adres, identyfikator, limit_sekund):
    koniec = time.monotonic() + limit_sekund
    while time.monotonic() < koniec:
        try:
            with urllib.request.urlopen(f"{adres}/result/{identyfikator}", timeout=30) as odpowiedz:
                wynik = json.load(odpowiedz)
        except urllib.error.HTTPError:
            wynik = {}
        if wynik.get("success") and "stdout" in wynik:
            return wynik["stdout"]
        time.sleep(0.5)
    return None


def main():
    parser = argparse.ArgumentParser(description="Wysyła zapytanie CPGQL do serwera REST Joern i wypisuje wynik")
    parser.add_argument("zapytanie", help="zapytanie w Scali, np. 1+1")
    parser.add_argument("--port", type=int, default=14150)
    parser.add_argument("--limit", type=int, default=60, help="czas oczekiwania na wynik w sekundach")
    argumenty = parser.parse_args()
    adres = f"http://127.0.0.1:{argumenty.port}"
    identyfikator = wyslij_zapytanie(adres, argumenty.zapytanie, argumenty.limit)
    wynik = pobierz_wynik(adres, identyfikator, argumenty.limit)
    if wynik is None:
        sys.exit("BŁĄD: brak wyniku w limicie czasu")
    print(wynik)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `joern` · danaco-id-0066 · plik `scripts/zapytanie-rest.py`
