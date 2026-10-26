---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/modele.md
temat: "Modele na dysku: zestawy plików, dobór modelu do zadania, porównanie na jednym briefie, czasy, modele wycofane"
---

# Modele i zestawy plików

## Kiedy czytać ten plik

Czytaj, zanim wybierzesz model albo złożysz polecenie dla innego niż Z-Image-Turbo: każda architektura wymaga własnego enkodera tekstu i VAE, a pomieszanie plików kończy się błędem albo złym obrazem. Komplety plików są gotowe w `scripts/zestawy.sh`.

## Dobór modelu do zadania

| Zadanie | Model | Dlaczego |
|---|---|---|
| szkice kierunków, tła, moodboardy, ilustracje | Z-Image-Turbo | najszybszy; czysty, reklamowy wygląd, gładkie tła pod tekst |
| szkice, gdy potrzebny bardziej fotograficzny, surowy wygląd | FLUX.2 klein | faktura tynku i szkła, prawdziwsze światło; sprawdzaj geometrię obiektów |
| finał z wieloma elementami, napisem w scenie, bogatą fakturą | Qwen-Image 2512 z Lightning 4 kroki | najbogatszy obraz; wielokrotnie wolniejszy |
| fotorealizm portretu lub produktu, gdy czas nie gra roli | SDXL RealVisXL, Chroma1-HD | niedestylowane: 12–30 kroków, minuty na krok |
| zmiana istniejącego zdjęcia poleceniem | FLUX.1 Kontext, Qwen-Image-Edit | `references/edycja-i-wideo.md` |

## Porównanie na jednym briefie (10.10.2026)

Ten sam prompt („słoik miodu lipowego w oknie”, `assets/kierunki-wzor.tsv`, kierunek `lato_w_sloiku`), ziarno 1, 512 × 288, 4 kroki, `--cfg-scale 1`, `-t 8`,
serwer obciążony wielokrotnie powyżej liczby rdzeni (obciążenie 100–240): czasy są więc zawyżone kilkakrotnie względem pustego serwera i służą do porównania
proporcji (`assets/przyklady/trzy-modele-slik.jpg`).

| Model | Czas obrazu | RAM modelu | Obraz (oglądany) |
|---|---|---|---|
| Z-Image-Turbo Q8_0 | 61–176 s (średnio ok. 110 s na serię 8 obrazów) | 10,5 GB | słoik w prawej trzeciej, gładka ściana po lewej (`spokoj_L` 0,4), czysty obraz o reklamowym wyglądzie, estetyka 5,8 |
| FLUX.2 klein 4B Q8_0 | 269–353 s (jedno wywołanie 663 s przy szczycie obciążenia) | 8,3 GB | bardziej fotograficzny: widoczna faktura tynku (`spokoj_L` 1,7–1,8), słoik bez nakrętki, miód przezroczysty; estetyka 5,9–6,1 |
| Qwen-Image 2512 Q4_K_M + Lightning 4 kroki | 1316 s (próbkowanie 1267 s, dekodowanie 26 s) | 16,9 GB | najbogatszy: szkło, odbicia, miód z głębią; słoik bliżej środka niż w prompcie, kadr mniej posłuszny |

Wnioski: (1) kolejność jakości zgadza się z kolejnością czasu, ale szkice kierunków robisz w Z-Image-Turbo, bo różnica idei jest widoczna w każdym modelu, a koszt
jest dziesięciokrotnie niższy; (2) finał w Qwen-Image planuj w godzinach przy obciążonym serwerze i tylko dla obrazu wybranego na planszy; (3) kadr („right third”,
„empty wall”) każdy model wykonuje inaczej: po zmianie modelu wracasz do oglądania.

### Modele na dysku (tylko do odczytu, właściciel root) — nie pobieraj kolejnych

Katalog obrazów: `M=/danaco-nexus/danaco-programs/models/obraz`, katalog wideo: `V=/danaco-nexus/danaco-programs/models/wideo`.
Architektury nie są zamienne. Każda wymaga własnego zestawu enkodera tekstu i VAE.

