#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/lektor_voxcpm.py
"""Dlugi tekst -> jeden plik WAV 48 kHz z VoxCPM2 (CPU), zdanie po zdaniu.

Uzycie (srodowisko python-lektor-voxcpm):
  python-lektor-voxcpm lektor_voxcpm.py tekst.txt wynik.wav [--opis "(Spokojny meski glos)"]
      [--probka probka.wav [--transkrypt "..."]] [--seed 7] [--kroki 10] [--pauza 0.35]

- tekst dzielony na zdania (. ! ? oraz nowe akapity -> dluzsza pauza),
- staly seed na kazde zdanie = powtarzalny wynik i spojna barwa przy Voice Design,
- opis glosu doklejany na poczatku KAZDEGO zdania (inaczej glos dryfuje miedzy zdaniami),
- obok wyniku zapisywany plik .segmenty.tsv (nr, poczatek_s, koniec_s, tekst) do kontroli ASR.
Liczby zapisuj slownie PRZED synteza (cyfry bywaja czytane blednie).
"""
import argparse, re, sys, time
import numpy as np, soundfile as sf, torch

a = argparse.ArgumentParser()
a.add_argument("tekst"); a.add_argument("wynik")
a.add_argument("--opis", default=""); a.add_argument("--probka"); a.add_argument("--transkrypt")
a.add_argument("--seed", type=int, default=7); a.add_argument("--kroki", type=int, default=10)
a.add_argument("--cfg", type=float, default=2.0); a.add_argument("--pauza", type=float, default=0.35)
a = a.parse_args()

tekst = open(a.tekst, encoding="utf-8").read().strip()
if re.search(r"\d", tekst):
    print("UWAGA: tekst zawiera cyfry - VoxCPM czyta je niepewnie, zapisz liczby slownie", file=sys.stderr)
akapity = [p.strip() for p in re.split(r"\n\s*\n", tekst) if p.strip()]

from voxcpm import VoxCPM
m = VoxCPM.from_pretrained("/danaco-nexus/danaco-programs/modele/lektor/voxcpm2", load_denoiser=False,
                           local_files_only=True, device="cpu", optimize=False)
sr = m.tts_model.sample_rate
kw = dict(cfg_value=a.cfg, inference_timesteps=a.kroki)
if a.probka:
    kw["reference_wav_path"] = a.probka
    if a.transkrypt:
        kw.update(prompt_wav_path=a.probka, prompt_text=a.transkrypt)

czesci, wiersze, t0, nr = [], [], 0.0, 0
for ia, akapit in enumerate(akapity):
    zdania = [z.strip() for z in re.split(r"(?<=[.!?…])\s+", akapit) if z.strip()]
    for zdanie in zdania:
        nr += 1
        torch.manual_seed(a.seed)
        t = time.time()
        w = m.generate(text=f"{a.opis}{zdanie}", **kw).astype(np.float32)
        print(f"[{nr}] {len(w)/sr:.2f} s audio w {time.time()-t:.1f} s: {zdanie[:60]}", file=sys.stderr)
        czesci.append(w); wiersze.append((nr, t0, t0 + len(w) / sr, zdanie)); t0 += len(w) / sr
        p = a.pauza * (2.5 if zdanie is zdania[-1] and ia < len(akapity) - 1 else 1)
        czesci.append(np.zeros(int(sr * p), np.float32)); t0 += p

sf.write(a.wynik, np.concatenate(czesci), sr, subtype="PCM_16")
with open(re.sub(r"\.wav$", "", a.wynik) + ".segmenty.tsv", "w", encoding="utf-8") as f:
    for r in wiersze:
        f.write(f"{r[0]}\t{r[1]:.2f}\t{r[2]:.2f}\t{r[3]}\n")
print(f"zapisano {a.wynik}: {t0:.1f} s, {nr} zdan", file=sys.stderr)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/lektor_voxcpm.py`
