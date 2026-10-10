# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/generuj.py
"""generuj.py MODEL zadania.tsv - jedno wczytanie modelu (ok. 8 s), wiele generacji, zapis WAV float 44,1 kHz.
Wiersz zadań (TAB): nazwa, prompt, prompt_negatywny (pusty), sekundy, kroki, cfg, seed. Linie z # pomijane."""
import sys, time, torch, soundfile as sf
from stable_audio_3 import StableAudioModel
t0 = time.time(); m = StableAudioModel.from_pretrained(sys.argv[1], device='cpu'); print(f'model {time.time()-t0:.1f} s', flush=True)
for w in open(sys.argv[2], encoding='utf-8'):
    if not w.strip() or w.startswith('#'): continue
    nazwa, prompt, neg, sek, kroki, cfg, seed = w.rstrip('\n').split('\t')
    t = time.time()
    a = m.generate(prompt=prompt, negative_prompt=neg or None, duration=float(sek), steps=int(kroki), cfg_scale=float(cfg), seed=int(seed))
    a = a[0] if a.dim() == 3 else a
    sf.write(f'{nazwa}.wav', a.float().cpu().numpy().T, 44100, subtype='FLOAT')
    print(f'{nazwa}: {time.time()-t:.1f} s, {a.shape[-1]/44100:.2f} s audio', flush=True)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/generuj.py`
