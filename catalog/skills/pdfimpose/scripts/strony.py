#!/usr/bin/env python3
# skill: pdfimpose
# danaco-id: danaco-id-0430
# program: pdfimpose
# plik: scripts/strony.py
"""PDF próbny o zadanym wymiarze strony, z napisem na każdej stronie (makiety do impozycji).

Użycie: strony.py WYNIK.pdf SZEROKOSC_MM WYSOKOSC_MM LICZBA_STRON NAPIS
Przy jednej stronie napis jest bez numeru, przy wielu ma numer dwucyfrowy (K01, K02…).
Do renderowania używa weasyprint z katalogu programów.
"""
import subprocess
import sys


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    wynik, szer, wys, liczba, napis = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    strony = [napis] if liczba == 1 else [f"{napis}{i:02d}" for i in range(1, liczba + 1)]
    html = (
        '<html><head><meta charset="utf-8"><style>'
        f"@page{{size:{szer}mm {wys}mm;margin:0}}"
        "div{height:100vh;display:flex;align-items:center;justify-content:center;"
        "font:bold 18pt sans-serif;page-break-after:always}"
        "</style></head><body>"
        + "".join(f"<div>{s}</div>" for s in strony)
        + "</body></html>"
    )
    subprocess.run(["weasyprint", "-", wynik], input=html.encode("utf-8"), check=True)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdfimpose` · danaco-id-0430 · plik `scripts/strony.py`
