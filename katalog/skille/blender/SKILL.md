---
name: blender
description: "Pakiet kompetencji renderu 3D: Blender 5.2.1 LTS bez okna (Cycles CPU, EEVEE przez llvmpipe) sterowany skryptami bpy – gotowe studio produktowe z modelu glb/obj/stl/fbx (cyklorama, światło trójpunktowe, HDRI, kadr i głębia ostrości liczone automatycznie, tło przezroczyste z cieniem), obrót 360° do MP4/WebM, szacunek czasu renderu przed finałem, mockupy identyfikacji, eksport glTF/STL/OBJ, animacja kluczami w API 5.x; uruchamianie z limitem wątków na serwerze współdzielonym. Sięgaj po ten skill przy „packshot / render produktu”, „zdjęcie produktu na białym tle z modelu 3D”, „turntable / obracający się produkt”, „mockup wizytówki, opakowania, szyldu”, „renderuj scenę 3D z kodu”, „zbuduj scenę/materiał/światło skryptem”, „ile potrwa render”, „eksport do glTF/STL/OBJ”, „animacja klatek”, „miniatura z pliku .blend”. Logo 3D – `logo3d`; sam moduł bpy – `python-bpy`."
license: Blender — GPL-2.0-or-later; wyrenderowane grafiki i modele są Twoje (GPL dotyczy programu, nie wyników).
---

# Blender – pakiet renderu produktowego i scen 3D

## Kiedy i po co

Blender bez okna to silnik powtarzalnego renderu z kodu: zdjęcia produktów z modeli 3D (bez sesji
fotograficznej), mockupy identyfikacji, obroty 360°, sceny parametryczne, eksport modeli na stronę
i do druku 3D. Pakiet daje gotowe studio produktowe, bezpieczne uruchamianie, szacunek czasu, przepisy
mockupów i wiedzę fotografa produktowego.

Nie używaj do: logo 3D (→ `logo3d`, ma dopracowane studio pod metal), podglądu modelu (→ `f3d`),
grafiki 2D (→ `magick`, `inkscape`), animacji płaskiej (→ `lottie-narzedzia`).

## Model mentalny specjalisty

1. **Skala rzeczywista w metrach** – od niej zależą głębia ostrości, miękkość cieni, odbicia.
2. **Światło opisuje kształt, HDRI daje odbicia, tło nie konkuruje.** Klucz 45° z boku-góry,
   wypełnienie 25%, kontra z tyłu; metal i szkło potrzebują otoczenia do odbić.
3. **Ekspozycja na produkt**: prześwietlenia < 0,5% pikseli; zbyt jasno = wszystko blade
   (zmierzone: 37% przepaleń przy mocy 4,5× za dużej).
4. **Tanio iteruj, drogo finalizuj**: podgląd 1/2 rozdzielczości i 16–32 próbki (sekundy) → akceptacja
   kadru → `budzet-renderu.sh` → finał. Jeden ciężki render naraz.
5. **Weryfikuj obraz, nie log**: Blender po cichu bierze zły silnik, złą scenę, kończy się kodem 0
   przy błędzie skryptu – sprawdzaj plik, pomiar, podgląd.

## Uruchamianie

**`bash scripts/b8.sh [plik.blend] [argumenty]`** – `blender -b --factory-startup -noaudio -t 8
--python-exit-code 1` z `nice 19`, `ionice idle`, `timeout` (`LIMIT`, domyślnie 1800 s), katalogi
Blendera poza zamkniętym `~`. Bez `-t` Cycles bierze wszystkie 32 wątki serwera.
Pozostałe: `blender-thumbnailer plik.blend mini.png` (miniatura bez renderu), `blender-launcher`
(konflikt bibliotek). CLI i API 5.x (silniki, operatory eksportu, akcje warstwowe):
`references/podstawy-cli-i-api.md`.

## Przepisy

### A. Packshot produktu z modelu (najczęstsze)
```bash
S=/danaco/programy/katalog/skille/blender/scripts
bash $S/b8.sh -P $S/studio-produkt.py -- --model produkt.glb --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model produkt.glb --wysokosc 0.26
bash $S/b8.sh -P $S/studio-produkt.py -- --model produkt.glb --wysokosc 0.26 --rozdzielczosc 1600x1600 --probki 128 -o packshot.png
```
Decyzje: `--wysokosc` zawsze rzeczywista; tło marki `--tlo "#HEX"` (przygaszone); metal/szkło →
HDRI studyjne `--hdri white_studio_02|ferndale_studio_08`, `--hdri-moc 0.5`; za jasno →
`STUDIO_E=150`; kadr `--kat/--elewacja/--ogniskowa` (`references/packshot.md`).
Liczby: `examples/01-packshot-butelki.md` (finał 95 s, przepalenia 0,16%, szum 0,09%).

