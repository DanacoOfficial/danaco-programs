#!/usr/bin/env python3
# skill: ksef
# danaco-id: danaco-id-0102
# program: ksef
# plik: scripts/pobierz-faktury.py
"""Pobiera faktury z KSeF do katalogu: okna po 90 dni, strony po 250, pliki XML i indeks TSV.

Użycie:
  pobierz-faktury.py --od 2026-07-01 --do 2026-10-10 --katalog faktury [--podmiot Subject2] [--data-typ PermanentStorage]

Wymaga zalogowanego profilu ksef (HOME i KSEF_CLI_TOKEN_STORE_KEY jak w SKILL.md). Ponowne uruchomienie
pomija pliki, które już leżą w katalogu, więc po przerwaniu wystarczy powtórzyć polecenie.
Domyślnie data-typ to PermanentStorage: faktura wystawiona 30 września, a odebrana 2 października trafia do
okna października, a przy Issue wypadłaby poza okno. Kod wyjścia: 0 - komplet, 1 - błąd KSeF lub zakres.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

OKNO_DNI = 90
STRONA = 250
PROBY_LIMITU = 6
MAKS_CZEKANIA_S = 900
WZORZEC_CZEKANIA = re.compile(r"Retry-After: (\d+)")


def ksef(*argumenty):
    for _ in range(PROBY_LIMITU):
        wynik = subprocess.run(["ksef", "--json", *argumenty], capture_output=True, text=True)
        try:
            odpowiedz = json.loads(wynik.stdout)
        except json.JSONDecodeError:
            raise SystemExit(f"ksef {argumenty[0]}: odpowiedź nie jest JSON-em: {wynik.stderr.strip()[:300]}")
        if odpowiedz.get("ok"):
            return odpowiedz["data"]
        blad = (odpowiedz.get("errors") or [{}])[0]
        if blad.get("code") != "RATE_LIMIT":
            raise SystemExit(f"ksef {' '.join(argumenty[:2])}: {blad.get('code')} {blad.get('message')} {blad.get('hint', '')}")
        czas = WZORZEC_CZEKANIA.search(f"{blad.get('message', '')} {blad.get('hint', '')}")
        czekaj = int(czas.group(1)) + 1 if czas else 60
        if czekaj > MAKS_CZEKANIA_S:
            raise SystemExit(f"ksef {' '.join(argumenty[:2])}: limit godzinowy KSeF, następna próba za {czekaj} s; "
                             "powtórz polecenie później, pobrane pliki zostaną pominięte")
        time.sleep(czekaj)
    raise SystemExit(f"ksef {' '.join(argumenty[:2])}: limit żądań nie ustąpił po {PROBY_LIMITU} próbach")


def okna(od, do):
    poczatek = od
    while poczatek <= do:
        koniec = min(poczatek + timedelta(days=OKNO_DNI - 1), do)
        yield poczatek, koniec
        poczatek = koniec + timedelta(days=1)


def faktury_okna(od, do, podmiot, typ_daty):
    numer_strony = 0
    while True:
        dane = ksef("invoice", "list", "--from", od.isoformat(), "--to", do.isoformat(), "--subject-type", podmiot,
                    "--date-type", typ_daty, "--page-size", str(STRONA), "--page-offset", str(numer_strony),
                    "--sort-order", "Asc")
        yield from dane["items"]
        if dane.get("is_truncated"):
            raise SystemExit(f"okno {od}..{do}: KSeF obciął wynik (limit zapytania); zmniejsz okno stałą OKNO_DNI")
        if not dane["has_more"]:
            return
        numer_strony += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--od", required=True, type=date.fromisoformat)
    ap.add_argument("--do", required=True, type=date.fromisoformat)
    ap.add_argument("--katalog", required=True)
    ap.add_argument("--podmiot", default="Subject2", help="Subject1 sprzedaż, Subject2 zakup (domyślnie), Subject3, SubjectAuthorized")
    ap.add_argument("--data-typ", default="PermanentStorage", help="Issue, Invoicing albo PermanentStorage")
    a = ap.parse_args()
    if a.od > a.do:
        raise SystemExit("--od jest późniejsze niż --do")
    katalog = Path(a.katalog)
    katalog.mkdir(parents=True, exist_ok=True)
    indeks = katalog / "indeks.tsv"
    znane = set()
    if indeks.exists():
        with open(indeks, encoding="utf-8", newline="") as f:
            znane = {w[0] for w in csv.reader(f, delimiter="\t")}
    nowe = pobrane = 0
    with open(indeks, "a", encoding="utf-8", newline="") as f:
        zapis = csv.writer(f, delimiter="\t")
        for poczatek, koniec in okna(a.od, a.do):
            for p in faktury_okna(poczatek, koniec, a.podmiot, a.data_typ):
                numer_ksef = p["ksefNumber"]
                plik = katalog / f"{numer_ksef}.xml"
                if not plik.exists():
                    ksef("invoice", "download", "--ksef-number", numer_ksef, "--out", str(plik), "--overwrite")
                    pobrane += 1
                if numer_ksef not in znane:
                    sprzedawca = p.get("seller", {}).get("nip", "")
                    zapis.writerow([numer_ksef, p.get("invoiceNumber", ""), p.get("issueDate", ""), sprzedawca,
                                    p.get("currency", ""), p.get("grossAmount", ""), p.get("invoiceType", "")])
                    znane.add(numer_ksef)
                    nowe += 1
    print(f"pobrano plików: {pobrane}, nowych wierszy indeksu: {nowe}, katalog: {katalog}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(1)
        raise

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ksef` · danaco-id-0102 · plik `scripts/pobierz-faktury.py`
