#!/usr/bin/env python3
# skill: ksef-narzedzia
# danaco-id: danaco-id-0103
# program: ksef-narzedzia
# plik: scripts/kontrola-fa3.py
"""Kontrola merytoryczna faktury FA(3) - to, czego XSD nie sprawdza.

Uzycie: python3 kontrola-fa3.py faktura.xml [faktura2.xml ...]
Sprawdza: sumy kontrolne NIP sprzedawcy i nabywcy, zgodnosc wierszy z P_13_x (netto wg stawki),
P_14_x z netto x stawka, P_15 = suma netto + VAT, ilosc x cena = wartosc wiersza, daty (P_1 nie
z przyszlosci, termin platnosci >= P_1), numer rachunku (suma kontrolna IBAN PL), dane korekty dla KOR.
Kod wyjscia: 0 - bez bledow, 2 - sa bledy (ostrzezenia nie zmieniaja kodu).
"""
import sys
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

# stawka (P_12) -> (pole P_13/P_14, stawka procentowa lub None gdy bez VAT)
STAWKI = {"23": ("1", 23), "22": ("1", 22), "8": ("2", 8), "7": ("2", 7), "5": ("3", 5),
          "4": ("4", 4), "3": ("4", 3), "0 KR": ("6_1", None), "0 WDT": ("6_2", None),
          "0 EX": ("6_3", None), "zw": ("7", None), "np I": ("8", None), "np II": ("9", None),
          "oo": ("10", None)}
GR = Decimal("0.01")


def lok(el):
    return el.tag.rsplit("}", 1)[-1]


def znajdz(el, *sciezka):
    for krok in sciezka:
        if el is None:
            return None
        el = next((d for d in el if lok(d) == krok), None)
    return el


def tekst(el, *sciezka):
    e = znajdz(el, *sciezka)
    return e.text.strip() if e is not None and e.text else None


def dec(x):
    return Decimal(x) if x not in (None, "") else Decimal(0)


def nip_ok(n):
    w = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    return n and len(n) == 10 and n.isdigit() and sum(int(a) * b for a, b in zip(n, w)) % 11 == int(n[9])


def iban_pl_ok(nrb):
    n = nrb.replace(" ", "")
    if n.startswith("PL"):
        n = n[2:]
    if len(n) != 26 or not n.isdigit():
        return False
    return int(n[2:] + "2521" + n[:2]) % 97 == 1   # PL = 25 21


def kontroluj(plik):
    bledy, uwagi = [], []
    root = ET.parse(plik).getroot()
    fa = znajdz(root, "Fa")
    for podm in ("Podmiot1", "Podmiot2"):
        nip = tekst(root, podm, "DaneIdentyfikacyjne", "NIP")
        if nip is not None and not nip_ok(nip):
            bledy.append(f"{podm}: NIP {nip} ma zla sume kontrolna")
        if podm == "Podmiot2" and nip is None:
            uwagi.append("nabywca bez NIP (konsument lub podmiot zagraniczny?) - sprawdz BrakID/KodUE")
    rodzaj = tekst(fa, "RodzajFaktury")
    # wiersze
    netto = {}
    for w in (d for d in fa if lok(d) == "FaWiersz"):
        nr = tekst(w, "NrWierszaFa")
        st = tekst(w, "P_12")
        if tekst(w, "P_11A") and not tekst(w, "P_11"):
            uwagi.append(f"wiersz {nr}: wartosc brutto (P_11A) - sumy netto nie sprawdzane")
            continue
        p11 = dec(tekst(w, "P_11"))
        il, cena = tekst(w, "P_8B"), tekst(w, "P_9A")
        if il and cena and (dec(il) * dec(cena)).quantize(GR, ROUND_HALF_UP) != p11.quantize(GR):
            bledy.append(f"wiersz {nr}: ilosc {il} x cena {cena} != wartosc {p11}")
        if st not in STAWKI:
            bledy.append(f"wiersz {nr}: nieznana stawka P_12={st}")
            continue
        netto[st] = netto.get(st, Decimal(0)) + p11
    if rodzaj in ("VAT", "ZAL", "UPR") or rodzaj is None:
        suma = Decimal(0)
        for st, kw in netto.items():
            pole, proc = STAWKI[st]
            p13 = dec(tekst(fa, f"P_13_{pole}"))
            if kw.quantize(GR) != p13.quantize(GR):
                bledy.append(f"stawka {st}: suma wierszy {kw} != P_13_{pole}={p13}")
        for pole in {v[0] for v in STAWKI.values()} | {"5", "11"}:
            p13 = dec(tekst(fa, f"P_13_{pole}"))
            suma += p13
            proc = next((v[1] for k, v in STAWKI.items() if v[0] == pole and k in netto), None)
            if proc is None:
                proc = {"1": 23, "2": 8, "3": 5, "4": 4}.get(pole)
            if pole in ("1", "2", "3", "4") and p13:
                p14 = dec(tekst(fa, f"P_14_{pole}"))
                oczek = (p13 * proc / 100).quantize(GR, ROUND_HALF_UP)
                if abs(p14 - oczek) > GR:
                    bledy.append(f"P_14_{pole}={p14}, a {p13} x {proc}% = {oczek}")
                suma += p14
            elif pole == "5":
                suma += dec(tekst(fa, "P_14_5"))
        p15 = dec(tekst(fa, "P_15"))
        if suma.quantize(GR) != p15.quantize(GR):
            bledy.append(f"P_15={p15}, a suma netto + VAT = {suma}")
    if rodzaj and rodzaj.startswith("KOR") and znajdz(fa, "DaneFaKorygowanej") is None:
        bledy.append("faktura korygujaca bez DaneFaKorygowanej")
    p1 = tekst(fa, "P_1")
    if p1 and date.fromisoformat(p1) > date.today():
        bledy.append(f"data wystawienia P_1={p1} z przyszlosci")
    for t in (fa.iter() if fa is not None else []):
        if lok(t) == "Termin" and t.text and p1 and t.text.strip() < p1:
            bledy.append(f"termin platnosci {t.text.strip()} przed data wystawienia {p1}")
        if lok(t) == "NrRB" and t.text and len(t.text.strip().replace(" ", "")) in (26, 28) and not iban_pl_ok(t.text.strip()):
            bledy.append(f"rachunek {t.text.strip()} ma zla sume kontrolna IBAN")
    return bledy, uwagi


def main():
    kod = 0
    for plik in sys.argv[1:]:
        bledy, uwagi = kontroluj(plik)
        print(f"{'BLAD' if bledy else 'OK'}\t{plik}")
        for b in bledy:
            print(f"  blad:  {b}")
        for u in uwagi:
            print(f"  uwaga: {u}")
        kod = 2 if bledy else kod
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ksef-narzedzia` · danaco-id-0103 · plik `scripts/kontrola-fa3.py`
