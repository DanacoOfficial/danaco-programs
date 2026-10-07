# skill: spacy
# danaco-id: danaco-id-0454
# program: spacy
# plik: scripts/utworz-docbin.py
import argparse
import json

import spacy
from spacy.tokens import DocBin


def wczytaj_przyklady(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)


def zbuduj_dokument(nlp, przyklad):
    doc = nlp.make_doc(przyklad["tekst"])
    encje = []
    for poczatek, koniec, etykieta in przyklad["encje"]:
        fragment = doc.char_span(poczatek, koniec, label=etykieta)
        if fragment is None:
            raise ValueError(f"zakres {poczatek}-{koniec} nie pokrywa się z granicami tokenów w tekście: {przyklad['tekst']}")
        encje.append(fragment)
    doc.ents = encje
    return doc


def main():
    parser = argparse.ArgumentParser(description="Zamienia przykłady NER z pliku JSON na plik DocBin (.spacy) do treningu")
    parser.add_argument("dane", help="plik JSON: lista obiektów z polami tekst i encje (lista trójek: początek, koniec, etykieta)")
    parser.add_argument("wyjscie", help="plik wynikowy .spacy")
    parser.add_argument("--jezyk", default="pl", help="kod języka pustego potoku")
    argumenty = parser.parse_args()
    nlp = spacy.blank(argumenty.jezyk)
    zbior = DocBin()
    przyklady = wczytaj_przyklady(argumenty.dane)
    for przyklad in przyklady:
        zbior.add(zbuduj_dokument(nlp, przyklad))
    zbior.to_disk(argumenty.wyjscie)
    print(f"zapisano {argumenty.wyjscie} ({len(przyklady)} dokumentów)")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `spacy` · danaco-id-0454 · plik `scripts/utworz-docbin.py`
