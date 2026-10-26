---
skill: pbrt-imgtool
danaco-id: danaco-id-0026
program: pbrt-imgtool
plik: references/mapowanie-tonow-i-barwa.md
temat: "Obróbka EXR z renderu do obrazu: ocena renderu, wybór mapowania tonów po arkuszu wariantów, ekspozycja, przestrzenie barw, świetliki"
---

# Mapowanie tonów i barwa renderu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zamieniasz EXR z `pbrt` na obraz do pokazania: wybierasz mapowanie tonów, poprawiasz
ekspozycję, usuwasz świetliki albo odpowiadasz na zarzut, że render jest płaski lub przepalony.

## Koncepcja obrazu

Render w EXR jest liniowy i ma zakres szerszy niż ekran; PNG musi go ścisnąć. O wyglądzie decyduje więc
obróbka, nie tylko scena. Zdecyduj przed konwersją: czy obraz ma wyglądać neutralnie jak pomiar (bez
mapowania, ekspozycja `--scale`), jak fotografia (`--tonemap`), czy filmowo, z miękkim przejściem do bieli
(`--aces-filmic`). Wybór potwierdzaj na arkuszu wariantów, nie z pamięci.

## Przepływ

1. `bash $SKILL_DIR/scripts/ocena-renderu.sh render.exr` — maksimum, średnia, udział składowych ponad biel
   i zalecenie.
2. `bash $SKILL_DIR/scripts/arkusz-tonow.sh render.exr arkusz.png` — cztery warianty obok siebie; obejrzyj arkusz.
3. `pbrt-imgtool convert <wybrane opcje> --outfile wynik.png render.exr`.
4. Obejrzyj wynik na rozmiarze docelowym: jasne partie bez szczegółów, czerń bez głębi i zafałszowane barwy
   to znaki, że wybrano zły wariant.

## Zmierzone na scenie z niebem (`assets/scena-niebo.pbrt`)

Maksimum 1,81, średnia 0,35, 2,72% składowych ponad biel. Na arkuszu:

| Wariant | Wygląd |
|---|---|
| bez mapowania | najwyższy kontrast, niebo i odbicie słońca w złocie obcięte do bieli |
| `--tonemap` (Reinhard) | bliski wariantowi bez mapowania, nieco miękkie światła |
| `--aces-filmic` | jaśniejszy obraz o niższym kontraście, czerń podniesiona; szklana kula traci kontur |
| `--aces-filmic --despike 4` | bez widocznej różnicy: szum tej sceny to rozproszone plamki, nie pojedyncze świetliki |

Wniosek: ACES nie jest „lepszy z zasady”. Przy sporadycznych przepaleniach ocena wzrokowa może wskazać Reinharda
albo wariant bez mapowania z niższą ekspozycją. ACES wybieraj, gdy w kadrze są źródła światła o jasności wielokrotnie
ponad biel.

## Opcje convert, których użycie wynika z celu

| Cel | Opcje |
|---|---|
| jaśniej lub ciemniej o stopień ekspozycji | `--scale 2` albo `--scale 0.5` przed mapowaniem |
| obraz miękki do bieli, filmowy | `--aces-filmic` |
| obraz fotograficzny z kontrolą bieli | `--tonemap --maxluminance N` (N to luminancja, która ma być biała) |
| pojedyncze jasne piksele | `--despike V`, gdzie V to luminancja progu (skrypt oceny podpowiada wartość) |
| zachowanie proporcji barw nasyconych | `--preservecolors` (zamiast obcinania składowych) |
| panel monitora szerokogamutowy | `--colorspace DCI-P3` albo `Rec2020`; domyślnie sRGB |
| wycinek kadru | `--crop x0,x1,y0,y1` |
| poprawka kontrastu po mapowaniu | `--gamma 1.1` (wartość powyżej 1 ściemnia światła pośrednie) |

Komunikat „out of gamut pixel channels clamped” oznacza obcięcie składowych powyżej 1 przy zapisie 8-bitowym;
skrypt oceny zamienia go na procent.

## Świetliki

Pojedyncze piksele o jasności wielokrotnie większej od sąsiadów pochodzą z rzadkich ścieżek światła. Rozpoznasz je
po wysokim stosunku maksimum do średniej (skrypt oceny zgłasza ryzyko powyżej 60). `--despike` zastępuje je medianą
3×3, ale zamazuje drobny, rzeczywisty połysk (iskry na metalu); przy rozproszonym szumie nie pomaga, wtedy potrzeba
więcej próbek (`references/seria-niebo-i-porownanie.md`). Podgląd rozkładu jasności:

```bash
pbrt-imgtool falsecolor --maxvalue 2 --outfile jasnosc.png render.exr
```

Obszary o wartości powyżej `--maxvalue` mają ostatni kolor skali; obraz pokazuje, gdzie mapowanie musi pracować.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt-imgtool` · danaco-id-0026 · plik `references/mapowanie-tonow-i-barwa.md`
