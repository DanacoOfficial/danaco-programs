#!/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
# skill: rdfpipe
# danaco-id: danaco-id-0207
# program: rdfpipe
# plik: scripts/ten-sam-graf.py
"""Sprawdza, czy dwa pliki RDF opisują ten sam graf (izomorfizm z węzłami pustymi).

Użycie: ten-sam-graf.py PLIK1 PLIK2
Format każdego pliku rdflib zgaduje z rozszerzenia (.ttl, .nt, .jsonld, .rdf, .trig, .nq).
Kod 0 i „ten-sam-graf”, gdy grafy są izomorficzne; kod 1 i liczba trójek różniących się — gdy nie;
kod 2, gdy pliku nie da się wczytać. Zastępuje rdfgraphisomorphism, który w rdflib 7.6.0 kończy się
wyjątkiem TypeError.
"""
import sys

from rdflib import Graph
from rdflib.compare import graph_diff, isomorphic, to_isomorphic


def wczytaj(sciezka):
    graf = Graph()
    try:
        graf.parse(sciezka)
    except Exception as blad:
        print(f"nie można wczytać {sciezka}: {blad}", file=sys.stderr)
        sys.exit(2)
    return graf


def main():
    if len(sys.argv) != 3:
        sys.exit("użycie: ten-sam-graf.py PLIK1 PLIK2")
    pierwszy, drugi = wczytaj(sys.argv[1]), wczytaj(sys.argv[2])
    if isomorphic(pierwszy, drugi):
        print("ten-sam-graf", len(pierwszy))
        return
    _, tylko_1, tylko_2 = graph_diff(to_isomorphic(pierwszy), to_isomorphic(drugi))
    print(f"różne grafy: tylko w pierwszym {len(tylko_1)}, tylko w drugim {len(tylko_2)}")
    sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rdfpipe` · danaco-id-0207 · plik `scripts/ten-sam-graf.py`
