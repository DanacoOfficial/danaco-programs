---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/integracje.md
temat: "Współpraca fastwan z ffmpeg, ocena-estetyki, python-ocena, depthflow, sd-cpp, comfyui i hyperframes"
---

# Integracje w potoku

## Kiedy czytać ten plik

Gdy ujęcie z `fastwan` jest jednym z ogniw: dostaje obraz z innego programu, dostaje napis, ma być płynniejsze, ma wejść do filmu.

## Potok

```
koncepcja → obraz startowy (sd-cpp / comfyui) → wybór wzrokiem i ocena-estetyki
          → fastwan: warianty 5 klatek → wybór → ujęcie 17 klatek
          → ffmpeg (napis, płynność, MP4) → hyperframes (film dłuższy, ścieżka dźwiękowa)
```

## Z kim i po co

| Program | Rola | Polecenie |
|---|---|---|
| `sd-cpp`, `comfyui` | obraz startowy ujęcia: kadr i kolor wybierasz tanio jako obraz nieruchomy | wynik jako zdjęcie `-i`, przycięty do proporcji ujęcia |
| `ocena-estetyki` | ranking środkowych klatek wariantów (`OCENA=1` w `warianty.sh`) albo obrazów startowych | `ocena-estetyki --model v25 --json katalog/` |
| `python-ocena` | zgodność z opisem (ImageReward), NIQE, mapa uwagi widza dla kadru | zob. skill `python-ocena` |
| `uvq` | ocena jakości wideo bez wzorca (MOS 1–5) dla ujęcia docelowego | zob. skill `uvq` |
| `ffmpeg` | napis, płynność 32 kl./s, kodowanie MP4, sklejanie, ostatnia klatka | niżej |
| `depthflow` | gdy wystarczy ruch kamery po nieruchomym zdjęciu: szybciej i bez dryfu | zamiast `fastwan`, gdy podmiot ma stać |
| `hyperframes` | film kilkusekundowy i dłuższy: ujęcia jako klipy, tytuł, animowany tekst, muzyka | ujęcie (MP4) jako `<video>` kompozycji |
| `python-wideo` | interpolacja RIFE, gdy `minterpolate` rozmywa | zob. skill `python-wideo` |

## Receptury ffmpeg

Napis na ujęciu (model nie pisze tekstu; kroje z `zasoby/kroje`):

```bash
ffmpeg -nostdin -v error -y -i ujecie.webm -vf "drawtext=fontfile=/danaco-nexus/danaco-programs/assets/kroje/Inter[opsz,wght].ttf:text='Poranek':fontsize=44:fontcolor=white:x=(w-text_w)/2:y=h*0.82:shadowcolor=black@0.5:shadowx=2:shadowy=2" -c:v libx264 -crf 20 -pix_fmt yuv420p napis.mp4
```

Ostatnia klatka jako zdjęcie następnego ujęcia i sklejenie:

```bash
ffmpeg -nostdin -v error -y -sseof -0.1 -i a.webm -frames:v 1 -update 1 koniec-a.png
ffmpeg -nostdin -v error -y -i a.webm -i b.webm -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0" -c:v libx264 -crf 20 -pix_fmt yuv420p ab.mp4
```

Zapętlenie krótkiego ujęcia jako tło (np. 8 s z ujęcia 1 s, odbicie zamiast skoku):

```bash
ffmpeg -nostdin -v error -y -i ujecie.webm -filter_complex "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,loop=loop=3:size=64:start=0" -c:v libx264 -crf 20 -pix_fmt yuv420p tlo.mp4
```

Wynik `fastwan` jest bez dźwięku; podkład dokładaj `-shortest`. Do `hyperframes` wprowadzaj ujęcie w MP4 H.264, nie w WebM VP8.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/integracje.md`
