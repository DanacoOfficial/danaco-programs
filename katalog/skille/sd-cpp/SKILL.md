---
name: sd-cpp
description: "stable-diffusion.cpp (sd-cpp, master-908) generuje obrazy z opisu na CPU bez GPU z modeli GGUF: Z-Image-Turbo (domyślny, 256 px w kilkadziesiąt sekund), FLUX.2 klein, Chroma1-HD, Qwen-Image, SDXL; serie wariantów, img2img, edycja zdjęcia poleceniem (FLUX.1 Kontext, Qwen-Image-Edit), krótkie wideo Wan 2.2, powiększanie ESRGAN, odczyt parametrów z PNG i konwersja wag do GGUF. Paczka ma zestawy plików modeli do wczytania jedną linią i skrypt odczytu parametrów obrazu. Sięgaj po ten skill, gdy pada: wygeneruj obraz, obraz z opisu, warianty grafiki, tło produktowe, img2img, lokalny generator obrazów, stable diffusion, jakim ziarnem powstał ten obraz, krótkie wideo z opisu. Serwer HTTP z API to sd-cpp-serwer, edycja zdjęcia jednym poleceniem flux-kontext, grafy z ControlNet comfyui, szkice SDXL w sekundach python-obrazy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, 10–24 GB RAM na proces); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0047
  program: sd-cpp
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "master-908-88411ef"
---

# sd-cpp — obraz i wideo z opisu na CPU

