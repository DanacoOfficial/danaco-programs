---
name: python-obrazy
description: "Środowisko Pythona „obrazy” (python-obrazy): diffusers 0.40, torch 2.14 CPU, transformers 5.17, accelerate, safetensors. Fotorealistyczny obraz i przeróbka img2img modelem RealVisXL 5 (SDXL) przez diffusers na CPU — gotowy skrypt references/sdxl_realvis.py z lokalną konfiguracją potoku (bez niej from_single_file pada offline); 768×768 / 12 kroków ok. 5,6 min, 21 GB RAM. Ocena zgodności obrazu z opisem SigLIP (references/clipscore.py) i inspekcja checkpointów safetensors bez wczytywania wag. SDXL-Turbo wycofany 02.10.2026 — szybkie szkice robi sd-cpp (Z-Image 256 px ok. 24 s). Finalna jakość, Z-Image, FLUX.2, Qwen-Image → sd-cpp / comfyui; usuwanie tła → rembg; powiększanie → realesrgan."
---

# python-obrazy — diffusers na CPU: fotorealizm SDXL, ocena SigLIP, komponenty modeli

Środowisko `/danaco-nexus/danaco-programs/obraz/python-obrazy/srodowisko` (Python 3.13), polecenie
`python-obrazy` (nakładka `exec` na interpreter). Sprawdzone 02.10.2026 na danaco-nexus
(CPU, 8 wątków, serwer obciążony przez inne zadania).

## 1. Do czego, a czego nie

| Zadanie | Narzędzie |
|---|---|
| fotorealistyczne zdjęcie produktu/wnętrza z opisu, z negatywnym promptem | **python-obrazy + RealVisXL 5** (przepis 1) |
| przeróbka istniejącego obrazu „w stronę opisu” (img2img): tło, światło, materiał | **python-obrazy + RealVisXL 5** (przepis 2) |
| ocena, który wariant pasuje do opisu; odsianie nietrafionych | **SigLIP** (przepis 3) |
| odczyt/kontrola nieznanego checkpointu (klucze, typy, liczba parametrów) | **safetensors** (przepis 5) |
| szybki szkic kompozycji, wiele pomysłów w kilka minut | `sd-cpp` z Z-Image-Turbo 256 px (ok. 24 s) |
| obraz finalnej jakości z czytelnym napisem, FLUX.2, Qwen-Image, edycja poleceniem | `sd-cpp` (GGUF w C++) |
| łańcuch: ControlNet, IP-Adapter, maski, kilka modeli | `comfyui` |
| tekst na obrazie | tło z modelu + napis `magick`/`inkscape` (modele mylą litery) |
| tło, wycinanie, powiększanie, retusz | `rembg`, `realesrgan`, `iopaint`, `magick` |

**Wycofane 02.10.2026:** SDXL-Turbo (licencja niekomercyjna; model usunięty z dysku) i CLIP ViT-B/32
(bez odwołań) — skrypty skilla z nich nie korzystają.

Modele: `/danaco-nexus/danaco-programs/modele/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors` (6,94 GB,
jeden plik SDXL z wbudowanymi enkoderami i VAE). Pozostałe modele obrazu w `/danaco-nexus/danaco-programs/modele/obraz`
to GGUF i pojedyncze pliki dla `sd-cpp`/`comfyui`; pełnych potoków diffusers dla nich nie ma.

## 2. RealVisXL 5 w diffusers — co działa i z jakimi nastawami

**Pułapka offline:** `StableDiffusionXLPipeline.from_single_file(plik)` pobiera konfigurację potoku
(tokenizery, `config.json` UNetu, VAE, enkoderów) z huggingface.co. Przy `HF_HUB_OFFLINE=1` kończy się
`OSError: We couldn't connect to 'https://huggingface.co'` — także z `original_config=…sd_xl_base.yaml`.
Rozwiązanie: `config=` wskazuje lokalny katalog z samą konfiguracją SDXL (3,2 MB, bez wag)
`references/sdxl-konfig/` — skrypt robi to sam.

Nastawy (sprawdzone 02.10.2026, prompt „product photo of a white ceramic coffee mug on a wooden table,
soft daylight”, ziarno 42):

| Nastawa | Wartość | Dlaczego |
|---|---|---|
| sampler | DPM++ 2M Karras (`DPMSolverMultistepScheduler`, `use_karras_sigmas=True`) | dobra jakość już przy 12 krokach |
| kroki | 12 (szkic 8, finał 20–25) | czas rośnie liniowo z krokami |
| CFG | 5 | wyżej — przesycenie, niżej — rozmyte detale |
| rozmiar | 768×768 (finał 1024 — ok. 1,8× dłużej na krok) | model uczony w 1024; 512 daje słabą geometrię |
| negatywny prompt | `blurry, deformed, duplicate objects, extra handles, text, watermark` | SDXL używa go (CFG > 1) |

