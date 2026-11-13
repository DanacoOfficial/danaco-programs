---
skill: cwebp
danaco-id: danaco-id-0955
program: cwebp
plik: references/measurements-and-animations.md
temat: "cwebp: pomiary, animacje i warianty do srcset"
---

# cwebp: pomiary, animacje i warianty do srcset

Kiedy czytać ten plik: dobierasz `-q` i `-m` dla serii zdjęć, kodujesz duże obrazy, robisz animowany
WebP z GIF-a albo z klatek PNG, przygotowujesz warianty szerokości do `srcset` i `<picture>`.

## Zdjęcie 1200×1198 (JPEG 215 264 B, pomiar 29.09.2026)

| Opcje | Rozmiar | Czas | SSIM Total (dB) |
|---|---|---|---|
| `-q 50` | 53 912 B | 0,08 s | 11,93 |
| `-q 75` (domyślnie) | 78 700 B | 0,08 s | 13,36 |
| `-q 80` | 102 486 B | 0,09 s | 14,54 |
| `-q 90` | 177 744 B | 0,09 s | 17,64 |
| `-q 80 -m 6` | 95 534 B | 0,16 s | — |
| `-q 80 -m 6 -sharp_yuv` | 97 092 B | 0,22 s | — |
| `-preset photo -q 80` | 98 664 B | 0,10 s | — |

`-m 6` daje około 7% mniejszy plik za dwukrotny czas — przy stronach budowanych raz zawsze się
opłaca. SSIM w decybelach to `−10·log10(1 − SSIM)`: 14,54 dB oznacza SSIM około 0,965.

Ta sama jakość w innych formatach (SSIM względem źródła): AVIF `-q 60 -s 6` 68 413 B (0,979), WebP
`-q 80 -m 6` 95 534 B (0,977), JPEG `jpegoptim --max=80` 190 366 B (0,991). AVIF był o 28% mniejszy
od WebP. Przy wysokiej jakości WebP ma sufit wynikający z próbkowania 4:2:0 — progu ssimulacra2 85
na części zdjęć nie osiąga nawet przy `-q 98`.

## Grafika płaska (PNG → WebP)

| Plik | `-lossless` | `-lossless -z 9` | `-near_lossless 60` | `-q 80` |
|---|---|---|---|---|
| zrzut interfejsu 640×360 (6 734 B) | 986 B | 988 B | 986 B | 2 066 B |
| logo z cieniem 632×332 (46 594 B) | 7 664 B | 7 340 B | 7 114 B | 7 196 B |

Przezroczystość w trybie stratnym (logo): `-q 80` 7 214 B; `-alpha_q 50` 5 378 B (mniej dokładny
cień); `-noalpha` 4 448 B z czarnym tłem; `-blend_alpha 0xffffff` 4 966 B z białym tłem.

## Duże obrazy (4800×4792)

| Opcje | Rozmiar | Czas, pamięć |
|---|---|---|
| `-q 80` | 480 262 B | 1,13 s, 108 MB |
| `-q 80 -mt` | 480 262 B | 1,05 s |
| `-q 80 -m 6 -mt` | 474 148 B | 1,45 s |
| `-q 80 -low_memory` | 481 894 B | 2,05 s, 108 MB |
| `-lossless -mt` | 6 295 422 B | 7,05 s, 438 MB |

`-mt` przyspiesza niewiele, najwięcej daje równoległość na poziomie plików (kilka procesów naraz).
Zdjęć nie koduj bezstratnie. Szerokość i wysokość nie mogą przekraczać 16 383 px (`BAD_DIMENSION`).

## Animacje

```bash
gif2webp -quiet ui.gif -o ui.webp                    # 40 klatek: GIF 37 844 B → 19 212 B
gif2webp -quiet -lossy -q 75 ui.gif -o ui-s.webp     # 42 566 B — większy od GIF-a
img2webp -loop 0 -lossy -q 80 -d 100 k01.png k02.png k03.png -o anim.webp
webpmux -info anim.webp | grep -E 'frames|Loop'
webpmux -get frame 5 ui.webp -o klatka5.webp         # tylko zmieniony prostokąt (np. 58×70)
magick ui.webp -coalesce kl/k-%02d.png               # pełne klatki 640×360
```

Płaską animację interfejsu przepakowuj bezstratnie (połowa rozmiaru GIF-a); `-lossy` tylko dla
animacji fotograficznych. `-d` to czas klatki w milisekundach. Klatki w pliku przechowują tylko
zmieniony prostokąt — pełne kadry daje `magick … -coalesce`.

## Warianty szerokości do `srcset`

```bash
for w in 480 960 1200; do cwebp -quiet -q 80 -m 6 -resize $w 0 foto.jpg -o foto-$w.webp; done
```

```html
<picture>
  <source type="image/avif" srcset="foto-480.avif 480w, foto-960.avif 960w, foto-1200.avif 1200w">
  <source type="image/webp" srcset="foto-480.webp 480w, foto-960.webp 960w, foto-1200.webp 1200w">
  <img src="foto-960.jpg" width="1200" height="1198" alt="Opis zdjęcia" loading="lazy"
       sizes="(max-width: 600px) 100vw, 960px">
</picture>
```

Wariant 480 px ważył 20 184 B, czyli 21% pełnego — telefon pobiera go zamiast 95 KB.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cwebp` · danaco-id-0955 · plik `references/measurements-and-animations.md`
