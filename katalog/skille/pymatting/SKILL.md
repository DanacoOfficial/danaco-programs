---
name: pymatting
description: "Wycina obiekt z dokładnymi, półprzezroczystymi krawędziami (włosy, futro, rozmycie ruchu) metodą alpha matting z trimapy — obraz z obszarami: pewny obiekt, pewne tło, pas niepewny (PyMatting 1.1.16: closed-form, KNN, LKM, shared matting, estymacja koloru pierwszego planu); wynik PNG z przezroczystością. Używaj zawsze, gdy maska z rembg albo innego modelu ma poszarpane lub twarde krawędzie na włosach i futrze, gdy masz własną trimapę albo gdy pada „popraw krawędź wycięcia”, „miękkie krawędzie włosów”, „alpha matting z trimapą”, także gdy użytkownik nie wymienia PyMatting. Automatyczne usuwanie tła bez trimapy robi rembg albo transparent-background."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0984
  program: pymatting
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.1.16"
---

# pymatting

Polecenie `pymatting` to skrypt `cutout` pakietu PyMatting zainstalowanego jako zależność środowiska
rembg. Z obrazu i trimapy liczy kanał alfa (domyślnie metodą closed-form) i kolor pierwszego planu
bez zabarwienia starym tłem, a zapisuje PNG RGBA. O jakości decyduje trimapa: szerokość pasa
niepewnego musi objąć całą strefę włosów, ale nie więcej.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pymatting` → `/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/pymatting` |
| wersja | PyMatting 1.1.16 (Python 3.13, środowisko rembg); zniknie, gdy środowisko rembg zostanie przebudowane bez niego |
| składnia | `pymatting OBRAZ TRIMAPA WYCINEK [--method cf\|sm\|knn\|lkm] [--scale S] [--radius R] [--epsilon E]` |
| czasy (320×480) | `cf` 2 s, `sm` 1,4 s, `lkm` 4,4 s, `knn` 5,5 s |

Kiedy co innego: maska bez trimapy — `rembg` (także `-a` z automatyczną trimapą); włosy i szkło
w jednym kroku — `transparent-background`; maska obiektu wskazanego punktem — `sam3`; API Pythona
z własną logiką — `python-rembg` (`from pymatting import …` w tym samym środowisku).

## Trimapa

Obraz w skali szarości tych samych wymiarów co zdjęcie: biel (≥ 0,9) — pewny obiekt, czerń
(≤ 0,1) — pewne tło, szarość — pas, w którym metoda liczy alfę. Najprościej zrobić ją z maski
`rembg -om` skryptem paczki: erozja daje pewny obiekt, dylatacja wyznacza pas.

## Przepisy

### Maska z rembg, trimapa i wycinek

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
OMP_NUM_THREADS=4 nice -n 10 rembg i -m u2netp -om foto.jpg maska.png 2>/dev/null
bash "$SKILL_DIR/scripts/trimapa-z-maski.sh" maska.png trimapa.png 6
OMP_NUM_THREADS=4 nice -n 10 pymatting foto.jpg trimapa.png wycinek.png
magick identify -format '%[channels] %wx%h\n' wycinek.png
# oczekiwane: trimapa 320x480, poziomy szarości: 3
# oczekiwane: srgba 4.0 320x480
```

Promień pasa 6 px pasuje do zdjęcia 320 px; dla zdjęcia 1600 px i włosów zacznij od 15–25 px.
Wynik obejrzyj na kontrastowym tle (`magick wycinek.png -background '#3366cc' -flatten k.jpg`).

### Porównanie metod

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 240x foto.jpg
OMP_NUM_THREADS=4 nice -n 10 rembg i -m u2netp -om foto.jpg maska.png 2>/dev/null
bash "$SKILL_DIR/scripts/trimapa-z-maski.sh" maska.png trimapa.png 5 >/dev/null
for m in cf sm lkm; do
  OMP_NUM_THREADS=4 pymatting foto.jpg trimapa.png w-$m.png --method $m && echo "$m $(magick w-$m.png -alpha extract -format '%[fx:mean]' info:)"
done
# oczekiwane: cf 0.
# oczekiwane: lkm 0.
```

`cf` (closed-form) jest domyślna i zwykle najlepsza; `sm` (shared matting) najszybsza do podglądu;
`lkm` z większym `--radius` lepiej radzi sobie z szerokim pasem; `knn` bywa najwolniejsza.

### Pułapki trimapy i skali

```bash przepis
magick -size 200x120 gradient:navy-orange foto.png
magick -size 200x120 xc:gray50 szara.png
pymatting foto.png szara.png x.png 2>&1 | tail -1 || true
magick -size 200x120 xc:black -fill white -draw 'rectangle 60,30 140,90' -fill gray50 -draw 'rectangle 50,20 150,100' -fill white -draw 'rectangle 70,40 130,80' tri.png
pymatting foto.png tri.png pol.png --scale 0.5
magick identify -format 'po skali %wx%h\n' pol.png
# oczekiwane: Trimap did not contain background values
# oczekiwane: po skali 100x60
```

`--scale 0.5` zmniejsza też wynik — przy dużych zdjęciach oszczędza pamięć, ale wycinek trzeba potem
złożyć z maską powiększoną do oryginału albo liczyć na kopii zmniejszonej świadomie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Trimap did not contain background values` / `foreground values` | brak czerni albo bieli w trimapie | skrypt `trimapa-z-maski.sh`, sprawdź `%k` (3 poziomy) |
| `cannot reshape array of size … into shape …` | różne wymiary obrazu i trimapy | trimapę rób z maski tego samego obrazu |
| wynik dwa razy mniejszy | `--scale 0.5` | skaluj świadomie albo bez `--scale` |
| bardzo dużo RAM na dużym zdjęciu | `cf` buduje macierz dla pasa niepewnego | węższy pas, `--method sm`, zmniejszona kopia |
| obwódka starego tła w krawędziach | zbyt szeroki pas na jednolitym tle | zmniejsz promień w skrypcie |

## Pliki paczki

- `scripts/trimapa-z-maski.sh` — uruchom, by z maski (`rembg -om`, `sam3`) zrobić trimapę z pasem
  niepewnym o zadanym promieniu.

## Powiązane programy

`rembg`, `python-rembg`, `transparent-background`, `sam3`, `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pymatting` · danaco-id-0984 · plik `SKILL.md`
