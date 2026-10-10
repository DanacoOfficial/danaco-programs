---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/kolor-i-druk.md
temat: "Kolor: sRGB, profile ICC, CMYK"
---
# Kolor: sRGB, profile ICC, CMYK

Kiedy czytać ten plik: obraz idzie do druku (CMYK, profil papieru, suma farb) albo plik w CMYK,
P3 lub Adobe RGB ma trafić na stronę bez przesunięcia barw.

## Zasady

- Obraz bez profilu = traktowany jak sRGB. Na WWW: konwersja do sRGB z profilem źródła, potem
  można `-strip` (sRGB jest domyślne).
- **Konwersja przez profile, nie przez `-colorspace`**: `-colorspace CMYK` to matematyka bez
  modelu farby i papieru – barwy na wydruku będą inne niż na ekranie.
- Profile w systemie: `/usr/share/color/icc/` – `sRGB.icc`, `ISOcoated_v2_bas.ICC` (FOGRA39,
  TAC 330%), `ISOcoated_v2_300_bas.ICC` (TAC 300%), `PSO_Uncoated_ISO12647_bas.ICC`,
  `PSO_Coated_NPscreen_ISO12647_bas.ICC`, `DCI-P3-D65.icc`, `AdobeCompat-v4.icc`.
  (`/danaco-nexus/danaco-programs/zasoby/grafika/icc/*.zip` to strony HTML zamiast archiwów – nie używać.)

## Polecenia

```bash
# RGB → CMYK do druku offsetowego (powlekany, TAC 300%)
magick foto.jpg -profile /usr/share/color/icc/sRGB.icc -profile /usr/share/color/icc/ISOcoated_v2_300_bas.ICC druk.tif
# CMYK/P3/Adobe RGB → sRGB na WWW
magick wej.jpg -profile /usr/share/color/icc/sRGB.icc -strip www.jpg   # gdy wej ma osadzony profil
# TAC (maks. suma farb) pliku CMYK
magick druk.tif -separate -evaluate-sequence mean -format '%[fx:maxima*400]\n' info:   # nie „sum” — sumę obcina do 100%
```
Pierwszy `-profile` przypisuje profil źródła (gdy plik go nie ma), drugi – konwertuje.

## Zmierzone 02.10.2026 (zdjęcie 800 px)

| Konwersja | TAC max | powrót do sRGB, RMSE |
|---|---|---|
| `-colorspace CMYK` (matematyczna) | 300% | 0,23% (odwracalna, ale nie odwzorowuje druku) |
| ISOcoated_v2 (FOGRA39) | 330% | 0,80% (barwy spoza gamy CMYK przycięte – tak wygląda druk) |
| ISOcoated_v2_300 | 300% | – |
| PSO_Uncoated | 300% | – |

Wniosek: profil zmienia barwy tak, jak zmieni je druk (podgląd „soft proof” = powrót do sRGB);
TAC ustawia profil, nie ręczna korekta. Wektorowe PDF do druku przygotuj programem `inkscape`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/kolor-i-druk.md`
