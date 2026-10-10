---
name: align-image-stack
description: "Wyrównuje serię zdjęć tej samej sceny zrobionych z ręki (align_image_stack z Hugina 2025.0.1): sam znajduje punkty kontrolne między klatkami o różnej ekspozycji lub ostrości, dopasowuje obrót, przesunięcie i opcjonalnie pole widzenia, a potem zapisuje wyrównane TIFF-y do fuzji, plik projektu Hugina albo scalony obraz HDR. Używaj zawsze, gdy bracketing albo seria do stosu ostrości była robiona bez statywu, gdy po fuzji w enfuse krawędzie się dublują, albo gdy zlecenie mówi „wyrównaj klatki”, „zdjęcia są przesunięte”, „HDR z ręki”. Fuzję robi potem enfuse, panoramę z kadrów nachodzących tylko częściowo prowadzi hugin_executor, a klatki ze statywu nie wymagają wyrównania."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0946
  program: align_image_stack
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "2025.0.1"
---

# align_image_stack

Narzędzie z pakietu Hugin: szuka punktów kontrolnych w siatce 5×5 między kolejnymi klatkami,
optymalizuje położenie każdej klatki względem pierwszej i przelicza obrazy. Działa na klatkach
o różnej jasności, bo dopasowuje wzór krawędzi, nie wartości pikseli.

## Kiedy `align_image_stack`, a kiedy inny program

