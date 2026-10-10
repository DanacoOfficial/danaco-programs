---
name: sd-cpp
description: "Generuje i edytuje obrazy na CPU modelami najwyższej jakości przez stable-diffusion.cpp: Z-Image-Turbo (domyślny, szybki), FLUX.2 klein, Qwen-Image 2512 z Lightning (napisy i złożone sceny), Chroma1-HD, SDXL RealVisXL; edycja poleceniem -r, img2img, --hires, ESRGAN, krótkie wideo Wan 2.2. Paczka uczy pracy od koncepcji: kierunki o różnych ideach, prompt z kadrem i wolnym miejscem na tekst, seria wariantów z planszą, pętla wzroku i pomiaru (spokój tła, estetyka), wybór i finał. Używaj zawsze, gdy pada: wygeneruj obraz, baner, tło strony, okładka, ilustracja, moodboard, warianty grafiki, obraz z opisu, stable diffusion, FLUX, Qwen-Image, jakim ziarnem powstał obraz. Grafy z ControlNet to comfyui, API HTTP to sd-cpp-serwer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, 10–24 GB RAM na proces); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0047
  program: sd-cpp
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "master-908-88411ef"
---

# sd-cpp — obraz z opisu na CPU, od koncepcji do wyboru

`sd-cpp` to `sd-cli` ze stable-diffusion.cpp: silnik modeli dyfuzyjnych w C++, bez Pythona i GPU. Daje to, czego agent nie narysuje z głowy: fotograficzny
obraz z światłem, fakturą i głębią. Ale model nie ma pomysłu. Wynik jest tak dobry, jak idea, którą mu dasz, i tak dobry, jak ocena, którą zrobisz po generowaniu.
Ta paczka uczy całej pętli: koncepcja, prompt, warianty, ocena, wybór, finał. Samo uruchomienie programu to najmniejsza część pracy.

## Jak myśleć o zadaniu

1. **Idea przed promptem.** Prompt „honey jar, professional photo, high quality” daje poprawny słoik bez myśli. Prompt z ideą („miód to lato zamknięte w słoiku”: słoik
   świecący w oknie, plama światła na ścianie, gładka ściana na nagłówek) daje obraz, który mówi to, co marka. Dowód na planszy w `references/przyklady-pasieka.md`.
