---
name: gifsicle
description: "Optymalizuje i edytuje animowane GIF bez renderowania od nowa (Gifsicle 1.96): -O3 koduje tylko zmiany między klatkami (bezstratnie, na animacjach z nieruchomym tłem nawet −78%), --lossy i --colors zmniejszają ze stratą, a także skalowanie, kadrowanie, zmiana tempa i pętli, wycinanie i łączenie klatek oraz inspekcja struktury pliku. Używaj zawsze, gdy zlecenie dotyczy istniejącego GIF-a: „zmniejsz GIF do maila”, „przyspiesz animację”, „wytnij klatkę”, „przytnij GIF”, „GIF za ciężki do komunikatora”. Nowy GIF z wideo przygotuj ffmpeg9 z paletą, a animację na stronę zapisz jako MP4 lub WebP (ffmpeg9, cwebp) — przy ruchu kamery są kilkadziesiąt razy mniejsze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0966"
  program: "gifsicle"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "1.96"
---

# gifsicle

Narzędzie do struktury pliku GIF: klatek, opóźnień, palet i sposobu nakładania klatek. Najważniejsza
funkcja to optymalizacja `-O3`, która zapisuje w kolejnych klatkach tylko prostokąt zmian
z przezroczystością w miejscu pikseli niezmienionych — bez żadnej straty jakości. Pozostałe
operacje (skalowanie, tempo, kadr, wybór klatek) wykonuje bez rozpakowywania animacji do rastrów.

## Kiedy `gifsicle`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| istniejący GIF jest za duży | `gifsicle -O3`, potem ewentualnie `--lossy=30…40` |
| zmiana tempa, pętli, wymiarów, wycięcie klatek z GIF-a | `gifsicle` |
| nowy GIF z wideo albo sekwencji zdjęć | `ffmpeg9` z `palettegen`/`paletteuse` (przepis w `references/gif-czy-wideo.md`), potem `gifsicle -O3` |
| animacja na stronę WWW | MP4/WebM w `<video autoplay muted loop playsinline>` (`ffmpeg9`) albo animowany WebP |
| pojedynczy obraz statyczny | PNG (`oxipng`, `pngquant`) albo WebP — nie GIF |
| obróbka treści klatek (napisy, filtry) | `magick`, `ffmpeg9` |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `gifsicle` (`/danaco-nexus/danaco-programs/bin/gifsicle` → `/usr/bin/gifsicle`, pakiet `gifsicle` 1.96-1build1) |
| wersja | `gifsicle --version` → `LCDF Gifsicle 1.96` |
| tryb | CPU, bez okna; `-j N` dodaje wątki przy skalowaniu |

```bash
gifsicle [opcje] wejscie.gif [selekcja klatek] -o wynik.gif
gifsicle -O3 --lossy=40 animacja.gif -o animacja-min.gif
```

