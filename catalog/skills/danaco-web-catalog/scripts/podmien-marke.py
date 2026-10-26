#!/usr/bin/env python3
# skill: danaco-web-catalog
# danaco-id: danaco-id-0099
# program: danaco-web-catalog
# plik: scripts/podmien-marke.py
"""Podmienia fikcyjną markę presetu na markę klienta w site.yaml, content/ i public/.

Użycie: podmien-marke.py KATALOG_WITRYNY --nowa "Zakwas" --domena zakwas.pl [--sucho]
Nazwę i domenę starej marki odczytuje z site.yaml (site.name, site.url). Zamienia nazwę, wariant bez
spacji i polskich znaków (adresy e-mail, domeny) oraz domenę. Po zamianie wypisuje pozostałe wystąpienia
starej nazwy (formy odmienione, np. „Soli”, trzeba poprawić ręcznie). Kod wyjścia 1, gdy coś zostało.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROZSZERZENIA = {".md", ".mdx", ".yaml", ".yml", ".json", ".svg", ".txt", ".html", ".mjs"}


def bez_znakow(tekst):
    rozlozony = unicodedata.normalize("NFD", tekst.replace("ł", "l").replace("Ł", "L"))
    return "".join(c for c in rozlozony if unicodedata.category(c) != "Mn")


def slug(tekst):
    return re.sub(r"[^a-z0-9]", "", bez_znakow(tekst).lower())


def odczytaj(site):
    nazwa = re.search(r"^\s+name:\s*(.+)$", site, re.M)
    adres = re.search(r"^\s+url:\s*(\S+)", site, re.M)
    if not nazwa or not adres:
        sys.exit("podmien-marke: brak site.name albo site.url w site.yaml")
    return nazwa.group(1).strip().strip("'\""), urlparse(adres.group(1)).hostname or ""


def pliki(katalog):
    for podkatalog in ("content", "public"):
        for p in (katalog / podkatalog).rglob("*"):
            if p.is_file() and p.suffix in ROZSZERZENIA:
                yield p
    yield katalog / "site.yaml"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("katalog")
    a.add_argument("--nowa", required=True)
    a.add_argument("--domena", required=True)
    a.add_argument("--sucho", action="store_true")
    o = a.parse_args()
    k = Path(o.katalog)
    stara, stara_domena = odczytaj((k / "site.yaml").read_text(encoding="utf8"))
    zamiany = [(stara_domena, o.domena), (stara, o.nowa), (slug(stara), slug(o.nowa))]
    zmienione = 0
    for p in pliki(k):
        tekst = p.read_text(encoding="utf8")
        nowy = tekst
        for co, naco in zamiany:
            if co:
                nowy = nowy.replace(co, naco)
        if nowy != tekst:
            zmienione += 1
            if not o.sucho:
                p.write_text(nowy, encoding="utf8")
    print(f"stara marka: {stara} ({stara_domena}); nowa: {o.nowa} ({o.domena}); zmienionych plików: {zmienione}{' (próba bez zapisu)' if o.sucho else ''}")
    wzorzec = re.compile(r"|".join(re.escape(x) for x in {bez_znakow(stara).lower(), bez_znakow(stara).split()[-1].lower()[:-1]} if len(x) > 3), re.I)
    reszta = 0
    for p in pliki(k):
        for nr, linia in enumerate(p.read_text(encoding="utf8").splitlines(), 1):
            if o.sucho:
                break
            if wzorzec.search(bez_znakow(linia)):
                reszta += 1
                print(f"pozostało: {p.relative_to(k)}:{nr}: {linia.strip()[:100]}")
    print(f"pozostałych wystąpień: {reszta}")
    sys.exit(1 if reszta else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/podmien-marke.py`