2. **Warianty różnią się ideą, nie filtrem.** Cztery kierunki × dwa ziarna na planszy; wybierasz „która idea”, nie „który ładniejszy”.
3. **Oko decyduje, miara uzupełnia.** Każdy obraz otwierasz narzędziem Read. Skrypt liczy to, czego nie widać w serii: miejsce na tekst, uszkodzenia, estetykę.
4. **Model dobierasz do zadania.** Szybki na szkice, mocny na finał z napisem lub wieloma elementami (`references/modele.md`).
5. **Napis klienta dokładasz poza generatorem.** Obraz robi nastrój, `magick` robi tekst.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/sd-cpp` → `obraz/sd-cpp/program/src/build/bin/sd-cli`, wersja `master-908-88411ef` |
| procesor | AMD Ryzen 9 9950X, 16 rdzeni fizycznych, 32 wątki, AVX-512; GPU brak (log `auto-fit: no GPU devices` to informacja) |
| modele | `/danaco-nexus/danaco-programs/modele/obraz` i `…/wideo`, tylko do odczytu; komplety plików: `scripts/zestawy.sh` |
| czasy | zależą od obciążenia serwera; tabela pomiarów: `references/modele.md` |
| domyślne pułapki | `-o ./output.png`, ziarno 42, CFG 7, 20 kroków: zawsze podawaj własne |

## Kiedy sd-cpp, a kiedy inny program

| Zadanie | Program |
|---|---|
| obraz z opisu, seria wariantów, img2img, Qwen-Image, FLUX.2, SDXL, `--hires`, LoRA, odczyt receptury z PNG | `sd-cpp` |
| ControlNet, IP-Adapter, maski rysowane grafem, kilka modeli w jednym łańcuchu | `comfyui`, `comfyui-mcp` |
| API HTTP z modelem trzymanym w pamięci | `sd-cpp-serwer` |
| edycja zdjęcia gotowym poleceniem | `flux-kontext` |
| szkice SDXL-Turbo w kilkanaście sekund | `python-obrazy` |
| czytelny napis, logo | napis `magick` albo `inkscape`, logo przestrzenne `logo3d` |
| samo powiększanie wielu plików | `realesrgan` |
| ocena wariantów | `ocena-estetyki`, `python-ocena` |

Podział z `comfyui` opisuje `references/przeplyw-pracy.md`: zadanie w jednym zdaniu „opis na obraz” to sd-cpp, zadanie „według tego szkicu, w tej masce” to comfyui.

## Przepływ pracy (skrót)

1. **Koncepcja** (`references/koncepcja-obrazu.md`): rdzeń zdanie, cztery kierunki o różnych ideach, test, banały branży do ominięcia.
2. **Prompt** (`references/prompty.md`): podmiot, światło, kadr, wolna przestrzeń, paleta, medium. Piszesz plik `kierunki.tsv` (wzór: `assets/kierunki-wzor.tsv`).
3. **Szkice**: `bash "$SKILL_DIR/scripts/seria-wariantow.sh" kierunki.tsv --model z-image --ziarna 1,2` daje obrazy, `receptury.tsv` i `plansza.png`.
4. **Wzrok**: otwierasz planszę i każdy obraz narzędziem Read, odpowiadasz na listę pytań (`references/ocena-i-wybor.md`).
5. **Pomiar**: `bash "$SKILL_DIR/scripts/ocena-wariantow.sh" katalog/` pokazuje uszkodzenia, spokój lewego i prawego pasa i estetykę.
6. **Wybór i dopracowanie**: jedna zmiana na próbę, to samo ziarno; dwie próby bez poprawy to znak, że problem jest w koncepcji.
7. **Finał**: model docelowy albo `--hires`, ponowne oglądanie; karta koncepcji (`assets/karta-koncepcji.yaml`) i receptury do klienta.

Budżet czasu i decyzje na etapach: `references/przeplyw-pracy.md`.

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
# limit: 600
. "$SKILL_DIR/scripts/zestawy.sh"
sd-cpp $Z_IMAGE -p "minimalist logo of a blue sphere on black background, studio lighting" \
  --cfg-scale 1 --steps 4 -W 256 -H 256 --seed 42 --diffusion-fa -t 8 -o kula.png > gen.log 2>&1
bash "$SKILL_DIR/scripts/parametry-png.sh" kula.png
# oczekiwane: ziarno 42 rozmiar 256x256 kroki 4 cfg 1.0 model z_image_turbo-Q8_0.gguf
# oczekiwane: opis: minimalist logo of a blue sphere
```

### Plan serii wariantów bez generowania

```bash przepis
cp "$SKILL_DIR/assets/kierunki-wzor.tsv" kierunki.tsv
bash "$SKILL_DIR/scripts/seria-wariantow.sh" kierunki.tsv --model flux2 --ziarna 1,2 --sucho --katalog proba
bash "$SKILL_DIR/scripts/seria-wariantow.sh" kierunki.tsv --model nie-ma > blad.txt 2>&1 || echo "kod=$?"
# oczekiwane: plan: model flux2, 512 x 288, kroki 4, ziarna 1,2
# oczekiwane: lato_w_sloiku ziarno 2
# oczekiwane: kod=2
```

### Pomiar wariantów: miejsce na nagłówek

```bash przepis
magick -size 512x288 gradient:'#f3e3c3'-'#e8cfa0' gladkie.png
magick -size 512x288 xc:gray50 -seed 1 +noise Random -attenuate 0.5 zajete.png
bash "$SKILL_DIR/scripts/ocena-wariantow.sh" gladkie.png zajete.png --bez-estetyki > tabela.txt
awk 'NR>1 {print $1, ($7 < 1.5 ? "gladkie" : "zajete")}' tabela.txt
# oczekiwane: gladkie.png gladkie
# oczekiwane: zajete.png zajete
```

### img2img: zmiana koloru z zachowaniem kompozycji

