#!/usr/bin/env python3
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/probuj-ugen.py
"""Sprawdza jednym poleceniem, czy generator spoza biblioteki scsyndef działa przy podanych wejściach.

Użycie: probuj-ugen.py NAZWA RODZAJ WEJŚCIE [WEJŚCIE ...] [--sekundy 1.0] [--wynik probka.wav]
NAZWA to klasa SuperCollider (np. BPF), RODZAJ to ar albo kr, a WEJŚCIA to liczby albo słowo SZUM
(biały szum jako sygnał wejściowy) lub IMPULS4 (impulsy cztery razy na sekundę). Kolejność wejść jest taka jak w
dokumentacji klasy, bez mul i add. Wynik: plik WAV z generatorem na wyjściu i miary głośności; kod wyjścia 0, gdy
dźwięk jest słyszalny, 3 przy ciszy (także gdy generator nie istnieje we wtyczkach), 2 gdy scsynth nie zapisał pliku.
"""
import argparse
import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scsyndef import AR, KR, Out, Partytura, SynthDef, UGen, WhiteNoise  # noqa: E402


def wejscie(zapis):
    if zapis == "SZUM":
        return WhiteNoise()
    if zapis == "IMPULS4":
        return UGen("Impulse", AR, [4.0, 0])
    return float(zapis)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("nazwa")
    parser.add_argument("rodzaj", choices=["ar", "kr"])
    parser.add_argument("wejscia", nargs="+")
    parser.add_argument("--sekundy", type=float, default=1.0)
    parser.add_argument("--wynik", default="probka.wav")
    argumenty = parser.parse_args()
    with SynthDef("proba") as sd:
        x = UGen(argumenty.nazwa, AR if argumenty.rodzaj == "ar" else KR, [wejscie(w) for w in argumenty.wejscia])
        Out(0, x * 0.3, x * 0.3)
    partytura = Partytura()
    partytura.definicja(sd)
    partytura.nuta(0.0, "proba")
    partytura.zapisz("proba.osc", argumenty.sekundy)
    przebieg = subprocess.run(
        ["scsynth", "-D", "0", "-V", "-1", "-N", "proba.osc", "_", argumenty.wynik, "48000", "WAV", "int16", "-o", "2"],
        capture_output=True, text=True, timeout=120)
    if not os.path.exists(argumenty.wynik) or os.path.getsize(argumenty.wynik) == 0:
        print("BŁĄD: scsynth nie zapisał wyniku;", (przebieg.stdout + przebieg.stderr).strip().splitlines()[-1:])
        return 2
    miary = subprocess.run(["sox", argumenty.wynik, "-n", "stat"], capture_output=True, text=True).stderr
    rms = next((float(w.split()[-1]) for w in miary.splitlines() if "RMS     amplitude" in w), 0.0)
    print(f"{argumenty.nazwa}.{argumenty.rodzaj}: RMS {rms:.4f}")
    if rms < 0.0005:
        print("CISZA: sprawdź kolejność wejść i zakres wartości")
        return 3
    print("dźwięk: tak")
    return 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
