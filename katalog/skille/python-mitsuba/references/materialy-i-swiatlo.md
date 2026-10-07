---
skill: python-mitsuba
danaco-id: danaco-id-0029
program: python-mitsuba
plik: references/materialy-i-swiatlo.md
temat: "Materiały i światło w Mitsubie: liniowy kolor marki, HDRI, szkło i max_depth, metale, plastiki, format wyniku"
---

# Materiały i światło

**Kiedy czytać ten plik.** Sięgnij po niego, gdy dobierasz wygląd produktu: kolor marki zadany jako hex, szkło, które wychodzi czarne, metal o właściwej barwie, lakier o ostrych odbiciach albo oświetlenie z mapy HDRI. Wszystkie liczby zmierzono na tym serwerze 02.10.2026 w Mitsubie 3.9.1.

## Kolor marki: wartości RGB są liniowe

W wariancie `llvm_ad_rgb` zapis `{"type":"rgb","value":[r,g,b]}` oznacza **liniowe** RGB. Podanie wprost wartości sRGB (na przykład 227/255, 6/255, 19/255 dla `#E30613`) daje kolor jaśniejszy i różowy. Test: płaszczyzna `diffuse` w stałym, białym otoczeniu powinna oddać dokładnie swój kolor.

| Podane `reflectance` | Kolor w PNG |
|---|---|
| sRGB wprost (0,890, 0,024, 0,075) | `#EF294C` (różowa) |
| przeliczone na liniowe (0,768, 0,002, 0,007) | `#DF0612`, czyli w przybliżeniu `#E30613` |

Przeliczenie: `c/12.92` dla c ≤ 0,04045, inaczej `((c+0.055)/1.055)**2.4`. Skrypt `produkt.py` robi to sam dla materiałów `plastik` i `mat`, a opcja `--kolor-liniowy` wypisuje wynik dla dowolnego koloru:

```bash przepis
python-mitsuba "$SKILL_DIR/scripts/produkt.py" --kolor-liniowy '#E30613'
python-mitsuba "$SKILL_DIR/scripts/produkt.py" --kolor-liniowy '#FFFFFF'
# oczekiwane: 0.768 0.002 0.007
# oczekiwane: 1.000 1.000 1.000
```

Kolory budowane własnym kodem przeliczaj tym samym wzorem. Dotyczy to też `specular_reflectance` metalu z `material: "none"`.

## Oświetlenie: HDRI zamiast punktów

Materiały połyskliwe (metal, szkło, lakier) pokazują to, co odbijają. Emiter `envmap` z mapą HDRI daje realistyczne odbicia jednym wierszem:

```python
"env": {"type": "envmap", "filename": ".../brown_photostudio_02_2k.hdr", "scale": 1.0}
```

Na serwerze leży 997 map Poly Haven 2K (licencja CC0) w katalogu `/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/`; mapy studyjne mają w nazwie `photostudio` albo `studio`. Obrót mapy ustawia `"to_world": mi.ScalarTransform4f().rotate([0,1,0], kąt)`. Pliki `.exr` Mitsuba też czyta (inaczej niż `f3d`). W `produkt.py` inną mapę wskazujesz opcją `--hdri`.

## Szkło: max_depth decyduje, czy w ogóle widać szkło

Kula `dielectric` (IOR 1,5) w oświetleniu HDRI, 400×300, 128 spp. Średnia jasność kuli:

| `max_depth` | Jasność kuli | Wygląd |
|---|---|---|
| 3 | 0,159 | górna połowa czarna (promień nie zdążył wyjść) |
| 4 | 0,416 | poprawnie dla pełnej kuli (dwie granice) |
| 6, 8, 16 | 0,424 | bez zmian; czas ten sam (około 0,5 s) |

Butelka albo szklanka (ścianka to cztery granice na przejście) i obiekty za szkłem potrzebują więcej, dlatego dla szkła ustawiaj **`max_depth` 12–16** (koszt pomijalny, bo ścieżki i tak giną), a dla metalu i plastiku 8.

Współczynniki załamania (IOR): szkło 1,5; woda 1,33; akryl 1,49; diament 2,42. Dalsze rodzaje szkła:

- cienka szyba bez przesunięcia obrazu: `thindielectric`;
- szkło kolorowe: `specular_transmittance` (kolor liniowy) albo ośrodek pochłaniający;
- butelka z płynem: osobne powierzchnie szkło–płyn z IOR względnym.

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" szklo szklo.png --spp 128 --szer 400 --wys 300
python-mitsuba -c "
import numpy as np
from PIL import Image
obraz = np.asarray(Image.open('szklo.png').convert('RGB'), dtype=float) / 255
print('niepusty' if obraz.mean() > 0.05 else 'za ciemny')
"
# oczekiwane: niepusty
```

Przepis sprawdza prosty warunek: obraz nie jest czarny. Jakość szkła ocenia się na obrazie, a liczba nie zastępuje oglądu.

## Metale i plastiki: parametry

- `roughconductor` z `material`: `Au`, `Ag`, `Cu`, `Al`, `Cr` i inne z tabel spektralnych. Kolor metalu pochodzi z danych fizycznych, nie z RGB (sprawdzono: złoto, miedź i aluminium różnią się barwą odbić poprawnie). Własny kolor metalu: `material: "none"` i `specular_reflectance` (liniowy!).
- `alpha` (chropowatość, rozkład GGX): 0,01–0,05 polerowany lub chrom; 0,1–0,2 szczotkowany lub satyna; 0,3–0,5 mat.
- `roughplastic` (`diffuse_reflectance` i `alpha`): 0,02 to lakier fortepianowy z ostrymi odbiciami okien HDRI, 0,15 satyna, 0,4 plastik matowy; porównanie wizualne w próbach zgodne z oczekiwaniem.
- Tkaniny, skóra, papier: `diffuse` (z mapą normalnych); Mitsuba nie ma gotowego modelu tkaniny.

## Wynik do dalszej pracy

Film `hdrfilm` daje liniowy obraz HDR. `write_bitmap("x.exr", img)` zachowuje cały zakres (do korekty i kompozycji), a `.png` to sRGB 8-bitowy z przycięciem jasnych miejsc, więc odblaski mogą się prześwietlić. Do kompozycji z tłem zapisuj EXR, do podglądu PNG.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mitsuba` · danaco-id-0029 · plik `references/materialy-i-swiatlo.md`
