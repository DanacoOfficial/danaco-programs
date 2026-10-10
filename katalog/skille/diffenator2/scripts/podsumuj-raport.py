#!/usr/bin/env python3
# skill: diffenator2
# danaco-id: danaco-id-0545
# program: diffenator2
# plik: scripts/podsumuj-raport.py
"""Podsumowuje raport HTML diffenator2 w terminalu: zmienione tabele i sekcje wizualne z liczbą pozycji.

Użycie: podsumuj-raport.py KATALOG_RAPORTU
Kod wyjścia: 0 — brak zmian wizualnych (sekcje Misshapen/Modified puste), 1 — są zmiany do obejrzenia,
2 — brak raportu w katalogu.
"""
import glob
import json
import os
import re
import sys


def tabele(tekst):
    m = re.search(r"fontdiff\s*=\s*(\{.*?\});\s*</script>", tekst, re.S)
    if not m:
        return {}
    wynik = {}
    for tabela, zmiany in json.loads(m.group(1)).items():
        if isinstance(zmiany, dict):
            opis = []
            for klucz, wartosc in zmiany.items():
                if isinstance(wartosc, dict) and "error" in wartosc:
                    opis.append(f"{klucz}: {wartosc['error'][0]}")
                elif isinstance(wartosc, dict):
                    opis.append(f"{klucz}: {len(wartosc)} zmian")
                else:
                    opis.append(klucz)
            wynik[tabela] = opis
        else:
            wynik[tabela] = [str(zmiany)]
    return wynik


def sekcje(tekst):
    wynik = []
    czesci = re.split(r'<div class="box-title">([^<]+)</div>', tekst)
    for tytul, tresc in zip(czesci[1::2], czesci[2::2]):
        piksele = [float(x) for x in re.findall(r"changed pixels: ([0-9.]+)%", tresc)]
        pozycje = len(re.findall(r'class="cell-(?:word|glyph)', tresc))
        wynik.append((tytul.strip(), pozycje, max(piksele) if piksele else 0.0))
    return wynik


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    raporty = sorted(glob.glob(os.path.join(sys.argv[1], "*-diffenator.html")))
    if not raporty:
        print(f"brak plików *-diffenator.html w {sys.argv[1]}", file=sys.stderr)
        sys.exit(2)
    zmiany_wizualne = 0
    for sciezka in raporty:
        tekst = open(sciezka, encoding="utf-8").read()
        print(f"== {os.path.basename(sciezka)}")
        for tabela, opis in tabele(tekst).items():
            print(f"tabela {tabela}: {'; '.join(opis)}")
        for tytul, pozycje, piksele in sekcje(tekst):
            if pozycje:
                zmiany_wizualne += pozycje
                print(f"wizualnie {tytul}: {pozycje} pozycji, najwięcej zmienionych pikseli {piksele:.2f}%")
    print(f"razem pozycji wizualnych: {zmiany_wizualne}")
    sys.exit(1 if zmiany_wizualne else 0)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `diffenator2` · danaco-id-0545 · plik `scripts/podsumuj-raport.py`
