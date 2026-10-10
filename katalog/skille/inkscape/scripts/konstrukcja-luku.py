#!/usr/bin/env python3
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/konstrukcja-luku.py
"""Konstrukcja geometryczna sygnetu typu łuk z punktem z jawnymi relacjami wymiarów oraz trzy warianty położenia punktu.

Użycie: konstrukcja-luku.py KATALOG [--os 19] [--grubosc 12] [--punkt 6.5] [--noga 22] [--kolor "#FFFFFF"] [--tlo "#1B1B2F"]
Siatka 96 x 96 j., środek łuku (48; 47). Zapisuje w KATALOGU: wariant-1-prog.svg, wariant-2-srodek.svg, wariant-3-domkniecie.svg
oraz wypisuje tabelę relacji (średnica punktu a promień światła łuku, odstęp punkt–łuk a promień punktu, grubość a odstęp).
Kod wyjścia: 0 relacje w tolerancji, 1 któraś relacja poza tolerancją (znak zbudowany „na oko”), 2 błąd użycia.
Skrypt jest szkieletem do przerobienia na własną konstrukcję: zmień figury w `warianty`, zostaw sprawdzanie relacji.
"""
import argparse
import os
import sys

CX, CY = 48.0, 47.0
TOLERANCJA = 0.08


def sygnet(os_r, t, noga, kolor, punkt=None, prawa_noga=None):
    """Łuk o osi os_r i grubości t na dwóch nogach z półokrągłymi stopami; punkt to (x, y, r) albo None; prawa_noga skraca prawą nogę."""
    r_zew, r_wew = os_r + t / 2, os_r - t / 2
    stopa = CY + noga
    s = t / 2
    stopa_p = CY + (noga if prawa_noga is None else prawa_noga)
    d = (f"M{CX - r_zew:g} {stopa:g}V{CY:g}A{r_zew:g} {r_zew:g} 0 0 1 {CX + r_zew:g} {CY:g}V{stopa_p:g}"
         f"A{s:g} {s:g} 0 0 1 {CX + r_wew:g} {stopa_p:g}V{CY:g}A{r_wew:g} {r_wew:g} 0 0 0 {CX - r_wew:g} {CY:g}"
         f"V{stopa:g}A{s:g} {s:g} 0 0 1 {CX - r_zew:g} {stopa:g}Z")
    elementy = [f'<path fill="{kolor}" d="{d}"/>']
    if punkt:
        x, y, r = punkt
        elementy.append(f'<circle fill="{kolor}" cx="{x:g}" cy="{y:g}" r="{r:g}"/>')
    return elementy


def plik(elementy, tlo):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96">'
            f'<rect width="96" height="96" fill="{tlo}"/>' + "".join(elementy) + "</svg>\n")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("katalog")
    p.add_argument("--os", type=float, default=19.0)
    p.add_argument("--grubosc", type=float, default=12.0)
    p.add_argument("--punkt", type=float, default=6.5)
    p.add_argument("--noga", type=float, default=22.0)
    p.add_argument("--kolor", default="#FFFFFF")
    p.add_argument("--tlo", default="#1B1B2F")
    a = p.parse_args()
    os.makedirs(a.katalog, exist_ok=True)
    swiatlo = a.os - a.grubosc / 2
    relacje = [
        ("srednica punktu = promien swiatla luku", 2 * a.punkt, swiatlo),
        ("odstep punkt-luk = promien punktu", swiatlo - a.punkt, a.punkt),
        ("noga = os luku + 3", a.noga, a.os + 3),
    ]
    zle = 0
    print("relacja\twartosc\tcel\twynik")
    for nazwa, w, cel in relacje:
        ok = abs(w - cel) / cel <= TOLERANCJA
        zle += not ok
        print(f"{nazwa}\t{w:g}\t{cel:g}\t{'OK' if ok else 'POZA'}")
    stopa = CY + a.noga
    warianty = {
        "wariant-1-prog": (CX, stopa, a.punkt),
        "wariant-2-srodek": (CX, CY, a.punkt),
        "wariant-3-domkniecie": (CX + a.os, stopa, a.punkt),
    }
    skrocona = a.noga - 2 * a.punkt - a.grubosc / 2
    for nazwa, punkt in warianty.items():
        prawa = skrocona if nazwa == "wariant-3-domkniecie" else None
        with open(f"{a.katalog}/{nazwa}.svg", "w", encoding="utf-8") as f:
            f.write(plik(sygnet(a.os, a.grubosc, a.noga, a.kolor, punkt, prawa), a.tlo))
    print(f"zapisano: {', '.join(n + '.svg' for n in warianty)}")
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