| Model | Plik dyfuzji (rozmiar) | Enkoder tekstu | VAE | Stan na serwerze |
|---|---|---|---|---|
| Z-Image-Turbo | `$M/z-image-turbo/z_image_turbo-Q8_0.gguf` (6,58 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` | `$M/vae-flux/split_files/vae/ae.safetensors` | sprawdzony, najszybszy do ogólnych obrazów |
| FLUX.2 klein 4B | `$M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf` (4,30 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` (bazowy) | `$M/flux2-vae/split_files/vae/flux2-vae.safetensors` | sprawdzony, najmniej pamięci |
| Chroma1-HD | `$M/chroma1-hd-gguf/Chroma1-HD-Q4_K_M.gguf` (5,57 GB) | `--t5xxl …t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | sprawdzony 10.10.2026: 384×384, 12 kroków, `--cfg-scale 4.0 --model-args chroma_use_dit_mask=false`, 8 wątków — 882 s, 11,5 GB, poprawny fotorealistyczny obraz; około 10× wolniej od Z-Image |
| Qwen-Image 2512 | `$M/qwen-image-2512/qwen-image-2512-Q4_K_M.gguf` (13,2 GB) | `--llm $M/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf` | `$M/qwen-image-vae/split_files/vae/qwen_image_vae.safetensors` | sprawdzony 10.10.2026 z LoRA Lightning 4 kroki (`$QWEN_IMAGE`, `<lora:Qwen-Image-2512-Lightning-4steps-V1.0-bf16:1>` w prompcie, `--cfg-scale 1 --sampling-method euler --flow-shift 3`): 512×288 w 1316 s przy obciążeniu 100–240, 16,9 GB RAM |
| FLUX.1 Kontext dev | `$M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (6,93 GB); gotowe polecenie `flux-kontext` | `--clip_l $M/enkodery/clip_l.safetensors` i `--t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | **sprawdzony 02.10.2026** — edycja zdjęcia poleceniem z zachowaniem twarzy (przepis 14, skill `flux-kontext`) |
| Qwen-Image-Edit 2511 | `$M/qwen-image-edit-2511/qwen-image-edit-2511-Q4_K_M.gguf` (13,2 GB) i LoRA Lightning 4/8 kroków w `$M/qwen-image-edit-2511-lightning/` | `--llm` Qwen2.5-VL-7B oraz `--llm_vision $M/enkodery/mmproj-F16.gguf` | `qwen_image_vae.safetensors` | edycja zdjęcia poleceniem; drugi silnik obok Kontext (przepis 14b) |
| SDXL RealVisXL 5 | `-m $M/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors` (6,94 GB, pełny model) | wbudowany | wbudowany | zestaw `$SDXL_REALVIS` (klasyczne SDXL, pełny model w jednym pliku `-m`); zmierzony 11.10.2026: 1024×1024, 12 kroków `dpm++2m` `karras`, `--cfg-scale 5`, `--vae-tiling`, 8 wątków, load ok. 20 — 12 min 04 s, 7,3 GB RAM; światło i faktura tkaniny bardzo dobre, ale napis na etykiecie zniekształcony (do napisów Z-Image albo Qwen-Image); model niedestylowany, więc kroki 20–30 i `--cfg-scale` 4–7 |
| Wan 2.2 TI2V 5B (wideo) | `$V/wan2.2-ti2v-5b/Wan2.2-TI2V-5B-Q8_0.gguf` (5,40 GB) | `--t5xxl $V/enkodery/umt5-xxl-encoder-Q8_0.gguf` (6,04 GB) | `$V/wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors` (1,41 GB) | sprawdzony technicznie (przepis 13) |
| FastWan 2.2 TI2V 5B (wideo, 3 kroki) | `$V/fastwan2.2-ti2v-5b/FastWan2.2-TI2V-5B-q6_k.gguf` (4,21 GB); gotowe polecenie `fastwan` | jak Wan 2.2 (umt5-xxl) | jak Wan 2.2 | **sprawdzony 02.10.2026**: 17 klatek 352×640 w ok. 185 s (przepis 13, skill `fastwan`) |
| ESRGAN | `--upscale-model /danaco-nexus/danaco-programs/models/esrgan/RealESRGAN_x4plus.pth` (też `x2plus`, `realesr-general-x4v3`) | — | — | sprawdzony (przepis 8) |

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
