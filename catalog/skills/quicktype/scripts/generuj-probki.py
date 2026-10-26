#!/usr/bin/env python3
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/generuj-probki.py
"""Zapisuje deterministyczny zbiór odpowiedzi API faktur (JSON) do katalogu.

Zbiór odtwarza zmienność prawdziwego API: pola opcjonalne i zerowalne, liczba
raz całkowita, raz ułamkowa, identyfikatory liczbowe w napisach, wyliczenie,
daty, mapa o dowolnych kluczach. Z opcją --dryf odpowiedzi mają format po
zmianie po stronie dostawcy.
"""
import argparse
import json
import random
import sys
from pathlib import Path

STATUSY = ["nowa", "wyslana", "oplacona", "anulowana", "korekta"]
STAWKI = ["23", "8", "5", "zw"]
MIASTA = [("Warszawa", "00-001"), ("Kraków", "30-002"), ("Gdańsk", "80-003"), ("Wrocław", "50-004"),
          ("Poznań", "60-005"), ("Łódź", "90-006"), ("Lublin", "20-007"), ("Katowice", "40-008"),
          ("Szczecin", "70-009"), ("Białystok", "15-010")]
FIRMY = ["Alfa", "Beta", "Gamma", "Delta", "Omega", "Sigma", "Lambda", "Kappa"]
KRAJE = ["PL"] * 18 + ["DE", "DE", "CZ", "SK"]
METODY = ["przelew", "karta", "blik", "gotówka"]
PRZYMIOTNIKI = ["Mały", "Duży", "Biały", "Czarny", "Żółty", "Gruby", "Cienki", "Twardy", "Miękki", "Szybki",
                "Mocny", "Lekki", "Ciężki", "Okrągły", "Płaski", "Długi", "Krótki", "Szeroki", "Wąski", "Głęboki"]
RZECZOWNIKI = ["kubek", "zeszyt", "długopis", "segregator", "marker", "notes", "karton", "worek", "pojemnik", "stojak"]
NAZWY = [f"{p} {r}" for p in PRZYMIOTNIKI for r in RZECZOWNIKI]


def adres(rng):
    miasto, kod = rng.choice(MIASTA)
    wynik = {"ulica": f"ul. Polna {rng.randint(1, 99)}", "kod": kod, "miasto": miasto}
    if rng.random() < 0.5:
        wynik["kraj"] = rng.choice(KRAJE)
    return wynik


def podmiot(rng, osoba_prywatna):
    wynik = {"nazwa": rng.choice(FIRMY) + " Sp. z o.o.", "adres": adres(rng)}
    wynik["nip"] = None if osoba_prywatna else "".join(str(rng.randint(0, 9)) for _ in range(10))
    if rng.random() < 0.6:
        wynik["email"] = f"biuro{rng.randint(1, 99)}@przyklad.pl"
    return wynik


def pozycje(rng):
    lista = []
    for lp in range(1, rng.randint(1, 4) + 1):
        ilosc = rng.choice([1, 2, 3, 5, 2.5, 0.5])
        lista.append({
            "lp": lp,
            "nazwa": rng.choice(NAZWY),
            "ilosc": ilosc,
            "cena_netto": rng.choice([10, 24.99, 7.5, 100, 3.2]),
            "vat": rng.choice(STAWKI),
        })
    return lista


def faktura(rng, numer, dryf):
    pozycje_faktury = pozycje(rng)
    wynik = {
        "id": 1000 + numer,
        "numer": f"FV/2026/{numer:04d}",
        "status": rng.choices(STATUSY, weights=[10, 25, 60, 4, 1])[0],
        "data_wystawienia": f"2026-0{rng.randint(1, 9)}-{rng.randint(10, 28)}",
        "sprzedawca": podmiot(rng, False),
        "nabywca": podmiot(rng, rng.random() < 0.3),
        "pozycje": pozycje_faktury,
        "kwota_brutto": round(sum(p["ilosc"] * p["cena_netto"] for p in pozycje_faktury) * 1.23, 2),
        "uwagi": rng.choice([None, None, "Płatne przelewem", "Dostawa kurierem"]),
        "tagi": rng.sample(["pilne", "cykliczna", "eksport"], rng.randint(0, 2)),
        "metadane": {rng.choice(["zrodlo", "operator", "kanal", "wersja"]): rng.choice(["api", "panel", "import"])},
    }
    if rng.random() < 0.5:
        wynik["termin_platnosci"] = f"2026-1{rng.randint(0, 2)}-{rng.randint(10, 28)}"
    if rng.random() < 0.4:
        wynik["rabat_procent"] = rng.choice([5, 10, 12.5])
    if rng.random() < 0.5:
        wynik["platnosci"] = [{"metoda": rng.choice(METODY),
                               "kwota": wynik["kwota_brutto"],
                               "data_czasu": f"2026-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}T10:{rng.randint(10, 59)}:00Z"}]
    if dryf:
        wynik["kwota_brutto"] = str(wynik["kwota_brutto"])
        wynik["rabat_procent"] = wynik.get("rabat_procent")
        wynik["waluta"] = rng.choice(["PLN", "EUR"])
    return wynik


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("katalog", help="katalog docelowy (tworzony)")
    parser.add_argument("-n", type=int, default=12, help="liczba odpowiedzi (domyślnie 12)")
    parser.add_argument("--ziarno", type=int, default=7, help="ziarno generatora (domyślnie 7)")
    parser.add_argument("--dryf", action="store_true", help="format po zmianie po stronie dostawcy")
    argumenty = parser.parse_args()
    if argumenty.n < 1:
        parser.error("-n musi być dodatnie")
    katalog = Path(argumenty.katalog)
    katalog.mkdir(parents=True, exist_ok=True)
    rng = random.Random(argumenty.ziarno)
    for numer in range(1, argumenty.n + 1):
        sciezka = katalog / f"faktura-{numer:03d}.json"
        sciezka.write_text(json.dumps(faktura(rng, numer, argumenty.dryf), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"zapisano {argumenty.n} plików w {katalog}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/generuj-probki.py`
