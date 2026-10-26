# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/analiza-spacy.py
import argparse
import sys

import spacy


def wczytaj_tekst(sciezka):
    if sciezka == "-":
        return sys.stdin.read()
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read()


def main():
    parser = argparse.ArgumentParser(description="Lematy, części mowy, zależności i encje spaCy dla tekstu polskiego")
    parser.add_argument("plik", help="plik tekstowy UTF-8 albo - dla standardowego wejścia")
    parser.add_argument("--limit", type=int, default=10, help="liczba tokenów do wypisania")
    parser.add_argument("--model", default="pl_core_news_lg", help="nazwa modelu spaCy")
    parser.add_argument("--bez-encji", action="store_true", help="pomija listę encji")
    argumenty = parser.parse_args()
    nlp = spacy.load(argumenty.model)
    doc = nlp(wczytaj_tekst(argumenty.plik))
    for token in list(doc)[: argumenty.limit]:
        print(token.text, token.lemma_, token.pos_, token.dep_, token.head.text)
    print("tokenów:", len(doc))
    if argumenty.bez_encji:
        return
    print("encje:")
    for encja in doc.ents:
        print(encja.text, encja.label_)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/analiza-spacy.py`
