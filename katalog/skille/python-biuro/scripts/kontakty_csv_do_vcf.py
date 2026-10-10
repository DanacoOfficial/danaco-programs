#!/usr/bin/env python3
# skill: python-biuro
# danaco-id: danaco-id-0436
# program: python-biuro
# plik: scripts/kontakty_csv_do_vcf.py
"""Zamienia CSV z kontaktami na plik vCard 3.0 gotowy do importu w Google, Outlooku i telefonach.

Użycie: python-biuro kontakty_csv_do_vcf.py kontakty.csv kontakty.vcf
Kolumny CSV (nagłówek, UTF-8, separator przecinek): imie, nazwisko, telefon, email, firma.
Telefon zapisuje w formacie E.164 (+48 dla numerów 9-cyfrowych), każdą wizytówkę po zapisie
wczytuje z powrotem i porównuje nazwę; kod 1, gdy któryś wiersz trzeba było pominąć.
"""
import csv
import re
import sys

import vobject


def telefon_e164(tekst):
    cyfry = re.sub(r"[^\d+]", "", tekst or "")
    if re.fullmatch(r"\d{9}", cyfry):
        return "+48" + cyfry
    if cyfry.startswith("0048"):
        return "+" + cyfry[2:]
    return cyfry


def wizytowka(wiersz):
    karta = vobject.vCard()
    imie, nazwisko = wiersz.get("imie", "").strip(), wiersz.get("nazwisko", "").strip()
    karta.add("n").value = vobject.vcard.Name(family=nazwisko, given=imie)
    karta.add("fn").value = f"{imie} {nazwisko}".strip()
    if wiersz.get("telefon"):
        tel = karta.add("tel")
        tel.value = telefon_e164(wiersz["telefon"])
        tel.type_param = "CELL"
    if wiersz.get("email"):
        mail = karta.add("email")
        mail.value = wiersz["email"].strip()
        mail.type_param = "WORK"
    if wiersz.get("firma"):
        karta.add("org").value = [wiersz["firma"].strip()]
    return karta


def main():
    if len(sys.argv) != 3:
        sys.exit("użycie: kontakty_csv_do_vcf.py kontakty.csv kontakty.vcf")
    zapisane, pominiete = [], 0
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as plik:
        for numer, wiersz in enumerate(csv.DictReader(plik), start=2):
            if not (wiersz.get("imie") or wiersz.get("nazwisko")):
                print(f"wiersz {numer}: brak imienia i nazwiska, pominięty", file=sys.stderr)
                pominiete += 1
                continue
            karta = wizytowka(wiersz)
            if vobject.readOne(karta.serialize()).fn.value != karta.fn.value:
                print(f"wiersz {numer}: wizytówka nie przeszła kontroli odczytu", file=sys.stderr)
                pominiete += 1
                continue
            zapisane.append(karta.serialize())
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as wynik:
        wynik.write("".join(zapisane))
    print(f"zapisano {len(zapisane)} wizytówek do {sys.argv[2]}, pominięto {pominiete}")
    sys.exit(1 if pominiete else 0)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-biuro` · danaco-id-0436 · plik `scripts/kontakty_csv_do_vcf.py`
