---
name: sd-cpp
description: "stable-diffusion.cpp (sd-cpp, master-908) na serwerze Danaco: generowanie obrazu z opisu na CPU bez GPU z modeli GGUF (Z-Image-Turbo, FLUX.2 klein, Qwen-Image, Chroma, SDXL), serie wariantów, img2img, powiększanie ESRGAN, odczyt parametrów z PNG, konwersja wag, edycja zdjęcia poleceniem FLUX.1 Kontext (polecenie flux-kontext) i Qwen-Image-Edit, krótkie wideo Wan 2.2 i FastWan (polecenie fastwan) oraz serwer HTTP sd-cpp-serwer z API OpenAI i A1111. Z-Image: 256 px ok. 24 s, 512 px ok. 84 s, 11–13 GB RAM, jeden proces naraz. Sięgaj, gdy pada: wygeneruj obraz, obraz z opisu, stable diffusion, sd-cpp, warianty grafiki, lokalny generator obrazów, img2img, tło produktowe pod packshot, logo 3D na tle generatywnym (logo3d)."
---

# sd-cpp (stable-diffusion.cpp) — obraz i wideo z opisu na CPU serwera Danaco

`sd-cpp` to stable-diffusion.cpp w wersji `master-908-88411ef`: silnik modeli dyfuzyjnych w C++ na
bibliotece ggml. Działa bez GPU i bez Pythona, a wagi czyta z plików GGUF albo safetensors. Obsługuje
Z-Image, FLUX.1 i FLUX.2, Qwen-Image, Chroma, SDXL i SD 1.x oraz wideo Wan 2.2. Tę samą bibliotekę
udostępnia serwer HTTP `sd-cpp-serwer` z API zgodnym z OpenAI i z AUTOMATIC1111.

Wszystkie wyniki w tym skillu pochodzą z 29.09.2026. Serwer Danaco (host `danaco-nexus`) ma procesor
AMD Ryzen 9 9950X (16 rdzeni, 32 wątki, AVX-512 z bf16 i vnni), 125 GiB RAM i żadnego GPU. Obciążenie
w czasie prób wynosiło 11–40.

## Do czego służy i kiedy sięgać

- **Obraz z opisu, lokalnie:** prompt nie opuszcza serwera, nic nie kosztuje, a wynik da się odtworzyć
  z metadanych w PNG.
- **Warianty jednej koncepcji:** seria z kolejnymi ziarnami (`-b`, `-s`), z której człowiek wybiera
  najlepszy wariant.
- **Przeróbka istniejącego obrazu opisem (img2img):** zachowuje kompozycję i zmienia treść (`-i`,
  `--strength`).
- **Powiększanie ESRGAN** (`-M upscale`) tym samym programem.
- **Odczyt parametrów**, jakimi powstał dany PNG (`-M metadata`), co przydaje się do audytu i powtórek.
- **Lokalne API generowania obrazów** dla aplikacji (`sd-cpp-serwer`).
- **Konwersja i kwantyzacja wag** do GGUF (`-M convert`).
- **Edycja zdjęcia poleceniem (FLUX.1 Kontext, Qwen-Image-Edit):** zmiana ubioru, tła, stylu albo napisu
  z zachowaniem twarzy i kompozycji (`flux-kontext`, przepis 14).
- **Krótkie wideo z opisu albo ze zdjęcia (Wan 2.2 TI2V 5B, FastWan):** `fastwan` liczy 1 s w ok. 3 min
  (przepis 13, skill `fastwan`); bazowy Wan jest kilkukrotnie wolniejszy.

### Kiedy nie używać — alternatywy na serwerze

| Zadanie / narzędzie | Kiedy wybrać zamiast sd-cpp | Różnica wobec sd-cpp |
|---|---|---|
| `comfyui` | przepływ wieloetapowy: ControlNet, IP-Adapter, maski, łańcuch kilku modeli | graf węzłów sterowany przez REST `/prompt`; sd-cpp to jedno polecenie na jeden krok |
| `python-obrazy` (diffusers) | własny kod w Pythonie, eksperymenty z potokiem | na CPU wolniejsze i bardziej pamięciożerne (skill sam uznaje FLUX.2 za niepraktyczny) |
| `magick`, `inkscape` + krój z `/danaco/programy/zasoby/kroje` | czytelny tekst na obrazie | modele dyfuzyjne mylą litery; tło generuj w sd-cpp, napis nakładaj typograficznie |
| `wideo-proceduralne`, `remotion`, `hyperframes` | ruch ze zdjęcia (paralaksa) albo animacja z kodu | wideo z sd-cpp na CPU jest wolne i przy małej rozdzielczości bezużyteczne (przepis 13) |
| `realesrgan` | samo powiększanie gotowych obrazów, wiele plików | ten sam model x4plus działał szybciej: 23,5 s zamiast 32,1 s (przepis 8) |
| `rembg`, `transparent-background` | wycięcie tła | wyspecjalizowane modele segmentacji; `u2net` w rembg liczy obraz w około 2 s (skill `rembg`) |
| `iopaint` | usunięcie obiektu, domalowanie według maski | LaMa, kilka sekund, bez promptu |
| `magick`, `gimp`, `inkscape` | retusz, kadrowanie, tekst, wektory | klasyczna edycja, żadnego generowania |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie CLI | `/danaco/programy/bin/sd-cpp` → `/danaco/programy/obraz/sd-cpp/program/src/build/bin/sd-cli` (ELF, 42 MB) |
| Serwer HTTP | `/danaco/programy/bin/sd-cpp-serwer` → `…/build/bin/sd-server` (43 MB) |
| Wersja | `stable-diffusion.cpp version master-908-88411ef, commit 88411ef` (pierwsza linia `--help`) |
| Źródła i dokumentacja | `/danaco/programy/obraz/sd-cpp/program/src/docs/` (np. `z_image.md`, `flux2.md`, `wan.md`, `qwen_image_edit.md`, `performance.md`, `caching.md`), API serwera w `…/src/examples/server/api.md` |
| Urządzenia | `sd-cpp --list-devices` → `CPU` i `AMD Ryzen 9 9950X 16-Core Processor` (oddzielone tabulatorem); log: `auto-fit: no GPU devices; using the default backend` (ostrzeżenie, nie błąd) |
| Wątki | `-t` domyślnie `-1`, czyli liczba rdzeni fizycznych (16) |
| Rejestr | `/danaco/programy/katalog/rejestr/ai.json`: wpisy `sd-cpp` i `sd-cpp-serwer`, status „dziala”, zweryfikowano 2026-09-29 |
| Opis katalogu | `/danaco/programy/obraz/sd-cpp/README.md` (sprawdzony komplet FLUX.2 klein i lista katalogów modeli) |

