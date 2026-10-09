---
skill: f3d
danaco-id: danaco-id-0014
program: f3d
plik: references/oswietlenie-i-antyaliasing.md
temat: "Oświetlenie HDRI, antyaliasing, kadr i tło: jak uzyskać jakościową miniaturę modelu 3D"
---

# Oświetlenie, antyaliasing, kadr i tło

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy miniatura z `f3d` wychodzi ciemna, płaska lub nieostra, gdy dobierasz mapę
HDRI do produktu, gdy wybierasz między FXAA, SSAA i renderem w podwójnej rozdzielczości albo gdy
ustawiasz kąt kamery, kadr i tło pod sklep internetowy. Wartości liczbowe poniżej pochodzą z
pomiarów wykonanych 02.10.2026 na modelu DamagedHelmet.glb.

## Oświetlenie: HDRI to podstawa dla modeli PBR

Domyślne światło `f3d` to jedno źródło przy kamerze i szare tło #333333. Model z materiałem
metalicznym (PBR) nie ma wtedy czego odbijać, więc wygląda jak ciemna, płaska plama. Mapa HDRI
dostarcza otoczenie, które metal może odbić, i dlatego jest warunkiem dobrego podglądu modeli PBR.

Średnia jasność kadru (skala 0–1) i czas renderu obrazu 800 × 800:

| Wariant | Jasność | Czas |
|---|---|---|
| domyślne światło | 0,16 | 0,63 s |
| `-q -t -a` (SSAO, tone mapping, FXAA) | 0,15 (ciemniej) | 1,11 s |
| `--hdri-file=… --hdri-ambient -t -a` | 0,23, metal z odbiciami | 0,9–2,4 s |
| to samo z `--hdri-skybox` | 0,40, tło jest zdjęciem otoczenia | 0,87 s |

Wnioski z tabeli:

- Same opcje jakości (`-q -t -a`) bez HDRI nie poprawiają jasności, a nawet ją obniżają. Tone mapping
  `-t` ma sens dopiero razem z `--hdri-file`.
- `--hdri-ambient` sprawia, że mapa oświetla scenę. Bez niej mapa nie wpływa na odbicia tak, jak
  oczekujesz od studia.
- `--hdri-skybox` pokazuje otoczenie jako tło. To rozwiązanie do ilustracji, nie do sklepu.

### Mapy HDRI na serwerze

Na serwerze leży 997 map HDRI Poly Haven w rozdzielczości 2K (licencja CC0):

```text
/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/*.hdr
```

Do produktu wybieraj mapy studyjne. Wyszukanie ich:

```bash
ls /danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne | /usr/bin/grep -iE "studio|softbox"
```

Wśród wyników są między innymi `brown_photostudio_01_2k.hdr` do `brown_photostudio_07_2k.hdr`,
`blue_photo_studio_2k.hdr`, `blocky_photo_studio_2k.hdr` i `art_studio_2k.hdr`.

Reguły doboru:

1. Tylko pliki `.hdr`. OpenEXR jest w tej wersji `f3d` wyłączony, więc plik `.exr` się nie wczyta.
2. Plenerowe mapy (`*_puresky`, parkingi) barwią produkt kolorem nieba i otoczenia. Do miniatury
   sklepowej wybieraj studyjne, neutralne.
3. Pierwszy render z daną mapą bywa wolniejszy (2,4 s wobec 0,9 s), bo `f3d` przetwarza mapę. Przy
   serii klatek każde wywołanie wczytuje mapę od nowa, więc koszt powtarza się przy każdej klatce.

## Tło

Do sklepu nie używaj `--hdri-skybox`. Zamiast tego wybierz jedno z dwóch:

- `--no-background`: tło przezroczyste, obraz PNG z kanałem alfa;
- `--background-color=#FFFFFF`: tło białe.

W obu przypadkach HDRI nadal oświetla model, o ile podasz `--hdri-ambient`. Tło i oświetlenie to
niezależne decyzje: model może stać na białym tle i mimo to odbijać studio.

## Antyaliasing: renderuj w 2× i pomniejszaj

Jakość mierzono wskaźnikiem SSIMULACRA2 względem odniesienia, którym był render 3200 px z SSAA
pomniejszony do 800 px. Wyższa wartość oznacza obraz bliższy odniesieniu.

| Metoda (800 × 800, HDRI) | Czas | SSIMULACRA2 |
|---|---|---|
| bez antyaliasingu | 0,74 s | 51,5 |
| `-a` (FXAA) | 0,78 s | 54,8 |
| `-a --anti-aliasing-mode=ssaa` | 0,98 s | 55,7 |
| render 1600 × 1600 bez AA, potem `magick -resize 800x800` | 1,01 s | 75,3 |

Wniosek: miniaturę finalną renderuj w podwójnej rozdzielczości i pomniejszaj. Ma ostrzejsze detale
tekstur i czystsze krawędzie, a kosztuje tyle samo czasu co SSAA. FXAA wystarcza do podglądu
roboczego, gdy liczy się szybkość, a nie ostrość.

Gotowa realizacja tego sposobu to `$SKILL_DIR/scripts/miniatura.sh`: bierze model, plik wynikowy i bok
obrazu, renderuje w 2× i pomniejsza przez `magick`. Zmienna `HDRI` włącza oświetlenie mapą.

```bash
HDRI=/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr \
  bash "$SKILL_DIR/scripts/miniatura.sh" model.glb miniatura.png 1000
```

## Kadr i kąt kamery

- `f3d` sam kadruje model: cały mieści się w kadrze z marginesem. Opcja `--camera-zoom-factor=1.3`
  przybliża kadr.
- Kąt, który pokazuje bryłę (przód, bok i górę): azymut 30–45° i elewacja 15–25°, na przykład
  `--camera-azimuth-angle=35 --camera-elevation-angle=20`. Kąty 0 i 0 spłaszczają obraz.
- Model „leży” na boku: ustaw oś w górę przez `--up=+Z`. Modele z CAD i STL są często Z-up.
- Miniatura sklepowa jest kwadratem: `--resolution=2000,2000`, potem pomniejszenie do 1000, tło białe
  albo przezroczyste.

## Modele bez materiału (STL, OBJ)

Pliki STL i OBJ bez materiału render domyślny pokazuje jako jednolitą bryłę. Poprawia to nadanie
koloru i chropowatości oraz SSAO, które uwydatnia wklęsłości:

```bash
f3d --verbose=quiet --output=podglad.png --resolution=600,600 \
    --color=0.8,0.8,0.82 --roughness=0.5 -q model.stl
```

## Co sprawdzić po renderze

- Średnia jasność poniżej 0,1 oznacza zwykle brak HDRI. Pomiar:
  `magick miniatura.png -colorspace gray -format "%[fx:mean]\n" info:`.
- Produkt powinien zajmować 70–90% krótszego boku kadru.
- Na metalu nie mogą zostać czarne plamy; jeśli są, sprawdź, czy podałeś `--hdri-ambient`.
- Krawędzie przy powiększeniu 100% nie mogą mieć schodków; jeśli mają, renderuj w 2× i pomniejszaj.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `f3d` · danaco-id-0014 · plik `references/oswietlenie-i-antyaliasing.md`
