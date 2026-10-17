---
name: mozjpeg-cjpeg
description: "Koduje zdjęcia do JPEG koderem mozjpeg 4.1.1 (trellis, tabela kwantyzacji Robidoux, zapis progresywny domyślnie): przy tej samej jakości percepcyjnej pliki 6–14% mniejsze niż z magick, wejście PNG, PPM, BMP, Targa i strumień stdin. Używaj zawsze, gdy powstaje nowy JPEG na stronę, do sklepu, CMS albo mediów społecznościowych z pliku bezstratnego (PNG po obróbce, render, zrzut) i format musi zostać JPEG-iem, także gdy zlecenie mówi tylko „zapisz jako JPG”, „zmniejsz zdjęcie na stronę” albo „eksport JPEG”. Istniejący JPEG optymalizuj bez straty mozjpeg-jpegtran albo jpegoptim; gdy format może być inny — cwebp, avifenc, cjxl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0978"
  program: "mozjpeg-cjpeg"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "4.1.1"
---

# mozjpeg-cjpeg

Koder JPEG z projektu mozjpeg: kwantyzacja trellis strojona pod percepcję (PSNR-HVS), tabela
kwantyzacji dobrana dla zdjęć, optymalizacja Huffmana i skanów progresywnych włączone domyślnie.
Wynik to zwykły JPEG, który otworzy każda przeglądarka i każdy stary system — przewaga jest
w rozmiarze, nie w formacie.

## Kiedy `mozjpeg-cjpeg`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nowy JPEG z PNG, renderu albo pliku po obróbce, format musi zostać JPEG | `mozjpeg-cjpeg` |
| istniejący JPEG: bezstratnie mniejszy, obrót, kadr | `mozjpeg-jpegtran` (bez ponownej kompresji) |
| istniejący JPEG do limitu jakości lub rozmiaru, usuwanie EXIF | `jpegoptim -m`/`-S` |
| setki zdjęć różnych formatów jednym poleceniem, z limitem rozmiaru | `caesiumclt` |
| JPEG o najwyższej jakości (próg ssimulacra2 ≥ 85) | porównaj z `cjpegli` (przy wysokiej jakości bywa o ok. 10% lepszy) |
| format dowolny | `avifenc`, `cjxl`, `cwebp` — kolejne 30–40% mniej przy tej samej jakości |
| skalowanie, kadrowanie, napisy | `magick`, `vips` przed `mozjpeg-cjpeg` |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `mozjpeg-cjpeg` (nakładka `/danaco-nexus/danaco-programs/bin/mozjpeg-cjpeg`) |
| binarium | `/danaco-nexus/danaco-programs/grafika/mozjpeg/program/bin/cjpeg` |
| wersja | `mozjpeg-cjpeg -version` → `mozjpeg version 4.1.1 (build 20260928)` |
| tryb | CPU, jeden wątek, bez okna, bez modeli i sieci |
| wejście | PNG (także z profilem ICC), PPM/PGM, BMP, Targa, JPEG (koduje od nowa), stdin |
| wyjście | `-outfile PLIK`; bez niego JPEG idzie na stdout |

```bash
mozjpeg-cjpeg [opcje] [plik-wejsciowy]
mozjpeg-cjpeg -quality 82 -outfile wynik.jpg wejscie.png
```

