#!/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python
# skill: danaco-assets
# danaco-id: danaco-id-0100
# program: danaco-assets
# plik: scripts/pokrycie-glifow.py
"""Pokrycie glifów kroju: 18 polskich liter, znaki typograficzne, osie i cechy OpenType.

Użycie: pokrycie-glifow.py PLIK [PLIK ...] [--tekst "napis marki"]
Kod wyjścia: 0 gdy każdy plik ma komplet polskich liter (i znaków z --tekst), 1 w przeciwnym razie.
"""
import sys
from fontTools.ttLib import TTFont

POLSKIE = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ"
TYPOGRAFIA = {"„": "cudzysłów dolny", "”": "cudzysłów górny", "–": "półpauza", "—": "pauza",
              "…": "wielokropek", " ": "twarda spacja", "€": "euro", "«": "kątowy", "№": "numero"}
CECHY = ["kern", "liga", "tnum", "lnum", "onum", "case", "ss01", "smcp"]


def raport(sciezka, tekst):
    font = TTFont(sciezka, lazy=True)
    cmap = font.getBestCmap()
    brak_pl = [z for z in POLSKIE if ord(z) not in cmap]
    brak_typ = [f"{z} ({n})" for z, n in TYPOGRAFIA.items() if ord(z) not in cmap]
    brak_tekst = sorted({z for z in tekst if not z.isspace() and ord(z) not in cmap})
    osie = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes} if "fvar" in font else {}
    cechy = set()
    if "GSUB" in font and font["GSUB"].table.FeatureList:
        cechy |= {f.FeatureTag for f in font["GSUB"].table.FeatureList.FeatureRecord}
    if "GPOS" in font and font["GPOS"].table.FeatureList:
        cechy |= {f.FeatureTag for f in font["GPOS"].table.FeatureList.FeatureRecord}
    print(f"== {sciezka}")
    print(f"polskie litery: {len(POLSKIE) - len(brak_pl)}/{len(POLSKIE)}" + (f"  BRAK: {''.join(brak_pl)}" if brak_pl else "  komplet"))
    print("znaki typograficzne: " + ("komplet" if not brak_typ else "brak " + ", ".join(brak_typ)))
    if tekst:
        print("napis: " + ("wszystkie znaki są" if not brak_tekst else "BRAK " + "".join(brak_tekst)))
    print("osie: " + (", ".join(f"{k} {v[0]:g}-{v[2]:g} (domyślnie {v[1]:g})" for k, v in osie.items()) or "brak (krój statyczny)"))
    print("cechy: " + (" ".join(c for c in CECHY if c in cechy) or "brak z listy kontrolnej"))
    return not brak_pl and not brak_tekst


def main(argv):
    tekst = ""
    if "--tekst" in argv:
        i = argv.index("--tekst")
        tekst = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    wyniki = [raport(p, tekst) for p in argv]
    return 0 if all(wyniki) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-assets` · danaco-id-0100 · plik `scripts/pokrycie-glifow.py`
