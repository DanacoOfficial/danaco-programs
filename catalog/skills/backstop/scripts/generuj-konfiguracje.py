#!/usr/bin/env python3
# skill: backstop
# danaco-id: danaco-id-1004
# program: backstop
# plik: scripts/generuj-konfiguracje.py
# Buduje backstop.json i haki z listy adresów: dla każdego adresu scenariusz całej strony (próg
# w procentach, te same wymiary) i scenariusz sekcji (próg 0), opcjonalnie stan hover lub klik
# i adres referencyjny (porównanie dwóch środowisk bez zapisanych wzorców).
# Użycie: generuj-konfiguracje.py --katalog K --adres 'etykieta|url|sel1,sel2|url_ref|hover:SEL' ...
import argparse
import json
import os
import shutil
import sys

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def scenariusze(opis, args):
    pola = (opis.split("|") + [""] * 5)[:5]
    etykieta, url, selektory, url_ref, akcja = [p.strip() for p in pola]
    if not etykieta or not url:
        sys.exit(f"adres wymaga etykiety i adresu: {opis}")
    wspolne = {"url": url, "hideSelectors": args.ukryj, "delay": args.opoznienie}
    if url_ref:
        wspolne["referenceUrl"] = url_ref
    wynik = []
    if not akcja:
        wynik.append({**wspolne, "label": etykieta, "misMatchThreshold": args.prog_strony,
                      "requireSameDimensions": True})
    sekcje = [s for s in selektory.split(",") if s]
    if sekcje:
        sekcja = {**wspolne, "label": f"{etykieta}_sekcje", "selectors": sekcje,
                  "misMatchThreshold": args.prog_komponentu, "requireSameDimensions": True}
        if akcja:
            rodzaj, _, cel = akcja.partition(":")
            if rodzaj not in ("hover", "click") or not cel:
                sys.exit(f"akcja to hover:SELEKTOR albo click:SELEKTOR: {akcja}")
            sekcja["label"] = f"{etykieta}_{rodzaj}"
            sekcja[f"{rodzaj}Selector"] = cel
            sekcja["postInteractionWait"] = 100
        wynik.append(sekcja)
    elif akcja:
        sys.exit(f"akcja wymaga selektora zrzutu: {opis}")
    return wynik


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--katalog", default=".")
    p.add_argument("--id", default="strona")
    p.add_argument("--adres", action="append", required=True)
    p.add_argument("--szerokosci", default="375,768,1280")
    p.add_argument("--wysokosc", type=int, default=800)
    p.add_argument("--ukryj", default="[data-zmienne]", type=lambda s: [x for x in s.split(",") if x])
    p.add_argument("--prog-strony", type=float, default=0.1)
    p.add_argument("--prog-komponentu", type=float, default=0.0)
    p.add_argument("--opoznienie", type=int, default=100)
    args = p.parse_args()
    nazwy = {375: "telefon", 768: "tablet", 1280: "desktop"}
    widoki = [{"label": nazwy.get(int(w), f"w{w}"), "width": int(w), "height": args.wysokosc}
              for w in args.szerokosci.split(",")]
    lista = [s for opis in args.adres for s in scenariusze(opis, args)]
    config = {
        "id": args.id,
        "viewports": widoki,
        "onBeforeScript": "onBefore.js",
        "onReadyScript": "onReady.js",
        "scenarios": lista,
        "paths": {"bitmaps_reference": "wzorce", "bitmaps_test": "wyniki/bitmaps_test",
                  "engine_scripts": "engine_scripts", "html_report": "wyniki/html_report",
                  "ci_report": "wyniki/ci_report", "json_report": "wyniki/json_report"},
        "report": ["CI", "json"],
        "engine": "puppeteer",
        "engineOptions": {"args": ["--no-sandbox", "--disable-dev-shm-usage"]},
        "resembleOutputOptions": {"usePreciseMatching": True, "ignoreAntialiasing": True},
        "asyncCaptureLimit": 2,
        "asyncCompareLimit": 4,
    }
    os.makedirs(os.path.join(args.katalog, "engine_scripts"), exist_ok=True)
    shutil.copy(os.path.join(ASSETS, "onBefore-stabilizacja.js"), os.path.join(args.katalog, "engine_scripts", "onBefore.js"))
    shutil.copy(os.path.join(ASSETS, "onReady-stabilizacja.js"), os.path.join(args.katalog, "engine_scripts", "onReady.js"))
    sciezka = os.path.join(args.katalog, "backstop.json")
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"{sciezka}: scenariuszy {len(lista)}, szerokości {len(widoki)}, zrzutów {len(lista) * len(widoki)}")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `backstop` · danaco-id-1004 · plik `scripts/generuj-konfiguracje.py`
