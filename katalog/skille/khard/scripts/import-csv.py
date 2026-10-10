#!/usr/bin/python3
# skill: khard
# danaco-id: danaco-id-0289
# program: khard
# plik: scripts/import-csv.py
"""Zamienia CSV z kolumnami imie, nazwisko, email, telefon (opcjonalnie firma) na wizytówki vCard 3.0
w katalogu vdir. UID pochodzi ze skrótu adresu e-mail, więc ponowny import nadpisuje zamiast dublować.
Użycie: /usr/bin/python3 import-csv.py PLIK.csv KATALOG_VDIR"""
import csv
import hashlib
import os
import sys

sys.path.insert(0, "/danaco-nexus/danaco-programs/poczta/kalendarze-cli/program/usr/lib/python3/dist-packages")
import vobject

plik_csv, katalog = sys.argv[1:3]
os.makedirs(katalog, exist_ok=True)
liczba = 0
for w in csv.DictReader(open(plik_csv, encoding="utf-8-sig")):
    k = vobject.vCard()
    k.add("uid").value = "klient-" + hashlib.sha1(w["email"].strip().lower().encode()).hexdigest()[:16]
    k.add("fn").value = f"{w['imie'].strip()} {w['nazwisko'].strip()}"
    k.add("n").value = vobject.vcard.Name(family=w["nazwisko"].strip(), given=w["imie"].strip())
    if w.get("firma"):
        k.add("org").value = [w["firma"].strip()]
    e = k.add("email")
    e.value = w["email"].strip()
    e.type_param = "WORK"
    if w.get("telefon"):
        t = k.add("tel")
        t.value = w["telefon"].strip()
        t.type_param = "CELL"
    with open(os.path.join(katalog, k.uid.value + ".vcf"), "w", encoding="utf-8", newline="") as f:
        f.write(k.serialize())
    liczba += 1
print(f"zapisano wizytówek: {liczba}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `khard` · danaco-id-0289 · plik `scripts/import-csv.py`
