---
skill: avifenc
danaco-id: danaco-id-0947
program: avifenc
plik: references/measurements.md
temat: "avifenc: pomiary jakości, szybkości i wsadów"
---

# avifenc: pomiary jakości, szybkości i wsadów

Kiedy czytać ten plik: dobierasz `-q` i `-s` dla serii zdjęć, planujesz wsad setek plików albo musisz
uzasadnić wybór AVIF zamiast WebP lub PNG liczbami.

## Jakość a rozmiar (zdjęcie lotnicze 1920×3417, JPEG 2,15 MB, 29.09.2026)

| `-q` | Rozmiar AVIF | PSNR |
|---|---|---|
| 40 | 644 290 B | 30,2 dB |
| 50 | 1 006 014 B | 33,3 dB |
| 60 | 1 404 099 B | 37,7 dB |
| 70 | 1 625 838 B | 39,7 dB |
| 80 | 1 853 414 B | 42,9 dB |
| 90 | 2 279 899 B | 46,6 dB — większy niż źródłowy JPEG |

Ten sam `-q 60` dał 27 KB dla zwykłego zdjęcia 1920×1368 i 1,4 MB dla zdjęcia pełnego drobnej
faktury — rozmiar zależy od treści, więc jakość dobieraj na kilku reprezentatywnych zdjęciach serii.
Dla stron zwykle 55–70, dla zdjęć wizerunkowych 75 i więcej.

## AVIF kontra WebP i PNG

| Materiał | Wynik |
|---|---|
| zdjęcie 1920×1368 (JPEG 179 KB) | AVIF `-q 60` 27,6 KB przy PSNR 45,46 dB; WebP `-q 80` 43,4 KB przy 45,28 dB |
| obraz z alfą 600×428 (PNG 195 KB) | AVIF `--qalpha 60` 11,4 KB, `--qalpha 100` 14,4 KB |
| animacja 3 klatki 400×300 | GIF 193 KB, AVIF 50 KB |
| zdjęcie bezstratnie (`-l`) | AVIF 1,82 MB, PNG 1,48 MB — PNG mniejszy |

## Szybkość kodera (`-q 60`)

| `-s` | zdjęcie lotnicze | czas | zdjęcie 1920×1368 | czas |
|---|---|---|---|---|
| 2 | 1 404 702 B | 4,96 s | 25 782 B | 1,21 s |
| 4 | 1 407 741 B | 1,30 s | 25 848 B | 0,56 s |
| 6 (domyślnie) | 1 404 099 B | 0,28 s | 27 328 B | 0,08 s |
| 10 | 1 385 374 B | 0,13 s | 28 863 B | 0,03 s |

`-s 4` daje co najwyżej około 6% mniejszy plik kosztem 4–7 razy dłuższego kodowania. Do wsadów
zostaw `-s 6`, `-s 2`–`4` tylko dla pojedynczych, kluczowych obrazów.

## Wątki i wsady

Jedno zdjęcie 1920×3417: `-j 1` 2,12 s, `-j 4` 0,64 s, `-j 8` 0,41 s, `-j all` (32 wątki) 0,28 s.
Wsad 24 zdjęć: szeregowo z `-j all` 3,2 s, równolegle 8 procesów po `-j 4` 1,1 s. Na współdzielonym
serwerze ograniczaj liczbę procesów i dodawaj `nice -n 10`; skalowanie z kodowaniem w jednym kroku
szybciej zrobi `vipsthumbnail … --path '%s.avif[Q=60]'` (ten sam koder aom, 0,20 s na zdjęcie).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `avifenc` · danaco-id-0947 · plik `references/measurements.md`
