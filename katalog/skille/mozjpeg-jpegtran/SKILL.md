---
name: mozjpeg-jpegtran
description: "Przekształca istniejące pliki JPEG bez ponownej kompresji (jpegtran z mozjpeg 4.1.1): przepakowanie z lepszym kodowaniem Huffmana i zapisem progresywnym, usuwanie metadanych (-copy none/icc/all), obrót, odbicie, transpozycja, kadrowanie, skala szarości i wklejanie fragmentu — piksele zostają nietknięte. Używaj zawsze, gdy trzeba obrócić, wykadrować albo odchudzić JPEG od klienta, z aparatu czy telefonu bez utraty jakości, utrwalić orientację EXIF przed usunięciem metadanych albo przygotować JPEG progresywny, także gdy zlecenie mówi tylko „obróć zdjęcie”, „przytnij JPG” albo „zmniejsz bez straty”. Do zmniejszenia ze stratą użyj jpegoptim -m albo caesiumclt, do nowego JPEG z PNG — mozjpeg-cjpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0979"
  program: "mozjpeg-jpegtran"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "4.1.1"
---

# mozjpeg-jpegtran

`jpegtran` działa na zakodowanych współczynnikach DCT, a nie na pikselach: przepisuje strumień
z lepszym kodowaniem entropijnym, przestawia bloki 8×8 przy obrocie i odbiciu albo wycina ich część.
Nie ma dekodowania i ponownej kwantyzacji, więc nie ma utraty jakości ani narastających artefaktów
przy kolejnych operacjach. Wersja z mozjpeg domyślnie zapisuje JPEG progresywny z optymalizacją skanów.

## Kiedy `mozjpeg-jpegtran`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| obrót, odbicie, kadr JPEG-a bez utraty jakości | `mozjpeg-jpegtran -rotate/-flip/-crop` |
| bezstratne odchudzenie, zapis progresywny, usunięcie metadanych | `mozjpeg-jpegtran -copy none` albo `jpegoptim` (praca w miejscu, wsady, raport CSV) |
| zmniejszenie ze stratą do limitu jakości lub rozmiaru | `jpegoptim -m`/`-S`, `caesiumclt` |
| nowy JPEG z PNG albo po obróbce pikseli | `mozjpeg-cjpeg`, `cjpegli` |
| obrót o dowolny kąt, skalowanie, korekta kolorów | `magick`, `vips` (z ponownym kodowaniem) |
| dopisanie lub edycja EXIF | `exiftool` |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `mozjpeg-jpegtran` (nakładka `/danaco-nexus/danaco-programs/bin/mozjpeg-jpegtran`) |
| binarium | `/danaco-nexus/danaco-programs/grafika/mozjpeg/program/bin/jpegtran` |
| wersja | `mozjpeg-jpegtran -version` → `mozjpeg version 4.1.1 (build 20260928)` |
| tryb | CPU, jeden wątek, bez okna; wejście tylko JPEG |
| wyjście | `-outfile PLIK` albo stdout |

```bash
mozjpeg-jpegtran [opcje] [wejscie.jpg]
mozjpeg-jpegtran -copy none -optimize -progressive -outfile wynik.jpg wejscie.jpg
```

Systemowy `jpegtran` (libjpeg-turbo) bez `-progressive` zapisuje plik sekwencyjny i potrafi go
powiększyć; wersja mozjpeg domyślnie zapisuje progresywnie. Pomoc: `mozjpeg-jpegtran -h` (wypisuje
`unknown option` i listę przełączników).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-copy none` | bez żadnych znaczników: usuwa EXIF, XMP, komentarze **i profil ICC** |
| `-copy icc` | zachowuje tylko profil ICC — bezpieczny wybór na stronę |
| `-copy comments` | domyślnie: tylko komentarze, EXIF i ICC znikają |
| `-copy all` | wszystko, także tag `Orientation` (patrz zasada 3) |
| `-optimize`, `-progressive` | włączone domyślnie w mozjpeg; `-revert` przywraca zapis sekwencyjny libjpeg |
| `-rotate 90/180/270`, `-flip horizontal/vertical`, `-transpose`, `-transverse` | przekształcenia bezstratne |
| `-crop WxH+X+Y` | kadr; początek wyrównany w dół do siatki bloków (8 albo 16 px), więc wynik bywa większy |
| `-perfect` | błąd (kod 1), gdy obrót lub odbicie nie da się wykonać na całych blokach |
| `-trim` | odrzuca niepełne bloki brzegowe (obraz traci kilka pikseli krawędzi) |
| `-grayscale` | usuwa kanały koloru bez ponownej kompresji luminancji |
| `-drop +X+Y plik.jpg` | wkleja inny JPEG (te same tablice i próbkowanie albo `-trim` do rekwantyzacji) |
| `-wipe WxH+X+Y` | zamazuje prostokąt na szaro (np. tablica rejestracyjna) |

## Zasady

1. **Profil ICC.** `-copy none` usuwa też profil; zdjęcie w Adobe RGB bez profilu pokaże się blado.
   Na stronę używaj `-copy icc`, a `-copy none` tylko dla plików w sRGB.
2. **Krawędzie przy obrocie.** Obraz o wymiarach niebędących wielokrotnością bloku MCU
   (16 px przy próbkowaniu 4:2:0) obrócony bez `-trim` dostaje nieobrócony pasek krawędzi
   (640×853 → 853×640 z błędnym brzegiem). Używaj `-perfect` (bezpieczny błąd) albo `-trim`
   (848×640 — świadomie obcięte 5 px).
3. **Orientacja EXIF.** Zdjęcia z telefonu często mają piksele „bokiem” i tag `Orientation`.
   Po `-rotate` z `-copy all` tag zostaje, więc przeglądarka obróci zdjęcie drugi raz. Po obrocie
   ustaw tag na 1 (`exiftool -Orientation#=1`) albo nie kopiuj EXIF (przepis 3).
