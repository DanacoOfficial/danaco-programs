"""sdxl_realvis.py "opis" [-n WARIANTY] [--kroki 12] [--rozmiar 768] [--cfg 5] [--neg "..."] [--obraz WEJ.png --sila 0.3-0.8] [-o KATALOG]

RealVisXL 5 (SDXL, fotorealizm) w diffusers na CPU, float32, sampler DPM++ 2M Karras.
Wagi: /danaco-nexus/danaco-programs/modele/obraz/sdxl-realvisxl-5 (jeden plik). Konfiguracja potoku (bez wag) leży
obok skryptu w sdxl-konfig/ - bez niej from_single_file szuka plików na huggingface.co i pada offline.
Sprawdzone 02.10.2026: wczytanie 5,5 s, 768x768 / 12 kroków 337 s, szczyt RAM 21 GB.
Z --obraz: img2img; liczba wykonanych kroków = kroki * siła.
Pliki: KATALOG/wariant_<seed>.png ; seed = 1..N (powtarzalne).
"""
import argparse, os, time
import torch
p = argparse.ArgumentParser(); p.add_argument('opis'); p.add_argument('-n', type=int, default=1)
p.add_argument('--kroki', type=int, default=12); p.add_argument('--rozmiar', type=int, default=768)
p.add_argument('--cfg', type=float, default=5.0)
p.add_argument('--neg', default='blurry, deformed, duplicate objects, extra handles, text, watermark')
p.add_argument('--obraz'); p.add_argument('--sila', type=float, default=0.5)
p.add_argument('-o', default='warianty'); a = p.parse_args()
torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', 8)))
from diffusers import (StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline,
                       DPMSolverMultistepScheduler)
W = '/danaco-nexus/danaco-programs/modele/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors'
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sdxl-konfig')
kl = StableDiffusionXLImg2ImgPipeline if a.obraz else StableDiffusionXLPipeline
t0 = time.time()
pipe = kl.from_single_file(W, config=K, torch_dtype=torch.float32, local_files_only=True)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
print(f'model {time.time()-t0:.1f} s', flush=True); os.makedirs(a.o, exist_ok=True)
kw = dict(prompt=a.opis, negative_prompt=a.neg, guidance_scale=a.cfg, num_inference_steps=a.kroki)
if a.obraz:
    from PIL import Image
    kw.update(image=Image.open(a.obraz).convert('RGB').resize((a.rozmiar, a.rozmiar)), strength=a.sila)
else:
    kw.update(height=a.rozmiar, width=a.rozmiar)
for seed in range(1, a.n + 1):
    t = time.time(); img = pipe(generator=torch.Generator().manual_seed(seed), **kw).images[0]
    img.save(f'{a.o}/wariant_{seed}.png'); print(f'wariant_{seed}.png {time.time()-t:.1f} s', flush=True)
