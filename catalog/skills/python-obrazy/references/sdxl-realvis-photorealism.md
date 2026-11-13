---
skill: python-obrazy
danaco-id: danaco-id-0045
program: python-obrazy
plik: references/sdxl-realvis-photorealism.md
temat: "RealVisXL 5 (SDXL) w diffusers: fotorealistyczny finał, img2img, nastawy, własny kod"
---

# RealVisXL 5 — fotorealistyczny obraz i przeróbka

## Kiedy czytać ten plik

Czytaj, gdy z opisu ma powstać fotorealistyczne zdjęcie produktu albo wnętrza w jakości finalnej,
gdy przerabiasz istniejące zdjęcie (img2img), dobierasz kroki, CFG i rozmiar albo piszesz własny
kod potoku SDXL na CPU.

## Model i konfiguracja

- Wagi: `/danaco-nexus/danaco-programs/models/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors`
  (6,94 GB, jeden plik SDXL z enkoderami i VAE).
- `from_single_file` potrzebuje konfiguracji potoku (tokenizery, `config.json` UNetu, VAE,
  enkoderów). Bez niej, przy `HF_HUB_OFFLINE=1`, kończy się `OSError: We couldn't connect to
  'https://huggingface.co'`. Konfigurację daje katalog `modele/obraz/sdxl-turbo` (ta sama
  architektura SDXL) — skrypt `scripts/sdxl-realvis.py` podaje go w `config=`; zmienna
  `SDXL_KONFIG` zmienia źródło.

## Nastawy (prompt „product photo of a white ceramic coffee mug on a wooden table, soft daylight”)

| Nastawa | Wartość | Dlaczego |
|---|---|---|
| sampler | DPM++ 2M Karras (`DPMSolverMultistepScheduler`, `use_karras_sigmas=True`) | dobra jakość już przy 12 krokach |
| kroki | 12 (szkic 8, finał 20–25) | czas rośnie liniowo z krokami |
| CFG | 5 | wyżej przesycenie, niżej rozmyte detale |
| rozmiar | 768×768 (finał 1024 — ok. 1,8× dłużej na krok) | model uczony w 1024; 512 daje słabą geometrię |
| negatywny prompt | `blurry, deformed, duplicate objects, extra handles, text, watermark` | SDXL używa go przy CFG > 1 |

Pomiar 02.10.2026: wczytanie 4,6–5,5 s, 768×768 przy 12 krokach 337 s (18–46 s na krok zależnie
od obciążenia), szczyt RAM 21 GB. Przed uruchomieniem `free -h` (co najmniej 25 GB wolne) i najwyżej
jeden taki proces naraz.

## Opis (prompt)

Po angielsku, rzeczowo: obiekt, materiał, otoczenie, światło, ujęcie („product photo of …, soft
daylight, shallow depth of field”). Napisy na obrazie zawodzą — tło z modelu, tekst `magick` albo
`inkscape`.

## img2img

`--obraz wejscie.png --sila S`: wykonanych kroków = kroki × siła. Próba przy sile 0,6: ściana
zamieniła się w marmur, kubek został biały, a doniczka w tle dostała ucho jak kubek (model powielił
motyw). Światło i faktura tła — siła 0,3–0,5; zmiana koloru obiektu — 0,75 i więcej, ale kompozycja
zaczyna się rozjeżdżać; do zmiany samego obiektu lepsze są maski (`iopaint`, `comfyui`) albo edycja
poleceniem w `sd-cpp` (Qwen-Image-Edit). Po każdej przeróbce obejrzyj całe tło.

## Własny kod

```python
import torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
torch.set_num_threads(8)
pipe = StableDiffusionXLPipeline.from_single_file(
    '/danaco-nexus/danaco-programs/models/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors',
    config='/danaco-nexus/danaco-programs/models/obraz/sdxl-turbo', dtype=torch.float32, local_files_only=True)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
img = pipe(prompt='…', negative_prompt='blurry, deformed', num_inference_steps=12, guidance_scale=5.0,
           height=768, width=768, generator=torch.Generator().manual_seed(7)).images[0]
```

- `dtype=torch.float32` na CPU; fp16 i bf16 na CPU są wolne albo niestabilne. Starszy argument
  `torch_dtype` działa, ale diffusers 0.40 ostrzega o jego wycofaniu.
- Potok wczytuj raz i generuj w pętli.
- img2img: `StableDiffusionXLImg2ImgPipeline.from_single_file(…)` z tymi samymi argumentami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-obrazy` · danaco-id-0045 · plik `references/sdxl-realvis-photorealism.md`
