---
skill: gifsicle
danaco-id: danaco-id-0966
program: gifsicle
plik: references/gif-czy-wideo.md
temat: "GIF czy wideo: pomiar formatów animacji i GIF z wideo"
---
# GIF czy wideo: pomiar formatów animacji i GIF z wideo

Kiedy czytać ten plik: decydujesz, w jakim formacie opublikować animację (strona, e-mail,
komunikator), albo musisz zrobić GIF z wideo lub sekwencji zdjęć i chcesz najlepszej jakości
przy danym rozmiarze.

## Pomiar na animacji ze zdjęcia (02.10.2026)

Materiał: 3 s, 15 kl/s, 480×320, powolny najazd kamery na zdjęcie (gradienty nieba, faktury) —
typowy animowany baner. Jakość: średnie ssimulacra2 trzech klatek względem źródła wideo.

| Wariant | Rozmiar | ssimulacra2 |
|---|---|---|
| `ffmpeg9 -i src.mp4 x.gif` (bez własnej palety) | 964 KB | 26,4 |
| paleta `palettegen=stats_mode=diff` + `paletteuse=dither=sierra2_4a` | 3,51 MB | 74,7 |
| to samo + `gifsicle -O3` | 3,51 MB | 74,7 |
| paleta + `dither=bayer:bayer_scale=3` | 2,90 MB | 76,6 |
| paleta + `dither=none` | 2,79 MB | 78,7 |
| `gifsicle -O3 --lossy=80` | 2,45 MB | 63,9 |
| `gifsicle -O3 --lossy=150` | 2,27 MB | 56,3 |
| `gifsicle -O3 --colors 64` | 2,29 MB | 19,9 |
| animowany WebP (`libwebp -quality 75`) | 459 KB | 71,7 |
| MP4 H.264 `-crf 26` | **46 KB** | **80,3** |

Wnioski:

- Animację ze zdjęć i gradientów publikuj jako MP4/WebM w `<video autoplay muted loop playsinline>`:
  tu 76 razy mniejsza przy wyższej jakości. GIF tylko tam, gdzie wideo nie działa.
- GIF bez własnej palety jest bezużyteczny (26,4). Zawsze dwa przebiegi: `palettegen` → `paletteuse`.
- Dithering zwiększa rozmiar i przy płynnym ruchu nie poprawia jakości — `dither=none` był
  najlepszy i najmniejszy. Przy gradientach bez ruchu sprawdź `bayer`.
- `gifsicle -O3` nic nie daje, gdy cała klatka się zmienia; działa przy nieruchomym tle (interfejs,
  wykres, animacja logo).
- Największe oszczędności: mniej klatek i pikseli (`fps=10,scale=360:-1` → 1,27 MB), krótsza pętla.

## GIF najlepszej jakości z wideo

```bash
ffmpeg9 -i src.mp4 -vf "fps=12,scale=400:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=none" -y wynik.gif
gifsicle -O3 wynik.gif -o wynik-min.gif
```

Wynik na materiale z tabeli: 1,71 MB (12 kl/s, 400 px). Jakość wariantów porównuj skryptem
`scripts/ocena-gif.sh` (wzorzec i wariant w tych samych wymiarach i z tą samą liczbą klatek).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gifsicle` · danaco-id-0966 · plik `references/gif-czy-wideo.md`
