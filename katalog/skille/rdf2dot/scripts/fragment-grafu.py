#!/usr/bin/env python3
# skill: rdf2dot
# danaco-id: danaco-id-0205
# program: rdf2dot
# plik: scripts/fragment-grafu.py
"""Wycina z grafu RDF otoczenie wskazanego zasobu i zapisuje je jako Turtle (wejście dla rdf2dot).

Użycie: fragment-grafu.py PLIK_RDF IRI_ZASOBU [GLEBOKOSC=2] [--format turtle|nt|xml|json-ld] > fragment.ttl
Otoczenie obejmuje trójki, w których zasób jest podmiotem albo obiektem, oraz kolejne trójki zasobów
sąsiednich do podanej głębokości. Węzły puste są przechodzone razem z zasobem, który je wskazuje.
Interpreter: /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python (zawiera rdflib).
"""
import argparse
import sys

import rdflib


def sasiedzi(graf, wezel):
    for p, o in graf.predicate_objects(wezel):
        yield (wezel, p, o)
    for s, p in graf.subject_predicates(wezel):
        yield (s, p, wezel)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("zasob")
    parser.add_argument("glebokosc", nargs="?", type=int, default=2)
    parser.add_argument("--format", default=None)
    argumenty = parser.parse_args()
    graf = rdflib.Graph().parse(argumenty.plik, format=argumenty.format)
    start = rdflib.URIRef(argumenty.zasob)
    if (start, None, None) not in graf and (None, None, start) not in graf:
        sys.exit(f"zasób {argumenty.zasob} nie występuje w grafie")
    wynik = rdflib.Graph()
    for przedrostek, adres in graf.namespaces():
        wynik.bind(przedrostek, adres)
    odwiedzone, kolejka = set(), [(start, 0)]
    while kolejka:
        wezel, poziom = kolejka.pop(0)
        if wezel in odwiedzone or poziom >= argumenty.glebokosc and not isinstance(wezel, rdflib.BNode):
            continue
        odwiedzone.add(wezel)
        for trojka in sasiedzi(graf, wezel):
            wynik.add(trojka)
            for sasiad in (trojka[0], trojka[2]):
                if isinstance(sasiad, (rdflib.URIRef, rdflib.BNode)) and sasiad not in odwiedzone:
                    kolejka.append((sasiad, poziom + 1))
    sys.stdout.write(wynik.serialize(format="turtle"))
    print(f"# trójek: {len(wynik)} z {len(graf)}", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rdf2dot` · danaco-id-0205 · plik `scripts/fragment-grafu.py`
