---
name: enblend
description: "Skleja nakładające się, wcześniej rzutowane kadry w jeden obraz bez widocznych szwów (Enblend 4.2): wyznacza optymalną linię szwu w części wspólnej i miesza kadry wieloskalowo, więc różnice jasności i drobne przesunięcia nie dają ostrej krawędzi. Używaj zawsze jako ostatniego kroku panoramy po rzutowaniu kadrów (nona z Hugina, hugin_executor), przy sklejaniu kafli dużego skanu lub mapy, gdy pada „sklej panoramę bez szwów”, „widać linię łączenia kadrów”, „połącz kadry z różną jasnością”. Wejściem są TIFF-y z kanałem alfa i położeniem na wspólnym płótnie; całą panoramę od surowych zdjęć prowadzi hugin_executor, a łączenie ekspozycji lub ostrości jednego kadru robi enfuse."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0962
  program: enblend
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "4.2"
---

# enblend

Program nie wyrównuje i nie rzutuje zdjęć. Dostaje kadry już ułożone na wspólnym płótnie
(położenie w nagłówku TIFF, kanał alfa oznacza piksele kadru), szuka w części wspólnej linii szwu
przez obszary podobne w obu kadrach i miesza obrazy w piramidzie, tak że różnica jasności rozkłada
się łagodnie.

## Kiedy `enblend`, a kiedy inny program

| Sytuacja | Wybór |
|---|---|
| kadry po rzutowaniu (`nona -m TIFF_m`) do sklejenia | `enblend` |
| panorama od surowych zdjęć (punkty, optymalizacja, rzutowanie) | `hugin_executor`, który na końcu wywołuje `enblend` |
| kafle skanu lub mapy z zakładką | `enblend` |
| kilka ekspozycji albo ostrości tego samego kadru | `enfuse` |
| klatki przesunięte o kilka pikseli | `align_image_stack`, potem `enfuse` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `enblend` → `/danaco-nexus/danaco-programs/bin/enblend` (pakiet `enblend`) |
| wersja | `enblend -V` → `enblend 4.2` |
| wejście | TIFF z kanałem alfa i położeniem (`XPOSITION`, `YPOSITION`); `magick -crop` zachowuje położenie |
| wyjście | domyślnie `a.tif` — zawsze `-o`; płótno obejmujące wszystkie kadry |
| czas | 2 kadry 400×427: około 0,3 s; ustaw `OMP_NUM_THREADS=4` |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-o PLIK` | wynik |
| `-l N` | liczba poziomów mieszania (mniej = węższe przejście) |
| `--fine-mask` | maska w pełnej rozdzielczości (dokładniejszy szew, wolniej) |
| `--save-masks=SZABLON`, `--load-masks=SZABLON` | zapis i ponowne użycie masek szwu (`maska-%n.tif`) |
| `-w`, `--wrap=horizontal` | panorama 360°, szew przez brzeg obrazu |
| `-f SZERxWYS+xX+yY` | rozmiar i przesunięcie płótna |
| `-d 8\|16`, `--compression=deflate` | głębia i kompresja wyniku |
| `-a` | wstępne złożenie kadrów, które się nie nakładają |

## Zasady

1. **Bez alfy nie ruszy.** Zwykły JPEG daje `input image "k0.jpg" does not have an alpha channel`.
   Kadry dostajesz z `nona -m TIFF_m` albo przygotowujesz `magick … -alpha set` do TIFF.
2. **Położenie ma znaczenie.** Kadry bez przesunięcia (np. po `+repage`) leżą jeden na drugim;
   enblend zgłasza, że obraz „does not belong to the set”, i wynik ma wymiar jednego kadru.
   Sprawdź położenie: `magick identify -format '%f %wx%h%O\n' *.tif`.
3. **Szew mierz.** `scripts/skok.sh PLIK OD DO` podaje największy skok średniej jasności sąsiednich
   kolumn: przy kadrze rozjaśnionym o 15% zwykłe nałożenie dało skok 15 na krawędzi kadru, enblend 8–9,
   czyli tyle, ile ma sama treść zdjęcia.
4. **Duchy w części wspólnej** (ruchome obiekty) usuwa się przez kształt maski: zapisz maski
   `--save-masks`, popraw je i wczytaj `--load-masks`.
5. **Domyślny `a.tif`** nadpisuje wynik — `-o` w każdym wywołaniu.

## Przepisy

Przepisy tną próbne zdjęcie na dwa kadry z zakładką 160 px skryptem `scripts/kadry.sh` (prawy kadr
rozjaśniony o 15%, jak inna ekspozycja).

### 1. Sklejenie dwóch kadrów i pomiar szwu

```bash przepis
bash "$SKILL_DIR/scripts/kadry.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
magick lewy.tif prawy.tif -background none -layers mosaic -alpha off nalozone.png
OMP_NUM_THREADS=4 nice -n 10 enblend -o panorama.tif lewy.tif prawy.tif 2>/dev/null
magick identify -format 'panorama %wx%h\n' panorama.tif
bash "$SKILL_DIR/scripts/skok.sh" nalozone.png 231 410
bash "$SKILL_DIR/scripts/skok.sh" panorama.tif 231 410
# oczekiwane: prawy.tif 400x427+240+0
# oczekiwane: panorama 640x427
# oczekiwane: nalozone.png: skok 15 przy x=240
# oczekiwane: przy x=303
```

Skok 8–9 przy x=303 to krawędź w treści zdjęcia (oryginał ma tam ten sam skok), nie szew.

### 2. Kadr bez kanału alfa

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
magick "$Z" -crop 400x427+0+0 lewy.jpg
magick "$Z" -crop 400x427+240+0 prawy.jpg
enblend -o x.tif lewy.jpg prawy.jpg 2>&1 | grep -o 'does not have an alpha channel' || true
# oczekiwane: does not have an alpha channel
```

