---
name: hunyuan3d
description: "Robi siatkę 3D ze zdjęcia jednego obiektu modelem Hunyuan3D-2 mini Turbo na CPU: bogaty, szczelny kształt (140 tys. wierzchołków krzesła z guzikami i nogami, 237 tys. robota) w 4–5 minut na 4 wątkach, bez tekstury. Używaj, gdy ze zdjęcia, ilustracji lub obrazu z generatora ma powstać model do druku 3D, rzeźbienia w Blenderze, renderu lub bazy pod własną teksturę, także gdy użytkownik mówi tylko „zrób model 3D z tego obrazka”. Kolor i UV daje sf3d, szybki szkic z kolorem wierzchołków TripoSR w python-3d."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie hunyuan3d, CPU, ok. 12 GB RAM; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1272
  program: hunyuan3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "Hunyuan3D-2 mini Turbo, hy3dgen 2.0.2"
---

# hunyuan3d

Model dyfuzyjny kształtu: dostaje zdjęcie obiektu z przezroczystym tłem i zwraca szczelną siatkę trójkątów. Daje najczystszą geometrię ze wszystkich
modeli „zdjęcie na 3D” na tym serwerze, ale bez koloru. Ta paczka uczy pracy od celu modelu (do czego służy), nie tylko obsługi: zła pierwsza decyzja
(złe zdjęcie, zła rozdzielczość siatki) kosztuje 5–10 minut, a nie sekundy.

## Na tym serwerze

| Element | Wartość (zmierzone 10.10.2026) |
|---|---|
| polecenie | `hunyuan3d` → `/danaco-nexus/danaco-programs/bin/hunyuan3d` (środowisko `3d/hunyuan3d/srodowisko`, torch 2.8 CPU) |
| model | Hunyuan3D-2 mini Turbo (DiT 0,6 mld parametrów, 5 kroków) z dekoderem FlashVDM, bfloat16; wagi `modele/3d/hunyuan3d-2-mini` (4,2 GB) |
| wejście | PNG z kanałem alfa: obiekt na przezroczystym tle (tło wycina `rembg`) |
| wyjście | GLB, OBJ, STL lub PLY (z rozszerzenia `-o`), sam kształt |
| czas | wczytanie 25–38 s, generowanie 196–238 s (`--oktree 256`, 4 wątki, serwer obciążony) |
| pamięć | 11,8–12,1 GB szczytu |
| rozmiar siatki | 71–237 tys. wierzchołków, zwykle szczelna |

## Kiedy hunyuan3d, a kiedy inny program

| Zadanie | Program |
|---|---|
| kształt do druku, rzeźbienia, renderu; bogaty detal geometrii | `hunyuan3d` |
| model z kolorem, UV i materiałem PBR w GLB, mała siatka | `sf3d` |
| szybki szkic bryły z kolorem wierzchołków (ok. minuta) | TripoSR w `python-3d` |
| model z serii zdjęć wokół obiektu | `colmap` i OpenMVS |
| część z wymiarów, otwory, tolerancje | `python-3d` (CadQuery) albo `openscad` |
| naprawa, retopologia, materiały, render | `blender` |
| kompresja pod stronę | `gltf-transform`, `gltfpack` |

## Droga pracy

1. **Cel modelu**: druk, strona, render, baza pod rzeźbę? Od tego zależą rozdzielczość siatki i to, czy potrzebny jest kolor (`references/koncepcja-modelu.md`).
2. **Zdjęcie**: jeden obiekt, widok z przodu pod lekkim kątem z góry, całość w kadrze, spokojne światło, bez cienia na tle (`references/przygotowanie-zdjecia.md`).
3. **Wycięcie tła**: `rembg i -m isnet-general-use zdjecie.jpg obiekt.png`; sprawdź, czy kanał alfa jest wszędzie poprawny.
4. **Szkic**: `--oktree 128 --kroki 3`, kilka minut i jedna plansza widoków (`scripts/widoki-siatki.sh`); decyzja, czy zdjęcie nadaje się do modelu.
5. **Finał**: `--oktree 256` (domyślnie), `--sciany N` gdy siatka ma być lżejsza.
6. **Kontrola**: `python-3d scripts/kontrola-siatki.py` i plansza widoków; oglądaj wszystkie cztery strony, bo tył jest zgadnięty z przodu. Progi: szczelna, jedna duża składowa, bez dziur w cienkich częściach.
7. **Dalsza obróbka** w `blender` (naprawa, retopologia, materiały), druk po kontroli szczelności, kompresja pod stronę w `gltf-transform` lub `gltfpack`; kolor i UV daje `sf3d`.

## Wywołanie

```bash
rembg i -m isnet-general-use zdjecie.jpg obiekt.png
hunyuan3d obiekt.png -o model.glb                         # 5 kroków, siatka 256, ok. 4–5 min na 4 wątkach
hunyuan3d obiekt.png -o szkic.glb --oktree 128 --kroki 3  # szkic
hunyuan3d obiekt.png -o lekki.glb --sciany 40000          # uproszczenie do 40 tys. ścian
```

