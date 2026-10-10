---
name: deepbump
description: "Tworzy z obrazu koloru mapę normalnych siecią neuronową ONNX na CPU (DeepBump, commit fad19ba), a z mapy normalnych mapę wysokości i krzywizny; ma też powiększanie tekstur x2 i x4. Używaj zawsze, gdy materiał PBR do Blendera trzeba zbudować z samego zdjęcia faktury (tkanina, papier, kamień, tynk) bez mapy wysokości, gdy potrzebna jest mapa wysokości lub krzywizny z gotowej mapy normalnych, albo gdy zlecenie mówi „zrób mapę normalnych”, „wypukłość faktury”, „normal map ze zdjęcia”. Do tłoczenia logo i tekstu z maski używaj dołączonego skryptu normal-z-maski.py (czyste tło bez szumu kafli), a gdy materiał jest w zasobach ambientCG, bierz jego gotową mapę NormalGL."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0013
  program: deepbump
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "fad19ba"
---

# deepbump

Sieć `deepbump256.onnx` przewiduje mapę normalnych z koloru w kaflach 256 px, które potem skleja.
Kolejne tryby liczą z mapy normalnych wysokość i krzywiznę bez sieci. Wynik to tekstura do
węzła Normal Map w Blenderze, nie geometria.

## Kiedy `deepbump`, a kiedy co innego

| Wejście i cel | Wybór | Dlaczego (pomiar 10.10.2026) |
|---|---|---|
| zdjęcie faktury bez mapy wysokości | `deepbump … color_to_normals` | jedyna droga; tkanina Fabric062: błąd kątowy 8,9° wobec 11,6° dla płaskiej mapy |
| logo, tekst, maska do tłoczenia lub folii | `scripts/normal-z-maski.py` | tło dokładnie 128,128,255; DeepBump zostawia na tle szum (odchylenie 13,1) |
| mapa wysokości (Displacement) | `scripts/normal-z-maski.py` | liczy gradient wprost, bez zgadywania |
| materiał z `zasoby/3d/ambientcg` | gotowy plik `*_NormalGL.jpg` | prawdziwa geometria skanu |
| wysokość lub krzywizna z mapy normalnych | `deepbump … normals_to_height`, `normals_to_curvature` | około 1 s na 1024 px |
| zwykłe powiększanie zdjęć | programy powiększania z dziedziny obraz | `lowres_to_highres` jest tylko dla tekstur i bardzo wolny |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `deepbump` → nakładka `/danaco-nexus/danaco-programs/bin/deepbump` → `3d/deepbump/program/cli.py` |
| wersja | repozytorium HugoTini/DeepBump, commit `fad19ba` (17.03.2025) |
| środowisko | `3d/deepbump/srodowisko` (Python 3.12, onnxruntime 1.30.0, numpy 2.5.3, imageio, scipy) |
| wątki | `DEEPBUMP_WATKI` (domyślnie 4) — onnxruntime ignoruje `OMP_NUM_THREADS` i `taskset` |
| czas | `color_to_normals` 1024 px: około 8 s; `lowres_to_highres x2` 1024 px: około 4 min przy kilkunastu rdzeniach |

```bash
deepbump WEJSCIE WYJSCIE color_to_normals|normals_to_height|normals_to_curvature|lowres_to_highres [opcje]
```

| Opcja | Wartości | Działanie |
|---|---|---|
| `--color_to_normals-overlap` | `SMALL`, `MEDIUM`, `LARGE` | zakładka kafli; większa łagodzi szwy, liczy dłużej |
| `--normals_to_height-seamless` | `TRUE`, `FALSE` | wysokość dla tekstury kaflowej (bez skoku na brzegu) |
| `--normals_to_curvature-blur_radius` | `SMALLEST` … `LARGEST` | rozmycie mapy krzywizny |
| `--lowres_to_highres-scale_factor` | `x2`, `x4` | powiększenie tekstury |

## Zasady

1. **Wejście musi mieć trzy kanały.** Szary PNG kończy się `ValueError: axes don't match array`.
   Zamień go na RGB: `magick maska.png PNG24:maska-rgb.png` (samo `-type TrueColor` nie wystarcza).
2. **Konwencja OpenGL** (+Y w górę) — Blender ją przyjmuje. Dla DirectX i Unreal odwróć zielony
   kanał: `magick n.png -channel G -negate n-dx.png`. Względem mapy DirectX błąd rośnie z 8,9° do 12,9°.
3. **Z koloru nie da się odtworzyć geometrii.** Sieć zgaduje wypukłość z jasności; ciemny nadruk
   na jasnym papierze „wklęśnie”. Mapę z DeepBump traktuj jako fakturę, siłę w węźle Normal Map
   trzymaj nisko (0,3–0,8) i oceń renderem próbnym.
4. **Logo i tekst — skrypt z maski.** `scripts/normal-z-maski.py --zbocze 4 --sila 6`: biel = wypukłe,
   zbocze około 0,3–0,5% szerokości mapy (5–8 px przy 1700 px wizytówki). Za ostre zbocze daje
   schodki na krawędzi tłoczenia w renderze.
5. **Obciążenie.** Przy wsadzie trzymaj `DEEPBUMP_WATKI=4` i `nice -n 10`; `lowres_to_highres`
   uruchamiaj tylko na małych teksturach (256–512 px) albo wcale.
