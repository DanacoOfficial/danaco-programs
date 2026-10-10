#!/usr/bin/env python3
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/przyklad-poglos.py
"""Pogłos FreeVerb na pliku wejściowym trybu NRT; zapisuje poglos.osc (4 s)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scsyndef import *
with SynthDef("poglos", mix=0.5, room=0.9) as sd:
    we = In(2, 2)
    Out(0, FreeVerb(we[0], sd.mix, sd.room, 0.3), FreeVerb(we[1], sd.mix, sd.room, 0.3))
pt = Partytura(); pt.definicja(sd); pt.nuta(0, "poglos")
pt.zapisz("poglos.osc", 4.0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
