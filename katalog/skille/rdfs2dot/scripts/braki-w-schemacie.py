#!/usr/bin/env python3
# skill: rdfs2dot
# danaco-id: danaco-id-0208
# program: rdfs2dot
# plik: scripts/braki-w-schemacie.py
"""Wypisuje, co w grafie RDF nie trafi na diagram rdfs2dot i dlaczego.

Użycie: braki-w-schemacie.py PLIK_RDF [--format turtle|nt|xml|json-ld]
Sekcje wyniku: deklaracje OWL bez odpowiednika RDFS, właściwości bez rdfs:domain, właściwości bez
rdfs:range, klasy użyte w rdfs:subClassOf, domain albo range bez deklaracji rdfs:Class.
Sekcja o klasach jest informacją: klasa bez deklaracji rdfs:Class wchodzi na diagram tylko przez subClassOf.
Kod wyjścia 0, gdy nie ma żadnych braków, 1 w przeciwnym razie. Interpreter z rdflib:
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
"""
import argparse
import sys

import rdflib
from rdflib.namespace import OWL, RDF, RDFS, XSD


def nazwa(graf, wezel):
    return graf.namespace_manager.normalizeUri(wezel) if isinstance(wezel, rdflib.URIRef) else str(wezel)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plik")
    parser.add_argument("--format", default=None)
    argumenty = parser.parse_args()
    graf = rdflib.Graph().parse(argumenty.plik, format=argumenty.format)
    braki = 0

    def raport(tytul, wezly):
        nonlocal braki
        wezly = sorted(set(wezly), key=str)
        if wezly:
            braki += len(wezly)
            print(f"{tytul} ({len(wezly)}):")
            for w in wezly:
                print(f"  {nazwa(graf, w)}")

    owl_klasy = [k for k in graf.subjects(RDF.type, OWL.Class) if (k, RDF.type, RDFS.Class) not in graf]
    owl_wlasciwosci = [p for t in (OWL.ObjectProperty, OWL.DatatypeProperty) for p in graf.subjects(RDF.type, t)
                       if (p, RDF.type, RDF.Property) not in graf]
    raport("owl:Class bez rdfs:Class", owl_klasy)
    raport("właściwości OWL bez rdf:Property", owl_wlasciwosci)
    wlasciwosci = set(graf.subjects(RDF.type, RDF.Property)) | set(owl_wlasciwosci)
    raport("właściwości bez rdfs:domain", [p for p in wlasciwosci if (p, RDFS.domain, None) not in graf])
    raport("właściwości bez rdfs:range", [p for p in wlasciwosci if (p, RDFS.range, None) not in graf])
    klasy = set(graf.subjects(RDF.type, RDFS.Class))
    uzyte = set(graf.objects(None, RDFS.subClassOf)) | set(graf.subjects(RDFS.subClassOf, None))
    uzyte |= set(graf.objects(None, RDFS.domain))
    uzyte |= {o for o in graf.objects(None, RDFS.range) if not str(o).startswith((str(XSD), str(RDFS)))}
    raport("klasy użyte w schemacie bez deklaracji rdfs:Class (diagram pokazuje je tylko przez rdfs:subClassOf)", [k for k in uzyte if isinstance(k, rdflib.URIRef) and k not in klasy])
    if not braki:
        print("brak braków: wszystkie deklaracje trafią na diagram")
    return 1 if braki else 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rdfs2dot` · danaco-id-0208 · plik `scripts/braki-w-schemacie.py`
