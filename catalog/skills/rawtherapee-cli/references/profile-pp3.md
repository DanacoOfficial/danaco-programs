---
skill: rawtherapee-cli
danaco-id: danaco-id-0989
program: rawtherapee-cli
plik: references/profile-pp3.md
temat: "Profile .pp3: profile z wydania, warianty ISO, sekcje i klucze, pomiary na prawdziwych RAW, korekcja obiektywu"
---

# Profile `.pp3`

## Kiedy czytać ten plik

Gdy wybierasz profil bazowy do prawdziwych zdjęć z aparatu, piszesz własny profil częściowy
(ekspozycja, balans bieli, rozmiar, ICC, odszumianie), sprawdzasz korekcję obiektywu albo
potrzebujesz nazwy klucza, której nie ma w `SKILL.md`.

## Profile z wydania

`/danaco-nexus/danaco-programs/graphics/rawtherapee/program/app/usr/bin/profiles/`: `Auto-Matched Curve - ISO Low|Medium|High.pp3`,
`Standard Film Curve - ISO Low|Medium|High.pp3`, `Unclipped.pp3`, `Film Negative.pp3`,
`Film Negative - Black and White.pp3`, katalogi `Non-raw`, `Pixel Shift`, `Pop`.

Pomiary 02.10.2026 na prawdziwych RAW z raw.pixls.us, średnia jasność 0–255 po zmniejszeniu
do 600 px, „jasne %” — odsetek pikseli prawie białych:

| Profil | Nikon D40 (aparat 127) | jasne % | Fuji X-T20 (aparat 122) | jasne % |
|---|---|---|---|---|
| brak `-p` (neutralny) | 114 | 0 | 94 | 0,01 |
| `Unclipped.pp3` | 114 | 0 | 94 | 0,01 |
| `Auto-Matched Curve - ISO Low.pp3` | **123** | 0,06 | **123** | 0,89 |
| `Standard Film Curve - ISO Low.pp3` | 137 | 0,46 | 126 | 0,28 |

*Auto-Matched Curve* (`HistogramMatching=true`) buduje krzywą tak, by histogram zgadzał się z
podglądem JPEG osadzonym w RAW — wynik prawie nie do odróżnienia od JPEG z aparatu, z zaletami RAW.
Na pliku bez osadzonego podglądu (DNG z konwertera) działa jak profil neutralny.

| Wariant | Co dodaje | ISO z `exiftool -ISO` |
|---|---|---|
| `ISO Low` | wyostrzanie po demozaikowaniu, bez odszumiania | do ok. 400 |
| `ISO Medium` | odszumianie chromy (auto) | ok. 400–1600 |
| `ISO High` | odszumianie luminancji 50 + mediana, demozaikowanie LMMSE | powyżej ok. 1600 |

Wspólne: odzysk świateł `HLRecovery` (Coloropp), korekcja obiektywu z lensfun (`LcMode=lfauto`),
korekcja aberracji chromatycznej.

## Sekcje i klucze

Profil może być częściowy: brakujące sekcje i klucze biorą wartości z wcześniejszego `-p` albo
neutralne. Pełny, rozwinięty profil (56 sekcji) zapisuje `-O` — tam sprawdzisz dokładną pisownię
każdego klucza, zanim dopiszesz go do własnego pliku. Wielkość liter i spacje w nazwach sekcji
mają znaczenie; błędna nazwa jest pomijana bez ostrzeżenia, więc po zmianie zawsze zmierz wynik.

| Sekcja | Klucze |
|---|---|
| `[Exposure]` | `Compensation` (EV), `Auto=true` z `Clip=0.02`, `HistogramMatching=true`, `Contrast`, `Saturation`, `HighlightCompr` |
| `[HLRecovery]` | `Enabled=true`, `Method=Coloropp` |
| `[White Balance]` | `Setting=Camera` (domyślnie), `autold`, `Custom` z `Temperature`, `Green` |
| `[Sharpening]` | `Enabled`, `Method=usm\|rld` (`DeconvRadius`, `DeconvAmount`) |
| `[PostDemosaicSharpening]` | `Enabled=true` |
| `[Directional Pyramid Denoising]` | `Enabled`, `Luma`, `Ldetail`, `Chroma`, `CMethod=AUT` |
| `[LensProfile]` | `LcMode=lfauto`, `UseDistortion`, `UseVignette`, `UseCA` |
| `[Resize]` | `Enabled=true`, `Method=Lanczos`, `DataSpecified` (3 szer.×wys., 4 dłuższy bok `LongEdge`), `AllowUpscaling=false`, `AppliesTo=Full image` |
| `[PostResizeSharpening]` | `Enabled=true` |
| `[Color Management]` | `OutputProfile=RTv4_sRGB\|RTv4_Medium\|RTv4_Wide\|RTv4_Rec2020`, `OutputProfileIntent=Relative\|Perceptual` |

Profile ICC wyjścia: `…/app/usr/bin/iccprofiles/output/` (`RTv4_Medium` ≈ AdobeRGB 1998).

## Korekcja obiektywu — czy zadziałała

```bash
printf '[LensProfile]\nLcMode=lfauto\nUseDistortion=true\nUseVignette=true\n' > obiektyw.pp3
rawtherapee-cli -o z.jpg -p obiektyw.pp3 -Y -c foto.raf; rawtherapee-cli -o bez.jpg -Y -c foto.raf
magick compare -metric RMSE z.jpg bez.jpg null:
```

Fuji X-T20: RMSE 0,13 (korekcja zastosowana); Nikon D40 z 18-55 mm II: 0 — obiektywu nie ma w bazie
lensfun (`…/app/usr/share/lensfun/version_1/*.xml`). RMSE 0 znaczy: korekcji nie było.

## Wydajność

NEF 6 Mpx: 0,7–1,5 s, 0,4 GB RAM; RAF 24 Mpx X-Trans: 2,7–4,7 s, 1,2–1,3 GB RAM. `OMP_NUM_THREADS=4`
prawie nie wydłuża czasu, a znacznie zmniejsza zużycie CPU na wspólnym serwerze; przy wsadach `nice -n 10`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rawtherapee-cli` · danaco-id-0989 · plik `references/profile-pp3.md`
