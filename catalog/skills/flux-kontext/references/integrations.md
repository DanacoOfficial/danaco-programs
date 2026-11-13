---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/integrations.md
temat: "Współpraca flux-kontext z innymi programami w potoku: przygotowanie wejścia, maski, powiększenie, ocena, napis, kontrola kolorów"
---

# Integracje

## Kiedy czytać ten plik

Czytaj, gdy edycja jest jednym ogniwem większego zadania: wejście wymaga przygotowania, wynik ma iść do druku albo na stronę, albo zmiana ma być ograniczona maską.

| Etap | Program | Użycie |
|---|---|---|
| przygotowanie wejścia | `magick` | `magick zdjecie.jpg -auto-orient -resize 384x224! zrodlo.png`; obracaj według EXIF przed zmniejszeniem, bok do wielokrotności 16 |
| wycięcie obiektu lub tła | `rembg`, `sam3` | maska przedmiotu; po edycji tła nałóż oryginalny przedmiot `magick` (przedmiot zostaje co do piksela) |
| zmiana ograniczona do obszaru | `iopaint`, `comfyui` | maska i inpainting; reszta kadru bez zmian; wybór: `references/program-selection.md` |
| ocena zgodności i jakości | `python-ocena` | `ocena-edycji.sh` woła `zgodnosc.py` (ImageReward, CLIP); jakość techniczną sprawdza `ocena-obrazu.py` (progi zdjęć) |
| ranking estetyki wielu wariantów | `ocena-estetyki` | tylko rozstrzygnięcie remisu; nie ocenia idei ani tożsamości |
| powiększenie wyniku | `realesrgan` | edycja pracuje w 512 px; do druku powiększ wynik albo nałóż zmianę na oryginał |
| napis klienta | `magick`, `inkscape` | tekst typograficzny dokładaj po edycji, nie generuj go modelem |
| kontrola koloru marki | `python-ocena` (skrypt `kolor-marki.py` jej paczki) | ΔE2000 zmienionego obszaru względem barwy marki |
| generowanie od zera, inny model edycji | `sd-cpp` | Qwen-Image-Edit 2511 (długi tekst), obraz od zera z koncepcją kierunków |
| łańcuchy, ControlNet, wiele zdjęć | `comfyui`, `comfyui-mcp` | ten sam model GGUF ładuje `UnetLoaderGGUF` |

## Typowy potok: zmiana tła produktu

1. `rembg` wycina produkt (maska).
2. `flux-kontext` zmienia tło całego zdjęcia (szkice 256 px, wybór).
3. `magick` nakłada oryginalny produkt z maską na wybrane tło: produkt identyczny co do piksela, tło z edycji.
4. `ocena-edycji.sh` z `--stale` na obszarze produktu: powinno być 0%.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/integrations.md`
