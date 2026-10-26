#!/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python
# skill: pypdfium2
# danaco-id: danaco-id-0435
# program: pypdfium2
# plik: scripts/strony.py
"""Renderuje strony PDF do PNG w zadanym DPI i zapisuje oczyszczony tekst każdej strony (API PDFium).

Użycie: strony.py PLIK.pdf KATALOG [--dpi 150] [--haslo HASŁO]
Wynik: KATALOG/strona-NNN.png i KATALOG/strona-NNN.txt; na stdout wiersz na stronę:
numer, wymiar obrazu w pikselach i liczba znaków tekstu (0 oznacza skan bez warstwy tekstu).
Tekst: końce wierszy \\r\\n zamienione na \\n, przeniesienia z łącznikiem U+2010 i miękkim scalone.
"""
import argparse
import os
import re

import pypdfium2 as pdfium

PRZENIESIENIE = re.compile("(\\w)[‐­-]\n(\\w)")


def main():
    p = argparse.ArgumentParser(description="Strony PDF do PNG i tekstu.")
    p.add_argument("pdf")
    p.add_argument("katalog")
    p.add_argument("--dpi", type=int, default=150)
    p.add_argument("--haslo")
    a = p.parse_args()
    os.makedirs(a.katalog, exist_ok=True)
    dokument = pdfium.PdfDocument(a.pdf, password=a.haslo)
    for nr, strona in enumerate(dokument, 1):
        obraz = strona.render(scale=a.dpi / 72).to_pil()
        obraz.save(os.path.join(a.katalog, f"strona-{nr:03d}.png"))
        tekst = strona.get_textpage().get_text_range().replace("\r\n", "\n")
        tekst = PRZENIESIENIE.sub(r"\1\2", tekst)
        with open(os.path.join(a.katalog, f"strona-{nr:03d}.txt"), "w", encoding="utf-8") as plik:
            plik.write(tekst)
        print(f"{nr}\t{obraz.width}x{obraz.height}\t{len(tekst.strip())}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pypdfium2` · danaco-id-0435 · plik `scripts/strony.py`
