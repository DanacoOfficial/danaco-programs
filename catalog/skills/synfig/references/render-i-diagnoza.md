---
skill: synfig
danaco-id: danaco-id-1173
program: synfig
plik: references/render-i-diagnoza.md
temat: "Render Synfig: formaty wyjścia, wątki, pętle, objaw przyczyna naprawa i lista kontrolna"
---

# Render i diagnoza

## Kiedy czytać ten plik

Czytaj, gdy render jest wolny, wynik ma zły format albo zacina się w pętli, oraz przy dostawie na stronę.

## Formaty wyjścia

| Cel | Droga |
|---|---|
| film na stronę | `scripts/render.sh scena.sif wynik.mp4` (PNG → H.264 yuv420p, `faststart`) |
| nakładka z przezroczystością | scena bez `solid_color`, `PRZEZROCZYSTOSC=1 … wynik.webm` (VP9 `yuva420p`) |
| GIF | `render.sh … wynik.gif` (paleta liczona z całości, bez pasów jak przy GIF-ie z Synfig) |
| klatki | `render.sh … wynik.png` zapisuje `wynik_0000.png`… |
| jedna klatka | `synfig -q -T 4 scena.sif -t png --time=1s -o klatka.png` |

Rozmiar nadpisują `-w` i `-h` (w `render.sh` dwa ostatnie argumenty); proporcje sceny mają się zgadzać, inaczej obraz jest przycięty.

## Wątki i czas

Synfig domyślnie bierze wszystkie rdzenie (`rendering threads 32`): zawsze `-T 4` (`WATKI` w `render.sh`) i `nice -n 10`.
Scena 640×360 z 49 klatkami renderuje się w kilka sekund; kolejne sekundy kosztują proporcjonalnie.

## Pętle

Czas końcowy jest włączny, więc scena `0s–1s` przy 24 kl./s ma 25 klatek, a ostatnia równa się pierwszej. W pętli odtwarzanej
w kółko daje to zacięcie. `PETLA=1` pomija ostatnią klatkę; `kontrola-petli.sh` porównuje szew ze zwykłym krokiem
(PSNR ostatniej do pierwszej klatki bliski PSNR dwóch sąsiednich oznacza płynną pętlę, wartość dużo wyższa to zdublowana klatka).

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nieczytelne znaki w napisach | błąd warstw `text` przy powtórzonej czcionce | napisy PNG (`napisy-i-kolory.md`) |
| `Zła wartość "ease" w <before>` | nieznana interpolacja | `halt`, `linear`, `constant`, `clamped`, `auto` |
| `Nierozpoznana zmienna kanwy` | zła nazwa w `--canvas-info` | `frame_rate`, `time_start`, `time_end`, `frame_end`, `w`, `h` |
| kolory jaśniejsze niż w pliku | gamma 2.2 | gamma 1.0 i sRGB |
| `Nie można załadować pliku` | błąd składni XML | `--canvas-info=all`, popraw znacznik |
| MP4 bez odtwarzania w Safari | `yuv444p` z `-t ffmpeg` | `render.sh` (yuv420p) |
| pętla zacina się | zdublowana klatka | `PETLA=1` |
| obraz przycięty | inne proporcje `-w`, `-h` niż sceny | te same proporcje |
| import nie pokazuje obrazu | ścieżka względem innego katalogu | ścieżka względem pliku `.sif` |

## Lista kontrolna

Przed renderem: gamma 1.0 i kolory sRGB, czasy z jednostką, napisy jako obrazy, `-T 4`.
Po renderze: `render.sh` wypisał kodek, wymiary i liczbę klatek zgodne z oczekiwaniem; siatka klatek obejrzana narzędziem Read
(napisy czytelne, ruch bez skoków); dla pętli `petla-ok`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synfig` · danaco-id-1173 · plik `references/render-i-diagnoza.md`
