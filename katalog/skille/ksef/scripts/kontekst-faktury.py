#!/usr/bin/env python3
# skill: ksef
# danaco-id: danaco-id-0102
# program: ksef
# plik: scripts/kontekst-faktury.py
"""Sprawdza przed budową faktury to, czego nie widzi ani schemat, ani KSeF: status VAT nabywcy i kurs waluty.

Użycie: kontekst-faktury.py dane.json

Czyta ten sam JSON co buduj-fa3.py. Dla nabywcy z NIP pyta wykaz podatników VAT (biala-lista-vat) o status w dniu
wystawienia i zgłasza nazwę różną od rejestrowej, a dla faktury w walucie pyta NBP (nbp-kursy do-faktury) o kurs z dnia roboczego przed datą
obowiązku podatkowego i porównuje go z polem kurs. Kody wyjścia: 0 - zgodne, 1 - rozbieżność lub brak danych.
"""
import json
import subprocess
import sys
from decimal import Decimal


def polecenie_json(*argumenty):
    wynik = subprocess.run(argumenty, capture_output=True, text=True)
    if wynik.returncode != 0:
        raise SystemExit(f"{argumenty[0]}: kod {wynik.returncode}: {(wynik.stderr or wynik.stdout).strip()[:300]}")
    return json.loads(wynik.stdout)


def status_nabywcy(nip, data, nazwa_w_danych):
    odpowiedz = polecenie_json("biala-lista-vat", "--data", data, "nip", nip)
    podmiot = odpowiedz["result"]["subject"]
    if podmiot is None:
        return f"BRAK: NIP {nip} nie występuje w wykazie na dzień {data}"
    uwaga = ""
    if nazwa_w_danych and " ".join(nazwa_w_danych.upper().split()) != " ".join(podmiot["name"].upper().split()):
        uwaga = f"; UWAGA nazwa w danych '{nazwa_w_danych}' różni się od rejestru"
    return f"{podmiot['statusVat']}: {podmiot['name']} (stan na {data}){uwaga}"


def kontrola_kursu(dane):
    obowiazek = dane.get("data_sprzedazy") or dane["data_wystawienia"]
    nbp = polecenie_json("nbp-kursy", "do-faktury", dane["waluta"], obowiazek)
    podany = Decimal(str(dane["kurs"]))
    oczekiwany = Decimal(str(nbp["kurs"]))
    zgodny = podany == oczekiwany
    opis = f"kurs w danych {podany}, NBP {oczekiwany} ({nbp['tabela']} z {nbp['data_tabeli']}, obowiązek {obowiazek})"
    return zgodny, opis


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        dane = json.load(f)
    kod = 0
    nip = str(dane.get("nabywca", {}).get("nip", "")).replace("-", "")
    if nip:
        wynik = status_nabywcy(nip, dane["data_wystawienia"], dane["nabywca"].get("nazwa", ""))
        print(f"nabywca: {wynik}")
        if not wynik.startswith("Czynny"):
            kod = 1
    else:
        print("nabywca: bez NIP, status VAT nie dotyczy")
    if dane.get("waluta", "PLN") != "PLN":
        if "kurs" not in dane:
            print("kurs: faktura w walucie bez pola kurs")
            kod = 1
        else:
            zgodny, opis = kontrola_kursu(dane)
            print(f"kurs: {'zgodny' if zgodny else 'ROZBIEZNOSC'}: {opis}")
            kod = kod if zgodny else 1
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ksef` · danaco-id-0102 · plik `scripts/kontekst-faktury.py`
