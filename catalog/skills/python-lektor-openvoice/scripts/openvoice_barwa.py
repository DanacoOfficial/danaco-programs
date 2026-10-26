#!/usr/bin/env python3
# skill: python-lektor-openvoice · danaco-id: danaco-id-0525 · program: python-lektor-openvoice · plik: scripts/openvoice_barwa.py
"""openvoice_barwa.py - zmiana barwy glosu nagrania na barwe z probki (OpenVoice V2, konwerter barwy) na CPU.

  python-lektor-openvoice openvoice_barwa.py --zrodlo lektor.wav --wzor probka.wav --wyjscie wynik.wav
  python-lektor-openvoice openvoice_barwa.py --zrodlo a.wav b.wav --wzor p1.wav p2.wav --katalog wyniki/ --tau 0.3

Tresc, jezyk i rytm zostaja z nagrania zrodlowego (np. polski lektor z piper, Supertonic, chatterbox), barwa
pochodzi z probki wzorca (kilka wzorcow = srednia). Model wczytuje sie raz na wszystkie pliki. Zapis 22,05 kHz mono.
Konwerter tworzony z pominieciem znaku wodnego wavmark (ToneColorConverter(enable_watermark=False) w OpenVoice
74a1d14 konczy sie TypeError, a wavmark pobiera model z sieci).
"""
import argparse
import os
import time

from openvoice.api import OpenVoiceBaseClass, ToneColorConverter

M = "/danaco-nexus/danaco-programs/models/lektor/openvoice-v2/converter"

p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
p.add_argument("--zrodlo", nargs="+", required=True, help="nagranie (nagrania) do zmiany barwy")
p.add_argument("--wzor", nargs="+", required=True, help="probka glosu docelowego, 5-30 s czystej mowy")
p.add_argument("--wyjscie", help="plik wyniku (jedno nagranie zrodlowe)")
p.add_argument("--katalog", help="katalog wynikow (wiele nagran; nazwy jak zrodla)")
p.add_argument("--tau", type=float, default=0.3, help="0.1-1.0; wyzej = mniej artefaktow, mniej podobienstwa (0.3)")
p.add_argument("--zapisz-wzor", help="zapisz wektor barwy wzorca (.pth) do ponownego uzycia")
p.add_argument("--wektor-wzoru", help="uzyj zapisanego wektora barwy zamiast --wzor (podaj wtedy --wzor -)")
a = p.parse_args()
if len(a.zrodlo) > 1 and not a.katalog:
    p.error("kilka nagran zrodlowych wymaga --katalog")
if len(a.zrodlo) == 1 and not (a.wyjscie or a.katalog):
    p.error("podaj --wyjscie albo --katalog")

t0 = time.time()
tc = ToneColorConverter.__new__(ToneColorConverter)
OpenVoiceBaseClass.__init__(tc, f"{M}/config.json", device="cpu")
tc.watermark_model = None
tc.version = getattr(tc.hps, "_version_", "v1")
tc.load_ckpt(f"{M}/checkpoint.pth")

if a.wektor_wzoru:
    import torch
    tgt = torch.load(a.wektor_wzoru, map_location="cpu", weights_only=True)
else:
    zapis = os.path.abspath(a.zapisz_wzor) if a.zapisz_wzor else None
    tgt = tc.extract_se(a.wzor, se_save_path=zapis)

if a.katalog:
    os.makedirs(a.katalog, exist_ok=True)
for zr in a.zrodlo:
    src = tc.extract_se([zr])
    cel = os.path.join(a.katalog, os.path.basename(zr)) if a.katalog else a.wyjscie
    tc.convert(audio_src_path=zr, src_se=src, tgt_se=tgt, output_path=cel, tau=a.tau)
    print(cel)
print(f"czas {time.time() - t0:.1f} s")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