Program nie zna `-h` ani `--help`: wypisuje wtedy `unknown option 'h'` i pełną listę przełączników
(to jedyny sposób na pomoc). Opcje mają jeden myślnik i można je skracać (`-qual`, `-prog`).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-quality N` | jakość 0–100 (domyślnie 75); użyteczny zakres 60–95. `N,M` = osobno luminancja i chrominancja |
| `-progressive`, `-optimize` | włączone domyślnie (inaczej niż w zwykłym libjpeg) — nie trzeba ich podawać |
| `-baseline` | JPEG sekwencyjny dla bardzo starych dekoderów; plik ok. 3% większy |
| `-sample HxV` | próbkowanie chrominancji; ta kompilacja daje **4:2:2 poniżej `-quality 90`, 4:4:4 od 90** |
| `-tune-hvs-psnr` (domyślnie), `-tune-ssim`, `-tune-psnr`, `-tune-ms-ssim` | cel trellis; `-tune-ssim` zmienia rozkład bitów tak mocno, że przy tym samym `-quality` plik bywa 1,8 raza większy |
| `-quant-table 0…8` | tabela kwantyzacji; domyślna `3` (Robidoux) wygrywa na zdjęciach |
| `-notrellis`, `-revert` | wyłącza trellis / wraca do ustawień libjpeg — tylko do porównań |
| `-grayscale` | JPEG w skali szarości |
| `-icc PLIK` | osadza profil ICC (profil z PNG przechodzi sam) |
| `-nojfif` | bez nagłówka JFIF (−18 B); przeglądarki to akceptują |
| `-outfile PLIK` | plik wyniku |

## Zasady

1. **Koduj z pliku bezstratnego.** `mozjpeg-cjpeg` przyjmuje JPEG, ale dekoduje go i kompresuje
   ponownie — każda taka generacja traci jakość. Istniejący JPEG zmniejszaj `mozjpeg-jpegtran`
   (bez straty) albo `jpegoptim -m` (świadoma strata, kontrola progu).
2. **Porównuj przy równej jakości, nie przy równym `-quality`.** Skale jakości koderów się różnią:
   na zdjęciu z przepisu 2 `-quality 82` dało 31 467 B przy ssimulacra2 84,16, a `magick -quality 82`
   35 031 B przy 84,14 — mozjpeg wygrywa o 10%, ale dopiero pomiar to pokazuje. Dobieraj jakość
   metryką (`scripts/dobierz-jakosc.sh`), nie liczbą przepisaną z innego programu.
3. **Skaluj przed kodowaniem.** Zmiana wymiarów do szerokości wyświetlania daje więcej niż jakakolwiek
   jakość; `magick … -resize … ppm:- | mozjpeg-cjpeg` robi to bez pliku pośredniego (przepis 4).
4. **Metadane.** Profil ICC z PNG trafia do JPEG-a (sprawdzone na Adobe RGB). EXIF z PNG nie
   przechodzi — gdy potrzebny, dopisz go `exiftool -tagsFromFile oryginal.jpg wynik.jpg`.
5. **Zdjęcia Adobe RGB** zostaw z profilem albo przelicz do sRGB (`magick -profile sRGB…`) przed
   kodowaniem, bo JPEG bez profilu pokaże się blado.
6. **Nie przekierowuj wyniku na terminal** — bez `-outfile` i bez `>` program wypisze dane binarne.

## Przepisy

Zdjęcie testowe: `a-53lXH3huw.jpg` (640×480) z `zasoby/zdjecia/unsplash-lite/podglad`, zmniejszone
do 75%, żeby wzorzec nie zawierał siatki bloków poprzedniego JPEG-a (inaczej porównania koderów
wypadają nierzetelnie).

### 1. Zdjęcie z PNG do JPEG na stronę

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
mozjpeg-cjpeg -quality 82 -outfile wynik.jpg wzorzec.png
magick identify -format '%m %wx%h progresywny=%[interlace] probkowanie=%[jpeg:sampling-factor]\n' wynik.jpg
# oczekiwane: JPEG 480x360 progresywny=JPEG
```

`%[interlace]` = `JPEG` oznacza zapis progresywny; `None` — sekwencyjny.

### 2. Przewaga nad magick przy tej samej jakości

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
mozjpeg-cjpeg -quality 82 -outfile moz.jpg wzorzec.png
magick wzorzec.png -quality 82 im.jpg
a=$(stat -c%s moz.jpg); b=$(stat -c%s im.jpg)
sa=$(ssimulacra2 wzorzec.png moz.jpg); sb=$(ssimulacra2 wzorzec.png im.jpg)
echo "mozjpeg $a B ($sa)  magick $b B ($sb)"
awk -v a="$a" -v b="$b" -v sa="$sa" -v sb="$sb" 'BEGIN{d=sa-sb; if (d<0) d=-d; if (a<b && d<1) print "mozjpeg-mniejszy-przy-tej-samej-jakosci"}'
# oczekiwane: mozjpeg-mniejszy-przy-tej-samej-jakosci
```

### 3. Najniższa jakość spełniająca próg ssimulacra2

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
"$SKILL_DIR/scripts/dobierz-jakosc.sh" wzorzec.png 80 dobrany.jpg
# oczekiwane: jakosc=
```

