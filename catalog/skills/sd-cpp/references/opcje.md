---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/opcje.md
temat: "Pełny przegląd opcji sd-cpp: tryby, modele i wykonanie, generowanie, wyjście, kody wyjścia"
---

# Opcje sd-cpp

## Kiedy czytać ten plik

Czytaj, gdy potrzebujesz opcji spoza przepisów (LoRA, hires, kafelkowanie VAE, cache, inpainting, ControlNet, adetailer), wartości domyślnych albo znaczenia kodu wyjścia.

## Pliki tymczasowe, pamięć i miejsce na wyniki

- sd-cpp **nie ma pamięci podręcznej ani plików tymczasowych**. Czyta wagi z katalogów modeli, a zapisuje
  tylko plik z `-o` i, przy `--preview`, podgląd z `--preview-path`.
- **Wartości domyślne zapisują do bieżącego katalogu:** `-o` to `./output.png`, a `--preview-path` to
  `./preview.png`. Zawsze podawaj `-o` z katalogiem projektu (np. `grafika/robocze/…`). Próby
  zapisuj w `$TMPDIR=/danaco-nexus/danaco-cache/accounts/$USER/tmp`, nigdy w `~`.
- **Pamięć RAM na proces** (szczyt według `/usr/bin/time -v`): Z-Image 11,3 GB przy 256 px i 12,6 GB
  przy 512 px, FLUX.2 klein 9,6 GB, Wan 2.2 od 15,4 GB (320x192) do 23,4 GB (640x352), ESRGAN
  0,5 GB. Uruchamiaj **jeden ciężki proces naraz** i przed startem sprawdź `free -g`.
- **Drugie uruchomienie ładuje wagi szybciej**, bo 10 GB plików zostaje w pamięci podręcznej systemu:
  `loading tensors completed, taking 1.12s (read: 1.00s …)`. To pamięć jądra, nie katalog na dysku.
- **Własne pliki**, czyli skonwertowane GGUF (przepis 12) i własne LoRA, trzymaj w projekcie albo
  w `/danaco-nexus/danaco-cache/accounts/$USER/`. Katalog `/danaco-nexus/danaco-programs/models` jest tylko do odczytu.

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
| `--cfg-scale` | **7.0** | modele turbo i distilled wymagają `1`; większa wartość podwaja pracę na krok |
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

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/opcje.md`
