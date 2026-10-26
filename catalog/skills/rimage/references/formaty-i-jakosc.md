---
skill: rimage
danaco-id: danaco-id-0992
program: rimage
plik: references/formaty-i-jakosc.md
temat: "Wybór formatu i jakości zdjęć na stronę, zmierzona zależność dssim od parametru jakości, szablon picture"
---
# Formaty i jakość

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy decydujesz, w jakim formacie i z jaką jakością przygotować zdjęcia, albo gdy klient pyta, dlaczego
wybrano dane ustawienia.

## Format

| Format | Zastosowanie | Uwagi |
|---|---|---|
| AVIF | zdjęcia, najmniejsze pliki | koder wolniejszy (1,2 s na zdjęcie 1200 px); przeglądarki nowoczesne |
| WebP | zdjęcia i grafika z przezroczystością | szybki koder; wysoka jakość ograniczona podpróbkowaniem koloru |
| MozJPEG | zapasowy format dla każdej przeglądarki | najlepszy JPEG w tej instalacji; progresywny domyślnie |
| OxiPNG | grafika płaska, zrzuty ekranu | bezstratny; dla logo często większy niż WebP bezstratny |
| JPEG XL | archiwum bez straty | domyślnie bezstratny; przeglądarki wspierają go ograniczenie |

Zestaw na stronę: AVIF + WebP + JPEG w tej samej szerokości, wskazany przez `<picture>`; przeglądarka pobierze pierwszy
obsługiwany format.

## Zależność jakości od parametru (zmierzone 10.10.2026)

Zdjęcie 1200 px (portret z zasobów, oryginał PNG 1,55 MB), miara `dssim` względem oryginału (0 = identyczne):

| Koder i `-q` | Rozmiar | dssim |
|---|---|---|
| MozJPEG 50 | 49,5 KB | 0,00432 |
| MozJPEG 70 | 72,7 KB | 0,00246 |
| MozJPEG 80 | 101,6 KB | 0,00148 |
| MozJPEG 90 | 165,6 KB | 0,00070 |
| WebP 60 | 56,9 KB | 0,00309 |
| WebP 75 | 69,3 KB | 0,00236 |
| WebP 85 | 107,1 KB | 0,00137 |
| AVIF 50 | 36,1 KB | 0,00480 |
| AVIF 60 | 46,2 KB | 0,00338 |
| AVIF 70 | 57,9 KB | 0,00240 |

Przy zbliżonej jakości (dssim ok. 0,0024) AVIF jest o ok. 20% mniejszy niż MozJPEG i o 17% mniejszy niż WebP.
Ta sama liczba `-q` oznacza co innego w każdym koderze, więc porównuj formaty po dssim, nie po `-q`.

## Progi dssim

| Zastosowanie | Próg dssim |
|---|---|
| hero, zdjęcia portfolio, druk poglądowy | do 0,0010 |
| zdjęcia w treści strony | do 0,0025 |
| miniatury i tła | do 0,0050 |

Progi zależą od zdjęcia; zdjęcie z drobną fakturą (liście, tkanina) zużywa więcej bitów niż gładkie niebo. Użyj
`scripts/dobierz-jakosc.sh` na reprezentatywnej próbce serii i obejrzyj wynik przy powiększeniu 100%, bo metryka nie
zastępuje oka przy twarzach i tekście.

## Szablon strony

```html
<picture>
  <source type="image/avif" srcset="foto-800.avif 800w, foto-1600.avif 1600w" sizes="(min-width: 900px) 800px, 100vw">
  <source type="image/webp" srcset="foto-800.webp 800w, foto-1600.webp 1600w" sizes="(min-width: 900px) 800px, 100vw">
  <img src="foto-800.jpg" srcset="foto-800.jpg 800w, foto-1600.jpg 1600w" sizes="(min-width: 900px) 800px, 100vw"
       width="800" height="533" alt="Opis zdjęcia" loading="lazy" decoding="async">
</picture>
```

`width` i `height` rezerwują miejsce i zapobiegają skokom układu; pierwszy obraz na stronie (LCP) nie dostaje `loading="lazy"`.
Szerokości dobierz do układu: 400 (telefon), 800 (kolumna), 1600 (ekran gęsty), nie powiększaj ponad szerokość oryginału
(`--no-upscale`).

## Grafika płaska i logo

Logo ze sztywnymi krawędziami zachowaj jako SVG; raster tylko, gdy musi. Dla rastra płaskiego sprawdź WebP bezstratny
(`rimage webp --lossless`) i OxiPNG, bo wygrywa raz jeden, raz drugi; w MozJPEG ustaw `--subsample 1`, żeby nasycone
kolory marki nie bladły.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rimage` · danaco-id-0992 · plik `references/formaty-i-jakosc.md`
