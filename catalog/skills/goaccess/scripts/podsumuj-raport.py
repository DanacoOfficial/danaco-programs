#!/usr/bin/env python3
# skill: goaccess
# danaco-id: danaco-id-1218
# program: goaccess
# plik: scripts/podsumuj-raport.py
# Zamienia raport JSON goaccess (-o json) na krótkie podsumowanie tekstowe do raportu diagnostycznego.
import argparse
import json
import sys

PANELE = (
    ("status_codes", "kody odpowiedzi"),
    ("requests", "najczęstsze adresy"),
    ("not_found", "adresy 404"),
    ("hosts", "adresy klientów"),
    ("browsers", "przeglądarki"),
    ("visitors", "dni"),
)


def wiersz_panelu(pozycja):
    tekst = f"{pozycja['hits']['count']:>7}  {pozycja['data']}"
    if isinstance(pozycja.get("avgts"), int) and pozycja["avgts"] > 0:
        tekst += f"  (średnio {pozycja['avgts'] / 1000:.1f} ms, maks. {pozycja.get('maxts', 0) / 1000:.1f} ms)"
    return tekst


def main():
    parser = argparse.ArgumentParser(description="Podsumowanie raportu JSON goaccess")
    parser.add_argument("raport", nargs="?", default="-", help="plik raportu JSON albo - (wejście)")
    parser.add_argument("--ile", type=int, default=5, help="liczba pozycji na panel")
    parser.add_argument("--bez-adresow", action="store_true", help="pomiń panel adresów klientów")
    args = parser.parse_args()

    zrodlo = sys.stdin if args.raport == "-" else open(args.raport, encoding="utf-8")
    dane = json.load(zrodlo)
    ogolne = dane["general"]
    print(f"okres: {ogolne['start_date']} – {ogolne['end_date']}")
    print(f"żądania: {ogolne['total_requests']}, poprawne: {ogolne['valid_requests']}, "
          f"błędne wiersze: {ogolne['failed_requests']}, wykluczone: {ogolne['excluded_hits']}")
    print(f"unikalni odwiedzający: {ogolne['unique_visitors']}, przesłane bajty: {ogolne['bandwidth']}")
    for klucz, nazwa in PANELE:
        if klucz == "hosts" and args.bez_adresow:
            continue
        panel = dane.get(klucz)
        if not panel or not panel.get("data"):
            continue
        print(f"-- {nazwa}:")
        for pozycja in panel["data"][: args.ile]:
            print(wiersz_panelu(pozycja))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `goaccess` · danaco-id-1218 · plik `scripts/podsumuj-raport.py`
