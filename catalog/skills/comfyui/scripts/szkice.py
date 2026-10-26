#!/usr/bin/env python3
# skill: comfyui
# danaco-id: danaco-id-0954
# program: comfyui
# plik: scripts/szkice.py
"""Seria szkiców dla kilku kierunków koncepcyjnych i kilku ziaren oraz plansza do wyboru.

Użycie: szkice.py KIERUNKI.tsv --katalog-serwera KATALOG [--ziarna 1,2] [--szerokosc 576] [--wysokosc 320]
                  [--port 19070] [--graf GRAF.json] [--plansza plansza.png] [--sucho]
KIERUNKI.tsv: wiersze "nazwa<TAB>prompt"; wiersze zaczynające się od # są pomijane.
Wynik: pliki NAZWA_sZIARNO_00001_.png w output/ serwera, plansza (wiersz na kierunek, kolumna na ziarno) i receptury.jsonl.
Kod wyjścia: 0 sukces, 1 błąd zadania, 2 błąd użycia.
"""
import argparse
import os
import subprocess
import sys

KATALOG_SKRYPTOW = os.path.dirname(os.path.abspath(__file__))
DOMYSLNY_GRAF = os.path.join(KATALOG_SKRYPTOW, "..", "assets", "graf-z-image-turbo-gguf.json")
SEKUNDY_NA_MILION_PIKSELI_NA_KROK = 95


def wczytaj_kierunki(sciezka):
    kierunki = []
    with open(sciezka, encoding="utf-8") as plik:
        for wiersz in plik:
            wiersz = wiersz.rstrip("\n")
            if not wiersz.strip() or wiersz.startswith("#"):
                continue
            nazwa, _, prompt = wiersz.partition("\t")
            if not prompt:
                sys.exit(f"BŁĄD: wiersz bez tabulatora: {wiersz[:60]}")
            kierunki.append((nazwa.strip(), prompt.strip()))
    if not kierunki:
        sys.exit("BŁĄD: brak kierunków w pliku")
    return kierunki


def zbuduj_plansze(katalog_wyjscia, kierunki, ziarna, szerokosc, plik_planszy):
    pliki = []
    for nazwa, _ in kierunki:
        for ziarno in ziarna:
            pliki.append(os.path.join(katalog_wyjscia, f"{nazwa}_s{ziarno}_00001_.png"))
    brakujace = [p for p in pliki if not os.path.exists(p)]
    if brakujace:
        sys.exit(f"BŁĄD: brak plików szkiców: {brakujace[:3]}")
    polecenie = ["magick", "montage", "-label", "%t", *pliki, "-tile", f"{len(ziarna)}x{len(kierunki)}",
                 "-geometry", f"{min(szerokosc, 520)}x+6+6", "-pointsize", "13", "-background", "#222222",
                 "-fill", "white", plik_planszy]
    subprocess.run(polecenie, check=True)


def main():
    sys.path.insert(0, KATALOG_SKRYPTOW)
    import comfy

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kierunki")
    parser.add_argument("--katalog-serwera", required=True)
    parser.add_argument("--ziarna", default="1,2")
    parser.add_argument("--szerokosc", type=int, default=576)
    parser.add_argument("--wysokosc", type=int, default=320)
    parser.add_argument("--port", type=int, default=19070)
    parser.add_argument("--graf", default=DOMYSLNY_GRAF)
    parser.add_argument("--plansza", default="plansza.png")
    parser.add_argument("--limit", type=int, default=1800)
    parser.add_argument("--sucho", action="store_true")
    argumenty = parser.parse_args()

    kierunki = wczytaj_kierunki(argumenty.kierunki)
    ziarna = [int(z) for z in argumenty.ziarna.split(",")]
    graf_bazowy = comfy.wczytaj_graf(argumenty.graf)
    kroki = next((w["inputs"].get("steps", 8) for w in graf_bazowy.values() if w["class_type"].startswith("KSampler")), 8)
    sekundy_na_szkic = argumenty.szerokosc * argumenty.wysokosc / 1e6 * SEKUNDY_NA_MILION_PIKSELI_NA_KROK * kroki
    razem = len(kierunki) * len(ziarna)
    print(f"plan: {len(kierunki)} kierunków x {len(ziarna)} ziaren = {razem} szkiców, "
          f"{argumenty.szerokosc}x{argumenty.wysokosc}, ok. {sekundy_na_szkic:.0f} s na szkic, razem ok. {razem * sekundy_na_szkic / 60:.0f} min")
    if argumenty.sucho:
        for nazwa, prompt in kierunki:
            print(f"  {nazwa}: {prompt[:100]}")
        return

    katalog_wyjscia = os.path.join(argumenty.katalog_serwera, "output")
    receptury = os.path.join(argumenty.katalog_serwera, "receptury.jsonl")
    for nazwa, prompt in kierunki:
        for ziarno in ziarna:
            graf = comfy.wczytaj_graf(argumenty.graf)
            comfy.zastosuj(graf, [f"5.text={prompt}", f"7.width={argumenty.szerokosc}", f"7.height={argumenty.wysokosc}",
                                  f"10.filename_prefix={nazwa}_s{ziarno}"])
            graf["8"]["inputs"]["seed"] = ziarno
            status, pliki, sekundy, _ = comfy.wykonaj_zadanie(argumenty.port, graf, argumenty.limit)
            print(f"{nazwa} ziarno {ziarno}: {status}, {sekundy:.0f} s, {pliki}")
            comfy.zapisz_recepture(receptury, graf, ziarno, status, sekundy, pliki)
            if status != "success":
                sys.exit(1)
    zbuduj_plansze(katalog_wyjscia, kierunki, ziarna, argumenty.szerokosc, argumenty.plansza)
    print(f"plansza: {argumenty.plansza}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui` · danaco-id-0954 · plik `scripts/szkice.py`
