---
name: python-obrazy
description: "Środowisko Pythona python-obrazy (diffusers 0.40, torch 2.14 CPU, transformers 5.17, accelerate, safetensors) do generowania i przeróbki obrazów modelami SDXL w diffusers bez sieci: szkice SDXL-Turbo w 1–4 krokach (512 px w około 10 s), fotorealistyczny finał i img2img RealVisXL 5, ocena zgodności wariantów z opisem przez SigLIP oraz rozpoznanie plików safetensors bez wczytywania wag; gotowe skrypty do każdego z tych zadań. Sięgaj po ten skill przy zleceniach: szybkie szkice obrazu, kilka wariantów kompozycji, fotorealistyczne zdjęcie produktu z opisu, przerób zdjęcie w stronę opisu, który wariant pasuje do opisu, co jest w tym pliku safetensors, własny potok diffusers na CPU. Z-Image, FLUX.2 i Qwen-Image to sd-cpp, łańcuchy z ControlNet comfyui, tło rembg, powiększanie realesrgan."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, offline); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0045
  program: python-obrazy
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, diffusers 0.40.0"
---

# python-obrazy — diffusers na CPU: szkice, fotorealizm, ocena

`python-obrazy` uruchamia Pythona środowiska `obraz/python-obrazy/srodowisko` z bibliotekami do
modeli generatywnych obrazu. Pracuje offline (`HF_HUB_OFFLINE=1`): modele wskazujesz ścieżką
z `/danaco-nexus/danaco-programs/models`, nie nazwą z Hub.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-obrazy` → interpreter środowiska (Python 3.13.15) |
| biblioteki | diffusers 0.40.0, transformers 5.17.0, torch 2.14.0+cpu, accelerate 1.15.0, safetensors 0.8.0 |
| modele diffusers | `modele/obraz/sdxl-turbo` (potok fp16, 6,5 GB), `modele/obraz/sdxl-realvisxl-5` (jeden plik 6,94 GB) |
| ocena | `modele/ocena/siglip-so400m-patch14-384` |
| alias | `diffusers-cli` (np. `diffusers-cli env` — wersje do zgłoszenia błędu) |

## Kiedy python-obrazy, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szybkie szkice i warianty kompozycji, przeróbka w kilka sekund | `scripts/sdxl-turbo.py` (tu) |
| fotorealistyczne zdjęcie produktu lub wnętrza w jakości finalnej | `scripts/sdxl-realvis.py` (tu) |
| wybór wariantu najlepiej pasującego do opisu | `scripts/clipscore.py` (tu) i oglądanie |
| Z-Image, FLUX.2, Qwen-Image, czytelny napis, edycja poleceniem | `sd-cpp` (GGUF) |
| ControlNet, IP-Adapter, maski, łańcuchy wielu modeli | `comfyui`, `comfyui-mcp` |
| trening i dostrajanie skryptem | `accelerate` |
| tło, powiększanie, retusz | `rembg`, `realesrgan`, `iopaint`, `magick` |
| estetyka obrazu (HPS, ImageReward) | `python-ocena` |

## Przepisy

Generowanie zajmuje rdzenie: zawsze `nice` i `OMP_NUM_THREADS` najwyżej 8, jeden proces naraz.

### Szkice SDXL-Turbo

```bash przepis
# limit: 400
OMP_NUM_THREADS=8 python-obrazy "$SKILL_DIR/scripts/sdxl-turbo.py" "product photo of a red ceramic coffee mug on a wooden table, soft daylight" -n 2 -o szkice > turbo.log 2>&1
grep -c 'szkic_.*512x512' turbo.log
ls szkice
# oczekiwane: 2
# oczekiwane: szkic_1.png
```

Jeden krok 512×512 trwa około 10 s, wczytanie potoku do 21 s. Zasady (bez CFG, 1–4 kroki, rozmiar
512): `references/sdxl-turbo-drafts.md`.

### Przeróbka obrazu w stronę opisu i ocena SigLIP

```bash przepis
# limit: 600
# opcja-spoza-pomocy: --obraz — opcja skryptu paczki sdxl-turbo.py
# opcja-spoza-pomocy: --kroki — opcja skryptu paczki sdxl-turbo.py
# opcja-spoza-pomocy: --sila — opcja skryptu paczki sdxl-turbo.py
OMP_NUM_THREADS=8 python-obrazy "$SKILL_DIR/scripts/sdxl-turbo.py" "product photo of a red ceramic coffee mug on a wooden table, soft daylight" -o wej > a.log 2>&1
OMP_NUM_THREADS=8 python-obrazy "$SKILL_DIR/scripts/sdxl-turbo.py" "product photo of a red ceramic coffee mug on a marble table, soft daylight" --obraz wej/szkic_1.png --kroki 2 --sila 0.5 -o przer > b.log 2>&1
python-obrazy "$SKILL_DIR/scripts/clipscore.py" "red mug on a wooden table|a dog on grass" wej/szkic_1.png > ocena.txt 2>/dev/null
grep -o 'red mug on a wooden table: kos 0\.[0-9]*' ocena.txt
test -s przer/szkic_1.png && echo przerobka-gotowa
# oczekiwane: red mug on a wooden table: kos 0.
# oczekiwane: przerobka-gotowa
```

Siła 0,5 zmienia tło i światło, obiekt zostaje; kosinusy SigLIP czytaj tylko w porównaniu z opisami
alternatywnymi (`references/evaluation-and-checkpoints.md`).

### Co jest w pliku safetensors

```bash przepis
python-obrazy "$SKILL_DIR/scripts/safetensors-info.py" /danaco-nexus/danaco-programs/models/obraz/sdxl-turbo/vae/diffusion_pytorch_model.fp16.safetensors > info.txt
cat info.txt
# oczekiwane: tensorow 248
# oczekiwane: decoder.up_blocks
```

### Środowisko i biblioteki

```bash przepis
python-obrazy -c "import diffusers, transformers, torch; print(diffusers.__version__, transformers.__version__, torch.__version__)"
diffusers-cli env 2>/dev/null | grep -o 'Diffusers version: [0-9.]*'
# oczekiwane: 0.40.0 5.17.0 2.14.0+cpu
# oczekiwane: Diffusers version: 0.40.0
```

### Fotorealistyczny finał RealVisXL

```bash przepis-bez-uruchomienia
# powód: 768×768 przy 12 krokach to około 5,5 min i 21 GB RAM
OMP_NUM_THREADS=8 nice -n 19 timeout 1800 python-obrazy "$SKILL_DIR/scripts/sdxl-realvis.py" \
  "product photo of a white ceramic coffee mug on a wooden table, soft daylight" -n 2 -o warianty
