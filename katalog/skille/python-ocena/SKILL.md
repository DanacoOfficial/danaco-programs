---
name: python-ocena
description: "Python 3.12 ze środowiskiem do mierzalnej oceny grafiki na CPU: metryki jakości bez wzorca pyiqa (NIQE, BRISQUE, MUSIQ, CLIP-IQA, LAION), zgodność obrazu z opisem (ImageReward, HPSv2.1, CLIP), symulacja daltonizmu (daltonlens), różnice barw i kontrast (colour-science, scikit-image) oraz mapa uwagi widza UNISAL. Używaj zawsze, gdy pada „wybierz najlepszy wariant grafiki z AI”, „oceń jakość obrazu liczbami”, „czy obraz zgadza się z opisem”, „czy wzrok trafia w nagłówek i przycisk”, „jak plansza wygląda dla daltonisty”, „czy kolor mieści się w tolerancji marki”. Szybki ranking estetyki katalogu bez kodu daje ocena-estetyki, różnicę względem wzorca po kompresji ssimulacra2 i butteraugli, generowanie obrazów sd-cpp i comfyui."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0985
  program: python-ocena
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Python 3.12, pyiqa 0.1.16, torch 2.14.0+cpu"
---

# python-ocena — liczbowa ocena grafiki

Metryki zawężają wybór i wyłapują regresje, ale żadna pojedyncza liczba nie zastępuje oka: finalnie
porównuj dwie metryki różnego charakteru i przy rozbieżności pokaż warianty człowiekowi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-ocena` → `/danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python` (skrypt uruchamiający, nie dowiązanie) |
| pakiety | pyiqa 0.1.16, torch 2.14.0+cpu, ImageReward, hpsv2, clip, daltonlens, colour 0.4.7, scikit-image, Pillow, numpy |
| wagi modeli | `/danaco-nexus/danaco-programs/modele/ocena/` (imagereward, hpsv2, clip-vit-l-14, laion-aesthetic, siglip); pyiqa — `/danaco-nexus/danaco-cache/torch/hub/pyiqa` |
| mapa uwagi | `/danaco-nexus/danaco-programs/obraz/unisal/program/run.py` (wagi w `training_runs/pretrained_unisal`) |
| zasady | zawsze `device='cpu'`, opisy po angielsku, `HF_HUB_OFFLINE=1`, `OMP_NUM_THREADS=4`, jedna metryka na wiele obrazów w jednym procesie |

| Zadanie | Program |
|---|---|
| metryki pyiqa, zgodność z opisem, daltonizm, ΔE, mapa uwagi | `python-ocena` |
| ranking estetyki katalogu jednym poleceniem | `ocena-estetyki` |
| jakość po kompresji względem wzorca | `ssimulacra2`, `butteraugli` |
| generowanie wariantów | `sd-cpp`, `comfyui` |
| retusz i edycja | `gimp`, `magick` |

## Przepisy

### Przepis 1. Środowisko

```bash przepis
python-ocena -c "import pyiqa, torch, ImageReward, hpsv2, clip, daltonlens, colour; print(pyiqa.__version__, torch.__version__)"
# oczekiwane: 0.1.16 2.14.0+cpu
```

### Przepis 2. NIQE i BRISQUE: zdjęcie kontra rozmyte

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 384x ostre.png
magick ostre.png -blur 0x4 rozmyte.png
OMP_NUM_THREADS=4 python-ocena "$SKILL_DIR/scripts/metryki.py" --metryki niqe,brisque ostre.png rozmyte.png 2> kierunki.txt
cat kierunki.txt
# oczekiwane: ostre.png	9.01	30.32
# oczekiwane: rozmyte.png	14.34	95.33
# oczekiwane: # niqe: niżej lepiej
```

Obie metryki statystyczne zgodnie ukarały rozmycie. Skrypt ładuje każdą metrykę raz na całą listę
obrazów; `--metryki musiq,clipiqa,laion_aes` dla droższych sieci na finalistach.

### Przepis 3. Zgodność z opisem (ImageReward, offline)

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 384x palma.png
OMP_NUM_THREADS=4 python-ocena "$SKILL_DIR/scripts/zgodnosc-z-opisem.py" "a palm tree under blue sky" palma.png 2> log1.txt
OMP_NUM_THREADS=4 python-ocena "$SKILL_DIR/scripts/zgodnosc-z-opisem.py" "a red sports car" palma.png 2> log2.txt
# oczekiwane: palma.png	0.57
# oczekiwane: palma.png	-2.28
```

Trafny opis dostaje wynik dodatni, nietrafny — wyraźnie ujemny: tak sprawdzisz, czy generator dał to,
co zamówiono. Opis zawsze po angielsku.

### Przepis 4. Daltonizm: czerwień i zieleń stają się nieodróżnialne

```bash przepis
magick -size 300x100 xc:'#d62728' -fill '#2ca02c' -draw 'rectangle 150,0 300,100' plansza.png
python-ocena "$SKILL_DIR/scripts/daltonizm.py" plansza.png sym
for f in plansza.png sym_DEUTAN.png; do magick "$f" -format "$f różnica R=%[fx:round(abs(p{75,50}.r-p{225,50}.r)*255)]\n" info:; done
# oczekiwane: sym_DEUTAN.png
# oczekiwane: plansza.png różnica R=170
# oczekiwane: sym_DEUTAN.png różnica R=12
```

Po symulacji deuteranopii czerwone i zielone pole prawie się zlewają — wykres kodujący informację
samym kolorem jest dla ok. 8% mężczyzn nieczytelny; dodaj etykiety, wzory albo inny kontrast jasności.

### Przepis 5. Mapa uwagi widza (UNISAL)

```bash przepis
# limit: 300
mkdir -p baner/images
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 384x baner/images/baner.png
OMP_NUM_THREADS=4 python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path baner --is_video False > unisal.log 2>&1
vipsheader baner/saliency/baner.png
# oczekiwane: baner/saliency/baner.png: 384x256 uchar, 1 band
```

UNISAL czyta tylko z `KATALOG/images` i pisze do `KATALOG/saliency`; inny układ daje pusty wynik.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd `cuda` albo cichy zły wynik | brak `device='cpu'` | `pyiqa.create_metric(…, device='cpu')` |
| `torch._C._LinAlgError` w NIQE | obraz zdegenerowany | metryka na prawdziwym obrazie |
| HPSv2 `expected … 3 channels` | PNG z alfą | `convert("RGB")` |
| próba pobrania wag | domyślne ścieżki bibliotek | jawne ścieżki z `modele/ocena`, `HF_HUB_OFFLINE=1` |
| CLIP myli treść | polski opis, silna korekta koloru | opis po angielsku, wynik orientacyjny |
| brak RAM | ImageReward, HPS i LAION naraz (12 GB) | jeden model naraz, `free -g` |
| bardzo długo przy wsadzie | osobny proces na obraz | jedna metryka, pętla w jednym procesie |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/metryki.py` | metryki pyiqa dla listy obrazów z kierunkiem skali, wynik TSV (ranking, odsiew serii) |
| `scripts/zgodnosc-z-opisem.py` | ImageReward offline: czy obrazy przedstawiają zamówioną treść |
| `scripts/daltonizm.py` | symulacja protanopii, deuteranopii i tritanopii do plików PNG |
| `references/metryki-i-modele.md` | dobór metryki i koszt, HPSv2, CLIP, ΔE i kontrast planszy, interpretacja mapy uwagi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `SKILL.md`
