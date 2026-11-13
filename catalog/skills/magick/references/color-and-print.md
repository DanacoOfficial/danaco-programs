---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/color-and-print.md
temat: "Kolor: sRGB, profile ICC, CMYK do druku, zamiar renderowania, symulacja wydruku"
---
# Kolor: sRGB, profile ICC, CMYK

Kiedy czytać ten plik: obraz idzie do druku (CMYK, profil papieru, suma farb, spad) albo plik w CMYK, P3 lub Adobe RGB ma trafić na stronę bez przesunięcia barw.

## Zasady

- **Obraz bez profilu = traktowany jak sRGB.** Na WWW zamień wejście o szerokiej gamie na sRGB profilem źródła, potem `-strip` (sRGB jest domyślne i profil można pominąć).
- **Konwersja przez profile, nie przez `-colorspace`.** `-colorspace CMYK` to matematyka bez modelu farby i papieru; barwy na wydruku wyjdą inne niż na ekranie.
- **Pierwszy `-profile` przypisuje profil źródła, drugi konwertuje.** Kolejność: `-profile źródło -intent … -profile cel`.
- **CMYK nie jest formatem dla ekranu.** Przeglądarki pokazują JPEG CMYK z przekłamaniem; na stronę tylko sRGB.

## Profile na serwerze (`/usr/share/color/icc/`)

| Plik | Do czego |
|---|---|
| `sRGB.icc`, `sRGB-v4.icc` | ekran, WWW |
| `ISOcoated_v2_bas.ICC` (FOGRA39, TAC 330%) | offset, papier powlekany (Europa); domyślny wybór drukarni, gdy nie podano innego |
| `ISOcoated_v2_300_bas.ICC` (TAC 300%) | powlekany, drukarnie z limitem 300% |
| `PSO_Uncoated_ISO12647_bas.ICC` | papier niepowlekany (kredowy mat, offset naturalny) |
| `PSO_Coated_300_NPscreen_ISO12647_bas.ICC` | powlekany, rastrowanie nieperiodyczne (NPscreen) |
| `ISOnewspaper_v4_26_bas.ICC`, `PSO_LWC_*`, `PSO_MFC_Paper_bas.ICC`, `PSO_SNP_Paper_bas.ICC` | gazeta, rotacja, papiery lekkie |
| `DisplayP3-v4.icc`, `AdobeCompat-v4.icc` | wejście o szerokiej gamie |

Profil papieru podaje drukarnia: **zapytaj o niego przed konwersją**; plik w złym profilu drukarnia i tak przekonwertuje inaczej. Katalog `zasoby/grafika/icc/*.zip` to strony HTML zamiast archiwów, nie używaj.

## Zamiar renderowania (intent) i kompensacja czerni

```bash
ICC=/usr/share/color/icc
magick foto.jpg -profile $ICC/sRGB.icc -intent Relative -black-point-compensation -profile $ICC/ISOcoated_v2_300_bas.ICC druk.tif
```

| Zamiar | Co robi | Kiedy |
|---|---|---|
| `Perceptual` | ściska całą gamę proporcjonalnie, zachowuje stosunki barw | zdjęcia z wieloma barwami spoza gamy druku (nasycone błękity, neony) |
| `Relative` + `-black-point-compensation` | zachowuje barwy w gamie, obcina te spoza; czerń źródła mapowana na czerń papieru | standard drukarski dla zdjęć i grafiki z kolorami marki w gamie |
| `Relative` bez kompensacji | jak wyżej, ale cienie zlewają się | rzadko; do testu |

Zmierzone na zdjęciu 800 px (sRGB do ISOcoated_v2_300, powrót do sRGB, błąd RMSE od oryginału): Perceptual 0,16%, Relative z kompensacją 0,52%, Relative bez kompensacji 4,6%. Cienie bez kompensacji czerni są wyraźnie przesunięte. Suma farb (TAC) po konwersji: 293–300%.

