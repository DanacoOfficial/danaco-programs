---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/parameters-and-timings.md
temat: "Parametry nakładki flux-kontext, czasy i pamięć na CPU, użycie w ComfyUI"
---

# Parametry, czasy i pamięć

## Kiedy czytać ten plik

Czytaj, gdy dobierasz rozmiar i liczbę kroków, planujesz serię edycji na współdzielonym serwerze
albo chcesz użyć tego samego modelu w grafie ComfyUI.

## Nakładka

`/danaco-nexus/danaco-programs/bin/flux-kontext` wywołuje `sd-cli` (stable-diffusion.cpp) z:
`--diffusion-model …/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf`,
`--vae …/vae-flux/split_files/vae/ae.safetensors`, `--clip_l …/enkodery/clip_l.safetensors`,
`--t5xxl …/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf`, `--cfg-scale 1.0 --guidance 2.5
--sampling-method euler --steps 8 --diffusion-fa -W 512 -H 512 -t ${KONTEXT_WATKI:-16}`.
Opcje podane w wywołaniu trafiają za domyślnymi i je zastępują (`-W`, `-H`, `--steps`, `--seed`,
`--guidance`). Bez argumentów albo z `-h` nakładka wypisuje krótką pomoc i kończy się kodem 0.

## Pomiary

| Ustawienie | Czas | RAM | Wynik |
|---|---|---|---|
| 256×256, 4 kroki, 8 wątków (10.10.2026, serwer obciążony) | 2 min 15 s | 12,7 GB | koło zmienione z niebieskiego na czerwone, tło białe |
| 256×144, 4 kroki, 8 wątków, ziarna 1–3 (10.10.2026, obciążenie 20–30, 3 procesy naraz) | 66–150 s | około 13 GB każdy | zmiana pory dnia: patrz `example-time-of-day-change.md` |
| 512×512, 8 kroków, 16 wątków (02.10.2026) | 236–247 s | 14,1 GB | czerwona czapka, twarz i tło bez zmian |
| 512×512, 16 kroków (02.10.2026) | 456 s | 14,1 GB | praktycznie ten sam obraz co przy 8 krokach |

Wnioski: rozmiary po obu bokach wielokrotność 16 (256×144, 384×224, 512×512); powyżej 8 kroków jakość nie rośnie; szkic edycji rób w 256 px i 4 krokach, finał w 512 px
i 8 krokach z tym samym ziarnem. Jeden proces dyfuzyjny naraz — każdy zajmuje kilkanaście GB.

## Drugi silnik i ComfyUI

- Qwen-Image-Edit 2511 z LoRA Lightning (pliki w `modele/obraz/qwen-image-edit-2511*`) robi edycję
  opisem także z długim tekstem na obrazie, ale jest kilkukrotnie cięższy (model 20 mld parametrów);
  wywołanie przez `sd-cpp` z `--llm`, `--llm_vision` i `--lora-model-dir`.
- W ComfyUI ten sam plik GGUF ładuje `UnetLoaderGGUF` (kategoria `unet_gguf`); ścieżki modeli
  w `obraz/comfyui/program/extra_model_paths.yaml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/parameters-and-timings.md`
