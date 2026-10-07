#!/usr/bin/env python3
"""Uzupelnienie typografa o polskie reguly, ktorych `typograf -l pl` nie stosuje.

Uzycie: python3 typografia_pl.py < wejscie.txt > wyjscie.txt   (UTF-8; Markdown: pomija bloki ``` i `kod`)
        python3 typografia_pl.py --sprawdz < plik.txt           (tylko raport, kod 1 gdy sa uwagi)
Reguly:
  - polpauza w zakresach liczb i dat: 2020-2026 -> 2020–2026, s. 12-15 -> 12–15
  - polpauza jako myslnik w zdaniu: " - " i " -- " -> " – "
  - twarda spacja po skrotach: ul. nr s. godz. tel. zob. rozdz. tab. rys. ok. prof. dr hab. inz. mgr im. sw. pkt ust. art. par.
  - twarda spacja miedzy liczba a jednostka/skrotem: 5 km, 20 tys., 100 zl, 2026 r., 3 osoby (liczba do 3 cyfr + slowo)
  - cudzyslow zagniezdzony: 'x' wewnatrz „…” -> «x»
Uruchamiaj PO `typograf -l pl` (typograf robi „”, …, twarde spacje po jednoliterowych).
"""
import re
import sys

NBSP = " "
SKROTY = r"(?:ul|al|pl|nr|s|godz|tel|zob|rozdz|tab|rys|ok|prof|dr|hab|inż|inz|mgr|im|św|sw|pkt|ust|art|par|poz|tzw|ks|gen|płk|plk)"
JEDNOSTKI = r"(?:km|m|cm|mm|kg|g|t|l|ml|zł|zl|gr|EUR|USD|PLN|tys\.|mln|mld|r\.|w\.|proc\.|°C|h|min|s|GB|MB|kB|TB)"


def popraw(linia):
    # zakresy liczb: 2020-2026, 12-15 (nie numery telefonow z wieloma czlonami, nie daty ISO 2026-10-02)
    linia = re.sub(r"(?<![\d-])(\d{1,4})-(\d{1,4})(?![\d-])", lambda m: f"{m.group(1)}–{m.group(2)}", linia)
    # myslnik w zdaniu
    linia = re.sub(r" (?:--|-|—) ", " – ", linia)
    # twarda spacja po skrotach (wielka lub mala litera na poczatku)
    linia = re.sub(r"\b((?i:" + SKROTY + r")\.?) (?=[\w„\d+])", lambda m: m.group(1) + NBSP if m.group(1).endswith(".") or m.group(1).lower() in ("nr", "dr") else m.group(0), linia)
    # liczba + jednostka/skrot
    linia = re.sub(r"(\d) (?=" + JEDNOSTKI + r"(?![\w]))", r"\1" + NBSP, linia)
    # liczba + slowo (3 osoby, 5 lat) - zeby liczba nie zostala sama na koncu wiersza
    linia = re.sub(r"(?<![\d.,:–-])(\d{1,3}) (?=[a-ząćęłńóśźż]{2,})", r"\1" + NBSP, linia)
    # zagniezdzony cudzyslow
    linia = re.sub(r"„([^”]*)”", lambda m: "„" + re.sub(r"['‘’]([^'‘’]+)['‘’]", r"«\1»", m.group(1)) + "”", linia)
    return linia


def main():
    sprawdz = "--sprawdz" in sys.argv
    w_kodzie = False
    uwagi = 0
    for nr, linia in enumerate(sys.stdin, 1):
        if linia.lstrip().startswith("```"):
            w_kodzie = not w_kodzie
            out = linia
        elif w_kodzie:
            out = linia
        else:
            czesci = re.split(r"(`[^`]*`)", linia)
            out = "".join(c if c.startswith("`") else popraw(c) for c in czesci)
        if sprawdz:
            if out != linia:
                uwagi += 1
                print(f"{nr}: {out.rstrip().replace(NBSP, '⍽')}")
        else:
            sys.stdout.write(out)
    if sprawdz:
        print(f"wierszy do poprawy: {uwagi}")
        sys.exit(1 if uwagi else 0)


if __name__ == "__main__":
    main()
