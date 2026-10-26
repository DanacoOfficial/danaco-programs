---
skill: glslviewer
danaco-id: danaco-id-0565
program: glslViewer
plik: references/kolor-i-pasmowanie.md
temat: "Kolor, pasmowanie i szum w tłach proceduralnych"
---

# Kolor, pasmowanie i szum w tłach proceduralnych

## Kiedy czytać ten plik

Czytaj go, gdy renderujesz gradient (zwłaszcza ciemny i subtelny), mieszasz kolory marki w shaderze, budujesz fakturę z szumu albo
widzisz schody i pasma na ekranie 4K. Liczby w tabelach zmierzono na `assets/gradient.frag` i `assets/fbm.frag`.

## Spis treści

- Pasmowanie gradientów
- Przestrzeń mieszania kolorów
- Szum i faktura
- Paleta marki i kontrast tekstu

## Pasmowanie gradientów

8 bitów na kanał to 256 poziomów, a ciemny, mało kontrastowy gradient ma ich kilkadziesiąt na całej szerokości. Pomiar (`gradient.frag`,
#0A0D1A do #1A1438, 3840 px):

| Wariant | Kolorów | Najszersze pasmo | PNG |
|---|---|---|---|
| zwykły `mix` | 46 | 126 px (widoczne schody na ekranie 4K) | 30 KB |
| `-DDITHER` (szum ±0,5 LSB) | 104 | 19 px (pasm nie widać) | 796 KB |

Ciemne i subtelne gradienty zawsze renderuj z ditheringiem: `c += (hash(gl_FragCoord.xy) - 0.5) / 255.0;`. PNG rośnie około 26 razy, bo szum słabo się
kompresuje. Do WWW eksportuj do AVIF lub WebP z jakością co najmniej 80 albo JPEG q 90; w wideo dodaj `-tune grain` lub wyższy bitrate, inaczej koder
usunie dithering i pasma wrócą.

## Przestrzeń mieszania kolorów

`mix()` na wartościach sRGB miesza w przestrzeni nieliniowej. Pomiar środka gradientu #0057B8 do #FFD100 (niebieski do żółtego):

| Mieszanie | Środek | L* | C* (nasycenie) |
|---|---|---|---|
| sRGB `mix` | #80945C | 58,5 | 32,2 (zieleń oliwkowa) |
| OKLab (`-DOKLAB` w `gradient.frag`) | #889A92 | 62,0 | 8,3 (szarość) |

Kolory dopełniające (niebieski i żółty, czerwony i zielony) przechodzą w OKLab przez szarość, w sRGB przez brudny kolor pośredni; żadne nie jest dobre.
Dla par dopełniających dodaj kolor pośredni (turkus lub fiolet marki) albo interpoluj odcień (OKLCH). OKLab sprawdza się dla par o podobnym odcieniu
(jasny i ciemny tego samego koloru): równomierna jasność bez dziury w środku.

## Szum i faktura

- Szum wartościowy (`szum()` w `assets/fbm.frag`) plus fbm (suma oktaw: częstotliwość razy 2,02, amplituda razy 0,5) daje naturalną fakturę; 4–6 oktaw
  wystarcza do teł, 8 do zbliżeń.
- Zawijanie dziedziny `fbm(p + fbm(p))` daje płynne, organiczne smugi (aurora, marmur).
- Mnożnik 2,02 zamiast 2,0 rozbija powtarzalność oktaw; przy dokładnie 2,0 widać siatkę.
- Hash `fract(sin(dot(...))*43758.5453)` wystarcza na CPU (llvmpipe); na niektórych GPU daje artefakty przy dużych współrzędnych, więc trzymaj współrzędne małe
  (`st*3.0`, nie piksele).
- Liczbę oktaw zmieniaj `#define` w pliku: `-DOKTAWY` nie zadziała z wartością, bo `-D` przyjmuje tylko flagi.

## Paleta marki i kontrast tekstu

Kolory z księgi znaku wpisuj jako `vec3` w sRGB w zakresie 0–1 (`#7C5CFF` to `vec3(0.486, 0.361, 1.0)`). Tło za tekstem sprawdź na najjaśniejszym
i najciemniejszym miejscu pod kątem kontrastu tekstu (APCA lub WCAG, program `apca-kontrast`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glslviewer` · danaco-id-0565 · plik `references/kolor-i-pasmowanie.md`