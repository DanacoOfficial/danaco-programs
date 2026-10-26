# skill: python-obrazy
# danaco-id: danaco-id-0045
# program: python-obrazy
# plik: scripts/sdxl-realvis.py
import argparse
import os
import time

import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline

WAGI = "/danaco-nexus/danaco-programs/models/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors"
# Konfiguracja potoku SDXL bez wag; bez niej from_single_file szuka plików na huggingface.co i pada offline.
KONFIG = os.environ.get("SDXL_KONFIG", "/danaco-nexus/danaco-programs/models/obraz/sdxl-turbo")
p = argparse.ArgumentParser(description="Fotorealizm RealVisXL 5 (SDXL) na CPU, DPM++ 2M Karras.")
p.add_argument("opis", help="opis po angielsku")
p.add_argument("-n", type=int, default=1, help="liczba wariantów (ziarna 1..N)")
p.add_argument("--kroki", type=int, default=12)
p.add_argument("--rozmiar", type=int, default=768)
p.add_argument("--cfg", type=float, default=5.0)
p.add_argument("--neg", default="blurry, deformed, duplicate objects, extra handles, text, watermark")
p.add_argument("--obraz", help="obraz wejściowy: tryb img2img")
p.add_argument("--sila", type=float, default=0.5)
p.add_argument("-o", default="warianty", help="katalog wyników")
a = p.parse_args()
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 8)))

klasa = StableDiffusionXLImg2ImgPipeline if a.obraz else StableDiffusionXLPipeline
t0 = time.time()
potok = klasa.from_single_file(WAGI, config=KONFIG, dtype=torch.float32, local_files_only=True)
potok.scheduler = DPMSolverMultistepScheduler.from_config(potok.scheduler.config, use_karras_sigmas=True)
print(f"model {time.time() - t0:.1f} s", flush=True)
os.makedirs(a.o, exist_ok=True)
argumenty = dict(prompt=a.opis, negative_prompt=a.neg, guidance_scale=a.cfg, num_inference_steps=a.kroki)
if a.obraz:
    from PIL import Image
    argumenty.update(image=Image.open(a.obraz).convert("RGB").resize((a.rozmiar, a.rozmiar)), strength=a.sila)
else:
    argumenty.update(height=a.rozmiar, width=a.rozmiar)
for ziarno in range(1, a.n + 1):
    t = time.time()
    obraz = potok(generator=torch.Generator().manual_seed(ziarno), **argumenty).images[0]
    obraz.save(f"{a.o}/wariant_{ziarno}.png")
    print(f"wariant_{ziarno}.png {time.time() - t:.1f} s", flush=True)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-obrazy` · danaco-id-0045 · plik `scripts/sdxl-realvis.py`
