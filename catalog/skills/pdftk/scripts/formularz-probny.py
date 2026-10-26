# skill: pdftk
# danaco-id: danaco-id-0431
# program: pdftk
# plik: scripts/formularz-probny.py
"""Tworzy próbny formularz PDF (AcroForm): pola tekstowe imie i miasto oraz pole wyboru zgoda.

Użycie (interpreter z reportlab): /danaco-nexus/danaco-programs/documents/unoserver/srodowisko/bin/python
  formularz-probny.py WYJŚCIE.pdf
Pola używają kroju Helvetica (jak wiele formularzy z sieci) — dobry materiał do sprawdzenia, jak
wypełnianie radzi sobie z polskimi znakami.
"""

import sys

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

plik = canvas.Canvas(sys.argv[1], pagesize=A4)
plik.setTitle("Formularz zgłoszeniowy")
plik.drawString(72, 790, "Formularz zgloszeniowy")
plik.drawString(72, 750, "Imie i nazwisko:")
plik.acroForm.textfield(name="imie", x=180, y=740, width=300, height=20, borderWidth=1)
plik.drawString(72, 710, "Miasto:")
plik.acroForm.textfield(name="miasto", x=180, y=700, width=300, height=20, borderWidth=1)
plik.drawString(72, 670, "Zgoda:")
plik.acroForm.checkbox(name="zgoda", x=180, y=665, size=16, buttonStyle="check")
plik.showPage()
plik.save()
print(f"zapisano {sys.argv[1]}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdftk` · danaco-id-0431 · plik `scripts/formularz-probny.py`
