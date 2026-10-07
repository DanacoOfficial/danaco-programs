#!/usr/bin/env python3
"""CER i WER wyniku OCR wzgledem tekstu wzorcowego (odleglosc Levenshteina, bez zaleznosci).

Uzycie: python3 cer.py wzorzec.txt wynik_ocr.txt [--bez-wielkosci] [--bez-interpunkcji]
Normalizacja: biale znaki do pojedynczej spacji, scalone przeniesienia „wy-\\nraz”.
CER = bledne znaki / znaki wzorca; WER = bledne slowa / slowa wzorca. Wypisuje tez bledy polskich liter.
Progi orientacyjne: CER < 1% dobry skan drukowany, 1-3% poprawny, > 5% wymaga poprawy obrazu lub innego OCR.
"""
import re
import sys


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def norm(t, wielkosc, interp):
    t = re.sub(r"(\w)[-‐]\s*\n\s*(\w)", r"\1\2", t)
    t = re.sub(r"\s+", " ", t).strip()
    if not wielkosc:
        t = t.lower()
    if not interp:
        t = re.sub(r"[^\w\s]", "", t)
    return t


def main():
    wz, oc = (open(p, encoding="utf-8").read() for p in sys.argv[1:3])
    wielk = "--bez-wielkosci" not in sys.argv
    interp = "--bez-interpunkcji" not in sys.argv
    a, b = norm(wz, wielk, interp), norm(oc, wielk, interp)
    cer = lev(a, b) / max(1, len(a))
    wa, wb = a.split(), b.split()
    wer = lev(wa, wb) / max(1, len(wa))
    pl = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ"
    ile_pl = sum(a.count(c) for c in pl)
    zgub_pl = max(0, ile_pl - sum(b.count(c) for c in pl))
    print(f"CER {100*cer:.2f}%  WER {100*wer:.2f}%  znakow {len(a)}  polskich liter {ile_pl}, brakuje {zgub_pl}")


if __name__ == "__main__":
    main()
