#!/usr/bin/env python3
# skill: ocr-vlm
# danaco-id: danaco-id-0422
# program: ocr-vlm
# plik: scripts/ocen-slowa.py
"""Ocena odsetka poprawnych polskich slow w tekscie (wg hunspell pl_PL).
Uzycie: ocen-slowa.py plik.txt [plik2.txt ...]
Male slowa (1-2 znaki) i liczby sa pomijane - licza sie tylko tokeny >=3 znakow
zlozone z liter (w tym polskich znakow diakrytycznych).
"""
import re
import subprocess
import sys

SLOWO = re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]{3,}")


def slowa(tekst: str) -> list[str]:
    return SLOWO.findall(tekst)


def bledne(lista: list[str]) -> set[str]:
    if not lista:
        return set()
    wejscie = "\n".join(lista)
    wynik = subprocess.run(
        ["hunspell", "-d", "pl_PL", "-l"],
        input=wejscie, capture_output=True, text=True, check=False,
    )
    return {w.strip() for w in wynik.stdout.splitlines() if w.strip()}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) > 1 else 2)
    for sciezka in sys.argv[1:]:
        with open(sciezka, encoding="utf-8") as f:
            tekst = f.read()
        lista = slowa(tekst)
        zle = bledne(lista)
        n = len(lista)
        poprawne = n - sum(1 for w in lista if w in zle)
        odsetek = (poprawne / n * 100) if n else 0.0
        print(f"{sciezka}\t{poprawne}/{n}\t{odsetek:.1f}%")
        if zle:
            unikalne_zle = sorted({w for w in lista if w in zle}, key=str.lower)
            print(f"  niepoprawne: {', '.join(unikalne_zle)}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocr-vlm` · danaco-id-0422 · plik `scripts/ocen-slowa.py`
