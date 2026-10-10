# skill: python-lektor-chatterbox
# danaco-id: danaco-id-0522
# program: python-lektor-chatterbox
# plik: scripts/lektor.py
"""Lektor Chatterbox Multilingual: jedno wczytanie modelu, wiele akapitów, opcjonalny klon głosu.

Użycie (interpreter python-lektor-chatterbox):
  lektor.py WYJ.wav (--tekst "…" | --plik tekst.txt) [--jezyk pl] [--probka glos.wav]
            [--ekspresja 0.5] [--cfg 0.5] [--temperatura 0.8] [--pauza 0.4]
Każdy niepusty wiersz pliku to osobny fragment; fragmenty łączy cisza --pauza sekund.
Wypisuje czas wczytania modelu, czas generowania, długość nagrania i RTF.
"""
import argparse
import contextlib
import io
import sys
import time

import torch
import torchaudio
from chatterbox import ChatterboxMultilingualTTS
from chatterbox.mtl_tts import SUPPORTED_LANGUAGES

MODELE = "/danaco-nexus/danaco-programs/modele/lektor/chatterbox"

p = argparse.ArgumentParser(description="Lektor Chatterbox Multilingual")
p.add_argument("wyj")
zrodlo = p.add_mutually_exclusive_group(required=True)
zrodlo.add_argument("--tekst")
zrodlo.add_argument("--plik")
p.add_argument("--jezyk", default="pl")
p.add_argument("--probka", help="próbka głosu do klonu (5–15 s czystej mowy)")
p.add_argument("--ekspresja", type=float, default=0.5, help="exaggeration: 0.3 spokojnie, 0.7–0.8 wyraziście")
p.add_argument("--cfg", type=float, default=0.5, help="cfg_weight: wyżej = wierniej tekstowi i próbce")
p.add_argument("--temperatura", type=float, default=0.8)
p.add_argument("--pauza", type=float, default=0.4, help="cisza między fragmentami, s")
a = p.parse_args()

if a.jezyk not in SUPPORTED_LANGUAGES:
    sys.exit(f"Nieobsługiwany język {a.jezyk}; dostępne: {', '.join(sorted(SUPPORTED_LANGUAGES))}")
if a.plik:
    with open(a.plik, encoding="utf-8") as f:
        fragmenty = [w.strip() for w in f if w.strip()]
else:
    fragmenty = [a.tekst]

t0 = time.time()
with contextlib.redirect_stderr(io.StringIO()):
    model = ChatterboxMultilingualTTS.from_local(MODELE, "cpu")
t1 = time.time()
print(f"model: {t1 - t0:.1f} s", flush=True)
if a.probka:
    model.prepare_conditionals(a.probka, exaggeration=a.ekspresja)

cisza = torch.zeros(1, int(a.pauza * model.sr))
czesci = []
for fragment in fragmenty:
    with contextlib.redirect_stderr(io.StringIO()):
        wav = model.generate(fragment, language_id=a.jezyk, exaggeration=a.ekspresja,
                             cfg_weight=a.cfg, temperature=a.temperatura)
    czesci += [wav, cisza]
nagranie = torch.cat(czesci[:-1], dim=1)
torchaudio.save(a.wyj, nagranie, model.sr)
dlugosc = nagranie.shape[-1] / model.sr
czas = time.time() - t1
print(f"generacja: {czas:.1f} s, audio: {dlugosc:.2f} s, RTF={czas / dlugosc:.2f}, fragmentow: {len(fragmenty)}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-chatterbox` · danaco-id-0522 · plik `scripts/lektor.py`
