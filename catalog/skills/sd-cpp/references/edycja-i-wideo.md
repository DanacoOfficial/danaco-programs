---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/edycja-i-wideo.md
temat: "Edycja zdjęcia poleceniem (FLUX.1 Kontext, Qwen-Image-Edit) i wideo Wan 2.2 oraz FastWan"
---

# Edycja poleceniem i wideo

## Kiedy czytać ten plik

Czytaj, gdy zdjęcie ma zostać zmienione poleceniem z zachowaniem twarzy i kadru albo gdy z opisu lub zdjęcia ma powstać krótkie wideo.

### 13. Wideo Wan 2.2 TI2V 5B: działa, ale w małej rozdzielczości daje szum

```bash
V=/danaco-nexus/danaco-programs/models/wideo
$N sd-cpp -M vid_gen --diffusion-model $V/wan2.2-ti2v-5b/Wan2.2-TI2V-5B-Q8_0.gguf \
  --vae $V/wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors --t5xxl $V/enkodery/umt5-xxl-encoder-Q8_0.gguf \
  -p "a cat walking slowly on green grass, sunny day" --cfg-scale 6.0 --sampling-method euler \
  -W 320 -H 192 --diffusion-fa --video-frames 9 --flow-shift 3.0 --steps 20 --seed 42 -o kot.webm
ffprobe9 -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames,r_frame_rate -of compact kot.webm
```

| Rozdzielczość, kroki | Czas | RAM (szczyt) | Obraz |
|---|---|---|---|
| 320x192, 6 | 86,8 s | 15,4 GB | zielono-czarny szum |
| 320x192, 20 | 169,2 s | 15,4 GB | kolorowe plamy, bez kota |
| 640x352, 20 | 531,7 s (próbkowanie 402,6 s, VAE 111,7 s) | 23,4 GB | rozpoznawalny kot na trawie, przesycone kolory |

Wszystkie przebiegi miały 9 klatek i CFG 6. Plik wynikowy to WebM z VP8, 9 klatek przy 16 kl./s,
czyli 0,5 s filmu, mimo domyślnego `--fps 24`. W logu pojawiają się linie `[ERROR] … gguf_init_from_reader
… 5 > 4`, które są nieszkodliwe (tabela błędów).

Wniosek: model trenowano w 1280x704, a w rozdzielczości poniżej około 640 px wynik jest bezużyteczny.
Pół sekundy filmu w 640x352 zajęło prawie 9 minut i 23 GB RAM. Ruch ze zdjęcia daje też paralaksa
(`depthflow`), animację — `remotion`/`hyperframes`. Uruchamiaj go w `tmux` z `timeout`.

**Szybsza droga: FastWan 2.2 (polecenie `fastwan`, skill `fastwan`).** Ta sama architektura po destylacji
DMD: 3 kroki, CFG 1, sigmy `1.0,0.757,0.522,0.0`. Sprawdzone 02.10.2026 (konto `danaco-official` i piaskownica
Nexusa): zdjęcie startowe 352×640, 17 klatek (ok. 1 s) — **185 s, 23,5 GB RAM**, z czego próbkowanie
26 s, a dekodowanie VAE 150 s. Daje spójny ruch osoby mówiącej do kamery; twarz z czasem odpływa od
zdjęcia startowego. Bazowy Wan z tej tabeli potrzebował 532 s na 9 klatek 640×352 i 20 kroków.

### 14. Edycja zdjęcia poleceniem: FLUX.1 Kontext dev (sprawdzone 02.10.2026)

Kontext dostaje zdjęcie (`-r`) i polecenie po angielsku, a zwraca to samo zdjęcie z wprowadzoną zmianą:
twarz, okulary, światło i tło zostają, jeśli polecenie każe je zachować. Gotowe polecenie `flux-kontext`
ma zestaw plików i parametrów (pełny warsztat: skill `flux-kontext`); to samo wprost w sd-cpp:

```bash
$N sd-cpp --diffusion-model $M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf \
  --vae $M/vae-flux/split_files/vae/ae.safetensors --clip_l $M/enkodery/clip_l.safetensors \
  --t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf -r zdjecie.png \
  -p "make the man wear a red baseball cap, keep his face, glasses and the background unchanged" \
  --cfg-scale 1.0 --guidance 2.5 --sampling-method euler --steps 8 --diffusion-fa -W 512 -H 512 --seed 42 -o edycja.png
```

| Kroki (512×512) | Czas | RAM | Wynik |
|---|---:|---:|---|
| 8 | 236–247 s (`danaco-official`, piaskownica Nexusa) | 14,1 GB | czerwona czapka, twarz i tło bez zmian |
| 16 | 456 s | 14,1 GB | praktycznie ten sam obraz co przy 8 krokach |

Wynik z tym samym ziarnem jest identyczny bajt w bajt na każdym koncie. `--cfg-scale` zostaw 1
(model ma wbudowane prowadzenie `--guidance`); ujemny prompt nic nie zmienia przy CFG 1.

### 14b. Edycja zdjęcia poleceniem: Qwen-Image-Edit 2511 + Lightning

Zestaw według `docs/qwen_image_edit.md`, przełożony na pliki serwera. Na tym CPU jest bardzo ciężki
(model 20 mld parametrów, 13,2 GB, plus enkoder 7B):

```bash
$N sd-cpp --diffusion-model $M/qwen-image-edit-2511/qwen-image-edit-2511-Q4_K_M.gguf \
  --vae $M/qwen-image-vae/split_files/vae/qwen_image_vae.safetensors \
  --llm $M/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf --llm_vision $M/enkodery/mmproj-F16.gguf \
  --lora-model-dir $M/qwen-image-edit-2511-lightning \
  -r zdjecie.png -p "replace the background with a beach <lora:Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16:1>" \
  --cfg-scale 1.0 --steps 4 --sampling-method euler --flow-shift 3 --diffusion-fa -W 512 -H 512 -o edycja.png
```

Kiedy który silnik: Kontext (przepis 14) — szybszy, mniej pamięci; Qwen-Image-Edit — polecenia
także po chińsku i z długim tekstem na obrazie, ale kilkukrotnie cięższy. Do szybkich poprawek lepsze są
`iopaint` (usuwanie obiektów), `rembg` (tło) i `sam3` (maska do `--mask`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/edycja-i-wideo.md`
