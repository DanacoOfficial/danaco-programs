---
skill: oiiotool
danaco-id: danaco-id-0981
program: oiiotool
plik: references/przestrzenie-i-widoki.md
temat: "oiiotool: przestrzenie barw, OCIO i widoki ACES 2.0"
---

# oiiotool: przestrzenie barw, OCIO i widoki ACES 2.0

Kiedy czytać ten plik: dobierasz `--iscolorspace` i widok wyświetlania do renderu, pracujesz
z konfiguracją studyjną ACES, przygotowujesz podgląd na ekran P3 albo HDR, konwertujesz tekstury
między sRGB a ACEScg.

## Konfiguracje na serwerze (sprawdzone 10.10.2026)

| Konfiguracja | Jak użyć |
|---|---|
| wbudowana `ocio://default` (OCIO 2.5.1, ACES 2.0) | domyślnie, gdy zmienna `OCIO` nie jest ustawiona |
| studyjna ACES 2.0 | `--colorconfig /danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio` (więcej przestrzeni kamer i widoków) |

Lista przestrzeni, aliasów, wyświetlaczy i widoków: `oiiotool --colorconfiginfo` (z konfiguracją
studyjną: `oiiotool --colorconfig PLIK --colorconfiginfo`).

## Najczęstsze przestrzenie i aliasy

| Przestrzeń | Aliasy | Typowe źródło |
|---|---|---|
| liniowe Rec.709 | `lin_rec709`, `lin_rec709_scene` | EXR z Blendera (domyślna konfiguracja Filmic/AgX) |
| ACEScg | `lin_ap1`, `"ACES - ACEScg"` | rendery w potoku ACES, tekstury ACES |
| ACES2065-1 | `lin_ap0`, `aces` | archiwum i wymiana między studiami |
| sRGB zakodowane | `srgb_texture`, `srgb_rec709_scene`, `srgb_tx` | tekstury kolorowe PNG i JPEG |
| sRGB wyświetlacz | `srgb_display` | gotowy obraz do oglądania |

## Konwersja kontra widok wyświetlania

`--colorconvert A B` przelicza wartości jeden do jednego, **bez mapowania tonów** — wszystko powyżej
1,0 obcina. Na obrazie HDR z wartościami do 8 prosta konwersja dała 201 600 z 230 400 pikseli
całkowicie białych; widok ACES 2.0 — 0 (sprawdzone `--colorcount 1,1,1`). Dlatego:

- tekstury i dane do dalszej obróbki — `--colorconvert` albo dane liniowe w EXR;
- obraz dla człowieka — `--iscolorspace X --ociodisplay "WYŚWIETLACZ" "WIDOK"` na samym końcu.

## Dobór widoku do celu

| Cel | Wyświetlacz / widok | Uwagi |
|---|---|---|
| zwykły ekran, strona WWW | `"sRGB - Display"` / `"ACES 2.0 - SDR 100 nits (Rec.709)"` | domyślne, bezpieczne |
| ekrany Apple, nowe telefony | `"Display P3 - Display"` / `"ACES 2.0 - SDR 100 nits (P3 D65)"` | szersza gama; PNG z profilem P3 |
| materiał HDR (telewizory, YouTube HDR) | `"Rec.2100-PQ - Display"` / widok HDR 1000 nits | potem kodowanie 10-bit PQ w ffmpeg |
| porównanie techniczne | widok `Un-tone-mapped` albo `Raw` | widać prawdziwe wartości z przepaleniami |
| tekstury i mapy dla innego programu | bez widoku | widok służy tylko do oglądania |

Ekspozycję zmieniaj na danych liniowych przed widokiem: `--mulc 0.5` to −1 EV, `--mulc 2` to +1 EV.

## Tekstury

```bash
oiiotool foto.png --colorconvert srgb_texture ACEScg -d half -o tekstura-acescg.exr
```

Mapy niekolorowe (normalne, chropowatość, metaliczność, wysokość) to dane, nie barwy — nigdy ich nie
konwertuj; inaczej oświetlenie w renderze będzie błędne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oiiotool` · danaco-id-0981 · plik `references/przestrzenie-i-widoki.md`
