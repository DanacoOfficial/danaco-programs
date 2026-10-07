# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/drzewo-stanza.py
import argparse
import sys

import stanza


def wczytaj_tekst(sciezka):
    if sciezka == "-":
        return sys.stdin.read()
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def main():
    parser = argparse.ArgumentParser(description="Drzewo zależności Universal Dependencies ze Stanzy dla tekstu polskiego")
    parser.add_argument("plik", help="plik tekstowy UTF-8 albo - dla standardowego wejścia")
    parser.add_argument("--procesory", default="tokenize,pos,lemma,depparse", help="lista procesorów Stanzy po przecinku")
    argumenty = parser.parse_args()
    potok = stanza.Pipeline("pl", processors=argumenty.procesory, download_method=None)
    doc = potok(wczytaj_tekst(argumenty.plik))
    liczba_slow = 0
    for zdanie in doc.sentences:
        for slowo in zdanie.words:
            print(slowo.id, slowo.text, slowo.lemma, slowo.upos, slowo.deprel, slowo.head)
            liczba_slow += 1
    print("zdań:", len(doc.sentences), "słów:", liczba_slow)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/drzewo-stanza.py`
