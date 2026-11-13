---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/parameters-and-script.md
temat: "Wszystkie parametry logo3d, budowa skryptu sceny i edycja pliku .blend"
---

# logo3d – wszystkie parametry, budowa skryptu, praca w Blenderze

## Kiedy czytać ten plik

Czytaj, gdy potrzebujesz pełnej tabeli opcji z wartościami domyślnymi, nazw obiektów sceny albo chcesz edytować zapisany plik .blend.

Wartości domyślne zweryfikowane z `argparse` w `/danaco-nexus/danaco-programs/graphics/logo3d/logo3d.py`
(01.10.2026). Domyślne zależą od sceny – kolumna „studio / przezroczysta”.

```
logo3d (--svg PLIK.svg | --tekst "NAPIS" [--font PLIK.ttf]) -o WYNIK.png [opcje]
```

`--font` przy `--tekst` jest opcjonalny: nakładka podstawia DINish Expanded Black
(`/danaco-nexus/danaco-programs/assets/kroje/usemodify/dinish/DINishExpanded-Black.otf`, zmienna `LOGO3D_FONT`).

| Parametr | Domyślnie (studio / przezroczysta) | Znaczenie |
|---|---|---|
| `--scena` | `studio` | `studio` (ciemne), `studio-jasne`, `przezroczysta` (PNG RGBA) |
| `--material` | `zloto` | `chrom srebro zloto miedz szczotkowany szklo plastik mat neon` |
| `--kolor #rrggbb` | z materiału | barwa bazowa (sRGB → liniowa); plastik w kolorze marki |
| `--szorstkosc 0..1` | z materiału | 0 lustro, 0,3 satyna, 0,7 mat |
| `--glebokosc` | wg wysokości liter / 0,08 | studio: 0,22 × krótszy bok (max 0,06 × dłuższy); podane ręcznie – ułamek dłuższego boku |
| `--bevel` | wg wysokości / 0,012 | studio: 0,03 × krótszy bok (max 0,008 × dłuższy) |
| `--bevel-segmenty` | 10 | 1 = ostre ścięcie; 4–10 gładki łuk |
| `--hdri` | `studio` | wbudowane: city courtyard forest interior night studio sunrise sunset; nazwa z 997 plików Poly Haven 2k (`zasoby/media/blender/polyhaven-hdri-pelne`) albo ścieżka |
| `--hdri-moc`, `--hdri-obrot` | 1,0 / 0° | obrót HDRI przesuwa refleksy |
| `--swiatla` | `studio` | tylko scena przezroczysta: `studio`, `dramatyczne`, `brak` |
| `--probki` | 256 / 128 | podgląd 16–48, finał 256–512, szkło 512+ |
| `--rozdzielczosc` | 1920x1080 / 1600x900 | |
| `--kamera` | `3/4` | sceny studyjne: `3/4`, `front`, `nisko` |
| `--kat-x`, `--kat-z` | 0 / 15, 0 / −20 | odchylenie i obrót logo (scena przezroczysta) |
| `--ogniskowa` | 85 mm | 85–135 mało zniekształceń |
| `--przyslona` | 4,0 | głębia ostrości w studiu; 0 = wyłączona |
| `--margines` | 1,25 | zapas kadru |
| `--ekspozycja` | 0,35 studio, 0 jasne/przezroczysta | +0,2…+0,5 gdy za ciemno |
| `--poswiata` | `#ffb86b` | barwa światła na tle studia; `brak` |
| `--tlo` | `przezroczyste` | w studiu: barwa cykloramy; w przezroczystej: spłaszczenie PNG na kolor |
| `--odstep` | 1,12 studio / 1,0 | odstęp liter `--tekst` |
| `--podloga` | – | przezroczysta: podłoga łapiąca cień (shadow catcher) |
| `--silnik` | CYCLES | EEVEE na serwerze bez GPU – niepewne |
| `--blend`, `--glb` | – | zapis sceny / eksport glTF (zapis PRZED renderem) |
| `LOGO3D_16BIT=1` | – | PNG 16 bit/kanał (postprodukcja bez pasmowania) |
| `LOGO3D_DIELEKTRYK=0.05` | 0,05 | mnożnik mocy softboxów i blendy dla plastiku/matu/neonu w studiu (dodane 01.10.2026) |
| `LOGO3D_SKRYPT=…` | – | własna kopia skryptu sceny |

## Obiekty w scenie (nazwy – do własnych skryptów bpy)

`logo` (siatka, jeden materiał), `kamera`, softboxy `klucz`, `wypelnienie`, `kontra`, `gora`
(światła Area z light linking do kolekcji `tylko_logo`), `blenda` (panel emisyjny z gradientem
na podłodze), `cyklorama`, `poswiata` (oświetla tylko kolekcję `tylko_tlo`); w scenie przezroczystej
`panel` nad logo. `scripts/animacja-logo.py` korzysta z tych nazw.

## Jak działa skrypt

1. Pusta scena; SVG przez wbudowany importer (`bpy.ops.import_curve.svg`) – każda ścieżka to
   krzywa; tekst przez `text_add`.
2. Krzywe → 2D, `fill_mode=BOTH` (zamknięte czoło i tył), extrude + bevel względem wymiarów.
   **Naprawa 01.10.2026:** Blender 5.2 importuje SVG jako krzywe 3D, a `fill_mode="BOTH"` rzucało
   `TypeError` – każde `--svg` kończyło się błędem (działał tylko `--tekst`).
3. Konwersja na siatkę, złączenie w obiekt `logo`, skala (dłuższy bok 7 m w studiu), auto-smooth 35°.
4. Scena, kadr z rzutu wszystkich narożników bryły, Cycles (adaptacyjne próbkowanie 0,006,
   OIDN, odbicia 12), AgX „Punchy” (studio) / „Medium High Contrast”.

## Wątki i obciążenie

Nakładka `logo3d` nie przekazuje `-t` – Cycles bierze wszystkie 32 wątki. Na współdzielonym
serwerze używaj `scripts/l3d.sh` (te same argumenty; `-t 8`, `nice 19`, `ionice idle`, `timeout`).
Zmierzone na 8 wątkach: podgląd 640×360/16 próbek 1,8–2,4 s (z ładowaniem Blendera); finał
1920×1080/256 próbek – 333 s, 2,3 GB RAM.

## Praca bezpośrednio w Blenderze

```sh
/danaco-nexus/danaco-programs/3d/blender/program/blender -b scena.blend -t 8 --python-expr "
import bpy
b = bpy.data.objects['logo'].active_material.node_tree.nodes['Principled BSDF']
b.inputs['Coat Weight'].default_value = 1.0      # lakier na plastiku
b.inputs['Coat Roughness'].default_value = 0.05
bpy.context.scene.render.filepath = '/sciezka/wynik.png'
bpy.ops.render.render(write_still=True)"
```
Pola Principled BSDF (Blender 5.x): `Coat Weight/Roughness` (lakier), `Anisotropic` +
`Anisotropic Rotation` (szczotkowanie), `Sheen Weight` (tkanina), `Subsurface Weight` (wosk,
żywica), `Thin Film Thickness/IOR` (opalizacja, tytan anodowany), `Transmission Weight` + `IOR`
1,45–1,55 (szkło, akryl). Uruchamiaj z `XDG_CACHE_HOME`/`BLENDER_USER_RESOURCES` ustawionymi jak
w `l3d.sh` (katalog domowy jest zamknięty do zapisu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/parameters-and-script.md`