Bez `-o` wynik idzie na stdout; z `-b` program nadpisuje pliki wejściowe.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-O1`, `-O2`, `-O3` | optymalizacja klatek (bezstratna); `-O3` próbuje najwięcej metod |
| `--lossy=N` | stratne dopasowanie kolorów pod kompresję LZW; 30–40 umiarkowanie, 80 i więcej wyraźne smugi |
| `-k N`, `--colors N` | redukcja palety (na zdjęciach niszczy obraz) |
| `-f`, `--dither`; `--color-method` | dithering i metoda doboru kolorów przy redukcji |
| `--resize WxH`, `--resize-width W`, `--resize-fit WxH` | skalowanie wszystkich klatek |
| `--crop X,Y+WxH` | kadr wszystkich klatek |
| `-d N` | opóźnienie klatki w setnych sekundy (10 = 0,10 s) |
| `-l[=N]`, `--no-loopcount` | pętla bez końca / N razy / bez pętli |
| `'#N'`, `'#N-M'`, `--delete '#N'` | wybór i usuwanie klatek (numeracja od 0) |
| `-U`, `--unoptimize` | rozpakowanie optymalizacji przed edycją pojedynczych klatek |
| `-I`, `--sinfo`, `--cinfo` | informacja o pliku, rozmiarach klatek i paletach |
| `-m`, `--merge` | połącz kilka GIF-ów w jedną animację |
| `-b`, `--batch` | modyfikuj pliki w miejscu |

## Zasady

1. **`-O3` pomaga tylko przy nieruchomym tle.** Animacja interfejsu z ruchomym elementem na stałym tle:
   835 047 → 179 896 B (−78%), klatki identyczne (`magick compare -metric AE` = 0). Najazd kamery na
   zdjęcie (każdy piksel się zmienia): 857 254 → 857 313 B — nic. Wtedy zmniejsz liczbę klatek
   i pikseli albo przejdź na wideo.
2. **`--lossy` mierz, nie zgaduj.** Na animacji ze zdjęcia `--lossy=40` dało −22% przy ssimulacra2
   77 względem GIF-a wyjściowego, `--lossy=80` −31% przy 69. Próg 75 i wyżej utrzymuj dla treści
   z twarzami i tekstem (`scripts/ocena-gif.sh`).
3. **`--colors` na zdjęciach niszczy obraz** (64 kolory: ssimulacra2 43 względem 83 bez redukcji).
   Redukcję palety stosuj do grafiki płaskiej.
4. **Największe oszczędności daje mniej danych:** mniej klatek, mniejsze wymiary, krótsza pętla.
   `--resize-width 240` z 320 px dało −42% przy zachowanej czytelności.
5. **Ostrzeżenie `too many colors, using local colormaps`** po `--lossy` jest normalne: klatki
   dostają własne palety. Nie jest błędem; `--colors 256` wymusza jedną paletę.
6. **Edycja pojedynczych klatek zoptymalizowanego GIF-a** wymaga `-U`, inaczej klatka zawiera tylko
   prostokąt zmian.
7. **GIF czy wideo:** dla animacji ze zdjęć MP4 H.264 był 76 razy mniejszy od GIF-a przy wyższej
   jakości (`references/gif-czy-wideo.md`). GIF zostaw tam, gdzie wideo nie działa: e-mail, część
   komunikatorów, systemy wymagające GIF.

## Przepisy

### 1. Animacja z nieruchomym tłem: `-O3` bez straty

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -crop 320x240+0+60 +repage tlo.png
for i in $(seq 0 11); do
  magick tlo.png -fill '#e0662a' -draw "rectangle $((20+i*20)),100 $((50+i*20)),130" k$(printf %02d "$i").png
done
magick -delay 8 -loop 0 k*.png ui.gif
gifsicle -O3 ui.gif -o ui-min.gif 2>/dev/null
echo "$(stat -c%s ui.gif) -> $(stat -c%s ui-min.gif)"
magick ui.gif -coalesce a-%02d.png; magick ui-min.gif -coalesce b-%02d.png
magick compare -metric AE a-07.png b-07.png null: 2>&1; echo
test "$(stat -c%s ui-min.gif)" -lt "$(( $(stat -c%s ui.gif) / 2 ))" && echo "o-ponad-polowe-mniej"
# oczekiwane: 0 (0)
# oczekiwane: o-ponad-polowe-mniej
```

### 2. Kompresja stratna z pomiarem jakości klatek

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
for i in $(seq 0 7); do magick zdjecie.jpg -crop 320x240+$((i*30))+60 +repage k$(printf %02d "$i").png; done
magick -delay 10 -loop 0 k*.png pan.gif
gifsicle -O3 --lossy=40 pan.gif -o pan-40.gif 2>/dev/null
"$SKILL_DIR/scripts/ocena-gif.sh" pan.gif pan-40.gif
# oczekiwane: klatek=8 ssimulacra2 srednio=
```

### 3. Informacja o pliku, szybsze tempo i krótsza pętla

```bash przepis
magick -size 200x120 xc:white \( -clone 0 -fill red -draw 'circle 60,60 60,20' \) \
  \( -clone 0 -fill blue -draw 'circle 140,60 140,20' \) -delete 0 -set delay 40 -loop 0 kolka.gif