```

Nastawy (DPM++ 2M Karras, 12 kroków, CFG 5, 768 px), img2img i własny kod:
`references/sdxl-realvis-photorealism.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `OSError: We couldn't connect to 'https://huggingface.co'` przy `from_single_file` | brak lokalnej konfiguracji potoku | `config=/danaco-nexus/danaco-programs/models/obraz/sdxl-turbo`, `local_files_only=True` |
| model wskazany nazwą z Hub się nie wczytuje | tryb offline | ścieżka z `/danaco-nexus/danaco-programs/models` |
| img2img Turbo nie zmienia obrazu | kroki × siła < 1 | `--kroki 2` przy sile 0,5 |
| obiekt nie zmienia koloru w img2img | siła za mała | siła ≥ 0,75 albo maska (`iopaint`, `comfyui`) |
| zdublowane obiekty, cechy obiektu na sąsiednich przedmiotach | img2img z dużą siłą | siła ≤ 0,5 albo maska |
| `ModuleNotFoundError` mimo środowiska | interpreter bazowy | polecenie `python-obrazy` |
| proces zajmuje wszystkie rdzenie | domyślne wątki torch | `OMP_NUM_THREADS=8`, `nice` |
| FLUX albo Z-Image „nie ma pliku” w diffusers | na dysku tylko GGUF | `sd-cpp` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/sdxl-turbo-drafts.md` | szkice i szybkie przeróbki: kroki, siła, rozmiar, droga do finału |
| `references/sdxl-realvis-photorealism.md` | finał fotorealistyczny, img2img, nastawy, własny kod potoku SDXL |
| `references/evaluation-and-checkpoints.md` | wybór wariantu SigLIP, rozpoznanie i szacunek pamięci pliku safetensors |
| `scripts/sdxl-turbo.py` | szkice tekst → obraz i przeróbki img2img SDXL-Turbo |
| `scripts/sdxl-realvis.py` | fotorealistyczny obraz albo img2img RealVisXL 5 |
| `scripts/clipscore.py` | zgodność obrazów z kilkoma opisami (SigLIP) |
| `scripts/safetensors-info.py` | zawartość i pamięć pliku safetensors bez wczytywania wag |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-obrazy` · danaco-id-0045 · plik `SKILL.md`
