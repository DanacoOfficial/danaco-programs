# skill: markdown-it
# danaco-id: danaco-id-0416
# program: markdown-it
# plik: scripts/render-bezpieczny.py
import argparse
import sys

from markdown_it import MarkdownIt


def wczytaj_tekst(sciezka):
    if sciezka == "-":
        return sys.stdin.read()
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def zapisz_wynik(tresc, sciezka):
    if sciezka is None:
        sys.stdout.write(tresc)
        return
    with open(sciezka, "w", encoding="utf-8") as plik:
        plik.write(tresc)


def zbuduj_parser(zachowaj_html):
    return MarkdownIt("commonmark", {"html": zachowaj_html})


def main():
    parser = argparse.ArgumentParser(description="Markdown do HTML z wyłączonym surowym HTML (treści niezaufane)")
    parser.add_argument("plik", help="plik Markdown albo - dla standardowego wejścia")
    parser.add_argument("--wyjscie", default=None, help="plik wynikowy; domyślnie standardowe wyjście")
    parser.add_argument("--zachowaj-html", action="store_true", help="przepuszcza surowy HTML jak polecenie markdown-it")
    argumenty = parser.parse_args()
    tekst = wczytaj_tekst(argumenty.plik)
    zapisz_wynik(zbuduj_parser(argumenty.zachowaj_html).render(tekst), argumenty.wyjscie)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `markdown-it` · danaco-id-0416 · plik `scripts/render-bezpieczny.py`
