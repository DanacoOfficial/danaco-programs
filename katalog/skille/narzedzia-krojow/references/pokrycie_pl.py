"""Pokrycie polskich znaków i typografii w pliku kroju (OTF/TTF/WOFF2).
Użycie: /danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko/bin/python3 pokrycie_pl.py krój.otf [...]
Sprawdzone 02.10.2026 (fontTools)."""
import sys
from fontTools.ttLib import TTFont
GRUPY = {
    "litery PL": "ĄĆĘŁŃÓŚŹŻąćęłńóśźż",
    "cudzysłowy PL i myślniki": "„”‚’–—",
    "twarda spacja, wielokropek": " …",
    "waluty i znaki": "€§©®°×−",
    "cyfry": "0123456789",
}
for p in sys.argv[1:]:
    f = TTFont(p); cmap = f.getBestCmap()
    print(p)
    for nazwa, znaki in GRUPY.items():
        brak = [f"U+{ord(z):04X}" + (f" {z}" if z.strip() else "") for z in znaki if ord(z) not in cmap]
        print(f"  {nazwa:28s} {'OK' if not brak else 'BRAK: ' + ', '.join(brak)}")
    os2, hhea, head = f["OS/2"], f["hhea"], f["head"]
    print(f"  metryki: winAscent {os2.usWinAscent} / yMax {head.yMax}, winDescent {os2.usWinDescent} / yMin {head.yMin}"
          f"{'  (najwyższe glify mogą być przycinane w Windows)' if os2.usWinAscent < head.yMax or os2.usWinDescent < -head.yMin else ''}")
    print(f"  cechy GSUB: {sorted({fr.FeatureTag for fr in f['GSUB'].table.FeatureList.FeatureRecord}) if 'GSUB' in f else '-'}")
