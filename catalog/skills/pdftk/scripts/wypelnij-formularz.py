# skill: pdftk
# danaco-id: danaco-id-0431
# program: pdftk
# plik: scripts/wypelnij-formularz.py
"""Wypełnia formularz PDF (AcroForm) danymi z JSON z zachowaniem polskich znaków i opcjonalnie spłaszcza.

Użycie: python-dokumenty-2 wypelnij-formularz.py FORMULARZ.pdf DANE.json WYJŚCIE.pdf [--plaski]
DANE.json: {"imie": "Żaneta Łęcka", "miasto": "Gdańsk", "zgoda": "/Yes"} (pole wyboru: wartość z
FieldStateOption poprzedzona ukośnikiem). pdftk fill_form zapisuje poprawne wartości, ale wygląd pól
rysuje krojem bez polskich liter — dlatego wartości ustawia pypdf, a wygląd tworzy pdftk przy
spłaszczaniu (--plaski) albo przeglądarka (NeedAppearances).
"""

import json
import subprocess
import sys
import tempfile

from pypdf import PdfWriter

formularz, dane_json, wyjscie = sys.argv[1:4]
plaski = "--plaski" in sys.argv
dane = json.load(open(dane_json, encoding="utf-8"))

zapis = PdfWriter(clone_from=formularz)
pola = zapis.get_fields() or {}
brak = sorted(set(dane) - set(pola))
if brak:
    sys.exit(f"brak pól w formularzu: {', '.join(brak)}; dostępne: {', '.join(sorted(pola))}")
for strona in zapis.pages:
    zapis.update_page_form_field_values(strona, dane, auto_regenerate=False)
zapis.set_need_appearances_writer(True)

if plaski:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as posredni:
        zapis.write(posredni.name)
        subprocess.run(["pdftk", posredni.name, "output", wyjscie, "flatten"], check=True)
else:
    zapis.write(wyjscie)
print(f"zapisano {wyjscie}: pola {len(dane)}{', spłaszczony' if plaski else ''}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdftk` · danaco-id-0431 · plik `scripts/wypelnij-formularz.py`
