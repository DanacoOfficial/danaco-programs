# skill: python-lektor-lekkie
# danaco-id: danaco-id-0524
# program: python-lektor-lekkie
# plik: scripts/lektor.py
"""Szybki lektor ONNX: Supertonic 3 (10 głosów, 31 języków, 44,1 kHz) albo głosy Piper (22,05 kHz).

Użycie (interpreter python-lektor-lekkie):
  lektor.py WYJ.wav (--tekst "…" | --plik tekst.txt) [--silnik supertonic|piper] [--glos M1]
            [--jezyk pl] [--kroki 8] [--tempo 1.0]
Supertonic: --glos F1–F5 albo M1–M5. Piper: --glos gosia, darkman albo mc_speech (polskie głosy z
modele/piper). Model wczytywany jest raz, akapity z pliku łączy cisza 0,3 s.
Wypisuje silnik, głos, częstotliwość, długość nagrania i czas generowania.
"""
import argparse
import io
import sys
import time
import wave

import numpy as np
import soundfile as sf

SUPERTONIC = "/danaco-nexus/danaco-programs/modele/lektor/supertonic-3"
PIPER = "/danaco-nexus/danaco-programs/modele/piper/pl_PL-{}-medium.onnx"

p = argparse.ArgumentParser(description="Szybki lektor ONNX")
p.add_argument("wyj")
zrodlo = p.add_mutually_exclusive_group(required=True)
zrodlo.add_argument("--tekst")
zrodlo.add_argument("--plik")
p.add_argument("--silnik", choices=["supertonic", "piper"], default="supertonic")
p.add_argument("--glos", default=None)
p.add_argument("--jezyk", default="pl")
p.add_argument("--kroki", type=int, default=8, help="Supertonic: mniej = szybciej, więcej = lepiej")
p.add_argument("--tempo", type=float, default=1.0)
a = p.parse_args()

if a.plik:
    with open(a.plik, encoding="utf-8") as f:
        fragmenty = [w.strip() for w in f if w.strip()]
else:
    fragmenty = [a.tekst]

t0 = time.time()
czesci = []
if a.silnik == "supertonic":
    from supertonic import TTS
    tts = TTS(model="supertonic-3", model_dir=SUPERTONIC, auto_download=False)
    glos = a.glos or "M1"
    if glos not in tts.voice_style_names:
        sys.exit(f"Nieznany głos {glos}; dostępne: {', '.join(tts.voice_style_names)}")
    styl = tts.get_voice_style(glos)
    sr = int(tts.sample_rate)
    for fragment in fragmenty:
        wav, _ = tts.synthesize(fragment, voice_style=styl, lang=a.jezyk, total_steps=a.kroki, speed=a.tempo)
        czesci.append(np.asarray(wav, dtype=np.float32).reshape(-1))
else:
    from piper import PiperVoice, SynthesisConfig
    glos = a.glos or "gosia"
    try:
        model = PiperVoice.load(PIPER.format(glos))
    except FileNotFoundError:
        sys.exit(f"Nieznany głos Piper {glos}; dostępne: gosia, darkman, mc_speech")
    sr = model.config.sample_rate
    konfiguracja = SynthesisConfig(length_scale=1.0 / a.tempo)
    for fragment in fragmenty:
        bufor = io.BytesIO()
        with wave.open(bufor, "wb") as w:
            model.synthesize_wav(fragment, w, syn_config=konfiguracja)
        bufor.seek(0)
        dane, _ = sf.read(bufor, dtype="float32")
        czesci.append(dane)

cisza = np.zeros(int(0.3 * sr), dtype=np.float32)
nagranie = np.concatenate([x for c in czesci for x in (c, cisza)][:-1])
sf.write(a.wyj, nagranie, sr)
print(f"silnik={a.silnik} glos={glos} czestotliwosc={sr} dlugosc={len(nagranie) / sr:.2f} s "
      f"czas={time.time() - t0:.2f} s")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-lekkie` · danaco-id-0524 · plik `scripts/lektor.py`
