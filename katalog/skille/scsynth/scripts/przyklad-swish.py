#!/usr/bin/env python3
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/przyklad-swish.py
"""Efekt przejścia swish: szum, filtr przemiatany i ruch w panoramie; zapisuje swish.osc."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scsyndef import *
with SynthDef("swish", dur=0.8, amp=0.5) as sd:
    f = XLine(300, 8000, sd.dur)
    env = EnvGen([0, (1, 0.6, "sin"), (0, 0.4, "sin")], time_scale=sd.dur, done=2)
    p = Pan2(RLPF(WhiteNoise(), f, 0.3) * env * sd.amp, Line(-0.8, 0.8, sd.dur))
    Out(0, p[0], p[1])
pt = Partytura(); pt.definicja(sd); pt.nuta(0.05, "swish", dur=0.8)
pt.zapisz("swish.osc", 1.0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
