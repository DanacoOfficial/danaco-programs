#!/usr/bin/env python3
# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: scripts/pomiar-trafien.py
"""Pomiar trafien prawdziwych i falszywych na probce z adnotacjami [V:klasa] i [S:klasa].

Uzycie: pomiar-trafien.py KORPUS WYNIK [WYNIK ...] [--bez-regul SUFIKS,SUFIKS] [--pokaz]
  KORPUS  katalog z kodem; linia z [V:..] to podatnosc, linia z [S:..] to bezpieczny sobowtor,
          linia bez adnotacji nie ma prawa dostac trafienia.
  WYNIK   plik SARIF (CodeQL, Semgrep --sarif-output) albo JSON Semgrepa (--json -o).
  --bez-regul   pomija reguly o podanych sufiksach identyfikatora (np. missing-rate-limiting).
  --pokaz       wypisuje kazde trafienie wraz z ocena.
Wynik: tabela per jezyk (TP, FP, FN, precyzja, czulosc) i lista pominietych podatnosci.
Kod 0 zawsze; liczby sa wynikiem pomiaru, nie kontrola.
"""
import argparse
import collections
import json
import pathlib
import re
import sys

ADNOTACJA = re.compile(r"\[([VS]):([a-z0-9-]+)\]")
JEZYKI = {".py": "python", ".js": "javascript", ".ts": "javascript", ".go": "go", ".java": "java"}


def wczytaj_adnotacje(korpus):
    adnotacje = {}
    for plik in sorted(pathlib.Path(korpus).rglob("*")):
        if not plik.is_file() or plik.suffix not in JEZYKI:
            continue
        for numer, linia in enumerate(plik.read_text(errors="replace").splitlines(), 1):
            trafienie = ADNOTACJA.search(linia)
            if trafienie:
                adnotacje[(plik.name, numer)] = (trafienie.group(1), trafienie.group(2))
    return adnotacje


def wczytaj_trafienia(sciezka):
    dane = json.load(open(sciezka))
    wynik = []
    if "runs" in dane:
        for przebieg in dane["runs"]:
            for r in przebieg.get("results", []):
                miejsce = r["locations"][0]["physicalLocation"]
                wynik.append((r["ruleId"], pathlib.Path(miejsce["artifactLocation"]["uri"]).name,
                              miejsce["region"]["startLine"]))
    else:
        for r in dane["results"]:
            wynik.append((r["check_id"], pathlib.Path(r["path"]).name, r["start"]["line"]))
    return wynik


def wiersz(nazwa, c):
    tp, fp, fn = c["TP"], c["FP"], c["FN"]
    precyzja = tp / (tp + fp) if tp + fp else 1.0
    czulosc = tp / (tp + fn) if tp + fn else 1.0
    return f"{nazwa:<12}{tp:>4}{fp:>4}{fn:>4}{precyzja:>10.2f}{czulosc:>9.2f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("korpus")
    parser.add_argument("wyniki", nargs="+")
    parser.add_argument("--bez-regul", default="")
    parser.add_argument("--pokaz", action="store_true")
    opcje = parser.parse_args()
    pominiete = set(opcje.bez_regul.split(",")) - {""}

    adnotacje = wczytaj_adnotacje(opcje.korpus)
    miejsca = collections.defaultdict(set)
    for sciezka in opcje.wyniki:
        for regula, plik, linia in wczytaj_trafienia(sciezka):
            sufiks = regula.split(".")[-1].split("/")[-1]
            if sufiks in pominiete:
                continue
            miejsca[(plik, linia)].add(sufiks)

    licznik = collections.defaultdict(collections.Counter)
    luki = []
    for klucz in sorted(set(miejsca) | set(adnotacje)):
        jezyk = JEZYKI[pathlib.Path(klucz[0]).suffix]
        typ = adnotacje.get(klucz, ("-", ""))[0]
        trafione = klucz in miejsca
        if typ == "V" and trafione:
            ocena = "TP"
        elif typ == "V":
            ocena = "FN"
            luki.append((klucz, adnotacje[klucz][1]))
        elif trafione:
            ocena = "FP"
        else:
            continue
        licznik[jezyk][ocena] += 1
        if opcje.pokaz and trafione:
            print(f"{ocena}\t{klucz[0]}:{klucz[1]}\t{','.join(sorted(miejsca[klucz]))}")

    print(f"{'jezyk':<12}{'TP':>4}{'FP':>4}{'FN':>4}{'precyzja':>10}{'czulosc':>9}")
    suma = collections.Counter()
    for jezyk in sorted(licznik):
        suma.update(licznik[jezyk])
        print(wiersz(jezyk, licznik[jezyk]))
    print(wiersz("razem", suma))
    for (plik, linia), klasa in luki:
        print(f"pominieta\t{plik}:{linia}\t{klasa}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `scripts/pomiar-trafien.py`
