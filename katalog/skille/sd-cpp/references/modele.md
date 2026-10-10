---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/modele.md
temat: "Modele na dysku: zestawy plików, stan sprawdzenia, modele wycofane i próba porównawcza"
---

# Modele i zestawy plików

## Kiedy czytać ten plik

Czytaj, zanim złożysz polecenie dla innego modelu niż Z-Image-Turbo: każda architektura wymaga własnego enkodera tekstu i VAE, a pomieszanie plików kończy się błędem albo złym obrazem.

### Modele na dysku (tylko do odczytu, właściciel root) — nie pobieraj kolejnych

Katalog obrazów: `M=/danaco-nexus/danaco-programs/modele/obraz`, katalog wideo: `V=/danaco-nexus/danaco-programs/modele/wideo`.
Architektury nie są zamienne. Każda wymaga własnego zestawu enkodera tekstu i VAE.

| Model | Plik dyfuzji (rozmiar) | Enkoder tekstu | VAE | Stan na serwerze |
|---|---|---|---|---|
| Z-Image-Turbo | `$M/z-image-turbo/z_image_turbo-Q8_0.gguf` (6,58 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` | `$M/vae-flux/split_files/vae/ae.safetensors` | sprawdzony, najszybszy do ogólnych obrazów |
| FLUX.2 klein 4B | `$M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf` (4,30 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` (bazowy) | `$M/flux2-vae/split_files/vae/flux2-vae.safetensors` | sprawdzony, najmniej pamięci |
| Chroma1-HD | `$M/chroma1-hd-gguf/Chroma1-HD-Q4_K_M.gguf` (5,57 GB) | `--t5xxl …t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | sprawdzony 10.10.2026: 384×384, 12 kroków, `--cfg-scale 4.0 --model-args chroma_use_dit_mask=false`, 8 wątków — 882 s, 11,5 GB, poprawny fotorealistyczny obraz; około 10× wolniej od Z-Image |
| Qwen-Image 2512 | `$M/qwen-image-2512/qwen-image-2512-Q4_K_M.gguf` (13,2 GB) | `--llm $M/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf` | `$M/qwen-image-vae/split_files/vae/qwen_image_vae.safetensors` | nietestowany, bardzo ciężki (20 mld parametrów) |
| FLUX.1 Kontext dev | `$M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (6,93 GB); gotowe polecenie `flux-kontext` | `--clip_l $M/enkodery/clip_l.safetensors` i `--t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | **sprawdzony 02.10.2026** — edycja zdjęcia poleceniem z zachowaniem twarzy (przepis 14, skill `flux-kontext`) |
| Qwen-Image-Edit 2511 | `$M/qwen-image-edit-2511/qwen-image-edit-2511-Q4_K_M.gguf` (13,2 GB) i LoRA Lightning 4/8 kroków w `$M/qwen-image-edit-2511-lightning/` | `--llm` Qwen2.5-VL-7B oraz `--llm_vision $M/enkodery/mmproj-F16.gguf` | `qwen_image_vae.safetensors` | edycja zdjęcia poleceniem; drugi silnik obok Kontext (przepis 14b) |
| SDXL RealVisXL 5 | `-m $M/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors` (6,94 GB, pełny model) | wbudowany | wbudowany | nietestowany; klasyczne SDXL, 20–30 kroków |
| Wan 2.2 TI2V 5B (wideo) | `$V/wan2.2-ti2v-5b/Wan2.2-TI2V-5B-Q8_0.gguf` (5,40 GB) | `--t5xxl $V/enkodery/umt5-xxl-encoder-Q8_0.gguf` (6,04 GB) | `$V/wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors` (1,41 GB) | sprawdzony technicznie (przepis 13) |
| FastWan 2.2 TI2V 5B (wideo, 3 kroki) | `$V/fastwan2.2-ti2v-5b/FastWan2.2-TI2V-5B-q6_k.gguf` (4,21 GB); gotowe polecenie `fastwan` | jak Wan 2.2 (umt5-xxl) | jak Wan 2.2 | **sprawdzony 02.10.2026**: 17 klatek 352×640 w ok. 185 s (przepis 13, skill `fastwan`) |
| ESRGAN | `--upscale-model /danaco-nexus/danaco-programs/modele/esrgan/RealESRGAN_x4plus.pth` (też `x2plus`, `realesr-general-x4v3`) | — | — | sprawdzony (przepis 8) |

**Wycofane 02.10.2026 (audyt programów) — nie używaj, nawet jeśli pliki jeszcze leżą:** FLUX.1 schnell
(w próbie niżej wolniejszy od Z-Image o 27% i z 57% większym zużyciem pamięci, bez zysku jakości),
Qwen-Image-Layered (2–5 h na obraz; maski warstw: `sam3`, `rembg`), Qwen3-4B-Instruct-2507
(enkoderem Z-Image jest bazowy Qwen3-4B). FLUX.1 Kontext dev i FastWan 2.2 **zostają w użyciu**
(decyzja właściciela 02.10.2026) — tabela wyżej.

SDXL-Turbo leży jako potok diffusers w `$M/sdxl-turbo` (pobrany ponownie 10.10.2026) i działa
w `python-obrazy` (szkic 512 px w około 10 s); sd-cpp go nie używa.

Próba audytu 02.10.2026: 512×512, 4 kroki, CFG 1, ziarno 42, `--diffusion-fa`, 16 wątków, prompt „kubek z
napisem DANACO na drewnianym stole”:

| Model | Czas | RAM | Dysk (model + enkodery) | Ocena wzrokowa |
|---|---:|---:|---:|---|
| Z-Image-Turbo Q8_0 | 85,7 s | 12,6 GB | 6,6 + 4,3 GB | poprawny kubek, czytelny napis |
| FLUX.2 klein 4B Q8_0 | 68,2 s | 9,6 GB | 4,3 + 4,3 GB | czytelny napis, **kubek z dwoma uchami** |
| FLUX.1 schnell Q8_0 (wycofany) | 109,0 s | 19,7 GB | 12,8 + 5,1 + 0,25 GB | poprawny kubek, czytelny napis |

Wniosek: domyślnie Z-Image-Turbo; FLUX.2 klein, gdy brakuje pamięci — i wtedy sprawdź geometrię obiektu.

W katalogach modeli leżą też
ControlNet (`$M/z-image-controlnet-union`, `$M/controlnet-union-sdxl`) i IP-Adapter (`$M/ip-adapter`),
których używa skill `comfyui`. sd-cpp ma opcje `--control-net` i `--ip-adapter`, ale tych plików z nim
nie sprawdzano.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/modele.md`