### 3. Kadry bez położenia

```bash przepis
bash "$SKILL_DIR/scripts/kadry.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg >/dev/null
magick prawy.tif +repage prawy-bez.tif
enblend -o zle.tif lewy.tif prawy-bez.tif 2>&1 | grep -o 'does not belong to the set' | head -n 1
magick identify -format 'wynik %wx%h\n' zle.tif
# oczekiwane: does not belong to the set
# oczekiwane: wynik 400x427
```

### 4. Zapis maski szwu do kontroli i poprawek

```bash przepis
bash "$SKILL_DIR/scripts/kadry.sh" /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg >/dev/null
OMP_NUM_THREADS=4 enblend --save-masks=maska-%n.tif -o panorama.tif lewy.tif prawy.tif 2>/dev/null
magick identify -format '%f %wx%h %[colorspace]\n' maska-1.tif
OMP_NUM_THREADS=4 enblend --load-masks=maska-%n.tif -o ponownie.tif lewy.tif prawy.tif 2>/dev/null
magick compare -metric PSNR panorama.tif ponownie.tif null: 2>&1 | awk '{printf "PSNR %.0f dB\n", $1}' || true
# oczekiwane: maska-1.tif 640x427 Gray
# oczekiwane: PSNR
```

Przy dwóch kadrach powstaje jedna maska (`maska-1.tif`); biel to obszar kadru, który ją dostał.
Po edycji maski (np. szew obchodzący przechodnia) wczytaj ją `--load-masks`. Wynik z wczytaną,
niezmienioną maską nie jest bajtowo równy pierwszemu (próba: PSNR 42 dB) — porównuj warianty
wizualnie, nie sumą kontrolną.

## Pliki paczki

- `scripts/kadry.sh` — dwa próbne kadry z alfą i położeniem; do przepisów i do sprawdzenia opcji.
- `scripts/skok.sh` — widoczność szwu pionowego jako największy skok jasności kolumn; uruchamiaj
  na wyniku i na zwykłym nałożeniu kadrów dla porównania.

## Powiązane programy

`hugin_executor` (panorama od surowych zdjęć, `nona`), `enfuse` (ekspozycje i ostrość jednego
kadru), `align_image_stack` (wyrównanie serii), `magick` (alfa, położenie, kontrola).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `enblend` · danaco-id-0962 · plik `SKILL.md`