Wątki: `--watki N` albo `HUNYUAN3D_WATKI` (domyślnie 16). Na współdzielonym serwerze model ponad 4 GB uruchamiasz pod blokadą ciężkich prób albo z 4 wątkami.

## Przepisy

### Pomoc i odrzucenie obrazu bez przezroczystości

```bash przepis
# limit: 300
hunyuan3d -h | head -1
ffmpeg -nostdin -v error -y -f lavfi -i color=c=white:s=128x128:d=0.04 -frames:v 1 -update 1 bez-alfy.png
hunyuan3d bez-alfy.png -o wynik.glb 2>&1 | tail -1 || true
# oczekiwane: usage: hunyuan3d.py
# oczekiwane: obraz musi mieć kanał alfa
```

### Kontrola siatki: szczelna, otwarta i uszkodzona

```bash przepis
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" "$SKILL_DIR/assets/przyklady/krzeslo-hunyuan3d-15k.glb" "$SKILL_DIR/assets/przyklady/flamingi-hunyuan3d-15k.glb" nie-ma.glb | awk -F'\t' '{ print $1, $7 }' || true
# oczekiwane: krzeslo-hunyuan3d-15k.glb OK
# oczekiwane: flamingi-hunyuan3d-15k.glb OTWARTA
# oczekiwane: nie-ma.glb USZKODZONY
```

### Plansza czterech widoków

```bash przepis
bash "$SKILL_DIR/scripts/widoki-siatki.sh" "$SKILL_DIR/assets/przyklady/krzeslo-hunyuan3d-15k.glb" widoki.png 300
magick identify -format "%wx%h\n" widoki.png
# oczekiwane: 600x600
```

### Generowanie szkicu: krzesło ze zdjęcia

```bash przepis-bez-uruchomienia
# powód: model 3,8 GB i ok. 12 GB RAM, 2,5–4 min na 4 wątkach; wykonaj pod blokadą pomiarów, jeden model naraz
hunyuan3d "$SKILL_DIR/assets/przyklady/krzeslo.png" -o szkic.glb --oktree 128 --kroki 3 --watki 4
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" szkic.glb | awk -F'\t' 'NR > 1 { print $1, $7 }'
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `obraz musi mieć kanał alfa` | zdjęcie bez przezroczystości | `rembg i -m isnet-general-use` i sprawdź alfę |
| siatka z dziurami, rozerwane cienkie części | cienkie skrzydła, szkło, włosy, kilka obiektów w kadrze | jeden obiekt, grubsze elementy, `--oktree 384`, naprawa w Blenderze |
| kilka dużych składowych | dwa obiekty na zdjęciu | wytnij jeden obiekt |
| siatka bez koloru | model tworzy sam kształt | `sf3d` albo malowanie w Blenderze |
| `model nie wyprowadził powierzchni` | zdjęcie bez wyraźnego obiektu albo za mało kroków | czytelniejsze zdjęcie, `--kroki 5` |
| `Got unsupported ScalarType BFloat16` | samodzielne wywołanie biblioteki bez poprawki nakładki | używaj polecenia `hunyuan3d`, nie własnego skryptu |
| serwer zwalnia | 16 wątków na współdzielonym serwerze | `--watki 4` albo blokada ciężkich prób |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/koncepcja-modelu.md` | przed zadaniem, w którym model ma coś znaczyć: cel, kierunki, banały, test koncepcji |
| `references/przygotowanie-zdjecia.md` | zdjęcie, kadr, wycięcie tła, co model gubi |
| `references/parametry-i-czasy.md` | czasy, pamięć i rozmiary siatki, dobór `--oktree`, `--kroki`, `--sciany`, porównanie z `sf3d` i TripoSR |
| `scripts/kontrola-siatki.py` | szczelność, składowe, wymiary i werdykt; uruchamiaj po każdym modelu |
| `scripts/widoki-siatki.sh` | plansza czterech widoków do oglądania |
| `assets/przyklady/krzeslo.png` | wejście próbne: krzesło 512 × 512 z przezroczystym tłem |
| `assets/przyklady/krzeslo-hunyuan3d-15k.glb` | wynik po uproszczeniu do 15 tys. ścian: wzór szczelnej siatki |
| `assets/przyklady/robot-hunyuan3d-15k.glb` | wynik dla robota: wzór modelu z drobnymi elementami |
| `assets/przyklady/flamingi-hunyuan3d-15k.glb` | wynik z otwartą siatką: wzór cienkich części, które model rozrywa |
| `assets/przyklady/porownanie-krzeslo.jpg` | od lewej: zdjęcie, TripoSR, hunyuan3d, sf3d na tym samym zdjęciu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hunyuan3d` · danaco-id-1272 · plik `SKILL.md`
