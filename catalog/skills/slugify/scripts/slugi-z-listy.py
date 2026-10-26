#!/usr/bin/env python3
# skill: slugify · danaco-id: danaco-id-1106 · program: slugify · plik: scripts/slugi-z-listy.py
"""Mapa slug -> tytuł z listy tytułów (jeden w wierszu) z rozstrzyganiem kolizji przyrostkiem -2, -3."""
import argparse
import sys

from slugify import slugify


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plik", help="plik z tytułami, jeden w wierszu; '-' oznacza stdin")
    parser.add_argument("--max-length", type=int, default=60, help="limit długości sluga (domyślnie 60)")
    parser.add_argument("--stopwords", nargs="*", default=[], help="słowa pomijane w slugu")
    parser.add_argument("--zajete", help="plik ze slugami już opublikowanymi, jeden w wierszu")
    args = parser.parse_args()

    zrodlo = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8")
    zajete = set()
    if args.zajete:
        with open(args.zajete, encoding="utf-8") as plik:
            zajete = {wiersz.strip() for wiersz in plik if wiersz.strip()}

    kolizje = puste = 0
    for wiersz in zrodlo:
        tytul = wiersz.strip()
        if not tytul:
            continue
        baza = slugify(tytul, max_length=args.max_length, word_boundary=True, stopwords=args.stopwords)
        if not baza:
            puste += 1
            print(f"pusty slug, nadaj ręcznie: {tytul}", file=sys.stderr)
            continue
        slug, numer = baza, 1
        while slug in zajete:
            numer += 1
            przyrostek = f"-{numer}"
            slug = baza[: args.max_length - len(przyrostek)].rstrip("-") + przyrostek
        if numer > 1:
            kolizje += 1
        zajete.add(slug)
        print(f"{slug}\t{tytul}")
    print(f"kolizje rozstrzygnięte: {kolizje}, puste: {puste}", file=sys.stderr)
    return 1 if puste else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
