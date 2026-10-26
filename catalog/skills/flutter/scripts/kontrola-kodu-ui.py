#!/usr/bin/env python3
# skill: flutter
# danaco-id: danaco-id-0940
# program: flutter
# plik: scripts/kontrola-kodu-ui.py
"""Kontrola kodu interfejsu Flutter: wady, których analyze nie widzi, a agent robi najczęściej.

Reguły (kod wyjścia 1 przy każdej uwadze, 0 gdy czysto, 2 przy błędzie użycia):
  kolor-poza-tokenami     Color(0x..) lub Colors.<nazwa> w lib/ poza lib/motyw/
  rozmiar-pisma-wprost    fontSize: poza lib/motyw/ (rozmiary wynikają z textTheme)
  odstep-nie-z-siatki     EdgeInsets/SizedBox z liczbą spoza siatki 4 px (dozwolone: 0, 1, 2, 6, 10, 12 przy ramkach 1-2 px nie)
  dotyk-bez-semantyki     GestureDetector/InkWell z onTap bez Semantics w sąsiednich 6 liniach
  ikona-bez-nazwy         IconButton bez tooltip, Icon bez semanticLabel poza dekoracją
  emoji-w-tekscie         znak emoji w literale tekstowym
  tekst-zastepczy         Lorem ipsum, 'Tekst tutaj', 'Przykładowy'
  pusty-catch             catch (...) {} bez obsługi
  print-w-kodzie          print( / debugPrint( w lib/
  identyfikator-nie-ascii identyfikator Dart z polską literą (kompilator odrzuca)
Użycie: kontrola-kodu-ui.py KATALOG_PROJEKTU
"""
import re
import sys
from pathlib import Path

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2705\u274C]")
ODSTEP = re.compile(r"(?:EdgeInsets\.(?:all|symmetric|only|fromLTRB)|SizedBox)\(([^)]*)\)")
LICZBA = re.compile(r"(?:horizontal|vertical|top|bottom|left|right|width|height)?:?\s*(\d+(?:\.\d+)?)")
POLSKIE = re.compile(r"\b[A-Za-z_]*[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ][A-Za-z_0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]*\s*(?:=|\(|;|,)")


def napisy(linia):
    return re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'|\"([^\"\\]*(?:\\.[^\"\\]*)*)\"", linia)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    lib = Path(sys.argv[1]) / "lib"
    if not lib.is_dir():
        print(f"brak katalogu {lib}", file=sys.stderr)
        return 2
    uwagi = []
    for plik in sorted(lib.rglob("*.dart")):
        w_motywie = "motyw" in plik.relative_to(lib).parts
        linie = plik.read_text(encoding="utf-8").splitlines()
        for nr, l in enumerate(linie, 1):
            kod = l.split("//")[0]
            if not w_motywie and (re.search(r"Color\(0x[0-9A-Fa-f]+\)", kod) or re.search(r"\bColors\.(?!transparent)\w+", kod)):
                uwagi.append((plik, nr, "kolor-poza-tokenami", l.strip()))
            if not w_motywie and re.search(r"\bfontSize\s*:", kod):
                uwagi.append((plik, nr, "rozmiar-pisma-wprost", l.strip()))
            for m in ODSTEP.finditer(kod):
                for n in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])", m.group(1)):
                    if float(n) not in (0, 1, 2) and float(n) % 4 != 0:
                        uwagi.append((plik, nr, "odstep-nie-z-siatki", l.strip()))
                        break
            if re.search(r"\b(GestureDetector|InkWell)\(", kod):
                okno = "\n".join(linie[max(0, nr - 7):nr + 6])
                if "onTap" in okno and "Semantics" not in okno:
                    uwagi.append((plik, nr, "dotyk-bez-semantyki", l.strip()))
            if re.search(r"\bIconButton\(", kod):
                okno = "\n".join(linie[nr - 1:nr + 8])
                if "tooltip" not in okno and "Semantics" not in okno:
                    uwagi.append((plik, nr, "ikona-bez-nazwy", l.strip()))
            for a, b in napisy(kod):
                t = a or b
                if EMOJI.search(t):
                    uwagi.append((plik, nr, "emoji-w-tekscie", l.strip()))
                if re.search(r"lorem ipsum|tekst tutaj|przykładowy tytuł", t, re.I):
                    uwagi.append((plik, nr, "tekst-zastepczy", l.strip()))
            if re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", kod):
                uwagi.append((plik, nr, "pusty-catch", l.strip()))
            if re.search(r"(?<![\w.])(print|debugPrint)\(", kod):
                uwagi.append((plik, nr, "print-w-kodzie", l.strip()))
            bez_napisow = re.sub(r"'[^']*'|\"[^\"]*\"", "''", kod)
            if POLSKIE.search(bez_napisow):
                uwagi.append((plik, nr, "identyfikator-nie-ascii", l.strip()))
    for plik, nr, regula, tekst in uwagi:
        print(f"{plik}:{nr}\t{regula}\t{tekst[:100]}")
    print(f"uwag: {len(uwagi)}", file=sys.stderr)
    return 1 if uwagi else 0


if __name__ == "__main__":
    sys.exit(main())
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter` · danaco-id-0940 · plik `scripts/kontrola-kodu-ui.py`