## Gamut: barwy, których druk nie ma

Druk CMYK ma mniejszą gamę niż ekran. Czyste nasycone barwy ekranowe wracają po obiegu przez CMYK przygaszone (zmierzone, ISOcoated_v2_300, Relative z kompensacją):

| Barwa sRGB | Po obiegu CMYK → sRGB |
|---|---|
| (0, 200, 255) błękit cyjanowy | (57, 191, 239) |
| (255, 0, 200) magenta | (193, 70, 148) |

Dla klienta z barwą marki w czystym RGB (neonowy błękit, magenta) uprzedź o przygaszeniu **przed drukiem**, pokaż symulację i zaproponuj odpowiednik w gamie CMYK.

## Symulacja wydruku na ekranie

```bash
magick druk.tif -profile $ICC/ISOcoated_v2_300_bas.ICC -intent Relative -black-point-compensation -profile $ICC/sRGB.icc symulacja.png
# albo od razu z RGB: pokazuje, jak ZOSTANIE odwzorowane
magick foto.jpg -profile $ICC/sRGB.icc -profile $ICC/ISOcoated_v2_300_bas.ICC -profile $ICC/sRGB.icc podglad-druku.png
```

Obejrzyj symulację obok oryginału w arkuszu (`contact-sheets-and-visual-review.md`) i pokaż klientowi, zanim wyślesz plik do drukarni. To jedyna uczciwa „próba kolorystyczna” bez wydruku; symulacja na ekranie nie zastępuje odbitki próbnej, gdy kolor jest krytyczny (barwa marki, skóra, produkt).

## Sumy farb, rozdzielczość i spad

```bash
magick druk.tif -separate -evaluate-sequence mean -format 'TAC %[fx:round(maxima*400)]%%\n' info:   # średnia z 4 kanałów × 400; nie „sum”
```

- **TAC (suma farb)**: profil ogranicza ją sam (300% lub 330%), ale ciemne zdjęcia dochodzą do granicy. Powyżej limitu drukarni plik odrzuci się albo farba będzie się odbijać.
- **Rozdzielczość**: 300 dpi dla zdjęć i grafiki oglądanych z bliska. Piksele = cale × dpi. Plakat 50×70 cm przy 150 dpi to 2953×4134 px; ustaw rozdzielczość: `-units PixelsPerInch -density 300`.
- **Spad**: 3 mm z każdej strony poza formatem cięcia; przy 300 dpi to 35 px. Ramka z koloru (`-border`) nie jest spadem: tło ma sięgać poza format cięcia, więc rozszerz obraz o prawdziwą treść albo skaluj z zapasem, żeby po przycięciu nie została biała obwódka.
- **Czerń**: tekst czarny w CMYK ma być 100% K bez innych farb (zasada drukarska); konwersja z RGB daje „bogatą czerń” złożoną ze wszystkich czterech farb i tekst się rozjeżdża. Tekst i cienkie linie składaj w CMYK od początku (`inkscape`, `scribus`), a nie konwertuj ze zdjęcia.
- **Format**: TIFF z kompresją LZW (`-compress LZW`) albo PDF/X z drukarni (`dokumenty`: preflight). JPEG CMYK tylko na życzenie drukarni.

## Odwrotnie: CMYK, P3, Adobe RGB na stronę

```bash
magick wej.jpg -profile $ICC/sRGB.icc -strip www.jpg           # gdy wej ma osadzony profil, zostanie użyty jako źródło
magick wej-cmyk.jpg -profile $ICC/ISOcoated_v2_bas.ICC -profile $ICC/sRGB.icc -strip www.jpg   # gdy CMYK bez profilu: wskaż źródło
```

`scripts/kontrola-obrazu.sh` ostrzega o CMYK i profilach szerokiej gamy. Po konwersji obejrzyj wynik: wyblakłe barwy oznaczają, że profil źródła pominięto.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/color-and-print.md`
