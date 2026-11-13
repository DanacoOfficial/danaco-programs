---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/postproduction-and-ci.md
temat: "Postprodukcja renderu, eksport na stronę i warianty do księgi znaku"
---

# Postprodukcja, eksport i workflow księgi znaku

## Kiedy czytać ten plik

Czytaj, gdy render logo trafia do dalszej obróbki (cień, blask, tło, WebP i AVIF), na stronę jako GLB albo do księgi znaku i mockupów.

## Postprodukcja (ImageMagick) – sprawdzone polecenia

```sh
magick logo-alfa.png \( +clone -background black -shadow 60x25+0+30 \) +swap -background none -layers merge +repage logo-cien.png   # miękki cień
magick neon.png \( +clone -blur 0x25 -evaluate multiply 1.6 \) -compose screen -composite neon-glow.png              # blask neonu
magick -size 1920x1080 radial-gradient:"#1a2440"-"#05070d" tlo.png && magick tlo.png logo-alfa.png -gravity center -composite hero.png
magick logo-alfa.png -trim +repage logo-trim.png                                                                    # przycięcie alfy
cwebp -q 85 hero.png -o hero.webp; avifenc -q 60 hero.png hero.avif; oxipng -o 4 --strip safe logo-trim.png
```
- Korekta barwna na PNG 16-bit (`LOGO3D_16BIT=1`), 8-bit dopiero na końcu.
- Delikatne ziarno maskuje pasmowanie gładkich metali: `-attenuate 0.3 +noise Gaussian`.
- Renderuj w docelowej rozdzielczości – Cycles jest ostrzejszy niż każdy skaler.
- Nie używaj `rembg` na renderze – scena przezroczysta ma alfę.

## Workflow księgi znaku (kolejność pracy)

1. Źródło: SVG w krzywych (skill `inkscape`, `zestaw-logo.sh`), sygnet osobno, HEX marki, krój.
2. `przygotuj-svg-3d.sh` → zero ostrzeżeń.
3. `przeglad-materialow.sh` (17 s) → wybór materiału z klientem na planszy.
4. Dla sceny przezroczystej: przegląd obrotu HDRI (`TRYB=hdri`).
5. Finały (jeden naraz, `l3d.sh`): znak en face 2048×2048 przezroczysty; logo 3/4 1920×1080 lub
   3840×2160 (hero); wariant jasny (`studio-jasne`); `.blend` do archiwum.
6. `kontrola-renderu.sh` na każdym finale; obejrzenie w 100%.
7. Animacja (`animuj.sh`): podgląd 480×270 → akceptacja → finał.
8. Web 3D: `glb-web.sh` (59–232 kB zamiast 2,6 MB).
9. Nazwy: `<marka>-<wariant>-<material>-<proporcja>-<szerokosc>.png`, np. `brzoza-logo-zloto-16x9-1920.png`.

## Logo 3D na stronie

```html
<script type="module" src="model-viewer.min.js"></script>
<!-- plik: /danaco-nexus/danaco-programs/3d/model-viewer/program/node_modules/@google/model-viewer/dist/model-viewer.min.js -->
<model-viewer src="brzoza.glb" camera-controls auto-rotate environment-image="neutral"
              shadow-intensity="0.6" exposure="1.1" alt="Logo Brzoza 3D"></model-viewer>
```
GLB z `glb-web.sh` używa EXT_meshopt_compression – model-viewer i three.js (z `MeshoptDecoder`)
go czytają; f3d – nie. Szkło w przeglądarce (`transmission`) wygląda słabiej niż w Cycles –
na stronę wybieraj metale/plastik.

## Mockupy

PNG z alfą nakładasz na zdjęcie (szyld, recepcja, opakowanie); perspektywa: `magick … -distort
Perspective '…'` albo render pod kątem zdjęcia (`--kat-x`, `--kat-z`, ogniskowa jak obiektyw zdjęcia).
Złożone sceny produktowe – skill `blender` (`references/mockups.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/postproduction-and-ci.md`
