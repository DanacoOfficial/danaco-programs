#!/usr/bin/env python3
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/cer.py
#
# Błąd znakowy CER = odległość Levenshteina / liczba znaków wzorca, po normalizacji białych znaków
# i usunięciu znaczników Markdown (#, *, |). Wielkość liter i polskie znaki się liczą.
# Użycie: cer.py WZORZEC.txt WYNIK.txt   (wypisuje: CER w procentach, liczba błędów, długość wzorca)
import re
import sys
from pathlib import Path


def normalizuj(tekst: str) -> str:
    tekst = re.sub(r"^=== .*$", " ", tekst, flags=re.M)
    tekst = re.sub(r"[#*|]|<[^>]+>", " ", tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def odleglosc(a: str, b: str) -> int:
    poprzedni = list(range(len(b) + 1))
    for i, znak_a in enumerate(a, 1):
        biezacy = [i]
        for j, znak_b in enumerate(b, 1):
            biezacy.append(min(poprzedni[j] + 1, biezacy[j - 1] + 1, poprzedni[j - 1] + (znak_a != znak_b)))
        poprzedni = biezacy
    return poprzedni[-1]


def cer(wzorzec: str, wynik: str) -> tuple[float, int, int]:
    w, r = normalizuj(wzorzec), normalizuj(wynik)
    bledy = odleglosc(w, r)
    return 100 * bledy / max(len(w), 1), bledy, len(w)


if __name__ == "__main__":
    procent, bledy, dlugosc = cer(Path(sys.argv[1]).read_text(encoding="utf-8"), Path(sys.argv[2]).read_text(encoding="utf-8"))
    print(f"{procent:.2f}\t{bledy}\t{dlugosc}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/cer.py`