6. **Kontrola wyniku** — `scripts/statystyka.py`: szum na prostokącie tła (`--tlo x,y,szer,wys`)
   i średni błąd kątowy względem mapy wzorcowej (`--wzor`).

Skrypty paczki uruchamiaj Pythonem środowiska programu, który ma numpy, imageio i scipy:
`PY=/danaco-nexus/danaco-programs/3d/deepbump/srodowisko/bin/python`.

## Przepisy

### 1. Materiał PBR z samego zdjęcia faktury

```bash przepis
A=/danaco-nexus/danaco-programs/zasoby/3d/ambientcg/Fabric062
PY=/danaco-nexus/danaco-programs/3d/deepbump/srodowisko/bin/python
nice -n 10 deepbump "$A/Fabric062_1K-JPG_Color.jpg" normal.png color_to_normals --color_to_normals-overlap SMALL
deepbump normal.png wysokosc.png normals_to_height --normals_to_height-seamless TRUE
deepbump normal.png krzywizna.png normals_to_curvature
$PY "$SKILL_DIR/scripts/statystyka.py" normal.png --wzor "$A/Fabric062_1K-JPG_NormalGL.jpg"
file wysokosc.png krzywizna.png | grep -c '1024 x 1024'
# oczekiwane: Color → Normals : merging
# oczekiwane: wymiary 1024x1024, kanaly 3
# oczekiwane: blad katowy wzgledem wzoru:
# oczekiwane: 2
# limit: 300
```

Błąd kątowy około 9° wobec 11,6° dla płaskiej mapy — DeepBump dodaje fakturę, ale nie odtwarza
prawdziwego splotu. W Blenderze: `normal.png` jako Non-Color do węzła Normal Map, `wysokosc.png`
do Displacement.

### 2. Tłoczenie logo: skrypt z maski kontra DeepBump

```bash przepis
PY=/danaco-nexus/danaco-programs/3d/deepbump/srodowisko/bin/python
magick -size 512x256 xc:black -fill white -draw 'rectangle 128,96 384,160' -draw 'rectangle 40,40 90,70' PNG24:maska.png
$PY "$SKILL_DIR/scripts/normal-z-maski.py" maska.png z-maski.png --zbocze 4 --sila 6
deepbump maska.png z-sieci.png color_to_normals
$PY "$SKILL_DIR/scripts/statystyka.py" z-maski.png --tlo 0,180,512,70
$PY "$SKILL_DIR/scripts/statystyka.py" z-sieci.png --tlo 0,180,512,70
# oczekiwane: tlo: srednia 128, 128, 255, odchylenie 0.00
# oczekiwane: z-maski.png: zbocze 4.0 px, siła 6.0
```

Druga statystyka pokazuje odchylenie tła kilkanaście jednostek — po oświetleniu widać pasy kafli.

### 3. Szary PNG — błąd i naprawa

```bash przepis
magick -size 256x256 xc:black -fill white -draw 'circle 128,128 128,60' szara.png
deepbump szara.png n.png color_to_normals 2>&1 | tail -n 1 || true
magick szara.png PNG24:rgb.png
deepbump rgb.png n.png color_to_normals >/dev/null && file n.png
# oczekiwane: ValueError: axes don't match array
# oczekiwane: 256 x 256, 8-bit/color RGB
```

### 4. Mapa dla silnika DirectX

```bash przepis
PY=/danaco-nexus/danaco-programs/3d/deepbump/srodowisko/bin/python
A=/danaco-nexus/danaco-programs/zasoby/3d/ambientcg/Fabric062
magick "$A/Fabric062_1K-JPG_Color.jpg" -resize 256x256 PNG24:faktura.png
deepbump faktura.png gl.png color_to_normals >/dev/null
magick gl.png -channel G -negate +channel dx.png
magick "$A/Fabric062_1K-JPG_NormalDX.jpg" -resize 256x256 wzor-dx.png
$PY "$SKILL_DIR/scripts/statystyka.py" dx.png --wzor wzor-dx.png
# oczekiwane: wymiary 256x256, kanaly 3
# oczekiwane: blad katowy wzgledem wzoru:
```

### 5. Powiększenie małej tekstury (powoli)

```bash przepis
A=/danaco-nexus/danaco-programs/zasoby/3d/ambientcg/Fabric062
magick "$A/Fabric062_1K-JPG_Color.jpg" -resize 128x128 PNG24:mala.png
DEEPBUMP_WATKI=4 nice -n 10 deepbump mala.png duza.png lowres_to_highres --lowres_to_highres-scale_factor x2 >/dev/null
file duza.png
# oczekiwane: 256 x 256
# limit: 300
```

## Pliki paczki

- `scripts/normal-z-maski.py` — deterministyczna mapa normalnych z maski lub mapy wysokości; sięgnij
  po niego przy logo, tekście, folii i tłoczeniu.
- `scripts/statystyka.py` — wymiary, szum tła i błąd kątowy względem wzoru; używaj do kontroli
  każdej mapy przed renderem.

## Powiązane programy

`blender`, `blender-produkt` (węzeł Normal Map, render próbny), `magick` (RGB, odwrócenie kanału G),
`mockup` (wizytówka z tłoczeniem z `--normal`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deepbump` · danaco-id-0013 · plik `SKILL.md`
