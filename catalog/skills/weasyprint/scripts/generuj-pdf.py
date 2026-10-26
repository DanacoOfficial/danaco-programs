# skill: weasyprint · danaco-id: danaco-id-0471 · program: weasyprint · plik: scripts/generuj-pdf.py
"""Seria PDF z jednego szablonu Jinja2 i listy rekordów JSON.

Użycie: /danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/python generuj-pdf.py SZABLON.html DANE.json KATALOG [--pole-nazwy nr] [--wariant pdf/a-3b]
Każdy rekord z listy trafia do szablonu jako zmienne; nazwa pliku to wartość pola --pole-nazwy
z ukośnikami zamienionymi na myślniki. Ścieżki względne w szablonie liczą się od jego katalogu.
"""
import argparse
import json
import pathlib
import sys

import jinja2
import weasyprint


def main():
    parser = argparse.ArgumentParser(description="Seria PDF z szablonu Jinja2 i danych JSON")
    parser.add_argument("szablon")
    parser.add_argument("dane")
    parser.add_argument("katalog")
    parser.add_argument("--pole-nazwy", default="nr")
    parser.add_argument("--wariant", default=None, help="np. pdf/a-3b, pdf/ua-1")
    args = parser.parse_args()

    szablon = pathlib.Path(args.szablon).resolve()
    rekordy = json.loads(pathlib.Path(args.dane).read_text(encoding="utf-8"))
    if not isinstance(rekordy, list) or not rekordy:
        sys.exit("dane muszą być niepustą listą obiektów JSON")
    srodowisko = jinja2.Environment(loader=jinja2.FileSystemLoader(szablon.parent),
                                    autoescape=True, undefined=jinja2.StrictUndefined)
    wzor = srodowisko.get_template(szablon.name)
    wyjscie = pathlib.Path(args.katalog)
    wyjscie.mkdir(parents=True, exist_ok=True)
    opcje = {"pdf_variant": args.wariant} if args.wariant else {}
    for rekord in rekordy:
        nazwa = str(rekord[args.pole_nazwy]).replace("/", "-")
        html = weasyprint.HTML(string=wzor.render(**rekord), base_url=str(szablon.parent))
        html.write_pdf(wyjscie / f"{nazwa}.pdf", **opcje)
        print(wyjscie / f"{nazwa}.pdf")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `weasyprint` · danaco-id-0471 · plik `scripts/generuj-pdf.py`