Wynik: wczytanie 4,6–5,5 s, **768×768 / 12 kroków: 337 s** (18–46 s na krok zależnie od obciążenia
serwera), szczyt RAM **21 GB**; kubek poprawny, jedno ucho, fotorealistyczne światło i rekwizyty.
Przed uruchomieniem `free -h` (≥ 25 GB wolne) i najwyżej jeden taki proces naraz.

### Przepis 1. Obraz z opisu

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/python-obrazy/references
OMP_NUM_THREADS=8 nice -n 19 timeout 1800 python-obrazy $R/sdxl_realvis.py \
  "product photo of a white ceramic coffee mug on a wooden table, soft daylight" -n 2 -o warianty
# model 5,5 s; warianty/wariant_1.png, wariant_2.png (ziarna 1, 2), ok. 5–6 min na wariant 768 px
```

Opis po angielsku, rzeczowo: obiekt, materiał, otoczenie, światło, ujęcie („product photo of …, soft
daylight, shallow depth of field”). Ziarno zapisuj przy wariancie — ten sam opis i ziarno dają ten sam
obraz. Kilka pomysłów naraz taniej sprawdzisz szkicem `sd-cpp` (Z-Image 256 px), a tu wygenerujesz
wybrany.

### Przepis 2. Przeróbka obrazu (img2img)

```bash
OMP_NUM_THREADS=8 nice -n 19 python-obrazy $R/sdxl_realvis.py \
  "product photo of a matte black ceramic coffee mug on a marble table, soft daylight" \
  --obraz kubek.png --sila 0.6 --kroki 10 -o przerobka
