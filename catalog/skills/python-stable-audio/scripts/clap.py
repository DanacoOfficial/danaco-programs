# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/clap.py
"""clap.py "opis" plik.wav [plik2.wav ...] - zgodność dźwięku z opisem (CLAP, laion/larger_clap_music_and_speech), kosinus -1..1."""
import sys, numpy as np, soundfile as sf, torch, torchaudio
from transformers import ClapModel, ClapProcessor
M = '/danaco-nexus/danaco-programs/models/ocena/clap-music-speech'
model = ClapModel.from_pretrained(M).eval(); proc = ClapProcessor.from_pretrained(M)
opisy = sys.argv[1].split('|')
with torch.no_grad():
    t = model.get_text_features(**proc(text=opisy, return_tensors='pt', padding=True))
    t = torch.nn.functional.normalize(t if isinstance(t, torch.Tensor) else t.pooler_output, dim=-1)
    for f in sys.argv[2:]:
        y, sr = sf.read(f, always_2d=True, dtype='float32'); y = torchaudio.functional.resample(torch.from_numpy(y.mean(1)), sr, 48000).numpy()
        a = model.get_audio_features(**proc(audio=[y], sampling_rate=48000, return_tensors='pt'))
        a = torch.nn.functional.normalize(a if isinstance(a, torch.Tensor) else a.pooler_output, dim=-1)
        print(f, ' '.join(f'{s:.3f}' for s in (a @ t.T)[0].tolist()))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/clap.py`