4. **Kadr nie jest co do piksela.** `-crop 300x200+101+57` dał 305×209, bo początek przesunął się
   do (96,48). Gdy potrzebny dokładny kadr, wytnij `jpegtran` z zapasem, a resztę zrób `magick`
   (z ponownym kodowaniem) albo zaakceptuj przesunięcie.
5. **Zysk zależy od źródła.** Zdjęcia już progresywne i zoptymalizowane (eksporty z Unsplash,
   Lightroom) zyskują 0,5% z `-copy icc`; większość zysku z `-copy none` to usunięte metadane.
   Pliki sekwencyjne z aparatu albo starego eksportu zyskują 5–15%.
6. **Kontrola bezstratności:** `magick compare -metric AE przed.jpg po.jpg null:` daje `0` przy
   przepakowaniu. Po obrocie porównanie z `magick -rotate` pokazuje drobne różnice zaokrągleń
   dekodera (RMSE 0,14%) — dowodem bezstratności jest czterokrotny obrót o 90° wracający do AE = 0.

## Przepisy

### 1. Bezstratne przepakowanie z zachowaniem profilu

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
mozjpeg-jpegtran -copy none -outfile bez-metadanych.jpg zdjecie.jpg
mozjpeg-jpegtran -copy icc -outfile z-profilem.jpg zdjecie.jpg
stat -c '%n %s' zdjecie.jpg bez-metadanych.jpg z-profilem.jpg
magick compare -metric AE zdjecie.jpg bez-metadanych.jpg null: 2>&1; echo
exiftool -s3 -ProfileDescription z-profilem.jpg
# oczekiwane: 0 (0)
# oczekiwane: sRGB IEC61966-2.1
```

Na tym zdjęciu 63 484 B → 59 753 B (`-copy none`, −5,9%) i 62 915 B (`-copy icc`).

### 2. Obrót bez strat: cztery obroty wracają do oryginału

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg a.jpg
cp a.jpg oryginal.jpg
mozjpeg-jpegtran -rotate 90 -perfect -copy icc -outfile obrocony.jpg a.jpg
magick identify -format 'po-obrocie %wx%h\n' obrocony.jpg
for i in 1 2 3 4; do mozjpeg-jpegtran -rotate 90 -perfect -copy icc -outfile b.jpg a.jpg; mv b.jpg a.jpg; done
magick compare -metric AE oryginal.jpg a.jpg null: 2>&1; echo
# oczekiwane: po-obrocie 480x640
# oczekiwane: 0 (0)
```

### 3. Zdjęcie z telefonu: utrwal orientację, potem usuń EXIF

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg tel.jpg
exiftool -q -overwrite_original -Orientation#=6 -Artist='Jan Kowalski' tel.jpg
mozjpeg-jpegtran -copy all -rotate 90 -perfect -outfile zle.jpg tel.jpg
exiftool -s3 -Orientation zle.jpg
mozjpeg-jpegtran -copy icc -rotate 90 -perfect -outfile dobre.jpg tel.jpg
exiftool -s3 -Orientation -Artist dobre.jpg | wc -l
magick identify -format '%wx%h\n' dobre.jpg
# oczekiwane: Rotate 90 CW
# oczekiwane: 0
# oczekiwane: 480x640
```

`zle.jpg` ma piksele obrócone i nadal tag „Rotate 90 CW” — wyświetli się obrócony dwa razy.
`dobre.jpg` nie ma tagu ani danych osobowych.

### 4. Obraz o wymiarach spoza siatki bloków: `-perfect` i `-trim`

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 640x427! -quality 85 nieparzysty.jpg
mozjpeg-jpegtran -rotate 90 -perfect -outfile x.jpg nieparzysty.jpg 2>&1 || echo "kod=$?"
mozjpeg-jpegtran -rotate 90 -trim -outfile przyciety.jpg nieparzysty.jpg
magick identify -format 'trim %wx%h\n' przyciety.jpg
# oczekiwane: transformation is not perfect
# oczekiwane: kod=1
# oczekiwane: trim 416x640
```

### 5. Kadr i skala szarości bez ponownej kompresji

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
mozjpeg-jpegtran -crop 300x200+101+57 -copy none -outfile kadr.jpg zdjecie.jpg
mozjpeg-jpegtran -grayscale -copy none -outfile szary.jpg zdjecie.jpg
magick identify -format '%f %wx%h %[colorspace]\n' kadr.jpg szary.jpg
# oczekiwane: kadr.jpg 305x209 sRGB
# oczekiwane: szary.jpg 640x480 Gray
```

## Wydajność i wyniki prób

Pomiary 2026-10-10 (danaco-nexus, serwer współdzielony): zdjęcie 1920×2560 — 0,40 s
(493 990 → 483 264 B z `-copy none`, −2,2%); 60 zdjęć `podglad` (4,46 MB) w pętli — 2,9 s
z `-copy icc` (−0,5%) i 4,4 MB → 4,27 MB z `-copy none` (−4,3%); siedem innych zdjęć: −5,3%,
wszystkie z `magick compare -metric AE` = 0. Program jest jednowątkowy; przy tysiącach plików
uruchom kilka pętli równolegle z `nice -n 10`.

## Powiązane programy

`mozjpeg-cjpeg` (nowy JPEG z pliku bezstratnego), `jpegoptim` (optymalizacja w miejscu, limit
jakości, raport CSV), `caesiumclt` (wsady ze stratą), `exiftool` (orientacja i metadane),
`magick`, `vips` (przekształcenia z ponownym kodowaniem).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mozjpeg-jpegtran` · danaco-id-0979 · plik `SKILL.md`