# sprawdzone: 160 s (6 wykonanych kroków), 21 GB RAM
```

Siła (`strength`) — jaka część obrazu jest przemalowana; wykonanych kroków = kroki × siła. Wynik próby
przy sile 0,6: **ściana zmieniła się w marmur, kubek został biały**, a doniczka w tle dostała ucho jak
kubek (artefakt: model „powielił” motyw). SigLIP potwierdził: „white mug on a wooden table” p = 0,49,
„black mug on marble” p = 0,01. Decyzje:
- światło, nastrój, faktura tła — siła 0,3–0,5;
- zmiana koloru/materiału obiektu — siła ≥ 0,75 (przy 0,6 obiekt zostaje), ale kompozycja zaczyna się
  rozjeżdżać; do zmiany samego obiektu z zachowaniem kształtu lepsze są maski (`iopaint`, `comfyui`)
  albo edycja poleceniem w `sd-cpp` (Qwen-Image-Edit 2511 + Lightning);
- po każdej przeróbce obejrzyj całe tło — img2img chętnie przenosi cechy obiektu na sąsiednie przedmioty.

### Przepis 3. Ocena: SigLIP + oko

```bash
python-obrazy $R/clipscore.py "white ceramic coffee mug on a wooden table|two mugs|a dog on grass" warianty/*.png
# rv768.png white ceramic coffee mug on a wooden table: kos 0.159 p 0.779 | two mugs: kos 0.110 p 0.014 | a dog on grass: kos 0.003 p 0.000
```

SigLIP so400m-patch14-384 (`/danaco-nexus/danaco-programs/modele/ocena/siglip-so400m-patch14-384`, 7,4 s na obraz
z wczytaniem modelu). Skrypt wypisuje kosinus i prawdopodobieństwo sigmoid (`logit_scale`, `logit_bias`
modelu). **Czytaj względnie:** kosinusy SigLIP są niskie (0,10–0,20 dla trafnego opisu), więc porównuj
z opisami alternatywnymi; p > 0,5 dla opisu docelowego i p < 0,05 dla „two mugs”/„deformed” to dobry
sygnał. Metryka nie wykrywa pewnie zdublowanych obiektów ani błędów anatomii (doniczka z uchem
z przepisu 2 przeszła bez kary) — decyzja zawsze po obejrzeniu (narzędzie Read wyświetla PNG; siatka:
`ffmpeg9 -i a.png -i b.png -i c.png -filter_complex hstack=3 siatka.png`).

Uwaga: `ocena/clip-vit-l-14` to plik `ViT-L-14.pt` w formacie OpenAI CLIP, nie wczyta się przez
`transformers`. Ocenę estetyki dają `ocena/aesthetic-predictor-v2-5`, `hpsv2`, `imagereward`.

### Przepis 4. Własny kod z potokiem

```python
import torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
torch.set_num_threads(8)
K = '/danaco-nexus/danaco-programs/katalog/skille/python-obrazy/references/sdxl-konfig'
pipe = StableDiffusionXLPipeline.from_single_file(
    '/danaco-nexus/danaco-programs/modele/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors',
    config=K, torch_dtype=torch.float32, local_files_only=True)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
img = pipe(prompt='…', negative_prompt='blurry, deformed', num_inference_steps=12, guidance_scale=5.0,
           height=768, width=768, generator=torch.Generator().manual_seed(7)).images[0]
img.save('obraz.png')
```

- `torch_dtype=torch.float32` na CPU (wagi fp16 są podnoszone przy wczytaniu); obliczenia fp16/bf16
  na CPU są wolne albo niestabilne.
- Potok wczytuj raz i generuj w pętli — wczytanie to ok. 5 s, generacja minuty.
- img2img: `StableDiffusionXLImg2ImgPipeline.from_single_file(…)` z tymi samymi argumentami.

## 3. Komponenty i checkpointy

### Przepis 5. Co jest w pliku `.safetensors` — bez wczytywania wag

```python
import math
from safetensors import safe_open
with safe_open('/danaco-nexus/danaco-programs/modele/obraz/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors', 'pt') as s:
    k = list(s.keys())
    print(len(k), s.get_slice(k[0]).get_dtype(), s.metadata())
    print(sum(math.prod(s.get_slice(x).get_shape()) for x in k) / 1e9, 'mld parametrów')
# 2526 tensorów, F16, metadane None, 3,47 mld parametrów — 2,7 s; prefiksy: model.diffusion_model (1680,
# UNet), conditioner.embedders (586, dwa enkodery CLIP), first_stage_model (VAE)
```

Zastosowania: rozpoznanie nieznanego pliku (UNet SDXL w formacie diffusers ma klucze `down_blocks.*`,
w jednym pliku oryginalnym `model.diffusion_model.*`, enkodery `conditioner.embedders.*`, VAE `first_stage_model.*`; FLUX `double_blocks.*`; VAE `encoder.*`/`decoder.*`),
szacunek pamięci (parametry × 4 B w float32: RealVisXL ≈ 13,9 GB — zgodne z 21 GB szczytu potoku), sprawdzenie typu przed decyzją, czy ładować. Serwer ma
125 GB RAM — wąskim gardłem jest czas CPU, nie pamięć.

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `OSError: We couldn't connect to 'https://huggingface.co'` przy `from_single_file` | brak lokalnej konfiguracji potoku | `config=…/references/sdxl-konfig`, `local_files_only=True` |
| zdublowane obiekty, cechy obiektu na sąsiednich przedmiotach | img2img z dużą siłą, za mały rozmiar | siła ≤ 0,5 albo maska; rozmiar ≥ 768 |
| obraz przesycony, „plastikowy” | CFG > 7 | CFG 4–6 |
| obiekt nie zmienia koloru w img2img | siła < 0,75 | większa siła albo maska/edycja poleceniem |
| `ModuleNotFoundError` mimo środowiska | interpreter bazowy | `python-obrazy` albo pełna ścieżka `…/srodowisko/bin/python` |
| proces zajmuje wszystkie rdzenie | domyślne wątki torch | `torch.set_num_threads(8)`, `OMP_NUM_THREADS=8`, `nice` |
| FLUX/Z-Image w diffusers „nie ma pliku” | na dysku tylko GGUF dla sd-cpp | `sd-cpp` |

## 5. Łączenie z innymi programami

Szkic `sd-cpp` (Z-Image 256 px) → wybór (SigLIP + oko) → finał fotorealistyczny RealVisXL (tu) albo
Z-Image 512–1024 w `sd-cpp` → `realesrgan` (powiększenie) → `rembg` (tło) → `magick`/`inkscape`
(tekst, logo) → `ffmpeg9`/`wideo-proceduralne` (ruch). Grafika dla klienta z modelu generatywnego:
sprawdź wymogi oznaczenia treści AI (`c2patool`).

## 6. Licencje

diffusers, transformers, accelerate — Apache-2.0; torch BSD. RealVisXL V5.0 — dostrojenie SDXL 1.0
(licencja CreativeML Open RAIL++-M, dopuszcza użycie komercyjne z ograniczeniami użycia); na dysku brak
karty modelu — przed płatną produkcją potwierdź warunki na stronie modelu. SigLIP — Apache-2.0.
Konfiguracja w `references/sdxl-konfig` to pliki JSON/tokenizery CLIP (MIT) bez wag.
