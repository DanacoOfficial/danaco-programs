# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/czytelnosc-zdan.py
import argparse
import sys

import spacy
import textstat


def wczytaj_tekst(sciezka):
    if sciezka == "-":
        return sys.stdin.read()
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def main():
    parser = argparse.ArgumentParser(description="Wskaźnik Flescha dla każdego zdania polskiego tekstu osobno")
    parser.add_argument("plik", help="plik tekstowy UTF-8 albo - dla standardowego wejścia")
    parser.add_argument("--szerokosc", type=int, default=60, help="liczba znaków zdania w wyniku")
    argumenty = parser.parse_args()
    textstat.set_lang("pl")
    nlp = spacy.load("pl_core_news_lg", disable=["ner"])
    doc = nlp(wczytaj_tekst(argumenty.plik))
    wskazniki = []
    for numer, zdanie in enumerate(doc.sents, 1):
        tekst = zdanie.text.strip()
        wskaznik = round(textstat.flesch_reading_ease(tekst), 1)
        wskazniki.append(wskaznik)
        print(numer, wskaznik, tekst[: argumenty.szerokosc])
    print("zdań:", len(wskazniki))
    if wskazniki:
        print("najtrudniejsze zdanie:", wskazniki.index(min(wskazniki)) + 1)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/czytelnosc-zdan.py`
