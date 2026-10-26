---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/jpeg-xl.md
temat: "JPEG XL w ImageMagick przez delegaty cjxl i djxl"
---
# JPEG XL w ImageMagick przez delegaty cjxl i djxl

Kiedy czytać ten plik: zapisujesz albo czytasz `.jxl` przez `magick`, delegat zachowuje się inaczej
niż oczekujesz, albo wybierasz między `magick`, `cjxl` i `vips` do JPEG XL.

## Stan na serwerze (10.10.2026)

- `magick -list format` nie zawiera JXL: pakiet Ubuntu ImageMagick 7.1.2-18 jest zbudowany bez libjxl.
- Bez delegatu `magick obraz.png obraz.jxl` kończy się kodem 0 i zapisuje **PNG** z rozszerzeniem
  `.jxl` (sygnatura `\x89PNG`); odczyt `.jxl` kończy się `no decode delegate for this image format`.
- `cjxl` i `djxl` 0.12.0 (`/danaco-nexus/danaco-programs/bin`) oraz `vips` 8.18 (moduł `vips-jxl.so`)
  obsługują JPEG XL natywnie.

## Jak działa delegat z paczki

`assets/delegates.xml` dodaje dwa wpisy, które ImageMagick wczytuje obok `/etc/ImageMagick-7/delegates.xml`,
gdy katalog jest w `MAGICK_CONFIGURE_PATH` (kilka katalogów rozdziela `:`):

| Kierunek | Polecenie delegatu | Co zachowuje |
|---|---|---|
| odczyt `jxl` | `djxl wej.jxl wyj.png` | profil ICC, 16 bitów, alfa |
| zapis `jxl` | obraz zapisany jako PAM, potem `cjxl wej.pam wyj.jxl -q Q` | alfa, 16 bitów; **bez profilu ICC** |

Jakość `Q` pochodzi z `-quality`; bez tej opcji delegat bierze jakość odczytaną z wejściowego JPEG
(ImageMagick przekazuje ją jako `%Q`) albo 85. Pierwsza wersja przekazywała PNG zamiast PAM —
zapis 1200×1800 trwał 7,5 s zamiast 2,1 s, bo `magick` kompresował pośredni PNG.

```bash
export MAGICK_CONFIGURE_PATH="$SKILL_DIR/assets"
magick -list delegate | grep jxl                  # dwa wiersze: jxl => i pam<= jxl
magick wej.tif -profile /usr/share/color/icc/sRGB.icc -quality 85 wyj.jxl   # najpierw sRGB
```

## Pomiary (zdjęcie 1200×1800, jakość 80, serwer pod obciążeniem 70–120)

| Droga | Czas | Rozmiar |
|---|---|---|
| `magick r.png -quality 80 a.jxl` (delegat PAM) | 2,1 s | 130 862 B |
| `cjxl r.png b.jxl -q 80` | 2,6 s | 130 862 B |
| `vips copy r.png 'c.jxl[Q=80]'` | 3,9 s | 127 751 B |
| `magick a.jxl a.png` (odczyt przez `djxl`) | 1,5 s | — |
| `cjxl foto.jpg d.jxl --lossless_jpeg=1` (bezstratne przepakowanie JPEG) | 0,34 s | 520 757 → 451 792 B (−13%) |

Delegat daje plik identyczny z `cjxl`, bo to ten sam koder. Bezstratne przepakowanie JPEG (odwracalne
do oryginalnego pliku bajt w bajt) jest możliwe tylko wtedy, gdy `cjxl` dostaje JPEG bezpośrednio —
przez `magick` obraz jest najpierw dekodowany.

## Kiedy co wybrać

| Sytuacja | Wybór |
|---|---|
| kompozycja albo napis i od razu zapis JXL | `magick` z delegatem |
| archiwum JPEG bez strat, mniejsze o kilkanaście procent | `cjxl --lossless_jpeg=1` |
| wsad wielu zdjęć do JXL | `vips` albo `cjxl` w pętli z `nice -n 10` |
| stała, systemowa obsługa JXL w `magick` | decyzja administratora: nakładka `bin/magick` z `MAGICK_CONFIGURE_PATH` albo wpis w `/etc/ImageMagick-7/delegates.xml` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/jpeg-xl.md`
