---
name: sf3d
description: "Robi z jednego zdjęcia obiektu lekki model 3D z UV, teksturą koloru i materiałem PBR w GLB, modelem Stable Fast 3D na CPU (10 tys. wierzchołków, szczelna siatka, tekstura 1024 × 1024, ok. 10 GB RAM). Używaj, gdy model ma od razu wyglądać jak zdjęcie: mockup, konfigurator, scena w Blenderze, model na stronę po kompresji, także gdy użytkownik mówi tylko „zrób model 3D z kolorami z tego zdjęcia”. Gęstą geometrię bez koloru daje hunyuan3d, szkic z kolorem wierzchołków TripoSR w python-3d."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie sf3d, CPU, ok. 10 GB RAM; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1277
  program: sf3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "Stable Fast 3D (backend CPU), torch 2.14 CPU"
---

# sf3d

Jedno przejście sieci (bez dyfuzji) zamienia zdjęcie obiektu w model z rozwinięciem UV, wypieczoną teksturą koloru i szacunkiem materiału (szorstkość, metaliczność). Wynik jest lekki
i od razu gotowy do podglądu, ale ma mało detali geometrii: gęsty kształt daje `hunyuan3d`. Ta paczka uczy pracy od celu modelu, bo kolor z jednego zdjęcia ma swoje granice.

## Na tym serwerze

| Element | Wartość (zmierzone 10.10.2026) |
|---|---|
| polecenie | `sf3d` → `/danaco-nexus/danaco-programs/bin/sf3d` (środowisko `3d/sf3d/srodowisko`, torch CPU, `texture_baker` i `uv_unwrapper` zbudowane na CPU) |
| model | `modele/3d/sf3d` (wagi 4,0 GB, konfiguracja, pamięć DINOv2 i CLIP w `hf/`), nakładka pracuje bez sieci |
| wejście | PNG z kanałem alfa: obiekt na przezroczystym tle (tło wycina `rembg`) |
| wyjście | GLB z UV, teksturą 1024 × 1024 (`--tekstura`) i materiałem PBR |
| czas | wczytanie 27–72 s; generowanie krzesła 91 s, robota 317 s, flamingów 700 s na 4 wątkach przy obciążeniu serwera 200–300 |
| pamięć | 9,6–11,1 GB szczytu |
| siatka | 10–12 tys. wierzchołków |

Czas generowania zależy głównie od obciążenia serwera: te same obiekty na wolnym serwerze nie były mierzone.

## Kiedy sf3d, a kiedy inny program

| Zadanie | Program |
|---|---|
| model z kolorem, UV i PBR, lekki | `sf3d` |
| gęsty szczelny kształt, detal geometrii, druk | `hunyuan3d` |
| szybki szkic z kolorem wierzchołków | TripoSR w `python-3d` |
| model z serii zdjęć | `colmap` i OpenMVS |
| kompresja pod stronę | `gltf-transform`, `gltfpack` |
| materiały, naprawa, render | `blender` |

## Droga pracy

1. **Cel**: konfigurator, mockup, scena? Kolor z jednego zdjęcia jest wiarygodny od strony zdjęcia i zgadnięty z tyłu (`references/photo-target-evaluation.md`).
2. **Zdjęcie**: jeden obiekt, widok z przodu pod lekkim kątem z góry, miękkie światło bez ostrych odblasków (odblask zostanie „wypieczony” w kolor).
3. **Wycięcie tła**: `rembg i -m isnet-general-use zdjecie.jpg obiekt.png`.
4. **Generowanie**: `sf3d obiekt.png -o model.glb`.
5. **Kontrola**: `python-3d scripts/kontrola-modelu.py model.glb` i obejrzenie z kilku stron (`f3d --output`).
6. **Obróbka**: kompresja w `gltf-transform`, materiały w `blender`.

## Wywołanie

```bash
rembg i -m isnet-general-use zdjecie.jpg obiekt.png
sf3d obiekt.png -o model.glb                                     # tekstura 1024, siatka bez przebudowy
sf3d obiekt.png -o lekki.glb --tekstura 512 --wierzcholki 5000   # lżejszy model
sf3d obiekt.png -o czysty.glb --remesh quad                      # przebudowa siatki na czworokąty
```