gifsicle -d 10 --loopcount=3 kolka.gif -o szybkie.gif
gifsicle -I szybkie.gif
# oczekiwane: 2 images
# oczekiwane: loop count 3
# oczekiwane: delay 0.10s
```

### 4. Miniatura: pierwsza klatka i zmniejszona animacja

```bash przepis
magick -size 320x240 xc:white \( -clone 0 -fill '#1a2b6d' -draw 'rectangle 40,40 280,200' \) \
  \( -clone 0 -fill '#e0662a' -draw 'circle 160,120 160,30' \) -delete 0 -set delay 20 -loop 0 anim.gif
gifsicle anim.gif '#0' -o pierwsza.gif
gifsicle --resize-width 160 -O3 anim.gif -o mala.gif
magick identify -format '%f %wx%h\n' pierwsza.gif 'mala.gif[0]'
# oczekiwane: pierwsza.gif 320x240
# oczekiwane: mala.gif 160x120
```

### 5. Kadr i usunięcie klatki

```bash przepis
magick -size 300x200 xc:white \( -clone 0 -fill red -draw 'rectangle 0,0 150,100' \) \
  \( -clone 0 -fill green -draw 'rectangle 150,100 300,200' \) \( -clone 0 -fill blue -draw 'circle 150,100 150,40' \) \
  -delete 0 -set delay 30 -loop 0 trzy.gif
gifsicle --crop 50,25+200x150 trzy.gif --delete '#1' -o wynik.gif
gifsicle -I wynik.gif | head -2
# oczekiwane: 2 images
# oczekiwane: logical screen 200x150
```

## Wyniki prób i wydajność (2026-10-10, danaco-nexus)

| Animacja 320×240, 12 klatek | Wynik | ssimulacra2 klatek |
|---|---|---|
| UI na nieruchomym zdjęciu, `-O3` | 835 047 → 179 896 B (−78%) | identyczne |
| najazd kamery na zdjęcie, `-O3` | 857 254 → 857 313 B | identyczne |
| ten sam najazd, `-O3 --lossy=40` | 667 326 B (−22%), 0,64 s | 77,1 (min 75,4) |
| `-O3 --lossy=80` | 590 348 B (−31%), 0,23 s | 68,8 (min 67,5) |
| `-O3 --colors 64` | 499 281 B (−42%) | 43 |
| `-O3 --resize-width 240` | 495 777 B (−42%), 0,18 s | — (inne wymiary) |

`-O3` na tych plikach trwał 0,05 s. Ocena 12 klatek skryptem `ocena-gif.sh` — około 1 s na wariant.

## Pliki paczki

- `scripts/ocena-gif.sh` — uruchom przed wyborem `--lossy`, `--colors` albo innego wariantu: liczy
  średnie i najniższe ssimulacra2 klatek względem wzorca (te same wymiary i liczba klatek).
- `references/gif-czy-wideo.md` — czytaj, gdy decydujesz o formacie animacji na stronę albo budujesz
  GIF z wideo (pomiar GIF, WebP i MP4 na tym samym materiale, przepis z paletą `ffmpeg9`).

## Powiązane programy

`ffmpeg9` (GIF z wideo z paletą, konwersja na MP4/WebM), `cwebp`, `img2webp` (animowany WebP),
`magick` (składanie klatek, `-coalesce`), `ssimulacra2` (pomiar jakości klatek), `oxipng`,
`pngquant` (obrazy statyczne).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gifsicle` · danaco-id-0966 · plik `SKILL.md`
