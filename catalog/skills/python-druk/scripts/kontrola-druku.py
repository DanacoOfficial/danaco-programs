#!/danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/python
# skill: python-druk
# danaco-id: danaco-id-0600
# program: python-druk
# plik: scripts/kontrola-druku.py
# Skrócony preflight PDF przed drukarnią: spady, fonty, ppi i kolor obrazów, OutputIntent; kod 1 = błędy.
import argparse
import subprocess
import sys

import pikepdf

PT_NA_MM = 25.4 / 72


def wyjscie(*polecenie: str) -> list[str]:
    return subprocess.run(polecenie, capture_output=True, text=True, check=True).stdout.splitlines()


def main() -> int:
    ap = argparse.ArgumentParser(description="kontrola PDF przed wysłaniem do drukarni")
    ap.add_argument("pdf")
    ap.add_argument("--spad-mm", type=float, default=3.0)
    ap.add_argument("--min-ppi", type=int, default=250)
    a = ap.parse_args()
    bledy, ostrzezenia = [], []
    pdf = pikepdf.open(a.pdf)
    for nr, strona in enumerate(pdf.pages, 1):
        tb = [float(x) for x in strona.get("/TrimBox", strona.MediaBox)]
        bb = [float(x) for x in strona.get("/BleedBox", strona.MediaBox)]
        spad = min(tb[0] - bb[0], tb[1] - bb[1], bb[2] - tb[2], bb[3] - tb[3]) * PT_NA_MM
        if nr in (1, len(pdf.pages)):
            print(f"strona {nr}: netto {(tb[2] - tb[0]) * PT_NA_MM:.1f}x{(tb[3] - tb[1]) * PT_NA_MM:.1f} mm, spad {spad:.1f} mm")
        if spad < a.spad_mm - 0.1:
            bledy.append(f"strona {nr}: spad {spad:.1f} mm < {a.spad_mm} mm")
    intencje = pdf.Root.get("/OutputIntents")
    profile = [str(o.get("/OutputConditionIdentifier")) for o in intencje] if intencje else None
    print("PDF", pdf.pdf_version, "| PDF/X:", pdf.docinfo.get("/GTS_PDFXVersion"), "| OutputIntent:", profile)
    fonty = wyjscie("pdffonts", a.pdf)[2:]
    print("fontów:", len(fonty))
    for w in fonty:
        k = w.split()
        if len(k) >= 5 and k[-5] == "no":
            bledy.append(f"font nieosadzony: {k[0]}")
    for w in wyjscie("pdfimages", "-list", a.pdf)[2:]:
        k = w.split()
        if len(k) < 14 or k[2] != "image":
            continue
        opis = f"str. {k[0]} obraz {k[3]}x{k[4]} {k[5]} {k[12]} ppi"
        print(" ", opis)
        if int(k[12]) < a.min_ppi:
            (bledy if int(k[12]) < 150 else ostrzezenia).append(f"{opis}: za mała rozdzielczość do druku")
        if k[5] == "rgb" and not intencje:
            ostrzezenia.append(f"{opis}: RGB bez OutputIntent, konwersję zrobi drukarnia")
    for o in ostrzezenia:
        print("OSTRZEŻENIE", o)
    for b in bledy:
        print("BŁĄD", b)
    print("wynik:", "BŁĘDY" if bledy else ("ok z ostrzeżeniami" if ostrzezenia else "ok"))
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-druk` · danaco-id-0600 · plik `scripts/kontrola-druku.py`
