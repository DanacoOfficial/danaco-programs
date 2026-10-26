#!/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python
# skill: fonttools
# danaco-id: danaco-id-0562
# program: fonttools
# plik: scripts/napis-na-krzywe.py
"""Napis z pliku kroju jako krzywe SVG: kształtowanie HarfBuzz (kerning GPOS, ligatury, cechy OpenType),
osie kroju zmiennego, światło między literami (tracking) i jedna ścieżka albo ścieżka na glif.

Użycie: napis-na-krzywe.py KROJ.ttf "Napis" -o napis.svg [--osie wght=700] [--cechy ss01,-liga]
        [--tracking 40] [--rozmiar 200] [--kolor '#111111'] [--margines 0] [--osobne]
Kształtowanie: uharfbuzz (środowisko fonttools); bez niego hb-shape z PATH.
Kod wyjścia 1, gdy krój nie ma któregoś znaku (glif .notdef) - napis nie powstaje.
"""
import argparse
import json
import subprocess
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def slownik_osi(tekst):
    osie = {}
    for para in filter(None, (tekst or "").split(",")):
        nazwa, wartosc = para.split("=")
        osie[nazwa.strip()] = float(wartosc)
    return osie


def slownik_cech(tekst):
    cechy = {}
    for wpis in filter(None, (tekst or "").split(",")):
        wpis = wpis.strip()
        if "=" in wpis:
            nazwa, wartosc = wpis.split("=")
            cechy[nazwa] = int(wartosc)
        elif wpis[0] in "+-":
            cechy[wpis[1:]] = wpis[0] == "+"
        else:
            cechy[wpis] = True
    return cechy


def ksztaltuj_uharfbuzz(sciezka, napis, osie, cechy):
    import uharfbuzz as hb

    font = hb.Font(hb.Face(hb.Blob.from_file_path(sciezka)))
    if osie:
        font.set_variations(osie)
    bufor = hb.Buffer()
    bufor.add_str(napis)
    bufor.guess_segment_properties()
    hb.shape(font, bufor, cechy)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(bufor.glyph_infos, bufor.glyph_positions)]


def ksztaltuj_hb_shape(sciezka, napis, osie, cechy_tekst):
    polecenie = ["hb-shape", "--output-format=json", "--no-glyph-names", sciezka, "--text", napis]
    if osie:
        polecenie.append("--variations=" + ",".join(f"{k}={v:g}" for k, v in osie.items()))
    if cechy_tekst:
        polecenie.append("--features=" + cechy_tekst)
    wynik = json.loads(subprocess.run(polecenie, check=True, capture_output=True, text=True).stdout)
    return [(g["g"], g["ax"], g["dx"], g["dy"]) for g in wynik]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kroj")
    parser.add_argument("napis")
    parser.add_argument("-o", "--wynik", required=True)
    parser.add_argument("--osie", help="np. wght=700,wdth=90")
    parser.add_argument("--cechy", help="np. ss01,-liga,kern")
    parser.add_argument("--tracking", type=float, default=0.0, help="tysięczne części em między literami")
    parser.add_argument("--rozmiar", type=float, default=200.0, help="wielkość em w px")
    parser.add_argument("--kolor", default="#000000")
    parser.add_argument("--margines", type=float, default=0.0, help="margines wokół napisu w px")
    parser.add_argument("--osobne", action="store_true", help="osobna ścieżka dla każdego glifu")
    a = parser.parse_args()

    tt = TTFont(a.kroj)
    upem = tt["head"].unitsPerEm
    osie = slownik_osi(a.osie)
    try:
        glify = ksztaltuj_uharfbuzz(a.kroj, a.napis, osie, slownik_cech(a.cechy))
        ksztaltowanie = "uharfbuzz"
    except ImportError:
        glify = ksztaltuj_hb_shape(a.kroj, a.napis, osie, a.cechy)
        ksztaltowanie = "hb-shape"

    kolejnosc = tt.getGlyphOrder()
    if any(gid == 0 for gid, *_ in glify):
        brak = "".join(z for z in a.napis if ord(z) not in tt.getBestCmap())
        print(f"BŁĄD: krój nie ma znaków: {brak or '(znak spoza cmap)'}", file=sys.stderr)
        return 1
    zestaw = tt.getGlyphSet(location=osie) if "fvar" in tt and osie else tt.getGlyphSet()
    skala = a.rozmiar / upem
    dodatek = a.tracking * upem / 1000.0
    sciezki, granice, x = [], BoundsPen(zestaw), 0.0
    for n, (gid, ax, dx, dy) in enumerate(glify):
        nazwa = kolejnosc[gid]
        macierz = (skala, 0, 0, -skala, (x + dx) * skala, -dy * skala)
        pioro = SVGPathPen(zestaw)
        zestaw[nazwa].draw(TransformPen(pioro, macierz))
        zestaw[nazwa].draw(TransformPen(granice, macierz))
        if pioro.getCommands():
            sciezki.append(pioro.getCommands())
        x += ax + (dodatek if n < len(glify) - 1 else 0)
    if granice.bounds is None:
        print("BŁĄD: napis bez kształtów (same spacje?)", file=sys.stderr)
        return 1
    x0, y0, x1, y1 = granice.bounds
    m = a.margines
    szer, wys = x1 - x0 + 2 * m, y1 - y0 + 2 * m
    tresc = ([f'<path d="{d}"/>' for d in sciezki] if a.osobne else [f'<path d="{" ".join(sciezki)}"/>'])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{szer:.2f}" height="{wys:.2f}" '
           f'viewBox="{x0 - m:.2f} {y0 - m:.2f} {szer:.2f} {wys:.2f}">\n'
           f'<g fill="{a.kolor}">\n' + "\n".join(tresc) + "\n</g>\n</svg>\n")
    with open(a.wynik, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{a.wynik}: {len(glify)} glifów, {len(tresc)} ścieżek, {szer:.0f}x{wys:.0f} px, kształtowanie {ksztaltowanie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fonttools` · danaco-id-0562 · plik `scripts/napis-na-krzywe.py`
