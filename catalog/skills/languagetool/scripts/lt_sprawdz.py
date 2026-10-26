#!/usr/bin/env python3
# skill: languagetool
# danaco-id: danaco-id-0410
# program: languagetool
# plik: scripts/lt_sprawdz.py
"""Korekta pliku przez usluge LanguageTool (127.0.0.1:8010) z raportem do przegladu.

Uzycie: python3 lt_sprawdz.py PLIK [--jezyk pl-PL] [--picky] [--wylacz REG1,REG2]
                              [--slownik slownik.txt] [--port 8010] [--json]
- slownik: slowa poprawne w projekcie (marki, nazwiska) - jedno w wierszu; ich zgloszenia pisowni sa pomijane,
- tekst dzielony na czesci po akapitach (do 20 000 znakow), pozycje przeliczane na wiersz:kolumna,
- wynik: wiersz:kol  KATEGORIA  REGULA  fragment -> propozycje | komunikat
Kod wyjscia: 0 - brak zgloszen, 1 - sa zgloszenia, 2 - blad uslugi.
Plik nie jest zmieniany - poprawki nanosi czlowiek (automat -a psuje tekst, patrz SKILL.md).
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request


def czesci(tekst, maks=20000):
    start = 0
    while start < len(tekst):
        koniec = min(len(tekst), start + maks)
        if koniec < len(tekst):
            k = tekst.rfind("\n\n", start, koniec)
            koniec = k + 2 if k > start else koniec
        yield start, tekst[start:koniec]
        start = koniec


def main():
    a = argparse.ArgumentParser()
    a.add_argument("plik")
    a.add_argument("--jezyk", default="pl-PL")
    a.add_argument("--picky", action="store_true")
    a.add_argument("--wylacz", default="")
    a.add_argument("--slownik")
    a.add_argument("--port", default="8010")
    a.add_argument("--json", action="store_true")
    o = a.parse_args()
    tekst = open(o.plik, encoding="utf-8").read()
    slowa = set()
    if o.slownik:
        slowa = {w.strip() for w in open(o.slownik, encoding="utf-8") if w.strip()}
    wyniki = []
    for przes, fragment in czesci(tekst):
        dane = {"text": fragment, "language": o.jezyk}
        if o.picky:
            dane["level"] = "picky"
        if o.wylacz:
            dane["disabledRules"] = o.wylacz
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{o.port}/v2/check",
                                         data=urllib.parse.urlencode(dane).encode())
            m = json.load(urllib.request.urlopen(req, timeout=120))["matches"]
        except (OSError, ValueError, KeyError) as e:
            print(f"blad uslugi LanguageTool na porcie {o.port}: {e}", file=sys.stderr)
            sys.exit(2)
        for x in m:
            poz = przes + x["offset"]
            frag = tekst[poz:poz + x["length"]]
            if x["rule"]["category"]["id"] == "TYPOS" and frag in slowa:
                continue
            wiersz = tekst.count("\n", 0, poz) + 1
            kol = poz - (tekst.rfind("\n", 0, poz) + 1) + 1
            wyniki.append({"wiersz": wiersz, "kolumna": kol, "kategoria": x["rule"]["category"]["id"],
                           "regula": x["rule"]["id"], "fragment": frag,
                           "propozycje": [r["value"] for r in x["replacements"][:3]], "komunikat": x["message"]})
    if o.json:
        print(json.dumps(wyniki, ensure_ascii=False, indent=1))
    else:
        for w in wyniki:
            print(f"{w['wiersz']}:{w['kolumna']}\t{w['kategoria']}\t{w['regula']}\t{w['fragment']} -> "
                  f"{', '.join(w['propozycje']) or '-'} | {w['komunikat']}")
        print(f"zgloszen: {len(wyniki)}")
    sys.exit(1 if wyniki else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `languagetool` · danaco-id-0410 · plik `scripts/lt_sprawdz.py`