### Modele na dysku (tylko do odczytu, właściciel root) — nie pobieraj kolejnych

Katalog obrazów: `M=/danaco/programy/modele/obraz`, katalog wideo: `V=/danaco/programy/modele/wideo`.
Architektury nie są zamienne. Każda wymaga własnego zestawu enkodera tekstu i VAE.

| Model | Plik dyfuzji (rozmiar) | Enkoder tekstu | VAE | Stan na serwerze |
|---|---|---|---|---|
| Z-Image-Turbo | `$M/z-image-turbo/z_image_turbo-Q8_0.gguf` (6,58 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` | `$M/vae-flux/split_files/vae/ae.safetensors` | sprawdzony, najszybszy do ogólnych obrazów |
| FLUX.2 klein 4B | `$M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf` (4,30 GB) | `--llm $M/enkodery/Qwen3-4B-Q8_0.gguf` (bazowy) | `$M/flux2-vae/split_files/vae/flux2-vae.safetensors` | sprawdzony, najmniej pamięci |
| Chroma1-HD | `$M/chroma1-hd-gguf/Chroma1-HD-Q4_K_M.gguf` (5,57 GB) | `--t5xxl …t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | nietestowany; wg `docs/chroma.md` `--cfg-scale 4.0 --model-args chroma_use_dit_mask=false` |
| Qwen-Image 2512 | `$M/qwen-image-2512/qwen-image-2512-Q4_K_M.gguf` (13,2 GB) | `--llm $M/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf` | `$M/qwen-image-vae/split_files/vae/qwen_image_vae.safetensors` | nietestowany, bardzo ciężki (20 mld parametrów) |
| FLUX.1 Kontext dev | `$M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (6,93 GB); gotowe polecenie `flux-kontext` | `--clip_l $M/enkodery/clip_l.safetensors` i `--t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf` | `ae.safetensors` | **sprawdzony 02.10.2026** — edycja zdjęcia poleceniem z zachowaniem twarzy (przepis 14, skill `flux-kontext`); licencja niekomercyjna |
| Qwen-Image-Edit 2511 | `$M/qwen-image-edit-2511/qwen-image-edit-2511-Q4_K_M.gguf` (13,2 GB) i LoRA Lightning 4/8 kroków w `$M/qwen-image-edit-2511-lightning/` | `--llm` Qwen2.5-VL-7B oraz `--llm_vision $M/enkodery/mmproj-F16.gguf` | `qwen_image_vae.safetensors` | edycja zdjęcia poleceniem, Apache-2.0; drugi silnik obok Kontext (przepis 14b) |
| SDXL RealVisXL 5 | `-m $M/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors` (6,94 GB, pełny model) | wbudowany | wbudowany | nietestowany; klasyczne SDXL, 20–30 kroków |
| Wan 2.2 TI2V 5B (wideo) | `$V/wan2.2-ti2v-5b/Wan2.2-TI2V-5B-Q8_0.gguf` (5,40 GB) | `--t5xxl $V/enkodery/umt5-xxl-encoder-Q8_0.gguf` (6,04 GB) | `$V/wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors` (1,41 GB) | sprawdzony technicznie (przepis 13) |
| FastWan 2.2 TI2V 5B (wideo, 3 kroki) | `$V/fastwan2.2-ti2v-5b/FastWan2.2-TI2V-5B-q6_k.gguf` (4,21 GB); gotowe polecenie `fastwan` | jak Wan 2.2 (umt5-xxl) | jak Wan 2.2 | **sprawdzony 02.10.2026**: 17 klatek 352×640 w ok. 185 s (przepis 13, skill `fastwan`) |
| ESRGAN | `--upscale-model /danaco/programy/modele/esrgan/RealESRGAN_x4plus.pth` (też `x2plus`, `realesr-general-x4v3`) | — | — | sprawdzony (przepis 8) |

**Wycofane 02.10.2026 (audyt programów) — nie używaj, nawet jeśli pliki jeszcze leżą:** FLUX.1 schnell
(słabszy od Z-Image w próbie niżej, ta sama licencja Apache-2.0), Qwen-Image-Layered
(2–5 h na obraz; maski warstw: `sam3`, `rembg`), SDXL-Turbo (licencja NC; szkic → Z-Image 256 px,
fotorealizm SDXL → RealVisXL 5), Qwen3-4B-Instruct-2507 (enkoderem jest bazowy Qwen3-4B).
FLUX.1 Kontext dev i FastWan 2.2 **zostają w użyciu** (decyzja właściciela 02.10.2026) — tabela wyżej.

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

## Pliki tymczasowe, pamięć i miejsce na wyniki

- sd-cpp **nie ma pamięci podręcznej ani plików tymczasowych**. Czyta wagi z katalogów modeli, a zapisuje
  tylko plik z `-o` i, przy `--preview`, podgląd z `--preview-path`.
- **Wartości domyślne zapisują do bieżącego katalogu:** `-o` to `./output.png`, a `--preview-path` to
  `./preview.png`. Zawsze podawaj `-o` z katalogiem projektu (np. `grafika/robocze/…`). Próby
  zapisuj w `$TMPDIR=/danaco/cache/konta/$USER/tmp`, nigdy w `~`.
- **Pamięć RAM na proces** (szczyt według `/usr/bin/time -v`): Z-Image 11,3 GB przy 256 px i 12,6 GB
  przy 512 px, FLUX.2 klein 9,6 GB, Wan 2.2 od 15,4 GB (320x192) do 23,4 GB (640x352), ESRGAN
  0,5 GB. Uruchamiaj **jeden ciężki proces naraz** i przed startem sprawdź `free -g`.
- **Drugie uruchomienie ładuje wagi szybciej**, bo 10 GB plików zostaje w pamięci podręcznej systemu:
  `loading tensors completed, taking 1.12s (read: 1.00s …)`. To pamięć jądra, nie katalog na dysku.
- **Własne pliki**, czyli skonwertowane GGUF (przepis 12) i własne LoRA, trzymaj w projekcie albo
  w `/danaco/cache/konta/$USER/`. Katalog `/danaco/programy/modele` jest tylko do odczytu.

## Przegląd opcji

Pełna pomoc (`sd-cpp --help`) ma 288 linii w trzech grupach. Serwer przyjmuje te same opcje modelu
i generowania oraz własne `-l/--listen-ip` (domyślnie 127.0.0.1) i `--listen-port` (domyślnie 1234).

### Tryby (`-M, --mode`)

| Tryb | Działanie |
|---|---|
| `img_gen` (domyślny) | obraz z opisu; z `-i` img2img, z `--mask` inpainting, z `-r` edycja modelami Qwen-Image-Edit/FLUX.2 |
| `vid_gen` | wideo (Wan, LTX-2, Hunyuan); **Wan wymaga `-M vid_gen` nawet dla jednej klatki** (`docs/wan.md`) |
| `upscale` | ESRGAN: `-i` wejście, `--upscale-model`, `--upscale-repeats`, `--upscale-tile-size` |
| `metadata` | odczyt metadanych obrazu: `--image`, `--metadata-format text/json`, `--metadata-brief`, `--metadata-all`, `--metadata-raw` |
| `convert` | zapis wag do GGUF z kwantyzacją `--type` (np. `q8_0`, `q4_K`) |
| `adetailer` | poprawianie wykrytych fragmentów (twarze, dłonie) modelem YOLOv8: `--ad-model`, `--ad-prompt`, `--extra-ad-args` |

### Modele i wykonanie (Context Options)

| Opcja | Działanie |
|---|---|
| `-m` | pełny model w jednym pliku (SD 1.x, SDXL) |
| `--diffusion-model` | sam model dyfuzji (Z-Image, FLUX, Qwen-Image, Wan, Chroma) |
| `--llm`, `--llm_vision` | enkoder tekstu typu LLM (Qwen3, Qwen2.5-VL, Mistral) i jego część wizyjna |
| `--clip_l`, `--clip_g`, `--t5xxl`, `--clip_vision` | klasyczne enkodery tekstu i obrazu |
| `--vae`, `--vae-format`, `--taesd` | VAE, wymuszenie formatu latentów, szybki mały dekoder (niższa jakość) |
| `--lora-model-dir` + `<lora:nazwa:waga>` w prompcie | LoRA; `--lora-apply-mode auto/immediately/at_runtime` |
| `--control-net`, `--ip-adapter`, `--photo-maker`, `--pulid-weights` | modele sterujące i tożsamości |
| `--upscale-model`, `--hires-upscalers-dir` | ESRGAN i modele do „highres fix” |
| `-t N` | liczba wątków (domyślnie rdzenie fizyczne) |
| `--diffusion-fa`, `--fa` | flash attention w modelu dyfuzji albo wszędzie |
| `--type q8_0/q4_K/…` | kwantyzacja wag przy ładowaniu albo przy `-M convert` |
| `--backend`, `--params-backend cpu/disk`, `--offload-to-cpu`, `--max-vram`, `--auto-fit` | rozmieszczenie wag; na tym serwerze wszystko jest na CPU |
| `--mmap`, `--eager-load`, `--disable-prefetch` | sposób ładowania wag |
| `--conditioning-cache-size N` | pamięć wyników enkodera tekstu dla powtarzanych promptów (domyślnie 0) |
| `--rng`, `--sampler-rng`, `--prediction`, `--model-args` | szczegóły zgodności z innymi interfejsami |
| `--list-devices` | lista urządzeń ggml (tu tylko CPU) |

### Generowanie (Generation Options)

| Opcja | Wartość domyślna | Uwagi |
|---|---|---|
| `-p`, `--prompt-file` | — | opis; z pliku przy długich tekstach |
| `-n`, `--negative-prompt-file` | `""` | działa tylko przy CFG > 1 |
| `-W`, `-H` | 512 × 512 | czas rośnie szybciej niż liczba pikseli (sekcja „Wydajność”) |
| `--steps` | **20** | modele turbo (Z-Image, FLUX.2 klein) potrzebują 4–8 kroków |
| `--cfg-scale` | **7.0** | modele turbo i distilled wymagają `1`; większa wartość podwaja pracę na krok (przepis 10) |
| `--guidance` | 3.5 | „distilled guidance” dla FLUX |
| `-s, --seed` | **42 (stałe!)** | `-s -1` losuje; bez zmiany ziarna każdy przebieg daje ten sam obraz |
| `--sampling-method` | `euler` dla Flux/SD3/Wan, `euler_a` dla pozostałych | 21 metod, m.in. `dpm++2m`, `lcm`, `res_multistep` |
| `--scheduler` | zależny od modelu | `discrete`, `karras`, `simple`, `flux2`, `beta`… |
| `-b, --batch-count` | 1 | kolejne obrazy dostają ziarno +1 |
| `-i`, `--strength` | 0.75 | img2img; siła odszumiania (0 = bez zmian, 1 = od zera) |
| `--mask`, `--control-image`, `--control-strength` | 0.9 | inpainting i ControlNet |
| `-r, --ref-image` | — | obraz odniesienia dla edycji (Qwen-Image-Edit, FLUX.2) |
| `--hires`, `--hires-scale`, `--hires-steps`, `--hires-upscaler` | wył., 2.0 | dwuprzebiegowe „highres fix” |
| `--vae-tiling`, `--vae-tile-size` | wył., 32x32 | mniejsza pamięć przy dużych obrazach |
| `--cache-mode easycache/dbcache/…`, `--cache-option` | wył. | przyspieszenie przez pomijanie podobnych kroków (sens przy wielu krokach) |
| `--circular`, `--circularx`, `--circulary` | wył. | tekstury bezszwowe |
| `--video-frames`, `--fps`, `--flow-shift`, `--high-noise-*` | 1, 24 | wideo; Wan 2.2 zapisuje 16 kl./s (przepis 13) |
| `--disable-image-metadata` | wył. | bez osadzania parametrów w PNG |

### Wyjście i diagnostyka (CLI Options)

| Opcja | Działanie |
|---|---|
| `-o` | plik wyniku; `%d`/`%03d` numeruje serię, rozszerzenie wybiera format: `.png`, `.jpg`, `.webp`, a dla wideo `.webm`, `.avi`, animowane `.webp` |
| `--output-begin-idx` | pierwszy numer serii (domyślnie 0 przy `%d`, inaczej 1) |
| `--compression-quality` | jakość JPEG, WebP i wideo (domyślnie 90) |
| `--preview none/proj/tae/vae`, `--preview-path`, `--preview-interval` | podgląd kroków pośrednich |
| `-v`, `--log-level debug/verbose/info/warn/error`, `--color` | poziom logu |
| `--imat-out`, `--imat-in` | macierz ważności do kwantyzacji (`docs/imatrix.md`) |

### Kody wyjścia (sprawdzone)

`0` oznacza sukces. `1` sd-cpp zwraca przy braku modelu („the following arguments are required:
model_path/diffusion_model”), przy złej ścieżce („cannot inspect model source '/nie/ma/model.gguf':
No such file or directory” i „new_sd_ctx_t failed”) oraz przy nieznanej opcji („unknown argument:
--nie-ma-opcji”, po czym wypisuje całą pomoc).

## Przepisy krok po kroku

Wspólne zmienne (Z-Image-Turbo):

```bash
. /danaco/programy/katalog/sciezki.sh
M=/danaco/programy/modele/obraz
Z="--diffusion-model $M/z-image-turbo/z_image_turbo-Q8_0.gguf --vae $M/vae-flux/split_files/vae/ae.safetensors --llm $M/enkodery/Qwen3-4B-Q8_0.gguf"
N="nice -n 19 ionice -c3 timeout 900"
```

### 1. Pierwszy obraz: szybki test 256 px

```bash
$N sd-cpp $Z -p "minimalist logo of a blue sphere on black background, studio lighting" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 42 -o z256.png
```

Wynik: 24,4 s, szczyt 11,3 GB RAM. Z logu:

- `Version: Z-Image`, `running in FLOW mode`;
- `total params memory size = 10509.14MB` (text_encoders 4076, diffusion_model 6273, vae 160);
- `get_learned_condition` 1,39 s, `sampling completed` 20,03 s, dekodowanie VAE 2,16 s.

Rozmiar 256 px służy do sprawdzenia promptu przed pełnym przebiegiem.

### 2. Obraz docelowy 512 px z flash attention

```bash
$N sd-cpp $Z -p "a red bicycle leaning against a white brick wall, morning sun, photo" \
  --cfg-scale 1 --steps 4 -W 512 -H 512 --seed 7 --diffusion-fa -o rower.png
```

Wynik: 84,2 s (próbkowanie 74,4 s, VAE 8,4 s), 12,6 GB RAM. Na obrazie czerwony rower przy białym
murze z cieniem liści, fotorealistyczny i bez artefaktów. Ten sam przebieg bez `--diffusion-fa` trwał
126,1 s, ale obciążenie serwera zmieniało się wtedy od 15 do 40, więc różnicę traktuj jako orientacyjną.
Przy 256 px pomiar był czysty: 22,6 s z FA wobec 24,4 s bez FA, szczyt pamięci bez zmian, obraz prawie
identyczny (RMSE 0,0045).

### 3. Seria wariantów z numeracją

```bash
$N sd-cpp $Z -p "watercolor painting of a lighthouse on a cliff" --cfg-scale 1 --steps 4 \
  -W 256 -H 256 --seed 100 -b 3 --diffusion-fa -o 'seria_%02d.png'
for f in seria_*.png; do sd-cpp -M metadata --image $f | grep -oE 'Seed: [0-9]+'; done
```

Wynik: 64,5 s dla trzech obrazów, czyli trzy próbkowania po 17–20 s przy jednym ładowaniu modelu.
Powstały pliki `seria_00.png`, `seria_01.png` i `seria_02.png` z ziarnami 100, 101 i 102.
`-b` oszczędza tylko ładowanie wag (około 2,5 s), a nie czas próbkowania.

### 4. Losowe ziarno i odtworzenie ulubionego wariantu

Domyślne ziarno to **42**, więc bez `-s` każde uruchomienie z tym samym promptem daje ten sam obraz.
Do eksploracji użyj `-s -1`. Wylosowane ziarno odczytasz z metadanych (przepis 5) i wpiszesz jako
`-s ZIARNO`, żeby powtórzyć wynik w większej rozdzielczości albo z innymi krokami.

### 5. Metadane: audyt i powtarzalność

```bash
sd-cpp -M metadata --image rower.png --metadata-brief
sd-cpp -M metadata --image rower.png --metadata-format json \
 | jq -r '.entries[] | select(.data.keyword=="parameters") | .data.text' | sed -n 's/.*SDCPP: //p' \
 | jq -c '{seed, w: .width, h: .height, steps: .sampling.steps, cfg: .sampling.guidance.txt_cfg, model: .models.diffusion_model, prompt: .prompt.positive}'
exiftool -s -Parameters rower.png
```

Wynik JSON: `{"seed":7,"w":512,"h":512,"steps":4,"cfg":1.0,"model":"z_image_turbo-Q8_0.gguf","prompt":"a red bicycle …"}`.
Odczyt trwa milisekundy. PNG zawiera blok tEXt `parameters` w stylu A1111 i JSON `SDCPP`
(`"schema":"sdcpp.image.params/v1"`, wersja programu, sampler, scheduler, ziarno, nazwy plików modeli).

Czego metadane nie zawierają:

- pełnych ścieżek modeli, tylko nazwy plików;
- opcji wykonania, takich jak `--diffusion-fa` i `-t`;
- JPEG zwrócony przez serwer nie ma żadnych parametrów, a PNG z `/sdapi/` je ma.

Całkowicie wyłącza je `--disable-image-metadata`.

### 6. Przeróbka istniejącego obrazu (img2img)

```bash
magick rower.png -resize 256x256 rower256.png
$N sd-cpp $Z -i rower256.png --strength 0.6 -p "a blue bicycle leaning against a white brick wall, morning sun, photo" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 7 --diffusion-fa -o i2i.png
```

Wynik: 19,6 s. Log pokazał `target t_enc is 2 steps`, czyli przy `--strength 0.6` wykonane zostały
2 z 4 kroków. Rower zmienił kolor na niebieski, a kadr, mur i cień zostały. Mniejsze `--strength`
bardziej trzyma się oryginału. `-W` i `-H` ustaw na rozmiar wejścia.

### 7. FLUX.2 klein 4B — drugi model do porównań

```bash
$N sd-cpp --diffusion-model $M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf \
  --vae $M/flux2-vae/split_files/vae/flux2-vae.safetensors --llm $M/enkodery/Qwen3-4B-Q8_0.gguf \
  -p "a red bicycle leaning against a white brick wall, morning sun, photo" \
  --cfg-scale 1.0 --steps 4 -W 512 -H 512 --seed 7 --diffusion-fa -o flux2.png
```

Wynik: 75,9 s (próbkowanie 62,7 s), 9,6 GB RAM, `Version: Flux.2 klein`, parametry 8338 MB. Na obrazie
czerwony rower w ostrym słońcu z wyraźnym cieniem. Styl różni się od Z-Image, więc przy ważnej grafice
generuj oba warianty. README katalogu podaje 182 s dla tego samego zestawu przy obciążeniu 70–140.

### 8. Powiększenie ESRGAN i porównanie z realesrgan

```bash
$N sd-cpp -M upscale --upscale-model /danaco/programy/modele/esrgan/RealESRGAN_x4plus.pth -i rower256.png -o rower_x4.png
realesrgan -i rower256.png -o rower_x4_ncnn.png -m /danaco/programy/obraz/realesrgan/program/models -n realesrgan-x4plus
magick compare -metric PSNR rower_x4.png rower_x4_ncnn.png null:
```

Wynik: sd-cpp potrzebował 32,1 s i 0,5 GB RAM (256 → 1024 px, 3,49 s na kafel), a `realesrgan` 23,5 s
i 2,2 GB. PSNR między wynikami to 41,3 dB, czyli praktycznie ten sam obraz. Do samego powiększania
używaj więc `realesrgan`. `-M upscale` przydaje się w skryptach, które już korzystają z sd-cpp.

### 9. Serwer HTTP: model ładowany raz

```bash
$N sd-cpp-serwer $Z --diffusion-fa --listen-port 18234 > serwer.log 2>&1 &
until curl -sf http://127.0.0.1:18234/v1/models >/dev/null; do sleep 1; done
curl -s http://127.0.0.1:18234/v1/models
curl -s -X POST http://127.0.0.1:18234/sdapi/v1/txt2img -H 'Content-Type: application/json' \
  -d '{"prompt":"a paper origami crane on a wooden desk, soft light","width":256,"height":256,"steps":4,"cfg_scale":1,"seed":11}' \
  | jq -r '.images[0]' | base64 -d > api1.png
```

Wynik:

- serwer odpowiadał po 2 s, `/v1/models` zwraca `{"data":[{"id":"sd-cpp-local",…}]}`;
- dwa kolejne zapytania trwały 21,5 s i 19,2 s, a obrazy z tym samym ziarnem były identyczne bajt po bajcie;
- proces cały czas trzyma 10,4 GB RAM.

Serwer oszczędza tylko ładowanie wag, więc ma sens dla aplikacji i długich serii. Zatrzymasz go przez
`ps -eo pid,args | grep '[s]d-cpp-serwer'` i `kill PID`. Nie zostawiaj go uruchomionego. Port domyślny
to 1234, a `-l 0.0.0.0` wystawiłoby API bez uwierzytelniania na zewnątrz, więc tego nie rób.

Inne punkty API (`src/examples/server/api.md`):

- `/v1/images/edits`;
- `/sdapi/v1/img2img` i `/sdapi/v1/samplers`;
- natywne zadania asynchroniczne: `POST /sdcpp/v1/img_gen`, `GET /sdcpp/v1/jobs/{id}`,
  `GET /sdcpp/v1/capabilities`.

### 10. Endpoint zgodny z OpenAI i pułapka CFG

```bash
curl -s -X POST http://127.0.0.1:18234/v1/images/generations -H 'Content-Type: application/json' \
  -d '{"prompt":"a paper origami crane on a wooden desk <sd_cpp_extra_args>{\"sample_params\":{\"sample_steps\":4,\"guidance\":{\"txt_cfg\":1.0}},\"seed\":11}</sd_cpp_extra_args>","n":1,"size":"256x256","output_format":"png"}' \
  | jq -r '.data[0].b64_json' | base64 -d > openai.png
```

Endpoint OpenAI nie ma pola `cfg_scale`. Bez `txt_cfg` w bloku `sd_cpp_extra_args` zadziałało domyślne
CFG 7,0: zapytanie trwało 41,4 s (próbkowanie 38,9 s zamiast około 18 s), bo każdy krok liczy się dwa
razy, a model turbo nie jest do tego przeznaczony. Z `"guidance":{"txt_cfg":1.0}` czas spadł do 22,2 s.
Serwer wycina blok `<sd_cpp_extra_args>` z promptu przed generowaniem. Obraz nie był bajtowo identyczny
z wynikiem `/sdapi/` przy tym samym ziarnie (RMSE 0,07), bo endpointy mają różne ustawienia domyślne.

### 11. Prompt po polsku

```bash
$N sd-cpp $Z -p "czerwony rower oparty o białą ceglaną ścianę, poranne słońce, zdjęcie" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 -s -1 --diffusion-fa \
  --preview proj --preview-path pl_podglad.png -o pl.png
sd-cpp -M metadata --image pl.png | grep -oE 'Seed: -?[0-9]+'
```

Wynik: 26,8 s. W logu pojawiło się `seed 2088685199`, a metadane zawierają `Seed: 2088685199`, więc
wylosowany wariant da się powtórzyć przez `-s 2088685199`. Na obrazie czerwony rower przy białej ścianie
w porannym świetle. Enkoder Qwen3 rozumie polski, ale ceglana faktura, którą dał angielski prompt
z przepisu 2, tutaj się nie pojawiła. Gdy szczegóły są ważne, pisz prompt po angielsku.

`--preview proj` zapisał podgląd 32x32 px (3172 B), czyli rzut latentów, który wystarcza tylko do
orientacji. `--preview vae` dekoduje pełnym VAE przy każdym kroku, a samo dekodowanie trwa około
2 s przy 256 px.

### 12. Konwersja i kwantyzacja wag

```bash
$N sd-cpp -M convert -m $M/vae-flux/split_files/vae/ae.safetensors -o ae-f16.gguf --type f16
$N sd-cpp --diffusion-model $M/z-image-turbo/z_image_turbo-Q8_0.gguf --vae ae-f16.gguf \
  --llm $M/enkodery/Qwen3-4B-Q8_0.gguf -p "minimalist logo of a blue sphere on black background, studio lighting" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 42 --diffusion-fa -o vaef16.png
magick compare -metric PSNR t16.png vaef16.png null:
```

Wynik: konwersja trwała 0,19 s (`streaming convert with 16 threads`) i zmniejszyła plik z 335 MB do
168 MB. Generowanie z nowym plikiem zajęło 24,2 s, a PSNR wobec obrazu z oryginalnym VAE wyniósł
73,6 dB, czyli praktycznie ten sam obraz. VAE i tak zajmuje w pamięci 160 MB, więc zysk dotyczy tylko
dysku.

Konwersja z `--type q8_0` przydaje się dla własnych modeli safetensors (np. SDXL fp16). Wynik trzymaj
w projekcie albo w `/danaco/cache/konta/$USER/`. Tę samą kwantyzację można zrobić w locie przez
`--type q8_0` przy generowaniu, ale wtedy koszt wraca przy każdym ładowaniu.

### 13. Wideo Wan 2.2 TI2V 5B: działa, ale w małej rozdzielczości daje szum

```bash
V=/danaco/programy/modele/wideo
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
(`wideo-proceduralne`), animację — `remotion`/`hyperframes`. Uruchamiaj go w `tmux` z `timeout`.

**Szybsza droga: FastWan 2.2 (polecenie `fastwan`, skill `fastwan`).** Ta sama architektura po destylacji
DMD: 3 kroki, CFG 1, sigmy `1.0,0.757,0.522,0.0`. Sprawdzone 02.10.2026 (konto `agent` i piaskownica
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
| 8 | 236–247 s (admin, `agent`, piaskownica Nexusa) | 14,1 GB | czerwona czapka, twarz i tło bez zmian |
| 16 | 456 s | 14,1 GB | praktycznie ten sam obraz co przy 8 krokach |

Wynik z tym samym ziarnem jest identyczny bajt w bajt na każdym koncie. `--cfg-scale` zostaw 1
(model ma wbudowane prowadzenie `--guidance`); ujemny prompt nic nie zmienia przy CFG 1.

### 14b. Edycja zdjęcia poleceniem: Qwen-Image-Edit 2511 + Lightning (licencja Apache-2.0)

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

Kiedy który silnik: Kontext (przepis 14) — szybszy, mniej pamięci, licencja niekomercyjna dopuszczona
przez właściciela przed wydaniem aplikacji; Qwen-Image-Edit — licencja Apache-2.0 bez ograniczeń, polecenia
także po chińsku i z długim tekstem na obrazie, ale kilkukrotnie cięższy. Do szybkich poprawek lepsze są
`iopaint` (usuwanie obiektów), `rembg` (tło) i `sam3` (maska do `--mask`).

### 15. Tło produktowe (backdrop) pod packshot i kompozycję

Modele dyfuzyjne słabo piszą tekst i słabo trzymają geometrię logo, więc do grafiki CI **nie generuj
całej reklamy jednym promptem**. Wygeneruj samo *tło* — gładkie studyjne, gradientowe albo fakturowe —
a produkt/logo dołóż osobno (przepis 16, `magick`, `inkscape`).

```bash
$N sd-cpp $Z -p "soft studio gradient backdrop, dark charcoal grey fading to black, empty product photography background, subtle top vignette, no objects, seamless" \
  --cfg-scale 1 --steps 4 -W 512 -H 512 --seed 21 --diffusion-fa -o tlo512.png
```

Wynik próby: 86,6 s, szczyt 12,6 GB — jednolity ciemny gradient bez obiektów i bez tekstu,
gotowy jako podkład. Uwagi praktyczne:

- **Trzymaj tło puste.** Frazy `no objects`, `empty`, `seamless` ograniczają halucynowanie
  przypadkowych przedmiotów, które psują packshot.
- **Format kadru.** Z-Image trenowano głównie pod kwadrat; do bannera poziomego generuj np. `-W 768
  -H 512` (czas rośnie z liczbą pikseli, sekcja „Wydajność") albo wygeneruj 512×512 i dokadruj/rozszerz
  w `magick`.
- **Powtarzalne serie teł** rób z jawnym `--seed` i numeracją `-o 'tlo_%02d.png' -b 4`, a ulubione
  ziarno odczytaj z metadanych (przepis 5) i podnieś rozdzielczość tym samym ziarnem.
- **Bezszwowa faktura** (tło kafelkowe pod www): dodaj `--circular` — wynik można powtarzać w poziomie
  i pionie bez widocznego szwu.
- Do jasnego studia zamień prompt na `seamless white studio backdrop, soft gradient, softbox lighting,
  empty`. Modele turbo z `--cfg-scale 1` reagują na krótkie, rzeczowe opisy sceny lepiej niż na długie.

### 16. sd-cpp + logo3d: tło generatywne pod przestrzennym logo

`logo3d` (skill `logo3d`, Blender Cycles) renderuje logo 3D **na przezroczystym tle** (`--scena
przezroczysta`, PNG RGBA), a sd-cpp dostarcza pod nie tło — to naturalny podział pracy: dyfuzja robi
atmosferę sceny, a `logo3d` czysty, ostry, powtarzalny logotyp z materiałem (złoto, chrom, szkło).

```bash
# 1) tło generatywne (jak w przepisie 15)
$N sd-cpp $Z -p "soft studio gradient backdrop, dark charcoal grey fading to black, empty, seamless" \
  --cfg-scale 1 --steps 4 -W 512 -H 512 --seed 21 --diffusion-fa -o tlo512.png
# 2) logo 3D na przezroczystym tle (RGBA), złoty materiał
logo3d --tekst DANACO --scena przezroczysta --material zloto --probki 24 --rozdzielczosc 512x512 -o logo_rgba.png
# 3) złożenie: logo wyśrodkowane na tle
magick tlo512.png logo_rgba.png -gravity center -composite packshot.png
# wariant: logo 60% i przesunięte, miękki cień pod logiem
magick tlo512.png \( logo_rgba.png -resize 60% \) -gravity center -geometry +0+40 -composite packshot2.png
```

Wynik próby: `logo3d` renderował **1,96 s** (24 próbki, 512×512, materiał złoto), plik RGBA 512×512
z kanałem alfa (średnie krycie alfa 0,08 — sam napis kryjący, reszta przezroczysta). Złożenie
`magick … -composite` trwa milisekundy i daje płaski PNG RGB 512×512 z logiem na wygenerowanym tle.
Uwagi:

- **Zgraj rozdzielczości.** Renderuj `logo3d` i tło w tym samym boku (tu 512×512), albo skaluj logo
  w kroku złożenia (`-resize`), żeby uniknąć nieostrości.
- **`--scena przezroczysta` jest kluczowe** — scena `studio`/`studio-jasne` daje PNG RGB 1920×1080
  z własnym tłem i nie nada się do nałożenia na tło z sd-cpp.
- **Materiał i światło logo** ustaw w `logo3d` (np. `--material chrom`, `--hdri city`), a nastrój tła
  w prompcie sd-cpp — dwa niezależne pokrętła, oba powtarzalne.
- **Cień/oprawę** dołóż w `magick` (np. `-shadow`) albo w `gimp`; dyfuzja nie musi ich malować.
- To rozwiązuje słabość modeli dyfuzyjnych z tekstem: napis marki pochodzi z `logo3d` (ostry,
  poprawny), nie z sd-cpp.

## Integracja z innymi programami serwera

- **magick:** kontrola wyniku (`magick identify`, `magick compare -metric RMSE a.png b.png null:`),
  zestawienia wariantów (`magick a.png b.png +append por.png`) i skalowanie wejścia do img2img.
- **realesrgan:** powiększenie gotowej grafiki (przepis 8). **rembg** i **transparent-background:**
  wycięcie obiektu na przezroczyste tło.
- **inkscape** i **gimp:** tekst, logo i retusz. Modele dyfuzyjne słabo piszą tekst, więc napisy dodawaj
  w edytorze.
- **logo3d:** przestrzenne logo (SVG/napis, Blender Cycles) na przezroczystym PNG RGBA, nakładane na
  tło z sd-cpp (przepis 16). Podział ról: sd-cpp — atmosfera/tło, logo3d — ostry, powtarzalny logotyp.
- **exiftool** i **jq:** audyt parametrów (przepis 5).
- **ffmpeg9:** konwersja wideo `.webm` do MP4 (`ffmpeg9 -i kot.webm -c:v libx264 -pix_fmt yuv420p kot.mp4`)
  i klatki kontrolne (`-vf "select=eq(n\,0)+eq(n\,4),tile=2x1"`).
- **comfyui:** te same pliki modeli w złożonych przepływach. Nie uruchamiaj ComfyUI i sd-cpp naraz,
  bo zabraknie RAM.
- **llama-cpp:** rozbudowanie albo przetłumaczenie promptu przed generowaniem (osobny proces, osobny model).

## Wydajność

| Przebieg (Z-Image, 4 kroki, CFG 1, chyba że podano inaczej) | Czas | RAM |
|---|---|---|
| 256 px | 24,4 s | 11,3 GB |
| 256 px + `--diffusion-fa` | 22,6 s | 11,3 GB |
| 512 px + `--diffusion-fa` | 84,2 s | 12,6 GB |
| 3 × 256 px (`-b 3`) | 64,5 s | 11,3 GB |
| img2img 256 px, `--strength 0.6` | 19,6 s | 11,4 GB |
| FLUX.2 klein 512 px | 75,9 s | 9,6 GB |
| ESRGAN x4, 256 → 1024 px | 32,1 s | 0,5 GB |
| Wan 2.2, 320x192, 9 klatek, 20 kroków | 169,2 s | 15,4 GB |
| Wan 2.2, 640x352, 9 klatek, 20 kroków | 531,7 s | 23,4 GB |
| 256 px z `-t 32` / `-t 8` (domyślnie 16: 24,1 s) | 56,7 s / 35,6 s | 11,3 GB |

- **Rozdzielczość:** podwojenie boku wydłużyło próbkowanie z około 19 s do 74 s, czyli prawie
  czterokrotnie. Przed pracą w 1024 px licz się z kilkoma minutami na obraz przy 4 krokach. Planuj od
  256 px, a finalną wersję wygeneruj z tym samym ziarnem albo powiększ.
- **Kroki i CFG:** czas jest proporcjonalny do liczby kroków. CFG > 1 podwaja pracę na krok (przepis 10).
- **`--diffusion-fa`:** na tym CPU był szybszy. `docs/performance.md` ostrzega, że na większości
  backendów spowalnia, więc sprawdzaj go na własnym przypadku.
- **Wątki:** zostaw domyślne 16, czyli rdzenie fizyczne. `-t 32` z wątkami SMT był ponad dwa razy
  wolniejszy (56,7 s zamiast 24,1 s przy 256 px), a `-t 8` trwał 35,6 s. Obraz jest bajtowo identyczny
  przy każdym `-t`. `-t 8` stosuj tylko wtedy, gdy trzeba zostawić rdzenie innym procesom.
- **Obciążenie serwera:** zawsze `nice -n 19 ionice -c3 timeout N`, jeden proces naraz. Czasy rosną
  wyraźnie z obciążeniem (README katalogu: 182 s wobec 76 s tutaj dla FLUX.2 klein).
- **`--cache-mode easycache`** (modele DiT) i **`ucache`** (UNet) pomijają podobne kroki. Mają sens przy
  20–50 krokach, a nie przy 4 krokach modeli turbo.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the following arguments are required: model_path/diffusion_model` (kod 1) | brak `-m` albo `--diffusion-model` | podaj model z tabeli |
| `cannot inspect model source '…': No such file or directory`, `new_sd_ctx_t failed` | literówka w ścieżce | `ls` ścieżki; zmienne `$M` i `$V` |
| `unknown argument: --…` i cała pomoc na ekranie | literówka w opcji (np. `--clip-l` zamiast `--clip_l`) | `sd-cpp --help \| grep -- --nazwa` |
| każde uruchomienie daje ten sam obraz | domyślne ziarno 42 | `-s -1` albo różne `-s` |
| wolno, a obraz przepalony albo dziwny przy modelu turbo | domyślne CFG 7 i 20 kroków | `--cfg-scale 1 --steps 4` (Z-Image, FLUX.2 klein) |
| endpoint `/v1/images/generations` dwa razy wolniejszy | brak CFG w API OpenAI, więc domyślne 7 | `sd_cpp_extra_args` z `"guidance":{"txt_cfg":1.0}` |
| `auto-fit: no GPU devices; using the default backend` | brak GPU | tylko informacja |
| `[ERROR] ggml - gguf_init_from_reader: tensor 'patch_embedding.weight' has invalid number of dimensions: 5 > 4` przy Wan | ggml nie czyta tensorów 5D; `src/model_io/gguf_io.cpp` przechodzi wtedy na własny `GGUFReader` | nieszkodliwe, generowanie idzie dalej |
| wideo to kolorowy szum | rozdzielczość daleko poniżej tej, na której trenowano model | przepis 13; do produkcji API wideo |
| nadpisany `output.png` albo `preview.png` w bieżącym katalogu | domyślne `-o` i `--preview-path` | zawsze podawaj obie ścieżki |
| proces zabity, `free` pokazuje brak pamięci | kilka procesów sd-cpp, ComfyUI albo serwer w tle | jeden proces; `ps -eo pid,rss,args \| grep '[s]d-'` |
| brak parametrów w pliku | JPEG z API albo `--disable-image-metadata` | zapisuj PNG |
| błąd przy ładowaniu enkodera albo zły obraz po zamianie plików | pomieszane architektury (np. `--t5xxl` z Z-Image) | zestaw z tabeli modeli; `docs/<model>.md` |

## Checklista

- [ ] Wybrany model i jego komplet plików pochodzą z tabeli, a licencja modelu pozwala na zamierzone użycie.
- [ ] Polecenie ma `nice -n 19 ionice -c3 timeout N`, w tle nie działa inny proces sd-cpp ani ComfyUI,
  `free -g` pokazuje zapas.
- [ ] Przy modelu turbo: `--cfg-scale 1 --steps 4`. Ziarno jest ustawione świadomie.
- [ ] Najpierw próba w 256 px, potem rozdzielczość docelowa.
- [ ] `-o` wskazuje katalog projektu albo `$TMPDIR`, a przy serii w nazwie jest `%02d`.
- [ ] Wynik sprawdzono na podglądzie i przez `magick identify`, a parametry przez `sd-cpp -M metadata`.
- [ ] Serwer HTTP po pracy jest zatrzymany.

## Ścieżka nauki

1. **Podstawy:** przepis 1 (256 px), potem `--steps`, `--cfg-scale`, `-s` i ich wpływ na czas i obraz.
2. **Powtarzalność:** metadane, `-s -1`, odtworzenie wariantu i seria `-b` (przepisy 3–5).
3. **Praca z obrazem wejściowym:** img2img i `--strength` (przepis 6), powiększanie (przepis 8).
4. **Modele:** FLUX.2 klein zamiast Z-Image (przepis 7). Czytaj `docs/<model>.md`, zanim złożysz zestaw
   plików.
5. **Integracja:** serwer HTTP, API sdapi i OpenAI, `sd_cpp_extra_args` (przepisy 9–10).
6. **Zaawansowane:** LoRA (`--lora-model-dir`), `--hires`, `--vae-tiling`, `--cache-mode`, `-M convert`
   z `--type` (przepis 12), wideo (przepis 13, szybciej `fastwan`) i edycja poleceniem `-r` (przepis 14 —
   `flux-kontext`, 14b — Qwen-Image-Edit).

## Licencja

stable-diffusion.cpp jest wydany na licencji **MIT** (`/danaco/programy/obraz/sd-cpp/program/src/LICENSE`,
„Copyright (c) 2023 leejet”). **Każdy model ma własną licencję.** Na dysku zapisano ją przy
Chroma1-HD (`license: apache-2.0`), FastWan 2.2 (`license: apache-2.0`) i FLUX.1 Kontext dev
(`LICENSE.md`: FLUX.1 [dev] Non-Commercial License — model wyłącznie do celów niekomercyjnych, w tym testów
i oceny poza produkcją; wyniki wolno wykorzystać, także komercyjnie, po przeglądzie treści i z oznaczeniem AI tam,
gdzie wymaga tego prawo; właściciel dopuścił model 02.10.2026 przed wydaniem aplikacji w sklepach).
Pozostałe katalogi nie mają karty modelu. Według kart publikowanych przez autorów
Z-Image-Turbo, Qwen-Image, Qwen-Image-Edit i Wan 2.2 są na Apache-2.0, FLUX.2 klein 4B — Apache-2.0, ale przed użyciem w materiale
dla klienta sprawdź aktualną kartę modelu. Obrazy z metadanymi ujawniają prompt, więc przed publikacją
usuń je (`magick in.png -strip out.png`) albo generuj z `--disable-image-metadata`.
