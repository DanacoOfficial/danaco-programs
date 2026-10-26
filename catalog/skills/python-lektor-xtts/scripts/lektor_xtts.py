#!/usr/bin/env python3
# skill: python-lektor-xtts
# danaco-id: danaco-id-1281
# program: python-lektor-xtts
# plik: scripts/lektor_xtts.py
"""Lektor XTTS-v2: lektor_xtts.py TEKST.txt WYNIK.wav [--glos NAZWA | --probka PROBKA.wav] [--jezyk pl] [--temperatura 0.65] [--ziarno N] [--pauza 0.35] [--watki 8]"""
import argparse
import os
import re
import sys
import time

import numpy as np
import soundfile
import torch

MODEL = "/danaco-nexus/danaco-programs/models/lektor/xtts-v2"
LIMIT_ZNAKOW = {"pl": 200}


def podziel(tekst, limit):
    zdania = []
    for akapit in re.split(r"\n\s*\n", tekst.strip()):
        biezace = ""
        for zdanie in re.split(r"(?<=[.!?…])\s+", akapit.replace("\n", " ").strip()):
            if len(zdanie) > limit:
                for czesc in re.split(r"(?<=[,;:])\s+", zdanie):
                    zdania.append((czesc, False))
                continue
            zdania.append((zdanie, False))
        if zdania:
            zdania[-1] = (zdania[-1][0], True)
    return [z for z in zdania if z[0].strip()]


def main():
    opis = argparse.ArgumentParser()
    opis.add_argument("tekst")
    opis.add_argument("wynik")
    opis.add_argument("--glos", default="Claribel Dervla")
    opis.add_argument("--probka")
    opis.add_argument("--jezyk", default="pl")
    opis.add_argument("--temperatura", type=float, default=0.65)
    opis.add_argument("--ziarno", type=int, default=7)
    opis.add_argument("--pauza", type=float, default=0.35)
    opis.add_argument("--watki", type=int, default=8)
    arg = opis.parse_args()
    torch.set_num_threads(arg.watki)
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
    start = time.time()
    konfig = XttsConfig()
    konfig.load_json(os.path.join(MODEL, "config.json"))
    model = Xtts.init_from_config(konfig)
    model.load_checkpoint(konfig, checkpoint_dir=MODEL, eval=True, use_deepspeed=False)
    print(f"model wczytany w {time.time() - start:.1f} s", file=sys.stderr)
    if arg.probka:
        gpt, glos = model.get_conditioning_latents(audio_path=[arg.probka])
    else:
        dane = model.speaker_manager.speakers[arg.glos]
        gpt, glos = dane["gpt_cond_latent"], dane["speaker_embedding"]
    limit = LIMIT_ZNAKOW.get(arg.jezyk, 200)
    fragmenty = podziel(open(arg.tekst, encoding="utf-8").read(), limit)
    kawalki = []
    start = time.time()
    for numer, (zdanie, koniec_akapitu) in enumerate(fragmenty, 1):
        torch.manual_seed(arg.ziarno + numer)
        wyjscie = model.inference(zdanie, arg.jezyk, gpt, glos, temperature=arg.temperatura, enable_text_splitting=False)
        kawalki.append(np.asarray(wyjscie["wav"], dtype=np.float32))
        kawalki.append(np.zeros(int(24000 * (arg.pauza * (2 if koniec_akapitu else 1))), dtype=np.float32))
    dzwiek = np.concatenate(kawalki)
    soundfile.write(arg.wynik, dzwiek, 24000)
    czas = time.time() - start
    print(f"zapisano {arg.wynik}: {len(dzwiek) / 24000:.1f} s dzwieku w {czas:.1f} s (RTF {czas / (len(dzwiek) / 24000):.2f})", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-xtts` · danaco-id-1281 · plik `scripts/lektor_xtts.py`
