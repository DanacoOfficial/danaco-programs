#!/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python
# skill: danaco-assets
# danaco-id: danaco-id-0100
# program: danaco-assets
# plik: scripts/sprawdz-zestaw.py
"""Kontrola spójności zestawu zasobów w katalogu projektu przed oddaniem.

Użycie: sprawdz-zestaw.py KATALOG [--max-zdjecie-kb 350]
Szuka: *.woff2/*.ttf (polskie litery), *.svg w katalogach ikon (jeden styl obrysu i siatka),
*.jpg/*.webp/*.avif (rozmiar, plik opisu `.txt` obok zdjęć z zdjecia-szukaj). Kod 1 przy każdym błędzie.
"""
import re
import sys
from collections import Counter
from pathlib import Path
from fontTools.ttLib import TTFont

POLSKIE = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ"
BLEDY = []


def blad(tekst):
    BLEDY.append(tekst)
    print("BŁĄD: " + tekst)


def kroje(katalog):
    pliki = [p for p in katalog.rglob("*") if p.suffix.lower() in (".woff2", ".ttf", ".otf") and "node_modules" not in p.parts]
    for p in pliki:
        cmap = TTFont(p, lazy=True).getBestCmap()
        brak = [z for z in POLSKIE if ord(z) not in cmap]
        if brak:
            blad(f"{p.relative_to(katalog)}: brak polskich liter {''.join(brak)}")
    print(f"kroje: {len(pliki)} plików sprawdzonych")


def ikony(katalog):
    pliki = [p for p in katalog.rglob("*.svg") if re.search(r"ikon|icons?", "/".join(p.relative_to(katalog).parts[:-1]), re.I)]
    if not pliki:
        print("ikony: brak katalogu ikon")
        return
    grubosci, siatki, rodzaje = Counter(), Counter(), Counter()
    for p in pliki:
        tresc = p.read_text(encoding="utf-8", errors="replace")
        grubosci.update(set(re.findall(r'stroke-width="([\d.]+)"', tresc)) or {"brak"})
        siatki.update(re.findall(r'viewBox="([^"]+)"', tresc)[:1] or ["brak"])
        rodzaje["obrys" if "stroke=" in tresc and 'fill="none"' in tresc else "wypełnienie"] += 1
    print(f"ikony: {len(pliki)} plików; grubość obrysu {dict(grubosci)}; siatka {dict(siatki)}; rodzaj {dict(rodzaje)}")
    if len(grubosci) > 1:
        blad("ikony mają różne grubości obrysu — jeden zestaw, jedna grubość")
    if len(siatki) > 1:
        blad("ikony mają różne siatki viewBox — zmieszane zestawy")
    if len(rodzaje) > 1:
        blad("zmieszane ikony obrysowe i wypełnione")


def zdjecia(katalog, limit_kb):
    pliki = [p for p in katalog.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".webp", ".avif") and "node_modules" not in p.parts]
    for p in pliki:
        kb = p.stat().st_size / 1024
        if kb > limit_kb:
            blad(f"{p.relative_to(katalog)}: {kb:.0f} KB, limit {limit_kb} KB — zmniejsz szerokość albo przejdź na AVIF/WebP")
        if p.name.startswith("unsplash-") and not list(p.parent.glob(p.name + ".*.txt")):
            blad(f"{p.relative_to(katalog)}: brak pliku opisu .txt obok zdjęcia (kopiuj go razem ze zdjęciem)")
    print(f"zdjęcia: {len(pliki)} plików sprawdzonych")


def main(argv):
    limit = 350
    if "--max-zdjecie-kb" in argv:
        i = argv.index("--max-zdjecie-kb")
        limit = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print(__doc__, file=sys.stderr)
        return 2
    katalog = Path(argv[0])
    kroje(katalog)
    ikony(katalog)
    zdjecia(katalog, limit)
    print("ZGODNY" if not BLEDY else f"NIEZGODNY ({len(BLEDY)})")
    return 1 if BLEDY else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-assets` · danaco-id-0100 · plik `scripts/sprawdz-zestaw.py`
