#!/usr/bin/env python3
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/przyklady.py
"""Wzorcowe partytury do przepisów skilla; zapisuje pliki .osc w bieżącym katalogu.

Użycie: przyklady.py swish|kolejnosc|poglos
  swish     — efekt przejścia: szum, filtr przemiatany i ruch w panoramie; zapisuje swish.osc (1 s)
  kolejnosc — dwie partytury z echem: źródło przed efektem (dobrze.osc) i za efektem (zle.osc, daje ciszę)
  poglos    — pogłos FreeVerb na pliku wejściowym trybu NRT (szyny 2 i 3); zapisuje poglos.osc (4 s)
Kod wyjścia 2 przy nieznanej nazwie przykładu.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scsyndef import (  # noqa: E402
    CombN, EnvGen, FreeVerb, In, Line, Out, Pan2, Partytura, RLPF, SinOsc, SynthDef, WhiteNoise, XLine, perc,
)


def swish():
    with SynthDef("swish", dur=0.8, amp=0.5) as sd:
        f = XLine(300, 8000, sd.dur)
        env = EnvGen([0, (1, 0.6, "sin"), (0, 0.4, "sin")], time_scale=sd.dur, done=2)
        p = Pan2(RLPF(WhiteNoise(), f, 0.3) * env * sd.amp, Line(-0.8, 0.8, sd.dur))
        Out(0, p[0], p[1])
    pt = Partytura()
    pt.definicja(sd)
    pt.nuta(0.05, "swish", dur=0.8)
    pt.zapisz("swish.osc", 1.0)


def kolejnosc():
    with SynthDef("blip", freq=880.0, bus=16.0) as zr:
        Out(zr.bus, SinOsc(zr.freq) * EnvGen(perc(0.002, 0.15), done=2) * 0.3)
    with SynthDef("echo", bus=16.0) as ef:
        x = In(ef.bus, 1)
        p = Pan2(x + CombN(x, 1.0, 0.25, 2.0) * 0.5, 0)
        Out(0, p[0], p[1])
    for nazwa, akcja in (("dobrze", 0), ("zle", 1)):
        pt = Partytura()
        pt.definicja(zr)
        pt.definicja(ef)
        pt.nuta(0.0, "echo", bus=16)
        pt.nuta(0.1, "blip", akcja=akcja, bus=16)
        pt.zapisz(nazwa + ".osc", 2.0)


def poglos():
    with SynthDef("poglos", mix=0.5, room=0.9) as sd:
        we = In(2, 2)
        Out(0, FreeVerb(we[0], sd.mix, sd.room, 0.3), FreeVerb(we[1], sd.mix, sd.room, 0.3))
    pt = Partytura()
    pt.definicja(sd)
    pt.nuta(0, "poglos")
    pt.zapisz("poglos.osc", 4.0)


PRZYKLADY = {"swish": swish, "kolejnosc": kolejnosc, "poglos": poglos}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in PRZYKLADY:
        print("użycie: przyklady.py " + "|".join(PRZYKLADY), file=sys.stderr)
        sys.exit(2)
    PRZYKLADY[sys.argv[1]]()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
