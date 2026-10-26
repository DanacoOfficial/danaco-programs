#!/usr/bin/env python3
# skill: typograf · danaco-id: danaco-id-0462 · program: typograf · plik: scripts/typografia_pl.py
import re
import sys

NBSP = " "
SKROTY = (
    r"(?:ul|al|pl|nr|s|godz|tel|zob|rozdz|tab|rys|ok|prof|dr|hab|inż|inz|mgr|im|św|sw|pkt|ust|art|par"
    r"|poz|tzw|ks|gen|płk|plk)"
)
JEDNOSTKI = (
    r"(?:km|m|cm|mm|kg|g|t|l|ml|zł|zl|gr|EUR|USD|PLN|tys\.|mln|mld|r\.|w\.|proc\.|°C|h|min|s|GB|MB|kB|TB)"
)


def zamien_skrot(dopasowanie):
    skrot = dopasowanie.group(1)
    if skrot.endswith(".") or skrot.lower() in ("nr", "dr"):
        return skrot + NBSP
    return dopasowanie.group(0)


def zagniezdzony_cudzyslow(dopasowanie):
    wewnatrz = re.sub(r"['‘’]([^'‘’]+)['‘’]", r"«\1»", dopasowanie.group(1))
    return "„" + wewnatrz + "”"


def popraw(linia):
    # Zakresy liczb, bez dat ISO i numerów telefonów z wieloma członami.
    linia = re.sub(r"(?<![\d-])(\d{1,4})-(\d{1,4})(?![\d-])", r"\1–\2", linia)
    linia = re.sub(r" (?:--|-|—) ", " – ", linia)
    linia = re.sub(r"\b((?i:" + SKROTY + r")\.?) (?=[\w„\d+])", zamien_skrot, linia)
    linia = re.sub(r"(\d) (?=" + JEDNOSTKI + r"(?![\w]))", r"\1" + NBSP, linia)
    linia = re.sub(r"(?<![\d.,:–-])(\d{1,3}) (?=[a-ząćęłńóśźż]{2,})", r"\1" + NBSP, linia)
    return re.sub(r"„([^”]*)”", zagniezdzony_cudzyslow, linia)


def przetworz_linie(linia):
    czesci = re.split(r"(`[^`]*`)", linia)
    return "".join(c if c.startswith("`") else popraw(c) for c in czesci)


def main():
    sprawdz = "--sprawdz" in sys.argv
    w_kodzie = False
    uwagi = 0
    for numer, linia in enumerate(sys.stdin, 1):
        if linia.lstrip().startswith("```"):
            w_kodzie = not w_kodzie
            wynik = linia
        elif w_kodzie:
            wynik = linia
        else:
            wynik = przetworz_linie(linia)
        if sprawdz:
            if wynik != linia:
                uwagi += 1
                print(f"{numer}: {wynik.rstrip().replace(NBSP, '⍽')}")
        else:
            sys.stdout.write(wynik)
    if sprawdz:
        print(f"wierszy do poprawy: {uwagi}")
        sys.exit(1 if uwagi else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typograf` · danaco-id-0462 · plik `scripts/typografia_pl.py`