Skrypt szuka binarnie w zakresie 40–95 (6–7 kodowań, około 1 s na obraz 480×640) i kończy się
kodem 2, gdy próg jest nieosiągalny — wtedy zmień koder (`cjpegli`, AVIF) zamiast podnosić `-quality`.

### 4. Potok: skalowanie w magick bez pliku pośredniego

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 320x ppm:- | mozjpeg-cjpeg -quality 80 > miniatura.jpg
magick identify -format '%m %wx%h\n' miniatura.jpg
# oczekiwane: JPEG 320x240
```

PPM jest szybszy do odczytu niż PNG i nie traci danych; strumień `png:-` też działa.

### 5. JPEG sekwencyjny dla starego dekodera i wersja w skali szarości

```bash przepis
magick -size 400x300 gradient:'#1a2b6d'-'#e0662a' wzorzec.png
mozjpeg-cjpeg -quality 80 -baseline -outfile sekwencyjny.jpg wzorzec.png
mozjpeg-cjpeg -quality 80 -grayscale -outfile szary.jpg wzorzec.png
magick identify -format '%f %[interlace] %[colorspace]\n' sekwencyjny.jpg szary.jpg
# oczekiwane: sekwencyjny.jpg None sRGB
# oczekiwane: szary.jpg JPEG Gray
```

## Wyniki prób (2026-10-10, danaco-nexus)

Siedem zdjęć `podglad` (zmniejszonych do 480 px szerokości), suma rozmiarów i średnie metryki:

| `-quality` | mozjpeg | ssimulacra2 | magick | ssimulacra2 |
|---|---|---|---|---|
| 70 | 155 622 B | 72,0 | 191 263 B | 74,3 |
| 75 | 174 481 B | 75,6 | 210 863 B | 76,7 |
| 80 | 225 969 B | 79,3 | 241 625 B | 79,4 |
| 85 | 263 882 B | 81,9 | 284 434 B | 82,1 |
| 90 | 382 752 B | 86,3 | 428 695 B | 87,9 |

Przy równej jakości mozjpeg daje 6–7% mniej przy ssimulacra2 ≈ 80–82 i ok. 14% mniej przy ≈ 76.
Powyżej 86 przewaga spada do 1–2%. Na tle innych koderów (pomiar 02.10.2026, 4 zdjęcia 1920 px,
próg ssimulacra2 ≥ 75): `mozjpeg` 504 KB, `cjpegli` 503 KB, `magick` 576 KB, `cwebp` 428 KB,
`avifenc` 299 KB, `cjxl` 303 KB; przy progu 85 `cjpegli` jest o ok. 10% lepszy od mozjpeg.

Progi interpretacji ssimulacra2 sprawdzone na tych próbach: 70 — dobra jakość na stronę (artefakty
widać dopiero przy porównaniu), 80 — nie do odróżnienia obok siebie w skali 1:1, 85 — bezpiecznie
dla zdjęć marki, 90 — wizualnie bezstratnie (tu mozjpeg nawet przy `-quality 95` dał 89,5, więc do tego progu
sięgnij po `cjxl` albo AVIF).

## Wydajność

Pomiary 2026-10-10 (danaco-nexus, serwer współdzielony): zdjęcie 480×640 — 0,06 s; zdjęcie
1920×2560 (4,9 MP) — 0,81 s (`magick` 0,19 s, ale plik o 37% większy przy niższej jakości).
Program jest jednowątkowy: wsady rozkładaj na procesy (`find … -exec` w kilku pętlach albo
`parallel`) i dodaj `nice -n 10`.

## Pliki paczki

- `scripts/dobierz-jakosc.sh` — uruchom, gdy trzeba wybrać najniższe `-quality` dla zadanego progu
  ssimulacra2 (kontrola jakości przy publikacji); argumenty: wzorzec PNG, próg, plik wyniku, opcjonalnie zakres.

## Powiązane programy

`mozjpeg-jpegtran` (bezstratne przepakowanie i obroty istniejących JPEG), `jpegoptim` (optymalizacja
istniejących JPEG), `cjpegli` (koder jpegli), `caesiumclt` (wsady), `ssimulacra2`, `butteraugli`
(pomiar jakości), `magick`, `vips` (przygotowanie obrazu), `avifenc`, `cjxl`, `cwebp` (inne formaty).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mozjpeg-cjpeg` · danaco-id-0978 · plik `SKILL.md`
