---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/packshot.md
temat: "Packshot i render produktu: światło, tło, HDRI, kadry, ekspozycja, wymagania sklepów"
---

# Packshot i render produktu

**Kiedy czytać ten plik.** Gdy trzeba wykonać zdjęcie produktu z modelu 3D do sklepu, katalogu,
kampanii albo strony: dobrać tło, światło, kadr, sprawdzić ekspozycję lub przygotować plik
na białym albo przezroczystym tle. Narzędziem jest `$SKILL_DIR/scripts/studio-produkt.py`
(cyklorama, trzy światła Area, HDRI, kadr liczony automatycznie, głębia ostrości, tryb
przezroczysty z cieniem, obrót 360°), uruchamiany przez `$SKILL_DIR/scripts/b8.sh`.

## Model mentalny fotografa produktowego

1. **Skala rzeczywista.** Model ma być w metrach (butelka 0,26 m, zegarek 0,045 m, but 0,12 m).
   Od skali zależą głębia ostrości (f/8 przy 0,9 m daje ostry produkt i miękkie tło), wielkość
   źródeł światła względem produktu (miękkość cieni) i odbicia HDRI. Opcja `--wysokosc`
   przeskalowuje model z pliku do rzeczywistej wysokości.
2. **Światło opisuje kształt.** Klucz z boku, z góry i z przodu (około 45°) buduje bryłę,
   wypełnienie (25% klucza) otwiera cienie, kontra z tyłu (pasek) rysuje krawędź i oddziela
   produkt od tła. Stosunek klucza do wypełnienia 4:1 to katalog, 8:1 dramatyczny, 2:1 płaski
   (e-commerce).
3. **Metal i szkło pokazują otoczenie.** HDRI studyjne (`studio_small_08`, `white_studio_02`,
   `ferndale_studio_08`) o sile 0,3–0,6 daje odbicia; samo światło Area na metalu daje czarne
   pola.
4. **Tło nie konkuruje.** Cyklorama (bez linii horyzontu) w barwie neutralnej albo w
   przygaszonej barwie marki; produkt jaśniejszy lub bardziej nasycony niż tło.
5. **Ekspozycja na produkt, nie na tło.** Przepalone poniżej 0,5% pikseli. Biel tła do sklepu
   dodaj w postprodukcji (tryb przezroczysty i `magick -background white -alpha remove`), a nie
   przepalając scenę.

## Przepływ pracy

1. Podgląd 800×800 przy 32 próbkach (kilka sekund) i ocena kadru.
2. Szacunek czasu finału: `bash $SKILL_DIR/scripts/budzet-renderu.sh studio-produkt.py 1600x1600 128 -- --model …`.
3. Finał w docelowej rozdzielczości, uruchomiony przez `b8.sh` z limitem `LIMIT`.
4. Pomiar i oględziny obrazu w pełnym rozmiarze oraz w detalu.

```bash
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --kat 25 --elewacja 12 --rozdzielczosc 800x800 --probki 32 -o podglad.png
```

## Opcje `studio-produkt.py`

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--model` | wymagana | plik glb, gltf, obj, stl, fbx lub ply |
| `--wysokosc` | jak w pliku | rzeczywista wysokość w metrach |
| `-o`, `--wyjscie` | wymagana | plik wynikowy; przy `--obrot` przedrostek klatek |
| `--tlo` | `#d9d6d0` | barwa cykloramy (sRGB) |
| `--hdri` | `studio_small_08` | nazwa z katalogu HDRI, bez `_2k.hdr` |
| `--hdri-moc` | 0,4 | siła HDRI |
| `--kat` | 25 | azymut kamery w stopniach (0 to na wprost) |
| `--elewacja` | 12 | wysokość kamery nad horyzontem w stopniach |
| `--ogniskowa` | 85 | ogniskowa w mm |
| `--przyslona` | 8 | f-stop; 0 wyłącza głębię ostrości |
| `--margines` | 1,35 | zapas kadru (1 to styk) |
| `--rozdzielczosc` | `1600x1600` | rozdzielczość w pikselach |
| `--probki` | 128 | próbki Cycles |
| `--klucz` | 1,0 | mnożnik mocy światła kluczowego |
| `--przezroczyste` | wyłączone | PNG RGBA bez cykloramy, cień na shadow catcherze |
| `--obrot` | 0 | liczba klatek obrotu 360°; 0 to jedno ujęcie |
| `--blend` | brak | zapis sceny `.blend` |

