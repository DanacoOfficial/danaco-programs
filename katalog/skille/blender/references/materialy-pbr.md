---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/materialy-pbr.md
temat: "Materiały PBR z tekstur zasoby/3d, nadruk na bryle, metal, szkło, skala tekstury"
---

# Materiały PBR i nadruk

**Kiedy czytać ten plik.** Gdy podłoże, rekwizyt lub produkt ma wyglądać jak prawdziwy materiał
(drewno, beton, tkanina, metal, karton), gdy nadruk klienta trzeba położyć na puszkę, butelkę albo
pudełko, albo gdy render wygląda „plastikowo”. Wszystko poniżej sprawdzone w Blenderze 5.2.1;
nazwy wejść Principled i operatory: `references/mockupy.md` (sekcja 5) i `references/podstawy-cli-i-api.md`.

## Biblioteka tekstur na serwerze

| Źródło | Ścieżka i nazwy plików | Rodziny |
|---|---|---|
| ambientCG 1K | `/danaco-nexus/danaco-programs/zasoby/3d/ambientcg/<Nazwa>/<Nazwa>_1K-JPG_Color.jpg`, `_Roughness.jpg`, `_NormalGL.jpg` (`_Metalness.jpg` dla metali, `_Displacement.jpg`) | Wood, WoodFloor, Planks, Concrete, PaintedPlaster, Bricks, Tiles, Metal, Leather, Fabric, Paper, Terrazzo, Travertine, Marble |
| Poly Haven | `.../zasoby/3d/polyhaven/tekstury/<n>/` (`_diff_`, `_rough_`, `_nor_gl_`) | tkaniny, skały, grunty |

Zawsze `NormalGL` (Blender czyta konwencję OpenGL), nigdy `NormalDX`. Przed użyciem sprawdź, czy katalog
istnieje (`ls`): `Marble012` nie ma na serwerze. Wybór nazwy: `ls ambientcg | grep ^WoodFloor`; w katalogu
leży też `<Nazwa>.png`, podgląd kuli, który możesz obejrzeć narzędziem Read zanim cokolwiek wczytasz.

`scripts/ujecie.py --powierzchnia WoodFloor040 --kafel 0.6` robi cały podłączony materiał: współrzędne
Object, węzeł Mapping skalujący do rzeczywistych metrów, kolor sRGB, roughness i normalna jako
Non-Color, normalna przez `NormalMap` o sile 0,7.

## Skala tekstury w metrach

Tekstura 1K to kafel o znanym rozmiarze fizycznym. Źle dobrana skala zdradza sztuczność szybciej niż
jakość próbkowania: deski o szerokości 25 cm przy puszce Ø 6,6 cm to najwyżej deska, nie parkiet.

| Materiał | `--kafel` (m) | Uwaga |
|---|---|---|
| deski podłogowe (WoodFloor) | 0,6–1,0 | deska ok. 8–12 cm szerokości w kadrze packshotu |
| blat drewniany (Wood) | 0,4–0,8 | słoje mają być widoczne, nie rozmyte |
| beton, tynk | 1,0–1,5 | większy kafel ukrywa powtarzalność |
| tkanina | 0,15–0,3 | splot widoczny dopiero w detalu |
| kafelki ceramiczne | 0,3–0,6 | spoina ma realny wymiar 2–3 mm |

Powtarzalność widać na dużych gładkich polach (beton): mnóż kafel przez 1,5 albo ogranicz widoczną
powierzchnię kadrem i głębią ostrości.

## Nadruk klienta na bryle

- **Puszka i butelka (walec):** `u` biegnie wokół obwodu, `v` po wysokości. Obwód puszki Ø 66 mm to
  207 mm, wysokość 122 mm, więc grafika ma proporcję około 1,7:1 (zadziałało 1536 x 904).
