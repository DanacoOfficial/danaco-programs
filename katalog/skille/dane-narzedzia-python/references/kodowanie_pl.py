#!/usr/bin/env python3
"""Rozstrzyga kodowanie polskiego pliku tekstowego tam, gdzie charset-normalizer myli
ISO-8859-2 z innymi kodowaniami jednobajtowymi. Dekoduje plik każdym kandydatem i punktuje:
+1 za polską literę diakrytyczną, -3 za znak spoza polskiego tekstu (mojibake), -50 za błąd.
Użycie: kodowanie_pl.py PLIK [PLIK...]   -> PLIK<TAB>kodowanie<TAB>pewnosc<TAB>drugie(punkty)"""
import sys

KANDYDACI = ["utf-8", "cp1250", "iso-8859-2", "cp852", "mac_latin2", "utf-16"]
POLSKIE = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")
DOZWOLONE = set("„”–—…«»°§€·’‘“")


def punkty(tekst):
    p = 0
    for z in tekst:
        if z in POLSKIE:
            p += 1
        elif ord(z) > 127 and z not in DOZWOLONE:
            p -= 3
        elif ord(z) < 32 and z not in "\r\n\t":
            p -= 3
    return p


def ocen(dane):
    wyniki = []
    for k in KANDYDACI:
        try:
            t = dane.decode(k)
        except (UnicodeDecodeError, UnicodeError):
            wyniki.append((-50, k))
            continue
        if k == "utf-16" and not dane[:2] in (b"\xff\xfe", b"\xfe\xff"):
            wyniki.append((-50, k))
            continue
        wyniki.append((punkty(t), k))
    wyniki.sort(reverse=True)
    return wyniki


for sciezka in sys.argv[1:]:
    dane = open(sciezka, "rb").read()
    if dane.startswith(b"\xef\xbb\xbf"):
        print(f"{sciezka}\tutf-8-sig\tpewne\tBOM")
        continue
    w = ocen(dane)
    (p1, k1), (p2, k2) = w[0], w[1]
    if p1 <= 0:
        pewnosc = "brak polskich liter"
    elif p1 == p2:
        pewnosc = "remis"
    else:
        pewnosc = "pewne" if p1 - p2 >= 3 else "niepewne"
    print(f"{sciezka}\t{k1}\t{pewnosc}\t{k2}({p2}) vs {p1}")
