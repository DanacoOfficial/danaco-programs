#!/usr/bin/env python3
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/zamien-na-tokeny.py
"""Zamienia klasy z domyślnej palety Tailwind w gotowym bloku na role z tokenów marki (assets/mapa-tokenow.json).

Użycie: zamien-na-tokeny.py PLIK [--mapa MAPA.json] [--zapisz] [--wyjscie PLIK2]
Bez --zapisz i --wyjscie wypisuje na stdout zmieniony kod, a raport na stderr. Prefiksy wariantów (hover:, md:, dark:) i krycie
(/50) zostają. Rodziny spoza mapy (czerwień, żółć, pomarańcz) nie są ruszane i trafiają do raportu jako „zostaje”.
Kod wyjścia: 0 zawsze, gdy plik się wczytał; 2 przy błędzie użycia.

Mapa jest punktem wyjścia, nie rozstrzygnięciem: po zamianie obejrzyj blok na zrzucie, bo ta sama szarość pełni rolę tła
w jednym miejscu, a tekstu w innym, i tylko właściwość klasy (bg, text, border) pozwala to rozróżnić.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

DOMYSLNA_MAPA = Path(__file__).resolve().parent.parent / "assets" / "mapa-tokenow.json"


def wczytaj_mape(sciezka):
    m = json.loads(Path(sciezka).read_text(encoding="utf-8"))
    rodzina_na_grupe = {r: g for g, lista in m["rodziny"].items() for r in lista}
    wlasciwosc_na_grupe = {w: g for g, lista in m["wlasciwosci"].items() for w in lista}
    return m, rodzina_na_grupe, wlasciwosc_na_grupe


def main():
    arg = sys.argv[1:]
    if not arg or arg[0].startswith("--"):
        print(__doc__, file=sys.stderr)
        return 2
    plik = Path(arg[0])
    mapa_sciezka = arg[arg.index("--mapa") + 1] if "--mapa" in arg else DOMYSLNA_MAPA
    zapisz = "--zapisz" in arg
    wyjscie = arg[arg.index("--wyjscie") + 1] if "--wyjscie" in arg else None
    if not plik.is_file():
        print(f"brak pliku: {plik}", file=sys.stderr)
        return 2
    m, rodzina_na_grupe, wlasciwosc_na_grupe = wczytaj_mape(mapa_sciezka)
    rodziny = "|".join(sorted({r for r in rodzina_na_grupe} | {"red", "orange", "amber", "yellow", "rose"}))
    wlasciwosci = "|".join(sorted(wlasciwosc_na_grupe, key=len, reverse=True))
    wzor = re.compile(rf"(?<![\w-])((?:[a-z0-9\[\]&:>*()-]+:)*)(!?)({wlasciwosci})-({rodziny})-(\d{{2,3}})((?:/\d+)?)(?![\w-])")
    wzor_bez = re.compile(r"(?<![\w-])((?:[a-z0-9\[\]&:>*()-]+:)*)(bg-white|bg-black|text-white|text-black|border-white|border-black)((?:/\d+)?)(?![\w-])")
    zrodlo = plik.read_text(encoding="utf-8")
    zamiany, zostaje = Counter(), Counter()

    def zamien(wynik):
        pref, wykrz, wlasc, rodz, odc, krycie = wynik.groups()
        grupa_r = rodzina_na_grupe.get(rodz)
        if not grupa_r:
            zostaje[f"{wlasc}-{rodz}-{odc}"] += 1
            return wynik.group(0)
        rola = m["mapa"][grupa_r][wlasciwosc_na_grupe[wlasc]].get(odc)
        if not rola:
            zostaje[f"{wlasc}-{rodz}-{odc}"] += 1
            return wynik.group(0)
        nowa = f"{pref}{wykrz}{wlasc}-{rola}{krycie}"
        zamiany[f"{wlasc}-{rodz}-{odc} -> {wlasc}-{rola}"] += 1
        return nowa

    def zamien_bez(wynik):
        pref, nazwa, krycie = wynik.groups()
        nowa = m["bez_odcienia"].get(nazwa)
        if not nowa:
            return wynik.group(0)
        zamiany[f"{nazwa} -> {nowa}"] += 1
        return f"{pref}{nowa}{krycie}"

    nowy = wzor_bez.sub(zamien_bez, wzor.sub(zamien, zrodlo))
    print(f"Zamieniono {sum(zamiany.values())} klas ({len(zamiany)} różnych); zostaje {sum(zostaje.values())}.", file=sys.stderr)
    for k, v in zamiany.most_common(12):
        print(f"  {v:>3} × {k}", file=sys.stderr)
    for k, v in zostaje.most_common(8):
        print(f"  zostaje {v} × {k}", file=sys.stderr)
    if zapisz:
        plik.write_text(nowy, encoding="utf-8")
    elif wyjscie:
        Path(wyjscie).write_text(nowy, encoding="utf-8")
    else:
        sys.stdout.write(nowy)
    return 0


if __name__ == "__main__":
    sys.exit(main())
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/zamien-na-tokeny.py`
