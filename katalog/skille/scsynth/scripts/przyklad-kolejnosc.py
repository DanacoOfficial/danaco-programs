#!/usr/bin/env python3
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/przyklad-kolejnosc.py
"""Dwie partytury z echem: źródło przed efektem (dobrze.osc) i za efektem (zle.osc, daje ciszę)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scsyndef import *
with SynthDef("blip", freq=880.0, bus=16.0) as zr:
    Out(zr.bus, SinOsc(zr.freq) * EnvGen(perc(0.002, 0.15), done=2) * 0.3)
with SynthDef("echo", bus=16.0) as ef:
    x = In(ef.bus, 1)
    p = Pan2(x + CombN(x, 1.0, 0.25, 2.0) * 0.5, 0)
    Out(0, p[0], p[1])
for nazwa, akcja in (("dobrze", 0), ("zle", 1)):
    pt = Partytura(); pt.definicja(zr); pt.definicja(ef)
    pt.nuta(0.0, "echo", bus=16)
    pt.nuta(0.1, "blip", akcja=akcja, bus=16)
    pt.zapisz(nazwa + ".osc", 2.0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