- **Widać jedną trzecią obwodu.** Kamera widzi z przodu łuk ok. 120°, czyli 1/3 szerokości grafiki;
  napis na całą szerokość ucina się na bokach (zmierzone w próbie 10.10.2026: „ŻURAWINA” na 100% szerokości
  było widoczne jako „RAWIN”). Trzymaj nazwę i znak w środkowych 30% szerokości, reszta to tło, wzór
  i teksty tylne. `ujecie.py` obraca puszkę o azymut kamery, żeby środek grafiki (u = 0,5) patrzył w obiektyw.
- **Pudełko:** grafika frontu o proporcjach ścianki (szerokość do wysokości 0,62:1 przy domyślnych wymiarach);
  pozostałe ścianki dostają materiał korpusu. Sześcian z prymitywu ma rozkład UV w kształcie krzyża, w którym
  front dostaje wycinek 0,25 x 0,25 obrazu (sprawdzone 11.10.2026: u 0,375–0,625, v 0,75–1), a `bpy.ops.uv.reset`
  obraca front o 90° (tekst pionowo, obraz ściśnięty). `ujecie.py` liczy więc UV z położenia wierzchołków (u po
  szerokości, v po wysokości), dzięki czemu front pokazuje cały nadruk we właściwym kierunku. Wzór: `assets/etykieta-pudelko.png`
  (620 x 1000 px). Grafika o proporcjach puszki zostaje ściśnięta.
- **Butelka:** siatka obrotowa z `ujecie.py` nie ma UV; z `--etykieta` skrypt dodaje współrzędne walcowe i pas
  etykiety (pełny obwód, wysokość z proporcji obrazu) pośrodku części walcowej, środek grafiki patrzy w obiektyw.
- **Gęstość:** 8 px/mm w nadruku dla całości, 20 px/mm dla makro (`references/mockupy.md`, sekcja 6).
- **Satyna zamiast matu:** nadruk `Roughness 0,38`, `Coat Weight 0,5`, `Coat Roughness 0,12` daje
  lakierowany pas światła na barwie; sam mat wygląda jak papier naklejony na metal.

## Metal, szkło, plastik

| Materiał | Ustawienia startowe | Pułapka |
|---|---|---|
| aluminium puszki | Metallic 1, Roughness 0,28, kolor (0,91; 0,92; 0,93) | bez HDRI czarne; bez fazowania krawędzi brak błysku na obrzeżu |
| pokrywa puszki | Metallic 1, Roughness 0,25 | osobny materiał (indeks 1), żeby nie dziedziczyć nadruku |
| chrom | Metallic 1, Roughness 0,06 | odbija wszystko; wymaga czystego, jasnego otoczenia |
| złoto | Metallic 1, kolor (0,95; 0,68; 0,30), Roughness 0,22 | AgX przygasza i blednie żółcień; porównaj próbkę |
| szkło | Transmission 1, IOR 1,5, Roughness 0 | `transmission_bounces` 10–12, bez tego czarne wnętrza; płyn jako osobna bryła |
| karton | Roughness 0,85, kolor kraft (brąz 0,50 / 0,34 / 0,19 liniowo; jaśniejsza „szarość” wychodzi na bokach pudełka na biało) | dodaj fazowanie 1 mm i teksturę Paper |

**Fazowanie to połowa realizmu.** Ostre krawędzie nie istnieją w produkcji; modyfikator Bevel
0,0012–0,0016 m z trzema segmentami łapie światło i daje cienką jasną linię na brzegu bryły. Bez niego
puszka wygląda jak rendering CAD.

## Diagnoza materiału

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| podłoże wygląda jak plastikowa folia | tekstura w złej skali albo `Non-Color` na kolorze | `--kafel`, kolor jako sRGB |
| normalna „odwrócona”, wypukłe zagłębienia | `NormalDX` | użyj `NormalGL` |
| metal czarny | brak otoczenia | `--hdri-energia 0.35`, jasne HDRI studyjne |
| nadruk rozmyty | grafika poniżej 4 px/mm lub interpolacja Linear | większy plik, `interpolation = "Cubic"` |
| nadruk odwrócony lustrzanie | UV odwrócone | obróć obraz w poziomie w `magick -flop` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/materialy-pbr.md`
