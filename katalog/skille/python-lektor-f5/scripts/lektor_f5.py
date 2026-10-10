#!/usr/bin/env python3
# skill: python-lektor-f5 · danaco-id: danaco-id-0523 · program: python-lektor-f5 · plik: scripts/lektor_f5.py
"""lektor_f5.py - lektor F5-TTS „Marek” (polski) na CPU, model wczytany raz na wiele akapitów.

  python-lektor-f5 lektor_f5.py --tekst "Zdanie." -o wynik.wav
  python-lektor-f5 lektor_f5.py --plik akapity.txt -o calosc.wav --pauza 0.5      # akapit = wiersz
  python-lektor-f5 lektor_f5.py --ref probka.wav --ref-text "Dokładna transkrypcja." --tekst "…" -o klon.wav

Domyślnie: próbka sample_lokomotywa.wav z poprawną transkrypcją, speed 0.85 (przy 1.0 model gubi
pierwsze słowa), nfe 16 (jakość jak 32, dwa razy szybciej), seed 42. Zapis 24 kHz mono, 16 bit.
Każdy akapit zapisuje też osobno (wynik_000.wav …), żeby poprawić jeden bez generowania całości.
"""
import argparse
import os
import time

import numpy as np
import soundfile as sf
import torch
import torchaudio

M = "/danaco-nexus/danaco-programs/modele/lektor/f5tts-pl-marek"
REF = f"{M}/samples/sample_lokomotywa.wav"
REF_TEXT = ("Stoi na stacji lokomotywa, ciężka, ogromna i pot z niej spływa: tłusta oliwa. "
            "Stoi i sapie, dyszy i dmucha, żar z rozgrzanego jej brzucha bucha.")


def _load(sciezka, *a, **k):  # torchaudio.load wymaga tu torchcodec, którego nie ma - czytamy soundfile
    x, sr = sf.read(str(sciezka), dtype="float32", always_2d=True)
    return torch.from_numpy(x.T.copy()), sr


torchaudio.load = _load

p = argparse.ArgumentParser()
p.add_argument("--tekst")
p.add_argument("--plik")
p.add_argument("-o", "--wyjscie", required=True)
p.add_argument("--ref", default=REF)
p.add_argument("--ref-text", default=None)
p.add_argument("--speed", type=float, default=0.85)
p.add_argument("--nfe", type=int, default=16)
p.add_argument("--seed", type=int, default=42)
p.add_argument("--pauza", type=float, default=0.4)
a = p.parse_args()
if a.ref != REF and not a.ref_text:
    p.error("własna próbka wymaga --ref-text z dokładną transkrypcją")
akapity = [a.tekst] if a.tekst else [w.strip() for w in open(a.plik, encoding="utf-8") if w.strip()]

from f5_tts.api import F5TTS  # noqa: E402  (po podmianie torchaudio.load)

t0 = time.time()
tts = F5TTS(model="F5TTS_v1_Base", ckpt_file=f"{M}/model_205500.pt", vocab_file=f"{M}/vocab.txt", device="cpu")
print(f"model: {time.time() - t0:.1f} s", flush=True)
czesci, sr = [], 24000
rdzen = os.path.splitext(a.wyjscie)[0]
for i, tekst in enumerate(akapity):
    t = time.time()
    wav, sr, _ = tts.infer(ref_file=a.ref, ref_text=a.ref_text or REF_TEXT, gen_text=tekst,
                           speed=a.speed, nfe_step=a.nfe, seed=a.seed)
    sf.write(f"{rdzen}_{i:03d}.wav", wav, sr, subtype="PCM_16")
    czesci += [wav, np.zeros(int(a.pauza * sr), dtype=wav.dtype)]
    print(f"[{i}] {time.time() - t:.1f} s, audio {len(wav) / sr:.2f} s: {tekst[:60]}", flush=True)
sf.write(a.wyjscie, np.concatenate(czesci[:-1]), sr, subtype="PCM_16")
print(f"zapisano {a.wyjscie}, razem {time.time() - t0:.1f} s")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
