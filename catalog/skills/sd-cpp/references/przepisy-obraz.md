---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/przepisy-obraz.md
temat: "Sprawdzone przepisy obrazu: 256 i 512 px, serie, ziarno, metadane, img2img, FLUX.2 klein, ESRGAN, prompt po polsku, konwersja wag"
---

# Przepisy obrazu krok po kroku

## Kiedy czytać ten plik

Czytaj, gdy generujesz obraz z opisu i chcesz sprawdzonych wywołań z pomiarami czasu i pamięci, odtworzyć wariant z metadanych, przerobić obraz (img2img) albo porównać modele.

## Przepisy krok po kroku

Numeracja przepisów jest wspólna dla całej paczki: 1–8 i 11–12 w tym pliku, 13–14b w
`edycja-i-wideo.md`, 15–16 w `tla-i-kompozycja.md`; przepisy serwera HTTP (dawne 9–10) opisuje skill
`sd-cpp-serwer`.

Wspólne zmienne (Z-Image-Turbo):

```bash
. /danaco-nexus/danaco-programs/catalog/paths.sh
M=/danaco-nexus/danaco-programs/models/obraz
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
$N sd-cpp -M upscale --upscale-model /danaco-nexus/danaco-programs/models/esrgan/RealESRGAN_x4plus.pth -i rower256.png -o rower_x4.png
realesrgan -i rower256.png -o rower_x4_ncnn.png -m /danaco-nexus/danaco-programs/images/realesrgan/program/models -n realesrgan-x4plus
magick compare -metric PSNR rower_x4.png rower_x4_ncnn.png null:
```

Wynik: sd-cpp potrzebował 32,1 s i 0,5 GB RAM (256 → 1024 px, 3,49 s na kafel), a `realesrgan` 23,5 s
i 2,2 GB. PSNR między wynikami to 41,3 dB, czyli praktycznie ten sam obraz. Do samego powiększania
używaj więc `realesrgan`. `-M upscale` przydaje się w skryptach, które już korzystają z sd-cpp.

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
w projekcie albo w `/danaco-nexus/danaco-cache/accounts/$USER/`. Tę samą kwantyzację można zrobić w locie przez
`--type q8_0` przy generowaniu, ale wtedy koszt wraca przy każdym ładowaniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/przepisy-obraz.md`
