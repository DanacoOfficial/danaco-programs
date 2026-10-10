#!/usr/bin/env python3
# skill: ocrmypdf
# danaco-id: danaco-id-0423
# program: ocrmypdf
# plik: scripts/ocena-stron.py
#
# Wskazuje strony z podejrzanym wynikiem OCR bez wzorca: udział słów nieznanych hunspell pl_PL, liczba znaków strony
# i udział znaków spoza liter, cyfr i interpunkcji. Wejście: tekst --sidecar ocrmypdf (strony rozdzielone znakiem \f).
# Użycie: ocena-stron.py SIDECAR.txt --stron N [--prog 30] [--min-znakow 200] [--najgorsze N]
# Wynik: TSV strona, znaki, slowa, nieznane_proc, smieci_proc, powtorka; ostatni wiersz DO_POWTORKI=3,7 (strony od 1).
import argparse
import re
import subprocess
from pathlib import Path


def nieznane(slowa: list[str]) -> set[str]:
    if not slowa:
        return set()
    wynik = subprocess.run(
        ["hunspell", "-d", "pl_PL,en_US", "-i", "UTF-8", "-l"], input="\n".join(slowa), capture_output=True, text=True
    )
    return set(wynik.stdout.split())


def ocen(strona: str) -> dict:
    slowa = re.findall(r"[^\W\d_]{3,}", strona)
    zle = nieznane(slowa)
    znaki = len(re.sub(r"\s", "", strona))
    smieci = len(re.findall(r"[^\w\s.,;:!?()\[\]„”\"'%/§€$@+\-–—]", strona))
    return {
        "znaki": znaki,
        "slowa": len(slowa),
        "nieznane": 100 * sum(1 for s in slowa if s in zle) / max(len(slowa), 1),
        "smieci": 100 * smieci / max(znaki, 1),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sidecar")
    parser.add_argument("--prog", type=float, default=30.0, help="udział nieznanych słów (%) od którego strona jest podejrzana")
    parser.add_argument("--min-znakow", type=int, default=200)
    parser.add_argument("--stron", type=int, required=True, help="liczba stron PDF (pdfinfo); ostatnia pusta strona nie ma własnego separatora")
    parser.add_argument("--najgorsze", type=int, default=0, help="dodatkowo N stron o najwyższym udziale nieznanych słów")
    argumenty = parser.parse_args()
    strony = Path(argumenty.sidecar).read_text(encoding="utf-8").split("\f")
    strony = (strony + [""] * argumenty.stron)[: argumenty.stron]
    oceny = [ocen(s) for s in strony]
    wybrane = {
        i for i, o in enumerate(oceny, 1)
        if o["znaki"] < argumenty.min_znakow or o["nieznane"] >= argumenty.prog or o["smieci"] >= 5
    }
    if argumenty.najgorsze:
        kolejnosc = sorted(range(1, len(oceny) + 1), key=lambda i: -oceny[i - 1]["nieznane"])
        wybrane.update(kolejnosc[: argumenty.najgorsze])
    print("strona\tznaki\tslowa\tnieznane_proc\tsmieci_proc\tpowtorka")
    for i, o in enumerate(oceny, 1):
        print(f"{i}\t{o['znaki']}\t{o['slowa']}\t{o['nieznane']:.1f}\t{o['smieci']:.1f}\t{'tak' if i in wybrane else 'nie'}")
    print("DO_POWTORKI=" + ",".join(str(i) for i in sorted(wybrane)))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ocrmypdf` · danaco-id-0423 · plik `scripts/ocena-stron.py`