Zmienna środowiskowa `STUDIO_E` (domyślnie 200) ustawia moc bazową świateł w watach na metr
kwadratowy skali sceny.

## Liczby z pomiarów (WaterBottle z gltf-sample-assets, 0,26 m)

| Ustawienie | Wynik |
|---|---|
| `STUDIO_E` 900 | tło 240/255, **36,8% pikseli przepalonych**, produkt bez rysunku |
| `STUDIO_E` 400 | tło 224, 0,40% przepalonych |
| `STUDIO_E` 200 (domyślne) | tło 209 (zadane `#d9d6d0` to 217), 0,16% przepalonych, złoto butelki z pełnym gradientem |
| podgląd 800×800 przy 32 próbkach | 6,9 s |
| finał 1600×1600 przy 128 próbkach, 8 wątków | 95 s, 2,7 GB RAM, szum tła 0,09% |
| przezroczyste 600×600 przy 32 próbkach | 4,6 s, PNG RGBA z cieniem |
| turntable 24 klatki 480×480 przy 16 próbkach | 44–45 s (1,9 s na klatkę), MP4 35 kB |

## Wymagania sklepów

Typowe, ale regulamin konkretnego sklepu rozstrzyga:

- tło czysto białe, RGB 255, 255, 255,
- produkt zajmuje około 85% dłuższego boku, bez napisów i ramek,
- 1000–1600 px na dłuższym boku (zoom), profil sRGB, JPEG lub PNG.

```bash
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --przezroczyste --margines 1.18 -o alfa.png
magick alfa.png -background white -alpha remove -alpha off produkt.jpg
```

Miękki cień z shadow catchera zostaje w pliku i wygląda naturalniej niż „wycięty” produkt. Na
ciemnym tle: `magick alfa.png -background '#3a4a5a' -alpha remove na-tle.png`; produkt stoi
na tle dzięki cieniowi zachowanemu w kanale alfa.

## Kadry

| Kadr | Parametry | Do czego |
|---|---|---|
| 3/4 (domyślny) | `--kat 25 --elewacja 12` | główne zdjęcie, widać front i bok |
| front | `--kat 0 --elewacja 5` | etykieta, porównania wariantów |
| góra | `--elewacja 60` | zegarki, kosmetyki płaskie, flatlay |
| hero nisko | `--elewacja 3 --ogniskowa 50` | monumentalnie, kampania |
| detal | `--ogniskowa 135 --przyslona 2.8 --margines 0.6` | faktura, logo na produkcie |

Ogniskowa 85–135 mm nie zniekształca kształtu; 35–50 mm stosuj tylko świadomie, dla perspektywy.

## Kryteria jakości efektu

| Kryterium | Próg lub metoda |
|---|---|
| przepalenia | poniżej 0,5% pikseli |
| szum | tło poniżej 1,5% (finał przy 128 próbkach: około 0,1%) |
| barwa produktu lub marki | porównanie z wzorem (próbka RGB); różnica powyżej 15 jednostek wymaga korekty |
| kontakt z podłożem | cień kontaktowy, brak szczeliny (detal pod niskim kątem) |
| ostrość | na produkcie lub znaku; f/8 całość, f/2,8–4 detal |
| kadr | produkt 60–85% dłuższego boku, nie ucięty |
| czas | finał policzony `budzet-renderu.sh` plus 25% |

## Typowe błędy w obrazie

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| blado, tło białe zamiast szarego | za dużo światła | `STUDIO_E` 150–250 albo `--klucz 0.6` |
| metal czarny lub płaski | brak czego odbijać | inne HDRI, `--hdri-moc 0.6`, obrót produktu przez `--kat` |
| produkt „lewituje” | model z pustą przestrzenią pod siatką | skrypt stawia dół obwiedni na z = 0; sprawdź niewidoczne obiekty modelu |
| ucięty kadr | `--margines` za mały przy szerokim produkcie | 1,3–1,5 |
| nieostry przód | f-stop za mały przy bliskim kadrze | `--przyslona 8–11` (detal 2,8–4 świadomie) |
| barwa inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę; przygaś kolor bazowy lub użyj looku „AgX - Base Contrast” |
| kamery i światła z pliku psują scenę | glTF z własnymi światłami | skrypt usuwa je przy imporcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/packshot.md`
