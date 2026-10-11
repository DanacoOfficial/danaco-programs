#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/seria_glosow.py
"""Seria wariantów głosu z jednego wczytania modelu: opis głosu albo próbka, wiele ziaren.

Użycie (środowisko python-lektor-voxcpm):
  python-lektor-voxcpm seria_glosow.py warianty.tsv KATALOG [--ziarna 7,11,23] [--kroki 10] [--cfg 2.0]

Wiersz warianty.tsv (tabulatory): nazwa, opis, tekst, ziarno, próbka, transkrypcja; pola ziarno, próbka
i transkrypcja mogą być puste. Puste ziarno przy --ziarna daje po jednym pliku na ziarno (nazwa-s7.wav).
Opis w nawiasie jest doklejany na początku tekstu; z próbką i bez transkrypcji próbka steruje barwą, z transkrypcją
jest najwierniejszym klonem. Wynik: KATALOG/NAZWA.wav (48 kHz) i KATALOG/czasy.tsv (audio_s, czas_s, rtf, ponowienia).
"""
import argparse
import csv
import resource
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch


def wczytaj_model():
    from voxcpm import VoxCPM
    return VoxCPM.from_pretrained("/danaco-nexus/danaco-programs/modele/lektor/voxcpm2", load_denoiser=False,
                                  local_files_only=True, device="cpu", optimize=False)


def main():
    a = argparse.ArgumentParser(description="Seria wariantów głosu VoxCPM2")
    a.add_argument("warianty")
    a.add_argument("katalog")
    a.add_argument("--ziarna", default="")
    a.add_argument("--kroki", type=int, default=10)
    a.add_argument("--cfg", type=float, default=2.0)
    a = a.parse_args()

    wiersze = []
    with open(a.warianty, encoding="utf-8") as plik:
        for w in csv.reader((l for l in plik if l.strip() and not l.startswith("#")), delimiter="\t"):
            w = (w + [""] * 6)[:6]
            if w[0] != "nazwa":
                wiersze.append(w)
    ziarna = [int(z) for z in a.ziarna.split(",") if z]
    zadania = []
    for nazwa, opis, tekst, ziarno, probka, transkrypcja in wiersze:
        if ziarno:
            warianty = [(nazwa, int(ziarno))]
        elif ziarna:
            warianty = [(f"{nazwa}-s{z}", z) for z in ziarna]
        else:
            warianty = [(nazwa, 7)]
        zadania += [(n, opis, tekst, z, probka, transkrypcja) for n, z in warianty]
    Path(a.katalog).mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    m = wczytaj_model()
    sr = m.tts_model.sample_rate
    print(f"model wczytany w {time.time() - t0:.1f} s", file=sys.stderr)
    with open(Path(a.katalog) / "czasy.tsv", "w", encoding="utf-8") as czasy:
        czasy.write("nazwa\tziarno\taudio_s\tczas_s\trtf\n")
        for nazwa, opis, tekst, ziarno, probka, transkrypcja in zadania:
            kw = dict(cfg_value=a.cfg, inference_timesteps=a.kroki)
            if probka:
                kw["reference_wav_path"] = probka
                if transkrypcja:
                    kw.update(prompt_wav_path=probka, prompt_text=transkrypcja)
            torch.manual_seed(ziarno)
            t = time.time()
            w = m.generate(text=f"{opis}{tekst}", **kw).astype(np.float32)
            dt = time.time() - t
            sf.write(Path(a.katalog) / f"{nazwa}.wav", w, sr, subtype="PCM_16")
            czasy.write(f"{nazwa}\t{ziarno}\t{len(w) / sr:.2f}\t{dt:.1f}\t{dt / (len(w) / sr):.2f}\n")
            czasy.flush()
            print(f"{nazwa}: {len(w) / sr:.2f} s audio w {dt:.1f} s", file=sys.stderr)
    print(f"szczyt pamięci {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/seria_glosow.py`
