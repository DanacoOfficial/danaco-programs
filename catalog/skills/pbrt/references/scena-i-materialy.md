---
skill: pbrt
danaco-id: danaco-id-0025
program: pbrt
plik: references/scena-i-materialy.md
temat: "Budowa pliku .pbrt: dyrektywy globalne, świat, materiały, światła i geometria"
---

# Plik sceny `.pbrt`: budowa, materiały, światła

## Kiedy czytać ten plik

Czytaj, gdy piszesz albo generujesz scenę `.pbrt` od zera, zmieniasz materiał (metal z danymi
widmowymi, szkło, lakier), dodajesz światło albo geometrię z innego programu, a także gdy scena
nie wczytuje się albo materiał „przecieka” na kolejne obiekty.

## Kolejność dyrektyw

1. Przed `WorldBegin`: `Integrator`, `Sampler`, `Film`, `PixelFilter`, `LookAt` i `Camera`.
2. Po `WorldBegin`: światła, materiały i kształty.
3. `AttributeBegin` … `AttributeEnd` izoluje transformację i materiał jednego obiektu; bez tej pary
   `Translate` i `Material` przechodzą na wszystkie kolejne kształty.

Szkielet: `assets/scena-kula.pbrt` (volpath, halton 16 spp, film 160×120, niebo, lampa punktowa,
podłoga z dwóch trójkątów, metalowa kula).

## Dyrektywy globalne

| Dyrektywa | Typowe wartości | Uwagi |
|---|---|---|
| `Integrator` | `"volpath"` z `"integer maxdepth" [5]` | domyślny wybór; `"bdpt"` i `"mlt"` dla trudnego światła (kaustyki, wnętrza) |
| `Sampler` | `"halton"`, `"sobol"`, `"zsobol"` | niska rozbieżność; `"independent"` daje wyraźnie więcej szumu przy tym samym spp |
| `Film` | `"rgb"` z `xresolution`, `yresolution`, `filename` | rozszerzenie nazwy decyduje o formacie (`.png`, `.exr`) |
| `Camera` | `"perspective"` z `"float fov"` | `LookAt` oko, cel, wektor „w górę” |

## Materiały

| Materiał | Parametry | Zastosowanie |
|---|---|---|
| `diffuse` | `"rgb reflectance"` | mat, podłoga, tło |
| `conductor` | `"spectrum eta"`, `"spectrum k"`, `"float roughness"` albo `uroughness`/`vroughness` | metale z danymi widmowymi; bez `eta` i `k` domyślnie miedź (`metal-Cu-*`) |
| `dielectric` | `"float eta"` (domyślnie 1,5), `"float roughness"` | szkło, woda, kaustyki |
| `coateddiffuse` | `"rgb reflectance"`, `"float roughness"` | lakier na podkładzie: opakowania, karoserie |
| `coatedconductor` | parametry powłoki i metalu | metal pod lakierem |

Wbudowane widma metali: `metal-Au-eta`/`metal-Au-k` (złoto), `metal-Ag-*` (srebro), `metal-Cu-*`
(miedź), `metal-Al-*` (aluminium) i inne — wpisuj je jako `"spectrum eta" "metal-Au-eta"`.
`pbrt --pixelmaterial x,y scena.pbrt` pokazuje, jaki materiał i jakie widma renderer widzi w pikselu.

## Światła

| Światło | Parametry | Uwagi |
|---|---|---|
| `infinite` | `"rgb L"` albo `"string filename" "niebo.exr"` | niebo jednolite albo mapa HDRI |
| `point` | `"rgb I"` | żarówka; pozycja przez `Translate` w `AttributeBegin` |
| `distant` | `"rgb L"`, `"point3 from"`, `"point3 to"` | słońce |
| `diffuse` (`AreaLightSource`) | `"rgb L"` przed kształtem | softbox; daje miękkie cienie |

Mapę nieba do `infinite` tworzy `pbrt-imgtool makesky`.

## Geometria

- `Shape "sphere"`, `"disk"`, `"cylinder"` — prymitywy.
- `Shape "trianglemesh"` z `"integer indices"` i `"point3 P"` — siatka wprost w pliku.
- `Shape "plymesh" "string filename" "model.ply"` — siatka z pliku PLY. Modele glTF, OBJ i STL
  klienta eksportuj do PLY w Blenderze (`blender -b -P`, operator `wm.ply_export`).
- `pbrt --toply scena.pbrt` przepisuje siatki trójkątów ze sceny do plików PLY.

## Narzędzia bez renderu

| Polecenie | Działanie |
|---|---|
| `pbrt --format scena.pbrt` | wypisuje scenę w jednolitym zapisie (każdy parametr z typem) |
| `pbrt --toply scena.pbrt` | jak wyżej, z siatkami przeniesionymi do PLY |
| `pbrt --upgrade scena-v3.pbrt` | przepisuje scenę pbrt-v3 na format v4 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt` · danaco-id-0025 · plik `references/scena-i-materialy.md`
