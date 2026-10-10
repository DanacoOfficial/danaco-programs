#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/mediana.py
"""Uruchamia Lighthouse N razy po kolei na jednym adresie i zapisuje medianę, minimum i maksimum
wyniku wydajności oraz metryk (LCP, FCP, CLS, TBT, Speed Index, waga strony) w pliku JSON.
Mediana, nie średnia: jeden przebieg zaburzony przez cudze obciążenie serwera nie przesuwa wyniku.
Kategorie dostępności, SEO i dobrych praktyk są deterministyczne i liczone z pierwszego przebiegu.
Użycie: mediana.py URL WYNIK.json [--przebiegi 5] [--preset desktop|telefon]"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile

METRYKI = {
    "lcp_ms": "largest-contentful-paint",
    "fcp_ms": "first-contentful-paint",
    "cls": "cumulative-layout-shift",
    "tbt_ms": "total-blocking-time",
    "si_ms": "speed-index",
    "waga_b": "total-byte-weight",
}


def przebieg(url, preset, katalog, nr):
    wyjscie = os.path.join(katalog, f"p{nr}.json")
    polecenie = ["nice", "-n", "10", "lighthouse", url, "--output=json", f"--output-path={wyjscie}",
                 "--chrome-flags=--headless --no-sandbox", "--quiet", "--only-categories=performance,accessibility,seo,best-practices"]
    if preset == "desktop":
        polecenie.append("--preset=desktop")
    subprocess.run(polecenie, check=True, stdout=subprocess.DEVNULL)
    return json.load(open(wyjscie, encoding="utf-8"))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("url")
    a.add_argument("wynik")
    a.add_argument("--przebiegi", type=int, default=5)
    a.add_argument("--preset", choices=["desktop", "telefon"], default="telefon")
    o = a.parse_args()
    serie = {k: [] for k in METRYKI}
    serie["wydajnosc"] = []
    pierwszy = None
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        for nr in range(o.przebiegi):
            d = przebieg(o.url, o.preset, t, nr)
            pierwszy = pierwszy or d
            serie["wydajnosc"].append(round(d["categories"]["performance"]["score"] * 100))
            for k, audyt in METRYKI.items():
                serie[k].append(d["audits"][audyt]["numericValue"])
    wynik = {"url": o.url, "preset": o.preset, "przebiegi": o.przebiegi, "metryki": {}}
    for k, wartosci in serie.items():
        wynik["metryki"][k] = {"mediana": round(statistics.median(wartosci), 3), "min": round(min(wartosci), 3),
                               "max": round(max(wartosci), 3)}
    wynik["kategorie"] = {k: round(v["score"] * 100) for k, v in pierwszy["categories"].items() if k != "performance"}
    json.dump(wynik, open(o.wynik, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    m = wynik["metryki"]
    print(f"wydajnosc {m['wydajnosc']['mediana']:.0f} (rozrzut {m['wydajnosc']['min']:.0f}-{m['wydajnosc']['max']:.0f}) "
          f"LCP {m['lcp_ms']['mediana']:.0f} ms CLS {m['cls']['mediana']:.3f} TBT {m['tbt_ms']['mediana']:.0f} ms")


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/mediana.py`
