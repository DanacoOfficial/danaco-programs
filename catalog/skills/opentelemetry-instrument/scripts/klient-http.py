# skill: opentelemetry-instrument
# danaco-id: danaco-id-0315
# program: opentelemetry-instrument
# plik: scripts/klient-http.py
import argparse
import time

import requests


def wczytaj_argumenty():
    parser = argparse.ArgumentParser(
        description="Wysyła kolejne żądania GET do lokalnego serwera i wypisuje średni czas jednego żądania."
    )
    parser.add_argument("liczba", type=int, help="liczba żądań")
    parser.add_argument("port", type=int, help="port serwera na 127.0.0.1")
    parser.add_argument("sciezka", nargs="?", default="/zdrowie", help="ścieżka żądania")
    return parser.parse_args()


def wyslij_zadania(liczba, adres):
    sesja = requests.Session()
    start = time.perf_counter()
    for _ in range(liczba):
        sesja.get(adres).raise_for_status()
    return (time.perf_counter() - start) / liczba * 1000


def main():
    argumenty = wczytaj_argumenty()
    if argumenty.liczba < 1:
        raise SystemExit("liczba żądań musi być dodatnia")
    adres = "http://127.0.0.1:%d%s" % (argumenty.port, argumenty.sciezka)
    try:
        sredni_czas_ms = wyslij_zadania(argumenty.liczba, adres)
    except requests.RequestException as blad:
        raise SystemExit("żądanie do %s nie powiodło się: %s" % (adres, blad))
    print("%d żądań: %.3f ms/żądanie" % (argumenty.liczba, sredni_czas_ms))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `opentelemetry-instrument` · danaco-id-0315 · plik `scripts/klient-http.py`
