---
skill: gifski
danaco-id: danaco-id-1135
program: gifski
plik: references/quality-and-formats.md
temat: "Dobór jakości do rozmiaru, pomiar SSIM, GIF a WebP, AVIF i MP4, animacje interfejsu"
---

# gifski — jakość, rozmiar i wybór formatu

Kiedy czytać ten plik: gdy GIF wychodzi za duży albo za słaby, gdy trzeba uzasadnić wybór formatu
animacji klientowi, albo gdy GIF ma pokazać interfejs (nagranie ekranu, demo).

## Pomiary na jednym materiale

4-sekundowy najazd kamery na zdjęcie, 640×360, 15 kl./s (pomiary z 29.09.2026, gifski 1.34.0):

| Opcje gifski | Rozmiar | Czas |
|---|---|---|
| `-Q 90` | 5,26 MB | 1,02 s |
| `-Q 85` | 4,47 MB | 0,97 s |
| `-Q 70` | 2,95 MB | 0,79 s |
| `-Q 50` | 1,25 MB | 0,52 s |
| `-Q 90 --lossy-quality 60` | 4,33 MB | 1,03 s |
| `-Q 90 --motion-quality 50` | 2,81 MB | 0,73 s |
| `-Q 90 --extra` | 5,33 MB | 1,65 s |

| Format tego samego klipu | Rozmiar | Uwagi |
|---|---|---|
| GIF gifski `-Q 90` | 5,26 MB | SSIM 0,943 |
| GIF ffmpeg `palettegen` + `paletteuse` | 9,20 MB | SSIM 0,956 |
| GIF ffmpeg bez palety | 3,12 MB | SSIM 0,705, pasmowanie |
| WebP animowany (`libwebp_anim`, q 80) | 1,39 MB | przeglądarki tak, część komunikatorów nie |
| AVIF animowany (`avifenc -s 8 -q 60`) | 0,08 MB | nowoczesne przeglądarki |
| MP4 H.264 CRF 23 | 0,16 MB | najlepszy, gdy wolno wideo |

## Dobór -Q do progu SSIM

Porównaj GIF ze źródłem przeskalowanym do tych samych wymiarów i klatkażu:

```bash
ffmpeg -v error -i anim.gif -i film.mp4 -lavfi \
 "[0:v]scale=640:360,format=yuv420p[a];[1:v]fps=15,scale=640:360,format=yuv420p[b];[a][b]ssim" -f null - 2>&1 | grep -o 'All:[0-9.]*'
```

Zmierzone: `-Q 90` 0,943, `-Q 70` 0,897, `-Q 50` 0,817. Dla dokumentacji wystarcza SSIM ≥ 0,9.

## Animacje interfejsu są tanie

gifski koduje w kolejnych klatkach tylko zmieniony fragment. 40 klatek 640×360 z rosnącym paskiem
postępu i napisem zajęło 37,8 KB — 118 razy mniej niż film tej samej rozdzielczości. Nagrania ekranu
i demo interfejsu są dla GIF dobre; najazdy kamery, szum i ruch całego kadru — drogie.

## Stały kolor marki

`--fixed-color 1a2b6d` umieszcza kolor w palecie każdej klatki (sprawdzone `gifsicle --cinfo`: 12 z 12
klatek), więc tło strony albo kolor logo nie jest przybliżany innym odcieniem.

## Czego nie robić

- `gifsicle -O3` na wyniku gifski powiększył plik z 4,47 do 5,14 MB — wynik jest już zoptymalizowany.
- `--fast-forward` skraca tylko opóźnienia (te same klatki, ten sam rozmiar); mniejszy plik daje
  niższy `--fps` albo krótszy wycinek.
- Opóźnienia GIF mają rozdzielczość 1/100 s; przy 15 kl./s gifski przeplata 4/100 i 8/100 s, żeby
  zachować czas.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gifski` · danaco-id-1135 · plik `references/quality-and-formats.md`
