---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/modele-i-czasy.md
temat: "Modele dostępne w ComfyUI na serwerze, czasy generowania na CPU i dobór modelu do zadania"
---
# Modele i czasy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz model do zadania albo planujesz budżet czasu generowania na CPU.

## Modele na tym serwerze (zapytanie `GET /models/…`, 10.10.2026)

| Typ | Pliki | Zastosowanie |
|---|---|---|
| `unet_gguf` | `z_image_turbo-Q8_0.gguf` | domyślny model tekst na obraz; 8 kroków, najszybszy na CPU |
| `unet_gguf` | `qwen-image-2512-Q4_K_M.gguf` | tekst na obraz, model 20 mld parametrów; znacznie wolniejszy i pamięciożerny |
| `unet_gguf` | `qwen-image-edit-2511-Q4_K_M.gguf`, `flux1-kontext-dev-Q4_K_M.gguf` | edycja obrazu poleceniem (opis po angielsku) |
| `unet_gguf` | `Wan2.2-TI2V-5B-Q8_0.gguf` | wideo z tekstu lub obrazu |
| `clip_gguf` | `Qwen3-4B-Q8_0.gguf` | enkoder tekstu dla Z-Image (typ `lumina2`) |
| `clip_gguf` | `Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf`, `mmproj-F16.gguf` | enkoder dla Qwen-Image i Qwen-Image-Edit |
| `clip_gguf` | `t5-v1_1-xxl-encoder-Q8_0.gguf`, `umt5-xxl-encoder-Q8_0.gguf` | enkodery T5 (FLUX Kontext, Wan) |
| `vae` | `ae.safetensors` (Z-Image, FLUX), `qwen_image_vae.safetensors`, `Wan2.2_VAE.safetensors` | dekodery obrazu |
| `checkpoints` | `RealVisXL_V5.0_fp16.safetensors` | SDXL, fotorealizm; bardzo wolny na CPU |
| `controlnet` | `diffusion_pytorch_model_promax.safetensors` (SDXL) | sterowanie kompozycją obrazem odniesienia |
| `ipadapter` | `ip-adapter-plus_sdxl_vit-h.safetensors` (SDXL) | styl lub podobieństwo z obrazu odniesienia |
| `upscale_models`, `loras` | puste w instalacji; po dodaniu ścieżek (`assets/extra-model-paths-wzor.yaml`) sześć sieci powiększających i cztery LoRA Lightning | `references/powiekszanie-modelem.md`, `references/edycja-qwen.md` |
| `rmbg` | puste | tło przez `rembg` |

Z modeli powyżej w tej paczce sprawdzono generowanie Z-Image Turbo (tekst na obraz i img2img) oraz SDXL RealVisXL (dane z 02.10.2026). Edycję Qwen-Image-Edit i powiększanie siecią zwalidowano 11.10.2026 (`references/edycja-qwen.md`, `references/powiekszanie-modelem.md`). Pozostałe modele
(Qwen-Image, wideo, ControlNet, IP-Adapter) są dostępne, ale ich czasy i jakość nie były mierzone w tej paczce; zaplanuj dla nich próbę z jednym
szkicem i osobny budżet czasu (godziny dla największych modeli).

Wycofane z instalacji (02.10.2026): FLUX.1 schnell, Qwen-Image-Layered i modele animacji twarzy.

## Czasy zmierzone (Z-Image Turbo Q8_0, 8 kroków, 8 wątków, `res_multistep`)

| Rozmiar | Czas na krok | Całe zadanie | Pomiar |
|---|---|---|---|
| 576 × 320 (0,18 Mpx) | 18–30 s (zależnie od obciążenia serwera) | 153–168 s przy obciążeniu 7–17 | 10.10.2026 |
| 512 × 512 (0,26 Mpx) | 31 s | 265 s (pierwsze, z wczytaniem modeli) | 02.10.2026 |
| 384 × 384 (0,15 Mpx) | 18 s | 150–159 s | 02.10.2026 |
| 256 × 256 | — | 123 s z wczytaniem modeli | 02.10.2026 |
| 512 × 512, 32 wątki | 19 s | — | 01.10.2026 |

Orientacyjnie: ok. 100–130 s na milion pikseli na krok przy 8 wątkach. Pierwsze zadanie po starcie serwera trwa dłużej o wczytanie modeli
(UNet 6,4 GB, enkoder 4,4 GB, VAE 0,3 GB). `KSampler` z `denoise` poniżej 1 wykonuje wszystkie kroki na skróconym harmonogramie, więc img2img
nie jest szybszy od generowania od zera.

SDXL RealVisXL 512 × 512, 8 kroków: 144–154 s na krok i 13 min 42 s całości przy skrajnie obciążonym serwerze (02.10.2026).

## Dobór modelu

| Zadanie | Model |
|---|---|
| koncepty, tła, moodboardy, ilustracje | Z-Image Turbo |
| fotorealistyczny portret lub produkt, gdy czas nie gra roli | SDXL RealVisXL (minuty na krok) |
| edycja istniejącego obrazu poleceniem | Qwen-Image-Edit lub FLUX Kontext (próba jednego szkicu) |
| pojedynczy prosty prompt bez grafu | `sd-cpp` |
| wierne zdjęcie produktu | render 3D (`blender`) lub fotografia |
| logo i znak | `inkscape`; obraz z dyfuzji nie jest wektorem ani znakiem do rejestracji |

## Pamięć

Każdy model i enkoder zajmuje RAM w całości. Z-Image: ok. 11 GB, SDXL: 9,8 GB, Qwen-Image: kilkadziesiąt GB. Serwer ma ok. 125 GB RAM,
więc dwa równoległe serwery ComfyUI szybko wyczerpują pamięć i obciążają procesor innych zadań; uruchamiaj jeden i kolejkuj zadania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/modele-i-czasy.md`
