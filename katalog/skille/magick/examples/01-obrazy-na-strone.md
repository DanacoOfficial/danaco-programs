# Przykład 1: zdjęcie na stronę – 3 szerokości × 3 formaty z jakością z pomiaru

**Zadanie.** Zdjęcie 2400×1350 (render pawilonu z `zasoby/3d/blender-studio`, zmniejszony) na stronę
w pełnej szerokości; najmniejsza waga przy wysokiej jakości.

```bash
bash scripts/obrazy-www.sh zdjecie.jpg www "480 1200 2400" 80
```
Wynik (02.10.2026, 45 s): tabela w `references/obrazy-www.md` (AVIF 1200 px: q63, 211 804 B;
WebP q85, 211 572 B; JPEG q90, 281 920 B; wszystkie ≥ 80 pkt SSIMULACRA2). Wygenerowany znacznik:
```html
<picture>
  <source type="image/avif" srcset="zdjecie-480.avif 480w, zdjecie-1200.avif 1200w, zdjecie-2400.avif 2400w" sizes="100vw">
  <source type="image/webp" srcset="zdjecie-480.webp 480w, zdjecie-1200.webp 1200w, zdjecie-2400.webp 2400w" sizes="100vw">
  <img src="zdjecie-1200.jpg" srcset="zdjecie-480.jpg 480w, zdjecie-1200.jpg 1200w, zdjecie-2400.jpg 2400w" sizes="100vw"
       width="2400" height="1350" loading="lazy" decoding="async" alt="">
</picture>
```
**Ocena.** Telefon (480 px) pobierze 35 kB zamiast 824 kB oryginału (−96%). Pierwsza wersja
skryptu bez `-sharp_yuv` dawała WebP poniżej progu przy q95 – pomiar wykrył problem, którego przy
„q=80 na oko” nikt by nie zauważył, a JPEG w libjpeg potrzebowałby q94 (346 kB) zamiast jpegli q90
(282 kB). Uzupełnij `alt` i `sizes` wg układu strony.