| Sytuacja | Wybór |
|---|---|
| bracketing z ręki przed fuzją | `align_image_stack -a`, potem `enfuse` |
| stos ostrości z ręki (zmienne powiększenie) | `align_image_stack -m -a`, potem `enfuse --hard-mask` |
| panorama, kadry nachodzące częściowo | `hugin_executor` (pto_gen, cpfind, nona) i `enblend` |
| klatki ze statywu | bez wyrównania — od razu `enfuse` |
| obrazy bez faktury (gładka ściana, niebo) | statyw albo ręczne przesunięcie `magick -crop` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `align_image_stack` → `/danaco-nexus/danaco-programs/bin/align_image_stack` (Hugin) |
| wersja | `align_image_stack version 2025.0.1` (pierwsze wiersze `--help`; opcji `--version` nie ma) |
| czas | 3 klatki 600×400: około 1 s; wielowątkowy — ustaw `OMP_NUM_THREADS=4` |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-a PRZEDROSTEK` | zapisz wyrównane klatki jako `PRZEDROSTEK0000.tif`, `0001` … (z kanałem alfa) |
| `-o PLIK` | zamiast klatek scal je do obrazu HDR (`PLIK.hdr`); z `-l` dla wejścia liniowego |
| `-p PLIK.pto` | zapisz projekt Hugina z punktami kontrolnymi (diagnostyka, dalsza praca) |
| `-C` | przytnij do części wspólnej wszystkich klatek |
| `-c N` | punkty kontrolne na pole siatki (domyślnie 8) |
| `-g N` | siatka N×N pól (domyślnie 5) |
| `-m` | optymalizuj pole widzenia (stos ostrości, zmiana powiększenia przy ostrzeniu) |
| `-d`, `-i`, `-x -y -z` | dystorsja, przesunięcie środka, położenie aparatu |
| `-f HFOV` | poziome pole widzenia, gdy brak EXIF (domyślnie przyjmuje 50°) |
| `-s N` | analiza na obrazie zmniejszonym 2^N razy (domyślnie 1) |
| `-t N` | odrzuć punkty o błędzie większym niż N pikseli (domyślnie 3) |
| `-v` | log; liczby `Number of good matches` dla każdego pola siatki |

## Zasady

1. **Wszystkie klatki muszą mieć te same wymiary** — inaczej komunikat `works only with images of
   the same size` i kod 1. Ujednolić wymiary przed wyrównaniem.
2. **Pierwsza klatka jest wzorcem.** Podawaj jako pierwszą klatkę środkową (0 EV) albo najlepiej
   ostrą; pozostałe są do niej dopasowywane.
3. **`-C` zmienia wymiary wyniku** (600×400 → 584×389 przy przesunięciu 13×9 px). Bez `-C` brzegi
   są przezroczyste (kanał alfa) i po spłaszczeniu wychodzą czarne.
4. **Obraz bez faktury** kończy się komunikatem `Increase error distance (-t parameter)… Exiting...`
   i kodem 1, bez plików wyniku.
5. **Komunikat `Unable to read EXIF data`** przy plikach bez EXIF jest nieszkodliwy; przy szerokim
   obiektywie podaj `-f` z prawdziwym polem widzenia.
6. **Mierz wynik.** `scripts/rozbieznosc.sh A B` liczy 1 − korelację map krawędzi (0 = pełna
   zgodność); dla serii próbnej spadła z 0,139 do 0,032–0,033 (dobór punktów jest losowy).

## Przepisy

Przepisy tworzą serię „z ręki” skryptem `scripts/seria-z-reki.sh`: trzy wycinki 600×400
przesunięte o 0, 7×4 i 13×9 px, z ekspozycją −2, 0 i +2 EV.

### 1. Wyrównanie serii i kontrola zgodności krawędzi

```bash przepis
bash "$SKILL_DIR/scripts/seria-z-reki.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
OMP_NUM_THREADS=4 nice -n 10 align_image_stack -a wyr_ -C k0.jpg k1.jpg k2.jpg 2>/dev/null | tail -n 1
bash "$SKILL_DIR/scripts/rozbieznosc.sh" k0.jpg k2.jpg
bash "$SKILL_DIR/scripts/rozbieznosc.sh" wyr_0000.tif wyr_0002.tif
magick identify -format '%f %wx%h\n' wyr_0002.tif
# oczekiwane: Written aligned images to files with prefix "wyr_"
# oczekiwane: rozbieznosc k0.jpg k2.jpg: 0.139
# oczekiwane: rozbieznosc wyr_0000.tif wyr_0002.tif: 0.03
# oczekiwane: wyr_0002.tif 584x389
```

### 2. Więcej punktów kontrolnych i projekt do diagnostyki

```bash przepis
bash "$SKILL_DIR/scripts/seria-z-reki.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg >/dev/null
OMP_NUM_THREADS=4 align_image_stack -p domyslnie.pto k0.jpg k1.jpg k2.jpg >/dev/null 2>&1
OMP_NUM_THREADS=4 align_image_stack -c 30 -p gesto.pto k0.jpg k1.jpg k2.jpg >/dev/null 2>&1
echo "punkty: $(grep -c '^c ' domyslnie.pto) / $(grep -c '^c ' gesto.pto)"
# oczekiwane: punkty:
```

Przy klatkach o bardzo różnej ekspozycji wiele dopasowań odpada; `-c 30` daje więcej punktów
i stabilniejsze wyrównanie (próba: 61 wobec 98 punktów). Plik `.pto` otworzysz w `hugin_executor`.

### 3. Seria do fuzji w enfuse

```bash przepis
bash "$SKILL_DIR/scripts/seria-z-reki.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg >/dev/null
OMP_NUM_THREADS=4 align_image_stack -a wyr_ -C -c 30 k1.jpg k0.jpg k2.jpg >/dev/null 2>&1
OMP_NUM_THREADS=4 enfuse -o fuzja.tif wyr_*.tif 2>/dev/null
magick fuzja.tif -alpha off fuzja.jpg && magick identify -format '%m %wx%h\n' fuzja.jpg
# oczekiwane: JPEG 584x389
```

Klatka 0 EV (`k1.jpg`) jest pierwsza, więc to ona jest wzorcem położenia.

### 4. Scalenie do HDR zamiast osobnych klatek

```bash przepis
bash "$SKILL_DIR/scripts/seria-z-reki.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg >/dev/null
OMP_NUM_THREADS=4 align_image_stack -o scena k1.jpg k0.jpg k2.jpg 2>/dev/null | tail -n 1
magick identify -format '%m %wx%h\n' scena.hdr
# oczekiwane: Written HDR output to scena
# oczekiwane: HDR 600x400
```

Plik `.hdr` wymaga dalej mapowania tonów (`oiiotool`, `darktable-cli`); do naturalnego wyniku
bez tonemappingu wybierz `-a` i `enfuse`.

### 5. Błędy: różne wymiary i obraz bez faktury

```bash przepis
magick -size 600x400 xc:gray50 a.jpg
magick -size 540x360 xc:gray60 b.jpg
align_image_stack -a x_ a.jpg b.jpg 2>&1 | grep -o 'works only with images of the same size' || true
magick -size 600x400 xc:gray60 c.jpg
align_image_stack -a x_ a.jpg c.jpg >log.txt 2>&1 || echo "kod=$?"
tail -n 1 log.txt; find . -name 'x_*' | wc -l
# oczekiwane: works only with images of the same size
# oczekiwane: kod=1
# oczekiwane: Exiting...
# oczekiwane: 0
```

## Pliki paczki

- `scripts/seria-z-reki.sh` — próbna seria przesuniętych klatek o różnej ekspozycji; do przepisów
  i do sprawdzenia opcji przed pracą na prawdziwej serii.
- `scripts/rozbieznosc.sh` — rozbieżność krawędzi dwóch klatek (0 = zgodne); uruchamiaj przed
  wyrównaniem i po nim.

## Powiązane programy

`enfuse` (fuzja ekspozycji i stos ostrości), `enblend` (szwy panoram), `hugin_executor` (panorama,
projekty `.pto`), `magick` (wymiary, spłaszczenie alfy), `oiiotool` (mapowanie tonów HDR).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `align-image-stack` · danaco-id-0946 · plik `SKILL.md`
