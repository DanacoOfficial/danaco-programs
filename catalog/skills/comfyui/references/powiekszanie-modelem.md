---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/powiekszanie-modelem.md
temat: "Powiększanie siecią (HAT, SwinIR, Nomos2) w grafie ComfyUI i jako polecenie powieksz-spandrel: kiedy które, ścieżka modeli i porównanie z pomiaru"
---
# Powiększanie siecią: węzeł w grafie albo polecenie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybrany obraz ma trafić na stronę lub do druku w większym rozmiarze. Są trzy drogi, a różnią się tym, czy treść obrazu ma się zmienić:

| Droga | Zmienia treść | Kiedy |
|---|---|---|
| `powieksz-spandrel` (polecenie) | nie | pojedynczy plik lub wsad; nie trzeba serwera |
| węzeł `ImageUpscaleWithModel` w grafie (`assets/graf-powiekszanie-model.json`) | nie | powiększenie jest jednym z kroków łańcucha (po inpaintingu, przed zapisem) |
| `img2img` z `denoise` 0,3–0,45 (`references/powiekszanie-i-img2img.md`) | tak, dokłada szczegół | obraz z dyfuzji, któremu brakuje faktury po zwykłym powiększeniu |

Zasada: najpierw sieć (wierna), a `img2img` tylko jeśli oko widzi gładką, plastikową fakturę. Sieć nie wymyśla treści, więc nie ryzykujesz zmiany twarzy, napisu ani układu.

## Modele (`modele/obraz/powiekszanie`)

| Plik | Skala | Zastosowanie |
|---|---|---|
| `Real_HAT_GAN_sharper.pth` | 4× | domyślny: najostrzejsze krawędzie na obrazach z kompresją JPEG; najwolniejszy |
| `SwinIR_realSR_x4_GAN.pth` | 4× | zdjęcia, szybszy od HAT |
| `4xNomos2_hq_dat2.pth`, `4xNomos2_realplksr_dysample.pth` | 4× | czyste wejścia bez bloków JPEG; na wejściu z kompresją dają bloki |
| `1xDeJPG_realplksr_otf.safetensors`, `1xDeNoise_realplksr_otf.safetensors` | 1× | usunięcie artefaktów JPEG lub szumu przed powiększeniem, bez zmiany rozmiaru |

Pomiar polecenia `powieksz-spandrel` na tym serwerze (opis w jego paczce): obraz 128 × 80 po JPEG do 512 × 320 na 4 wątkach: Real-ESRGAN 3,7 s, HAT 22,5 s, SwinIR 12,1 s, DAT2 15,3 s (z blokami).
PSNR nagradza rozmycie; oceniaj okiem w 100%.

## Ścieżka modeli: lista `upscale_models` jest pusta bez dodatkowej konfiguracji

Instalacja ComfyUI ma katalog `models/upscale_models` pusty, a modele leżą w `modele/obraz/powiekszanie`. Węzeł `UpscaleModelLoader` pokazuje wtedy pustą listę
i graf kończy się `Value not in list`. Dodaj ścieżkę przy starcie serwera (instalacja jest tylko do odczytu, więc plik trzymasz w katalogu zadania):

```bash
sed "s#KATALOG_ZADANIA#$COMFYUI_KATALOG#" "$SKILL_DIR/assets/extra-model-paths-wzor.yaml" > "$COMFYUI_KATALOG/extra-model-paths.yaml"
python3 "$SKILL_DIR/scripts/comfy.py" start "$COMFYUI_KATALOG" --port "$PORT" --modele-dodatkowe "$COMFYUI_KATALOG/extra-model-paths.yaml"
curl -s "localhost:$PORT/models/upscale_models"   # sześć plików
```

## Graf `assets/graf-powiekszanie-model.json`

`LoadImage` → `UpscaleModelLoader` (węzeł 2, nazwa modelu) → `ImageUpscaleWithModel` → `ImageScaleBy` (węzeł 4, `scale_by`) → zapis. Sieć daje zawsze 4×, więc `scale_by` 0,5 daje 2×
(lepsza ostrość niż 4× z interpolacji), a 1,0 zostawia 4×. Węzeł liczy kafelkami, więc pamięć nie rośnie z rozmiarem obrazu; czas rośnie z liczbą pikseli.

### Co zmierzono (11.10.2026, wykonane w kolejce z postępem)

Zdjęcie liści 192 × 128 po JPEG (jakość 70), model HAT, `scale_by` 0,5: wynik 384 × 256 w 105 s przy obciążeniu serwera ok. 200. Plansza `assets/przyklady/powiekszenie-modelem-kontra-lanczos.jpg`
(lewo: Lanczos 2×, prawo: HAT; oba powiększone dwukrotnie do oglądania): HAT ma wyraźne krawędzie liści i żyłki, Lanczos rozmywa; HAT lekko wygładza fakturę tła (malarski efekt),
co przy zdjęciu z kompresją jest zyskiem, a przy czystym obrazie z dyfuzji bywa stratą. Wniosek dla obrazu z Z-Image: powiększ siecią, obejrzyj w 100% i dopiero przy plastikowej fakturze rozważ `img2img`.

## Kolejność w łańcuchu

1. Najpierw usunięcie artefaktów (`1xDeJPG` dla wejścia z JPEG), potem powiększenie, potem ewentualna korekta koloru w `magick`.
2. Napis dokładasz po powiększeniu, na obrazie docelowym, żeby miał ostre krawędzie.
3. Format wyjściowy po powiększeniu: WebP i AVIF przez `rimage`; sprawdź jakość `ssimulacra2` względem PNG.

## Powiązane

`powieksz-spandrel` (polecenie), `realesrgan` (szybki wsad), `references/powiekszanie-i-img2img.md` (dopracowanie dyfuzją), `magick` (skala, napisy), `ssimulacra2` (jakość po kompresji).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/powiekszanie-modelem.md`
