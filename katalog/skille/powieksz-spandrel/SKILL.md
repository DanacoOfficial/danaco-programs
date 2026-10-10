---
name: powieksz-spandrel
description: "Powiększa obraz 4 razy sieciami HAT, SwinIR, Real-ESRGAN albo DAT2 przez bibliotekę spandrel na CPU, kafelkami, więc rozmiar wejścia nie ogranicza pamięci. Domyślny model to Real HAT GAN: na zdjęciu zdegradowanym kompresją JPEG dał ostrzejsze krawędzie i wyższe PSNR i SSIM niż Real-ESRGAN, w ok. 22 s na 4 wątkach dla wyniku 512 × 320. Używaj, gdy mały obraz, klatka z wideo lub miniatura ma trafić na stronę albo do druku w większym rozmiarze, a Real-ESRGAN wychodzi rozmyty lub malarski. Prosta zmiana rozmiaru to magick."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie powieksz-spandrel, CPU; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1279
  program: powieksz-spandrel
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "spandrel 0.4.2, torch CPU"
---

# powieksz-spandrel

Jedno polecenie, cztery sieci powiększające (każda 4×): `hat-real-gan` (domyślna), `swinir-realsr-gan`, `realesrgan-x4plus`, `dat2-nomos2`. Obraz jest dzielony na kafelki z zakładką, każdy liczony osobno
i sklejany, więc pamięć nie rośnie z rozmiarem obrazu. Wybór modelu zależy od zdjęcia: poniżej zmierzone różnice na obrazie zdegradowanym kompresją, czyli najczęstszym wejściu (miniatura, klatka z wideo, obraz z sieci).

## Na tym serwerze

| Element | Wartość (zmierzone 10.10.2026) |
|---|---|
| polecenie | `powieksz-spandrel` → `/danaco-nexus/danaco-programs/bin/powieksz-spandrel` (python ComfyUI, spandrel 0.4.2, torch CPU) |
| wagi | `modele/obraz/powiekszanie`: `Real_HAT_GAN_sharper.pth`, `SwinIR_realSR_x4_GAN.pth`, `4xNomos2_hq_dat2.pth`; Real-ESRGAN z `modele/esrgan` |
| wejście i wyjście | PNG, JPEG, WebP → PNG, powiększenie 4× |
| kafelek | 128 px z zakładką 16 px (`--kafel`, `--zakladka`), wątki `--watki` (domyślnie 8, `POWIEKSZ_WATKI`) |
| czas | 128 × 80 → 512 × 320 na 4 wątkach: HAT 22,5 s, DAT2 15,3 s, SwinIR 12,1 s, Real-ESRGAN 3,7 s |

## Który model

| Zdjęcie | Model | Powód |
|---|---|---|
| zdegradowane (JPEG, miniatura, klatka wideo), wynik ma być ostry | `hat-real-gan` | najwyższy SSIM (0,660) i PSNR (22,2 dB) spośród sieci GAN, czyste krawędzie |
| liczy się szybkość, wiele obrazów | `realesrgan-x4plus` | 6 razy szybszy od HAT, wynik bardziej „malarski” (SSIM 0,641) |
| zdjęcie czyste, bez kompresji | `swinir-realsr-gan` | ostry, mniej agresywny od HAT (SSIM 0,626) |
| czysty obraz o dużej jakości źródła | `dat2-nomos2` | na obrazie z artefaktami JPEG psuje wynik blokami (SSIM 0,572): tylko dla czystych wejść |

Pomiar na jednym obrazie: lis w śniegu 512 × 320 pomniejszony do 128 × 80 i zapisany jako JPEG; wynik porównany ze wzorcem (`assets/przyklady/porownanie-modeli.jpg`). Wzorcowy bicubic daje PSNR 22,9 dB i SSIM 0,654,
bo PSNR nagradza rozmycie; ocena wzrokowa i SSIM rozstrzygają o ostrości. Wynik jednego obrazu nie jest rankingiem ogólnym: przy ważnym zleceniu sprawdź model na 2–3 próbkach
(`scripts/metryki.sh`).

## Droga pracy

1. Wytnij fragment z detalem (np. 128 × 128) i powiększ nim kilka modeli.
2. Wybierz model okiem (porównaj w 100%) i metryką (`scripts/metryki.sh` względem wzorca, gdy go masz).
3. Powiększ cały obraz wybranym modelem.
4. Przeskaluj do rozmiaru docelowego w `magick` (4× z modelu, potem 0,5× lub 0,75×, jeśli trzeba mniej).

## Wywołanie

```bash
powieksz-spandrel -i maly.png -o duzy.png                              # HAT, 4×
powieksz-spandrel -i maly.png -o duzy.png --model realesrgan-x4plus     # szybciej
powieksz-spandrel -i foto.jpg -o foto4x.png --kafel 192 --watki 16      # większy kafelek
```

## Przepisy

### Pomoc i odrzucenie nieistniejącego pliku

```bash przepis
powieksz-spandrel -h | head -1
powieksz-spandrel -i nie-ma.png -o x.png 2>&1 | tail -1 || true
# oczekiwane: usage: powieksz.py
# oczekiwane: brak pliku wejściowego
```

### Powiększenie 128 × 80 do 512 × 320 modelem HAT

```bash przepis
# limit: 600
powieksz-spandrel -i "$SKILL_DIR/assets/przyklady/lr-jpg-128x80.png" -o duzy.png --watki 4 | sed 's/^[^:]*: //'
bash "$SKILL_DIR/scripts/metryki.sh" duzy.png "$SKILL_DIR/assets/przyklady/wzorzec-512x320.png"
# oczekiwane: 128x80 -> 512x320
# oczekiwane: PSNR 22.
# oczekiwane: SSIM 0.6
```

### Szybszy model do serii

```bash przepis
# limit: 600
powieksz-spandrel -i "$SKILL_DIR/assets/przyklady/lr-jpg-128x80.png" -o szybki.png --model realesrgan-x4plus --watki 4 | sed 's/^[^:]*: //'
bash "$SKILL_DIR/scripts/metryki.sh" szybki.png "$SKILL_DIR/assets/przyklady/wzorzec-512x320.png"
# oczekiwane: model realesrgan-x4plus
# oczekiwane: PSNR 21.
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| bloki i prostokątne artefakty | `dat2-nomos2` na obrazie z kompresją JPEG | `hat-real-gan` albo `swinir-realsr-gan` |
| wynik rozmyty, malarski | Real-ESRGAN na zdjęciu o drobnej fakturze | `hat-real-gan` |
| szwy między kafelkami | za mała zakładka | `--zakladka 32` |
| długi czas | HAT jest ok. 6 razy wolniejszy od Real-ESRGAN | `--model realesrgan-x4plus` do serii, `--watki 16` pod blokadą |
| PSNR niższy niż bicubic mimo ostrego wyniku | PSNR nagradza rozmycie | oceniaj okiem i SSIM |
| obraz z kanałem alfa traci przezroczystość | polecenie liczy RGB | wytnij alfę osobno (`magick`) i dołącz do wyniku |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/metryki.sh` | PSNR i SSIM wyniku względem wzorca |
| `assets/przyklady/lr-jpg-128x80.png` | wejście próbne (zdegradowany obraz 128 × 80) |
| `assets/przyklady/wzorzec-512x320.png` | wzorzec do metryk |
| `assets/przyklady/porownanie-modeli.jpg` | wycinki: wzorzec, bicubic, Real-ESRGAN (góra), DAT2, HAT, SwinIR (dół) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `powieksz-spandrel` · danaco-id-1279 · plik `SKILL.md`
