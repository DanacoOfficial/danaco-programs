# skill: python-obrazy
# danaco-id: danaco-id-0045
# program: python-obrazy
# plik: scripts/sdxl-turbo.py
import argparse
import os
import time

import torch
from diffusers import AutoPipelineForImage2Image, AutoPipelineForText2Image

MODEL = "/danaco-nexus/danaco-programs/modele/obraz/sdxl-turbo"
p = argparse.ArgumentParser(description="Szybkie szkice SDXL-Turbo na CPU (1–4 kroki, bez CFG).")
p.add_argument("opis", help="opis po angielsku")
p.add_argument("-n", type=int, default=1, help="liczba wariantów (ziarna 1..N)")
p.add_argument("--kroki", type=int, default=1)
p.add_argument("--rozmiar", type=int, default=512)
p.add_argument("--obraz", help="obraz wejściowy: tryb img2img")
p.add_argument("--sila", type=float, default=0.5, help="img2img: kroki × siła musi dać co najmniej 1")
p.add_argument("-o", default="szkice", help="katalog wyników")
a = p.parse_args()
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 8)))

klasa = AutoPipelineForImage2Image if a.obraz else AutoPipelineForText2Image
t0 = time.time()
potok = klasa.from_pretrained(MODEL, dtype=torch.float32, variant="fp16", local_files_only=True)
print(f"model {time.time() - t0:.1f} s", flush=True)
os.makedirs(a.o, exist_ok=True)
argumenty = dict(prompt=a.opis, num_inference_steps=a.kroki, guidance_scale=0.0)
if a.obraz:
    from PIL import Image
    argumenty.update(image=Image.open(a.obraz).convert("RGB").resize((a.rozmiar, a.rozmiar)), strength=a.sila)
else:
    argumenty.update(height=a.rozmiar, width=a.rozmiar)
for ziarno in range(1, a.n + 1):
    t = time.time()
    obraz = potok(generator=torch.Generator().manual_seed(ziarno), **argumenty).images[0]
    obraz.save(f"{a.o}/szkic_{ziarno}.png")
    print(f"szkic_{ziarno}.png {obraz.size[0]}x{obraz.size[1]} {time.time() - t:.1f} s", flush=True)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-obrazy` · danaco-id-0045 · plik `scripts/sdxl-turbo.py`
