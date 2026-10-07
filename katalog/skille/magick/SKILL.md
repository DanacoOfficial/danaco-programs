---
name: magick
description: "Pakiet kompetencji obróbki rastrów: ImageMagick 7 (konwersja, skalowanie, kadrowanie, kompozycja, tekst, tryby mieszania, mogrify, montage, compare) plus gotowe skrypty – responsywne obrazy na stronę (AVIF/WebP/JPEG z jakością dobieraną metryką SSIMULACRA2 i gotowym <picture> srcset), komplet grafik social media z kontrolą kontrastu tekstu i strefami bezpiecznymi, mockup grafiki w perspektywie na zdjęciu, audyt plików (profil ICC, CMYK, orientacja, GPS i dane osobowe w metadanych), konwersja CMYK przez profile ICC z pomiarem TAC. Sięgaj po ten skill przy „skonwertuj/skaluj/przytnij obraz”, „przygotuj zdjęcia na stronę / srcset / WebP / AVIF”, „zmniejsz wagę obrazów bez utraty jakości”, „grafika na Facebook/Instagram/LinkedIn/story”, „dodaj tekst lub logo na zdjęciu”, „mockup logo na ścianie/szyldzie ze zdjęcia”, „znak wodny”, „miniatury wsadowo”, „porównaj dwa obrazy”, „CMYK do druku”, „usuń metadane / GPS”; to pierwszy wybór do rastrów przed specjalistycznymi koderami (cwebp, avifenc, cjpegli, oxipng)."
license: ImageMagick — Apache License 2.0 — bez ograniczeń użycia komercyjnego. Delegaty zewnętrzne (Ghostscript, Inkscape) mają własne licencje.
---

# magick – pakiet obróbki obrazów rastrowych

## Kiedy i po co

ImageMagick jest kombajnem do rastrów: każda operacja z wiersza poleceń, łańcuchowo, wsadowo.
Pakiet dokłada wiedzę i skrypty do zadań, które klienci zlecają najczęściej: lekkie i ostre obrazy
na stronę, grafiki do mediów społecznościowych, mockupy ze zdjęć, przygotowanie do druku, audyt
plików przed publikacją.

Nie używaj do: wektorów (→ `inkscape`, `resvg`), obrazów > 256 MP (→ `vips`), wideo (→ `ffmpeg`),
retuszu ręcznego (→ GIMP/Krita), usuwania tła (→ modele segmentacji, np. `rembg`).

## Model mentalny specjalisty

1. **Jakość mierz metryką percepcyjną** (SSIMULACRA2), nie parametrem kodera – „q80” znaczy co innego
   w każdym koderze i zdjęciu (zmierzone: libjpeg q85 = 74,9 pkt, jpegli q90 = 80,8).
2. **Najpierw piksele, potem koder**: właściwa szerokość (`srcset`) daje więcej niż najlepszy koder.
3. **Kolor przez profile ICC**: sRGB na ekran, profil papieru do druku; `-colorspace CMYK` to tylko
   matematyka.
4. **Czytelność mierzy się w najgorszym miejscu** (kontrast tekstu nad najjaśniejszym fragmentem).
5. **Kolejność operacji ma znaczenie** (`-auto-orient` przed `-strip`, `+repage` po `-crop`,
   skalowanie w świetle liniowym).
6. **Metadane to też treść**: GPS, autor, numer seryjny aparatu – usuwaj przed publikacją.

## Uruchamianie

`magick` (ImageMagick 7.1.2-18 Q16, `/usr/bin/magick`). Limity: 32 000 px na bok, 256 MP, 1 GiB
pamięci; odczyt z URL zablokowany. PDF czyta się (sprawdzone 02.10.2026 – dawna uwaga o zepsutym
Ghostscripcie nieaktualna). SVG – zawsze z `-density` albo lepiej `resvg`. Narzędzia obok: `cwebp`,
`avifenc`, `cjpegli`, `cjpeg`, `oxipng`, `pngquant`, `ssimulacra2`, `dssim`, `butteraugli`,
`exiftool`, `vips`. Wszystkie skrypty pakietu ustawiają `LC_ALL=C` (polski przecinek psuje `printf`).

## Przepisy

### A. Obrazy na stronę (najczęstsze)
```bash
bash scripts/obrazy-www.sh zdjecie.jpg www "480 960 1600 2400" 80      # próg SSIMULACRA2
```
Decyzje: próg 80 zdjęcia treści, 70 miniatury, 85–90 portfolio fotografa; szerokości do 2× największej
szerokości CSS; obraz LCP bez `loading="lazy"`; zrzuty ekranu i grafiki płaskie – PNG + `oxipng`.
Liczby i wnioski: `references/obrazy-www.md`, `examples/01-obrazy-na-strone.md`.