`sd-cpp` to `sd-cli` ze stable-diffusion.cpp: silnik modeli dyfuzyjnych w C++ (ggml), bez Pythona
i GPU, czytający wagi GGUF i safetensors. Jedno wywołanie = jeden krok pracy (obraz, seria,
img2img, powiększenie, konwersja). Ten plik jest mapą; szczegóły w `references/`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/sd-cpp` → `obraz/sd-cpp/program/src/build/bin/sd-cli` |
| wersja | `stable-diffusion.cpp version master-908-88411ef` (pierwszy wiersz `--help`) |
| procesor | AMD Ryzen 9 9950X, 16 rdzeni, 32 wątki, AVX-512; GPU brak (log `auto-fit: no GPU devices` to informacja) |
| modele | `/danaco-nexus/danaco-programs/modele/obraz` i `…/wideo`, tylko do odczytu; zestawy plików: `scripts/zestawy.sh` |
| czasy (Z-Image, 4 kroki, `-t 8`, serwer obciążony) | 256 px 50 s, img2img 256 px 41 s, ESRGAN 256 → 1024 px 61 s |
| domyślne pułapki | `-o ./output.png`, ziarno 42, CFG 7, 20 kroków — zawsze podawaj własne |

## Kiedy sd-cpp, a kiedy inny program

| Zadanie | Program |
|---|---|
| obraz z opisu jednym poleceniem, serie, img2img | `sd-cpp` |
| API HTTP (OpenAI, AUTOMATIC1111) z modelem trzymanym w pamięci | `sd-cpp-serwer` |
| edycja zdjęcia poleceniem z gotowym zestawem | `flux-kontext` |
| grafy: ControlNet, IP-Adapter, maski, łańcuchy modeli | `comfyui`, `comfyui-mcp` |
| szkice SDXL-Turbo w 10 s, fotorealizm RealVisXL w Pythonie | `python-obrazy` |
| czytelny napis, logo | tło z sd-cpp, napis `magick` lub `inkscape`, logo `logo3d` |
| samo powiększanie wielu plików | `realesrgan` (szybszy od `-M upscale`) |

## Model mentalny

1. Każda architektura ma własny komplet plików (dyfuzja, enkoder tekstu, VAE) — bierz go z
   `scripts/zestawy.sh`, nie składaj z pamięci (`references/modele.md`).
2. Modele turbo (Z-Image, FLUX.2 klein) wymagają `--cfg-scale 1 --steps 4`; domyślne CFG 7 podwaja
   pracę na krok i psuje obraz.
3. Najpierw 256 px, potem rozdzielczość docelowa tym samym ziarnem; czas rośnie szybciej niż liczba
   pikseli.
4. Parametry każdego obrazu są w jego PNG (`scripts/parametry-png.sh`) — wariant da się odtworzyć.
5. Jeden ciężki proces naraz, `nice`, `timeout`, `-t 8` na współdzielonym serwerze.

## Przepisy

Każdy przepis wczytuje zestawy: `. "$SKILL_DIR/scripts/zestawy.sh"`.

### Wersja i kody błędów

```bash przepis
sd-cpp --help > pomoc.txt 2>&1; head -1 pomoc.txt
sd-cpp --diffusion-model /nie/ma/model.gguf -p test > blad.txt 2>&1 || echo "kod=$?"
grep -o -m1 'cannot inspect model source' blad.txt
# oczekiwane: stable-diffusion.cpp version master-908-88411ef
# oczekiwane: kod=1
# oczekiwane: cannot inspect model source
```

### Obraz 256 px z Z-Image-Turbo i jego parametry

```bash przepis
# limit: 400
. "$SKILL_DIR/scripts/zestawy.sh"
sd-cpp $Z_IMAGE -p "minimalist logo of a blue sphere on black background, studio lighting" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 42 --diffusion-fa -t 8 -o kula.png > gen.log 2>&1
bash "$SKILL_DIR/scripts/parametry-png.sh" kula.png
# oczekiwane: ziarno 42 rozmiar 256x256 kroki 4 cfg 1.0 model z_image_turbo-Q8_0.gguf
# oczekiwane: opis: minimalist logo of a blue sphere
```

### img2img: zmiana koloru z zachowaniem kompozycji

```bash przepis
# limit: 600
. "$SKILL_DIR/scripts/zestawy.sh"
sd-cpp $Z_IMAGE -p "a blue ceramic mug on a wooden table, photo" --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 7 --diffusion-fa -t 8 -o wejscie.png > a.log 2>&1
sd-cpp $Z_IMAGE -i wejscie.png --strength 0.6 -p "a red ceramic mug on a wooden table, photo" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 7 --diffusion-fa -t 8 -o czerwony.png > b.log 2>&1
grep -o 'target t_enc is [0-9]* steps' b.log
test -s czerwony.png && echo przerobka-gotowa
# oczekiwane: target t_enc is 2 steps
# oczekiwane: przerobka-gotowa
```

`--strength 0.6` wykonuje 2 z 4 kroków: kadr zostaje, zmienia się treść opisana w poleceniu.

### Powiększenie ESRGAN i konwersja wag

```bash przepis
# limit: 400
. "$SKILL_DIR/scripts/zestawy.sh"
magick -size 256x256 gradient:'#1f4fd8'-'#f2f2f2' male.png
sd-cpp -M upscale --upscale-model "$ESRGAN_X4" -i male.png -t 8 -o duze.png > up.log 2>&1
python3 -c 'import struct; d = open("duze.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
sd-cpp -M convert -m "$M/vae-flux/split_files/vae/ae.safetensors" -o ae-f16.gguf --type f16 > conv.log 2>&1
python3 -c 'import os; print("MB", round(os.path.getsize("ae-f16.gguf") / 1e6))'
# oczekiwane: png 1024 1024
# oczekiwane: MB 168
```

Pełne przepisy z pomiarami (512 px, serie `-b`, losowe ziarno, FLUX.2 klein, prompt po polsku):
`references/przepisy-obraz.md`.

### Wideo i edycja poleceniem

```bash przepis-bez-uruchomienia
# powód: Wan 2.2 w 640×352 to około 9 min i 23 GB RAM, edycja Kontext 512 px około 4 min
. "$SKILL_DIR/scripts/zestawy.sh"
sd-cpp -M vid_gen $WAN22 -p "a cat walking slowly on green grass" --cfg-scale 6.0 -W 640 -H 352 --video-frames 9 --flow-shift 3.0 --steps 20 --diffusion-fa -t 8 -o kot.webm
sd-cpp $KONTEXT -r zdjecie.png -p "make the man wear a red cap, keep everything else unchanged" --cfg-scale 1.0 --guidance 2.5 --steps 8 --diffusion-fa -t 8 -o edycja.png
```

Szczegóły, czasy i Qwen-Image-Edit: `references/edycja-i-wideo.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każde uruchomienie daje ten sam obraz | domyślne ziarno 42 | `-s -1` albo różne `--seed` |
| wolno i przepalony obraz z modelem turbo | domyślne CFG 7 i 20 kroków | `--cfg-scale 1 --steps 4` |
| nadpisany `output.png` w bieżącym katalogu | domyślne `-o` | zawsze `-o` z katalogiem projektu |
| `unknown argument` i cała pomoc | literówka w opcji (`--clip-l` zamiast `--clip_l`) | `grep` w `sd-cpp --help` |
| proces zabity, brak pamięci | kilka procesów dyfuzyjnych naraz | jeden naraz, `free -g` |
| `-t 32` dwa razy wolniej niż domyślnie | wątki SMT | domyślne 16 albo `-t 8` |
| wideo to kolorowy szum | rozdzielczość poniżej 640 px | `references/edycja-i-wideo.md`, szybciej `fastwan` |

Pełna tabela błędów, wydajność i lista kontrolna: `references/wydajnosc-i-bledy.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/modele.md` | wybór modelu i jego kompletu plików, stan sprawdzenia, modele wycofane, porównanie |
| `references/opcje.md` | pełny przegląd opcji, tryby, wartości domyślne, kody wyjścia, pliki tymczasowe |
| `references/przepisy-obraz.md` | przepisy 1–8 i 11–12 z pomiarami: 512 px, serie, metadane, FLUX.2, ESRGAN, konwersja |
| `references/edycja-i-wideo.md` | edycja poleceniem (Kontext, Qwen-Image-Edit) i wideo Wan 2.2, FastWan |
| `references/tla-i-kompozycja.md` | tła produktowe, kompozycja z logo3d, łączenie z magick, rembg, realesrgan, ffmpeg |
| `references/wydajnosc-i-bledy.md` | czas, wątki, pamięć, typowe błędy, lista kontrolna, ścieżka nauki |
| `scripts/zestawy.sh` | komplety plików modeli jako zmienne (`$Z_IMAGE`, `$FLUX2_KLEIN`, `$CHROMA`, `$KONTEXT`, `$WAN22`, `$ESRGAN_X4`) |
| `scripts/parametry-png.sh` | ziarno, rozmiar, kroki, CFG, model i opis zapisane w PNG |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `SKILL.md`
