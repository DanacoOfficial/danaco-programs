#!/usr/bin/env python3
# skill: zynaddsubfx · danaco-id: danaco-id-0536 · program: zynaddsubfx · plik: scripts/renderuj.py
"""Uruchamia ZynAddSubFX bez okna, gra nuty z brzmienia .xiz i zapisuje WAV rejestratorem /HDDRecorder.

Akord: renderuj.py --xiz BRZMIENIE.xiz --nuty 60,64,67 --czas 2 --wyjscie akord.wav
Sekwencja: renderuj.py --xiz BRZMIENIE.xiz --plik nuty.json --wyjscie melodia.wav
Plik nuty.json to lista [start_s, czas_s, kanał, nuta, głośność]. Dodatkowe części: --czesc 1=BRZMIENIE.xiz
(część N słucha kanału N). Render trwa tyle, ile nagranie.
Efekty i dowolne parametry OSC przed nagraniem: --osc /sysefx0/efftype=1 --osc /Psysefxvol0/part0=127
(wartość bez kropki to liczba całkowita, z kropką zmiennoprzecinkowa, True/False logiczna, reszta tekst).
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osc import Zyn


def zdarzenia(nuty):
    wlaczenia = [(t, 1, k, n, g) for t, d, k, n, g in nuty]
    wylaczenia = [(t + d, 0, k, n, 0) for t, d, k, n, g in nuty]
    return sorted(wlaczenia + wylaczenia, key=lambda z: (z[0], z[1]))


def wartosc_osc(tekst):
    if tekst in ("True", "False"):
        return tekst == "True"
    try:
        return int(tekst)
    except ValueError:
        pass
    try:
        return float(tekst)
    except ValueError:
        return tekst


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--xiz", required=True, help="brzmienie części 0")
    a.add_argument("--czesc", action="append", default=[], help="N=brzmienie.xiz dla części N>0")
    a.add_argument("--nuty", help="akord: numery MIDI po przecinku")
    a.add_argument("--czas", type=float, default=2.0, help="czas trzymania akordu w sekundach")
    a.add_argument("--plik", help="JSON z listą [start, czas, kanał, nuta, głośność]")
    a.add_argument("--osc", action="append", default=[], help="ŚCIEŻKA=WARTOŚĆ wysłane przed nagraniem (powtarzalne)")
    a.add_argument("--glosnosc", type=int, default=100)
    a.add_argument("--wyjscie", required=True)
    a.add_argument("--port", type=int, default=47312)
    a.add_argument("--czestotliwosc", type=int, default=44100)
    a.add_argument("--wybrzmienie", type=float, default=1.0)
    a = a.parse_args()
    if bool(a.nuty) == bool(a.plik):
        sys.exit("podaj dokładnie jedno z: --nuty, --plik")
    wyj = os.path.abspath(a.wyjscie)
    if a.nuty:
        nuty = [[0.0, a.czas, 0, int(n), a.glosnosc] for n in a.nuty.split(",")]
    else:
        nuty = json.load(open(a.plik, encoding="utf-8"))
    proces = subprocess.Popen(
        ["zynaddsubfx", "-U", "-O", "null", "-I", "null", "-r", str(a.czestotliwosc), "-P", str(a.port)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(2)
        z = Zyn(a.port)
        z("/load_xiz", 0, os.path.abspath(a.xiz))
        for wpis in a.czesc:
            numer, sciezka = wpis.split("=", 1)
            z("/load_xiz", int(numer), os.path.abspath(sciezka))
            z(f"/part{numer}/Penabled", True)
            z(f"/part{numer}/Prcvchn", int(numer))
        for wpis in a.osc:
            sciezka, wartosc = wpis.split("=", 1)
            z(sciezka, wartosc_osc(wartosc))
        time.sleep(1)
        z("/HDDRecorder/preparefile", wyj)
        z("/HDDRecorder/start")
        t0 = time.monotonic()
        for t, wl, k, n, g in zdarzenia(nuty):
            time.sleep(max(0.0, t0 + t - time.monotonic()))
            if wl:
                z("/noteOn", k, n, g, pauza=0)
            else:
                z("/noteOff", k, n, pauza=0)
        time.sleep(a.wybrzmienie)
        z("/HDDRecorder/stop")
        time.sleep(1)
    finally:
        proces.send_signal(signal.SIGTERM)
        proces.wait(timeout=20)
    if not os.path.getsize(wyj):
        sys.exit("plik wyjściowy jest pusty")
    print(subprocess.run(["soxi", "-D", wyj], capture_output=True, text=True).stdout.strip(), "s,", wyj)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