### B. Produkt na białym/przezroczystym tle (sklep)
```bash
bash $S/b8.sh -P $S/studio-produkt.py -- --model produkt.glb --wysokosc 0.26 --przezroczyste --margines 1.18 -o alfa.png
magick alfa.png -background white -alpha remove -alpha off produkt.jpg
```
Cień zostaje (shadow catcher). Wymagania sklepów: `references/packshot.md`.

### C. Obrót 360° (turntable)
```bash
ROZ=960x960 PROBKI=24 bash $S/turntable.sh produkt.glb wynik/tt 72 -- --wysokosc 0.26
```
MP4 + WebM, kontrola szwu pętli. 72 kl. = 3 s @ 24 fps. `references/animacja-i-wideo.md`.

### D. Mockup identyfikacji
Wizytówka gotową sceną: `mockup wizytowka --front front.png --folia maska.png …` (25,9 s) – **uwaga:
wybiela ciemne barwy** (#1E2A23 → 93,110,101), szczegóły i obejście w `references/mockupy.md` §8.
Własne mockupy (papier, kubek, szyld, ekran): skala, grubość, blenda pod folię, tłoczenie bump,
UV grafiki – `references/mockupy.md` §1–7.

### E. Scena własna z kodu / import modelu / eksport
Szkielet sceny, operatory `wm.stl_export`, `wm.obj_export`, `export_scene.gltf`, import glTF/OBJ/STL/PLY/FBX:
`references/podstawy-cli-i-api.md`. Model na stronę – kompresja `gltfpack` (skill `logo3d`, `glb-web.sh`).

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| prześwietlenia | < 0,5% pikseli (`/danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh`) |
| szum | tło < 1,5% (finał 128 próbek: ~0,1%) |
| barwa produktu/marki | porównana z wzorem (próbka RGB); różnica > 15 jednostek – korekta |
| kontakt z podłożem | cień kontaktowy, brak szczeliny (oglądaj detal pod niskim kątem) |
| ostrość | na produkcie / na znaku (detal) – f/8 całość, f/2,8–4 detal |
| kadr | produkt 60–85% dłuższego boku, nie ucięty |
| pętla turntable | szew ≈ krok sąsiednich klatek |
| czas | finał policzony `budzet-renderu.sh` (+25%) i uruchomiony z `LIMIT` |

## Lista kontrolna przed oddaniem

- [ ] Uruchamiane przez `b8.sh`, jeden ciężki render naraz.
- [ ] Skala w metrach; kamery/światła z pliku modelu usunięte.
- [ ] Podgląd zaakceptowany, budżet policzony, finał w docelowej rozdzielczości.
- [ ] Pomiar: przepalenia, szum, barwa wzorcowa; obraz obejrzany w 100% i w detalu.
- [ ] Sklep: białe tło 255, produkt ~85%, sRGB.
- [ ] Wideo: `ffprobe` (h264, yuv420p, liczba klatek), szew pętli.
- [ ] `.blend` sceny zachowany w projekcie; próby z `$TMPDIR` usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

`inkscape` (grafika i maski na mockup) → **blender** (`mockup`, `studio-produkt.py`) → `magick`
(tło, kadr, WebP/AVIF) → `ffmpeg` (wideo). Modele: `zasoby/3d` (gltf-sample-assets, Kenney,
Poly Haven 863 tekstury, ambientCG), HDRI Poly Haven 997 plików 2k; fotogrametria `colmap`/`openmvs`
→ import; `f3d` podgląd; `gltfpack`/`gltf-transform` web; `logo3d` (logo jako bryła do sceny);
`blenderproc` (sceny biblioteczne `mockup`).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| każde uruchomienie Blendera | `scripts/b8.sh` |
| packshot, tło przezroczyste, kadry | `scripts/studio-produkt.py`, `references/packshot.md`, `examples/01-…`, `02-…` |
| ile potrwa finał / animacja | `scripts/budzet-renderu.sh` |
| obrót 360° | `scripts/turntable.sh`, `references/animacja-i-wideo.md` |
| mockup identyfikacji | `references/mockupy.md`, `examples/03-mockup-wizytowki.md` |
| CLI, API 5.x, scena od zera, eksport | `references/podstawy-cli-i-api.md` |
| coś nie działa | `references/bledy.md` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 02.10.2026.
