---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/metryki-i-modele.md
temat: "Metryki pyiqa i modele zgodności z opisem w środowisku python-ocena: kierunki skal, koszty, HPSv2, CLIP, colour-science, kontrast, saliency"
---

# Metryki i modele środowiska

## Kiedy czytać ten plik

Gdy wybierasz metrykę do serii wariantów, potrzebujesz HPSv2, CLIP, różnicy barw ΔE albo kontrastu
planszy, planujesz pamięć i czas zestawu modeli albo interpretujesz rozbieżne wyniki.

## Metryki bez wzorca (pyiqa 0.1.16)

| Metryka | Charakter | Kierunek | Koszt (pierwsze użycie) |
|---|---|---|---|
| `niqe` | statystyczna naturalność | niżej lepiej | ok. 6 s, wagi 8 KB |
| `brisque` | zniekształcenia percepcyjne | niżej lepiej | jak wyżej |
| `musiq` | sieć, ogólna jakość | wyżej lepiej | ok. 17 s, 104 MB |
| `clipiqa` | jakość i estetyka bez opisu | wyżej lepiej (0–1) | ok. 23 s, 244 MB |
| `laion_aes` | estetyka (CLIP + głowica) | wyżej lepiej (1–10) | ok. 27 s, 890 MB |

Wagi trafiają do wspólnej pamięci `torch.hub` (`/danaco-nexus/danaco-cache/torch/hub/pyiqa`), są już
tam m.in. NIQE, BRISQUE, MUSIQ i LAION. Kierunek skali podaje `metryka.lower_better`. Na obrazie
zdegenerowanym (płaski gradient, jednolite bloki) NIQE rzuca `torch._C._LinAlgError` — licz na
prawdziwych obrazach. Stylizacja celowo obniża „naturalność” (NIQE, BRISQUE), MUSIQ karze ją mniej.

Zasada odsiewu: tanio (NIQE, BRISQUE) całą serię, drogie sieci tylko na finalistach; finalnie dwie
metryki różnego charakteru, a przy rozbieżności — decyzja człowieka.

## Zgodność obrazu z opisem

- **ImageReward** (`scripts/zgodnosc-z-opisem.py`): skala ok. −3…+3. Zdjęcie palmy: „a palm tree
  under blue sky” 0,57, „a red sports car” −2,28 (10.10.2026). Ładowanie ok. 40 s.
- **HPSv2.1**: `from hpsv2 import img_score; img_score.score(["obraz.png"], "a chair",
  cp="/danaco-nexus/danaco-programs/modele/ocena/hpsv2/HPS_v2.1_compressed.pt", hps_version="v2.1")` —
  „a chair” 0,24 wobec 0,04 dla błędnego opisu. Wymaga RGB: PNG z alfą daje `expected input … to have
  3 channels` — `Image.open(p).convert("RGB")`.
- **CLIP** (`clip.load('ViT-B/32', device='cpu')`, softmax po liście opisów): silna korekta kolorów
  potrafi go zmylić (przebarwiona kawa rozpoznana jako „a sports car”) — wynik orientacyjny.

Opisy zawsze po angielsku; `HF_HUB_OFFLINE=1` i jawne ścieżki wag z `/danaco-nexus/danaco-programs/modele/ocena/`.
Zestaw ImageReward, HPS i LAION naraz zajmuje ok. 12 GB RAM i 2 min — sprawdź `free -g`.

## Kolor i kontrast

```python
import colour, numpy as np
from PIL import Image
from skimage import color
print(colour.difference.delta_E([50, 2, 3], [50, 5, 7]))           # ΔE2000 dwóch kolorów Lab
lum = color.rgb2gray(np.array(Image.open('plansza.png').convert('RGB')) / 255)
print("RMS", lum.std(), "Michelson", (lum.max() - lum.min()) / (lum.max() + lum.min() + 1e-8))
```

ΔE poniżej ok. 1 jest niezauważalne, 2–3 zauważalne przy zestawieniu, wyżej wyraźne — kryterium „czy to
jeszcze kolor marki”. Kontrast planszy łącz z symulacją daltonizmu: dobry dla typowego widzenia może
zniknąć po deuteranopii.

## Mapa uwagi (UNISAL)

`run.py predictions_from_folder --folder_path KATALOG --is_video False` czyta `KATALOG/images`, pisze
mapy w skali szarości do `KATALOG/saliency` (te same nazwy, wymiary wejścia), ok. 4 s. Mapa pokazuje,
gdzie pada wzrok w pierwszej sekundzie (kontrast, twarze, tekst) — test kompozycji banera: czy gorące
punkty leżą na nagłówku i przycisku. Nałożenie: `magick obraz.png mapa.png -compose multiply -composite`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/metryki-i-modele.md`
