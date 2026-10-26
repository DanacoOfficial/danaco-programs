#!/usr/bin/env python3
# skill: lhci
# danaco-id: danaco-id-1033
# program: lhci
# plik: scripts/porownaj-raporty.py
"""Porównanie dwóch przebiegów Lighthouse CI (katalogi upload filesystem z manifest.json):
kategorie, metryki Core Web Vitals, waga i liczba żądań – dla przebiegu reprezentatywnego (mediana).
Użycie: porownaj-raporty.py KATALOG_PRZED KATALOG_PO [--markdown]
Kod wyjścia 1, gdy którakolwiek kategoria spadła o >= 5 pkt albo LCP/TBT wzrosły o >= 10 % i >= 100 ms (regresja).
"""
import json, sys

METRYKI = [("largest-contentful-paint", "LCP [ms]", 1), ("total-blocking-time", "TBT [ms]", 1),
           ("cumulative-layout-shift", "CLS", 1), ("first-contentful-paint", "FCP [ms]", 1),
           ("speed-index", "Speed Index [ms]", 1), ("total-byte-weight", "Waga [KiB]", 1024)]


def wczytaj(kat):
    man = json.load(open(f"{kat}/manifest.json"))
    wynik = {}
    for m in man:
        if m["isRepresentativeRun"]:
            wynik[m["url"].split("/", 3)[-1] or "/"] = json.load(open(m["jsonPath"]))
    return wynik


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 2:
        sys.exit(__doc__)
    md = "--markdown" in sys.argv
    przed, po = wczytaj(a[0]), wczytaj(a[1])
    regresja = False
    for strona in sorted(set(przed) | set(po)):
        if strona not in przed or strona not in po:
            print(f"# {strona}: tylko w jednym przebiegu"); continue
        p, q = przed[strona], po[strona]
        wiersze = []
        for k in q["categories"]:
            s1 = round((p["categories"][k]["score"] or 0) * 100); s2 = round((q["categories"][k]["score"] or 0) * 100)
            regresja |= s2 <= s1 - 5
            wiersze.append((k, s1, s2, f"{s2 - s1:+d}"))
        for audyt, nazwa, dz in METRYKI:
            v1 = p["audits"].get(audyt, {}).get("numericValue"); v2 = q["audits"].get(audyt, {}).get("numericValue")
            if v1 is None or v2 is None:
                continue
            f = "{:.3f}" if audyt == "cumulative-layout-shift" else "{:.0f}"
            zm = (v2 - v1) / v1 * 100 if v1 else 0
            if audyt in ("largest-contentful-paint", "total-blocking-time") and v2 - v1 >= 100 and (not v1 or zm >= 10):
                regresja = True
            wiersze.append((nazwa, f.format(v1 / dz), f.format(v2 / dz), f"{zm:+.0f} %" if v1 else "–"))
        print(f"\n{'## ' if md else ''}{strona}")
        if md:
            print("| Miara | Przed | Po | Zmiana |\n|---|---|---|---|")
            for w in wiersze: print("| " + " | ".join(map(str, w)) + " |")
        else:
            for w in wiersze: print(f"  {w[0]:<22} {str(w[1]):>8} → {str(w[2]):>8}  {w[3]}")
    print("\nREGRESJA" if regresja else "\nbez regresji")
    sys.exit(1 if regresja else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lhci` · danaco-id-1033 · plik `scripts/porownaj-raporty.py`