```bash przepis
# limit: 900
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
# limit: 900
. "$SKILL_DIR/scripts/zestawy.sh"
magick -size 256x256 gradient:'#1f4fd8'-'#f2f2f2' male.png
sd-cpp -M upscale --upscale-model "$ESRGAN_X4" -i male.png -t 8 -o duze.png > up.log 2>&1
python3 -c 'import struct; d = open("duze.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
sd-cpp -M convert -m "$M/vae-flux/split_files/vae/ae.safetensors" -o ae-f16.gguf --type f16 > conv.log 2>&1
python3 -c 'import os; print("MB", round(os.path.getsize("ae-f16.gguf") / 1e6))'
# oczekiwane: png 1024 1024
# oczekiwane: MB 168
```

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
| wolno i przepalony obraz z modelem destylowanym | domyślne CFG 7 i 20 kroków | `--cfg-scale 1 --steps 4` |
| nadpisany `output.png` w bieżącym katalogu | domyślne `-o` | zawsze `-o` z katalogiem projektu |
| `unknown argument` i cała pomoc | literówka w opcji (`--clip-l` zamiast `--clip_l`) | `grep` w `sd-cpp --help` |
| proces zabity, brak pamięci | kilka procesów dyfuzyjnych naraz | jeden naraz, `free -g` |
| `-t 32` wolniejsze niż `-t 16` | wątki SMT | `-t 16` albo `-t 8` |
| wideo to kolorowy szum | rozdzielczość poniżej 640 px | `references/edycja-i-wideo.md` |
| ten sam prompt i ziarno w innym rozmiarze daje inną scenę | kompozycja zależy od rozmiaru | powiększaj wybrany szkic, nie generuj od nowa |

Pełna tabela błędów i wydajność: `references/wydajnosc-i-bledy.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/koncepcja-obrazu.md` | zawsze przed obrazem, który ma coś znaczyć: rdzeń, kierunki, test, banały branż |
| `references/przeplyw-pracy.md` | planowanie zadania: etapy, budżet czasu, decyzje, sd-cpp czy comfyui |
| `references/prompty.md` | pisanie promptu: struktura sceny, kadr, różnice między modelami, napisy, negatywy |
| `references/ocena-i-wybor.md` | po serii: pętla wzroku, lista pytań, miary i progi, wybór, przejście do finału |
| `references/bledy-typowe-agenta.md` | przed pierwszym generowaniem i po nieudanej serii |
| `references/przyklady-pasieka.md` | rozpracowany brief od koncepcji do finału z planszami i wynikami modeli |
| `references/modele.md` | wybór modelu, komplety plików, czasy, jakość, wycofane modele |
| `references/powiekszanie.md` | `--hires`, ESRGAN, img2img: jak powiększyć wybrany szkic i co każda droga daje |
| `references/opcje.md` | opcje spoza przepisów: LoRA, kafelkowanie VAE, cache, inpainting, kody wyjścia |
| `references/przepisy-obraz.md` | sprawdzone wywołania z pomiarami: 512 px, serie `-b`, metadane, FLUX.2, ESRGAN, konwersja |
| `references/edycja-i-wideo.md` | edycja poleceniem (Kontext, Qwen-Image-Edit) i wideo Wan 2.2, odesłanie do FastWan |
| `references/tla-i-kompozycja.md` | tła produktowe, kompozycja z `logo3d`, łączenie z `magick`, `rembg`, `ffmpeg` |
| `references/wydajnosc-i-bledy.md` | czas, wątki, pamięć, błędy, lista kontrolna, ścieżka nauki |
| `scripts/seria-wariantow.sh` | seria szkiców z pliku kierunków: receptury i plansza |
| `scripts/ocena-wariantow.sh` | pomiar serii: uszkodzenia, spokój pasów pod tekst, estetyka |
| `scripts/zestawy.sh` | komplety plików modeli jako zmienne (`$Z_IMAGE`, `$FLUX2_KLEIN`, `$QWEN_IMAGE`, `$SDXL_REALVIS`, `$CHROMA`, `$KONTEXT`, `$WAN22`, `$ESRGAN_X4`) |
| `scripts/parametry-png.sh` | ziarno, rozmiar, kroki, CFG, model i opis zapisane w PNG |
| `assets/kierunki-wzor.tsv` | wzór pliku czterech kierunków (brief pasieki), punkt startu dla `seria-wariantow.sh` |
| `assets/karta-koncepcji.yaml` | karta koncepcji do wypełnienia przed finałem i przekazania klientowi |
| `assets/przyklady/plansza-szkicow-z-image.jpg` | porównanie z własną planszą: cztery kierunki w dwóch ziarnach, Z-Image-Turbo |
| `assets/przyklady/bez-koncepcji-i-z-idea.jpg` | dowód wartości koncepcji: ten sam model, brief bez idei i z ideą |
| `assets/przyklady/trzy-modele-slik.jpg` | wybór modelu: Z-Image-Turbo, FLUX.2 klein i Qwen-Image na jednym promptcie |
| `assets/przyklady/napis-w-scenie.jpg` | decyzja o napisie w obrazie: szyld wygenerowany w dwóch modelach |
| `assets/przyklady/esrgan-i-lanczos.jpg` | decyzja o powiększaniu: wycinek ESRGAN obok Lanczosa |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `SKILL.md`
