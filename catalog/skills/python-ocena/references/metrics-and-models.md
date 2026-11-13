---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/metrics-and-models.md
temat: "Metryki pyiqa, modele zgodności z opisem i estetyki w środowisku python-ocena: kierunki skal, koszt, API w Pythonie, pamięć, co mierzy która miara"
---
# Metryki i modele środowiska

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własny kod oceny w Pythonie, planujesz pamięć i czas zestawu modeli albo wybierasz miarę do zadania, którego nie pokrywa żaden skrypt paczki. Progi dla miar
są w `references/progi.md`, a ich pomiar w `references/kalibracja.md`.

## Co mierzy która miara

| Miara | Charakter | Kierunek | Wykrywa dobrze (AUC na pogorszeniach zdjęć) | Wykrywa słabo |
|---|---|---|---|---|
| `niqe` | statystyczna naturalność | niżej lepiej | rozmycie, szum, powiększenie (0,96–0,99) | płaski kontrast (0,65); karze też grain i gładkie gradienty obrazów z generatora |
| `brisque` | zniekształcenia percepcyjne | niżej lepiej | rozmycie, powiększenie, JPEG (0,96–0,98) | płaski kontrast (0,61) |
| `musiq` | sieć, ogólna jakość | wyżej lepiej | rozmycie, powiększenie (1,00), JPEG i szum (0,95) | płaski kontrast (0,62) |
| `clipiqa` | jakość i estetyka bez opisu | wyżej lepiej (0–1) | JPEG (0,99), rozmycie i powiększenie (0,96–0,98) | szum (0,90) |
| `laion_aes` | estetyka (CLIP i głowica) | wyżej lepiej (1–10) | rozmycie 5 px (0,99) | szum (0,76), rozmycie 2 px (0,92) |
| `v25` (`ocena-estetyki`) | estetyka (SigLIP) | wyżej lepiej (1–10) | szum (0,98), JPEG i rozmycie 5 px (0,96) | płaski kontrast (0,72), rozmycie 2 px (0,78) |

Płaski kontrast (obraz bez głębi tonalnej) wychwytuje rozstęp jasności (`ocena-obrazu.py`, kolumna `rozstep`), nie sieci.

## Koszt i pamięć

| Element | Koszt (pierwsze użycie) |
|---|---|
| NIQE, BRISQUE | kilka sekund, wagi 8 KB |
| MUSIQ | ok. 17 s, 104 MB |
| CLIP-IQA | ok. 23 s, 244 MB |
| LAION aesthetic | ok. 27 s, 890 MB |
| ImageReward | ładowanie ok. 40 s |
| zestaw ImageReward, HPS i LAION naraz | ok. 12 GB RAM, ok. 2 min |
| mapa uwagi UNISAL | ok. 6 s na proces, ułamek sekundy na obraz |

Czasy z serwera bez dużego obciążenia. Przy obciążonym serwerze kilka razy dłużej: 12 obrazów przez `ocena-obrazu.py` zajęło 4 min, a `zgodnosc.py` z trzema modelami dla trzech par ponad 5 min.
Wagi pyiqa są we wspólnej pamięci `torch.hub` (`/danaco-nexus/danaco-cache/models/torch/hub/pyiqa`); wagi pozostałych modeli w `/danaco-nexus/danaco-programs/models/ocena/`.

## API w Pythonie

```python
import contextlib, sys, pyiqa
with contextlib.redirect_stdout(sys.stderr):          # pyiqa pisze komunikaty na stdout
    metryka = pyiqa.create_metric("musiq", device="cpu")
print(metryka.lower_better, float(metryka("obraz.png")))   # kierunek skali i wynik
```

ImageReward: `ImageReward.load(".../imagereward/ImageReward.pt", med_config=".../imagereward/med_config.json", device="cpu").score("a palm tree under blue sky", "obraz.png")`.
Zakres ok. −3…+3; czyta tylko początek opisu (ok. 35 tokenów).

HPSv2.1: `from hpsv2 import img_score; img_score.score(Image.open(p).convert("RGB"), "a chair", cp=".../hpsv2/HPS_v2.1_compressed.pt", hps_version="v2.1")`; wymaga RGB.

CLIP: `clip.load("ViT-L/14", device="cpu", download_root=".../clip-vit-l-14")`; podobieństwo to cosinus osadzeń obrazu i tekstu, opis do 77 tokenów.

Wszystko po angielsku, `device="cpu"`, `HF_HUB_OFFLINE=1`, jawne ścieżki wag.

## Ranking i odsiew

Tanio (NIQE, MUSIQ, CLIP-IQA) całą serię, drogie sieci (ImageReward, LAION, `v25`) tylko ocalałych; finalnie dwie miary różnego charakteru, a przy rozbieżności decyzja oka.
Wiele metryk w jednym procesie ładuje model raz: pętla po obrazach wewnątrz procesu, nigdy proces na obraz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/metrics-and-models.md`
