---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/web-images.md
temat: "Obrazy na stronę – formaty, jakość percepcyjna, srcset"
---
# Obrazy na stronę – formaty, jakość percepcyjna, srcset

Kiedy czytać ten plik: przygotowujesz zdjęcia na stronę i musisz wybrać formaty, szerokości,
progi jakości i atrybut `sizes`, albo interpretujesz tabelę ze `scripts/obrazy-www.sh`.

## Jak myśli specjalista od wydajności obrazów

1. **Jakość mierzy się, nie zgaduje.** „q=80” znaczy co innego w każdym koderze i każdym zdjęciu.
   Miarą jest metryka percepcyjna względem wzorca: **SSIMULACRA2** (`ssimulacra2 wzor.png test.png`,
   0–100; ≥ 90 nieodróżnialne z bliska, 80 wysoka jakość, 70 dobra, < 60 artefakty). Pomocniczo
   `dssim`, `butteraugli`. ssimulacra2 czyta PNG/JPEG – AVIF/WebP najpierw dekoduj (`magick x.avif x.png`).
2. **Najmniejszy plik spełniający próg** – wyszukiwanie binarne jakości (`scripts/obrazy-www.sh`).
3. **Rozmiar w pikselach ważniejszy niż koder**: obraz 2400 px wyświetlany w 600 px to 16× za dużo
   danych. `srcset` + `sizes` – przeglądarka bierze właściwą szerokość.
4. **`width`/`height` w `<img>`** – rezerwacja miejsca, brak przeskoku układu (CLS).
5. **Kolor**: na WWW sRGB; profil szerokiej gamy (P3, Adobe RGB) bez konwersji = wyblakłe barwy.

## Zmierzone 02.10.2026 (render 2400×1350, próg 80, `obrazy-www.sh`, 45 s)

| szer. | AVIF (q / B) | WebP sharp_yuv (q / B) | JPEG jpegli (q / B) |
|---|---|---|---|
| 480 | 60 / 34 874 | 82 / 35 464 | 87 / 45 178 |
| 1200 | 63 / 211 804 | 85 / 211 572 | 90 / 281 920 |
| 2400 | 66 / 697 771 | 86 / 796 608 | 85 / 745 438 |

Wnioski z pomiaru:
- **WebP bez `-sharp_yuv` nie osiągnął 80 pkt nawet przy q95** (79,4; 76,7 przy 2400 px) – próbkowanie
  barw 4:2:0 rozmywa drobne kolorowe detale. Z `-sharp_yuv`: q90 → 84,6 pkt i 278 kB (1200 px).
- **jpegli vs libjpeg** przy 80 pkt (1200 px): `cjpegli -q 90` 282 kB, `cjpeg -quality 94` 346 kB →
  jpegli o 19% mniej. libjpeg q85 dawał tylko 74,9 pkt – „q85 wystarcza” to mit dla szczegółowych zdjęć.
- AVIF i WebP (sharp_yuv) zbliżone na małych szerokościach; AVIF wygrywa na dużych.
- Kolejność `<source>`: AVIF, WebP, fallback JPEG.

## Inne decyzje

| Sytuacja | Decyzja |
|---|---|
| zdjęcie, gradient | AVIF/WebP/JPEG jak wyżej |
| zrzut ekranu, grafika z tekstem, płaskie barwy | PNG → `oxipng -o 4 --strip safe`; stratnie `pngquant --quality 70-90` (sprawdź ssimulacra2); WebP lossless |
| logo, ikony | SVG (`inkscape`, `svgo`), raster tylko jako zapas |
| obraz LCP (nad zgięciem) | bez `loading="lazy"`, `fetchpriority="high"`, preload |
| miniatury galerii | próg 70, szerokości 320/640 |
| tło dekoracyjne rozmyte | próg 60–70, AVIF |

## `sizes` – jak liczyć

`sizes` mówi przeglądarce, jak szeroki będzie obraz w CSS **zanim** pobierze CSS: np. kolumna
treści max 720 px, pełna szerokość na telefonie → `sizes="(min-width: 760px) 720px, 100vw"`.
Bez `sizes` przeglądarka zakłada 100vw i pobierze za duży plik na desktopie z wąską kolumną.

## Skrypt: wywołanie i wynik

```bash
bash scripts/obrazy-www.sh zdjecie.jpg www "480 1200 2400" 80
FORMATY="webp jpg" ROZMIAR_CSS="(min-width: 760px) 720px, 100vw" ALT="Opis" bash scripts/obrazy-www.sh foto.jpg www "480 960"
```

Skrypt nie powiększa (pomija szerokości większe od wzorca), skaluje w świetle liniowym z lekkim
wyostrzeniem, usuwa metadane i zapisuje `www/<nazwa>.html` ze znacznikiem `<picture>`; `width`
i `height` to wymiary wzorca (proporcje dla rezerwacji miejsca). Czas zależy od faktury zdjęcia:
640 px, jeden format — 1,2 s; zdjęcie 1920×3417 z gęstą roślinnością, 2 szerokości × 3 formaty —
97 s pod obciążeniem serwera (10.10.2026). Na tym zdjęciu próg 80 osiągnęły: 480 px AVIF q63
(185 kB), WebP q82 (188 kB), JPEG q91 (237 kB) — faktura kosztuje, więc dla takich zdjęć rozważ
próg 70.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/web-images.md`