### B. Grafiki social media
```bash
LOGO_NEGATYW=logo-negatyw.svg bash scripts/social-grafiki.sh zdjecie.jpg logo.svg "Nagłówek" social 62 55
```
OG 1200×630, IG 1080×1080 i 1080×1350, story 1080×1920 ze strefami; krycie gradientu dobierane do
kontrastu 4,5:1 w najjaśniejszym miejscu; raport kontrastu logo. Zasady kompozycji:
`references/kompozycja-i-social.md`; przykład `examples/02-grafiki-social.md`.

### C. Mockup ze zdjęcia (logo na ścianie, plakat, ekran)
```bash
bash scripts/wstaw-w-perspektywe.sh zdjecie.jpg logo.png "x1,y1 x2,y2 x3,y3 x4,y4" wynik.jpg nadruk 0.85
```
Narożniki: LG, PG, PD, LD. Tryby `nadruk` (faktura przebija), `szyld` (cień), `ekran` (świeci).
Mockupy 3D (wizytówka, kubek) – skill `blender`.

### D. Audyt przed publikacją / oddaniem
```bash
bash scripts/kontrola-obrazu.sh *.jpg
magick zdjecie.jpg -auto-orient -strip czyste.jpg          # orientacja, potem metadane
```

### E. Druk
```bash
magick foto.jpg -profile /usr/share/color/icc/sRGB.icc -profile /usr/share/color/icc/ISOcoated_v2_300_bas.ICC druk.tif
```
Profile, TAC, soft proof: `references/kolor-i-druk.md`. PDF wektorowy: skill `inkscape` (`druk-cmyk.sh`).

### F. Operacje codzienne
Skalowanie, kadr, znak wodny, tekst, mogrify, montage, compare, cień, dopełnienie do kwadratu:
`references/przepisy-podstawowe.md`; geometria, `-compose`, `-fx`, generatory:
`references/operatory-zaawansowane.md`.

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| jakość obrazu WWW | SSIMULACRA2 ≥ 80 (treść), ≥ 70 (miniatury) wobec wzorca w tej samej szerokości |
| waga | wariant mobilny < 60 kB (480 px), główny < 250 kB (1200 px) dla typowego zdjęcia |
| markup | `<picture>` AVIF → WebP → JPEG, `srcset` + `sizes`, `width`/`height` |
| kolor | sRGB na WWW; druk przez profil papieru, TAC ≤ 300% (powlekany 300–330%) |
| tekst na grafice | ≥ 4,5:1 w najjaśniejszym bloku pod tekstem; logo ≥ 3:1 |
| metadane | brak GPS/autora/numerów seryjnych w publikowanych plikach |
| geometria | brak rozciągnięć (proporcje), `+repage`, orientacja poprawna |

## Lista kontrolna przed oddaniem

- [ ] Wzorzec w najwyższej jakości zachowany; pochodne wygenerowane skryptem.
- [ ] Jakość sprawdzona metryką, nie „na oko”; obraz obejrzany w 100%.
- [ ] Szerokości dobrane do układu; `sizes` zgodny z CSS.
- [ ] `kontrola-obrazu.sh`: sRGB, orientacja, brak GPS/autora.
- [ ] Grafiki z tekstem: kontrast OK we wszystkich formatach, strefy story.
- [ ] Druk: profil papieru, TAC; PDF wektorowy przez `inkscape`.
- [ ] Pliki próbne usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

`inkscape` (logo i warianty → PNG/SVG do kompozycji) → **magick** (kompozycja, warianty, audyt) →
`cwebp`/`avifenc`/`cjpegli`/`oxipng` (kodowanie) → strona; `blender`/`logo3d` (rendery →
postprodukcja tutaj); `exiftool` (selektywne metadane); `vips` (ogromne pliki); `ffmpeg`
(sekwencje → wideo); `shot-scraper`/`playwright` (zrzuty stron → przegląd montage).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| obrazy na stronę, srcset, formaty, jakość | `scripts/obrazy-www.sh`, `references/obrazy-www.md`, `examples/01-…` |
| grafiki social, tekst na zdjęciu | `scripts/social-grafiki.sh`, `references/kompozycja-i-social.md`, `examples/02-…` |
| mockup ze zdjęcia | `scripts/wstaw-w-perspektywe.sh`, `examples/03-…` |
| audyt plików, metadane | `scripts/kontrola-obrazu.sh` |
| kolor, CMYK, profile | `references/kolor-i-druk.md` |
| operacje codzienne | `references/przepisy-podstawowe.md`, `references/operatory-zaawansowane.md` |
| coś nie działa | `references/bledy.md` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 02.10.2026.