Wątki: `--watki N` albo `SF3D_WATKI` (domyślnie 16). Model ponad 4 GB: na współdzielonym serwerze pod blokadą pomiarów albo z 4 wątkami; jeden model naraz.

## Przepisy

### Pomoc i odrzucenie obrazu bez przezroczystości

```bash przepis
# limit: 300
sf3d -h | head -1
ffmpeg -nostdin -v error -y -f lavfi -i color=c=white:s=128x128:d=0.04 -frames:v 1 -update 1 bez-alfy.png
sf3d bez-alfy.png -o wynik.glb 2>&1 | tail -1 || true
# oczekiwane: usage: sf3d.py
# oczekiwane: obraz musi mieć kanał alfa
```

### Kontrola modelu: tekstura, szczelność i uszkodzony plik

```bash przepis
python-3d "$SKILL_DIR/scripts/kontrola-modelu.py" "$SKILL_DIR/assets/przyklady/krzeslo-sf3d.glb" nie-ma.glb | awk -F'\t' '{ print $1, $5, $7 }' || true
# oczekiwane: krzeslo-sf3d.glb 1024x1024 OK
# oczekiwane: nie-ma.glb - USZKODZONY
```

### Podgląd modelu z dwóch stron

```bash przepis
f3d --verbose=quiet --output=a.png --resolution=300,300 --camera-azimuth-angle=30 --camera-elevation-angle=20 "$SKILL_DIR/assets/przyklady/krzeslo-sf3d.glb"
f3d --verbose=quiet --output=b.png --resolution=300,300 --camera-azimuth-angle=150 --camera-elevation-angle=20 "$SKILL_DIR/assets/przyklady/krzeslo-sf3d.glb"
magick identify -format "%wx%h " a.png b.png
# oczekiwane: 300x300 300x300
```

### Generowanie modelu ze zdjęcia

```bash przepis-bez-uruchomienia
# powód: model 4 GB, ok. 10 GB RAM i od 90 s do kilkunastu minut zależnie od obciążenia serwera; wykonaj pod blokadą pomiarów
sf3d "$SKILL_DIR/assets/przyklady/krzeslo.png" -o krzeslo.glb --watki 8
python-3d "$SKILL_DIR/scripts/kontrola-modelu.py" krzeslo.glb
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `obraz musi mieć kanał alfa` | zdjęcie bez przezroczystości | `rembg i -m isnet-general-use` i sprawdź alfę |
| odblask lub cień „przyklejony” do tekstury | światło na zdjęciu zostało wypieczone w kolor | miękkie światło, bez błysków i cienia pod obiektem |
| tył modelu ma inny charakter niż przód | tył zgadnięty z jednego zdjęcia | oceń widok z tyłu; zdjęcie z drugiej strony daje osobny model |
| robot wygląda na metalowy | materiał PBR oszacowany z obrazu | popraw w `blender` metaliczność i szorstkość |
| cienkie elementy zniekształcone (nogi flamingów) | siatka 10 tys. wierzchołków i szacunek kształtu | `hunyuan3d` dla geometrii |
| czas rośnie kilkukrotnie | obciążony serwer, 4 wątki | wolniejszy start jest normalny; czekaj lub `--watki 8` pod blokadą |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/photo-target-evaluation.md` | cel modelu, przygotowanie zdjęcia, kryteria oceny, porównanie z hunyuan3d i TripoSR, zmierzone czasy |
| `scripts/kontrola-modelu.py` | tekstura, szczelność, składowe i werdykt; po każdym modelu |
| `assets/przyklady/krzeslo.png` | wejście próbne: krzesło 512 × 512 z przezroczystym tłem |
| `assets/przyklady/krzeslo-sf3d.glb` | wynik: model z UV i teksturą 1024 × 1024 do kontroli skryptem |
| `assets/przyklady/porownanie-krzeslo.jpg` | od lewej: zdjęcie, TripoSR, hunyuan3d, sf3d na tym samym zdjęciu |
| `assets/przyklady/robot-flamingi-sf3d.jpg` | wyniki sf3d dla robota i flamingów z dwóch stron |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sf3d` · danaco-id-1277 · plik `SKILL.md`
