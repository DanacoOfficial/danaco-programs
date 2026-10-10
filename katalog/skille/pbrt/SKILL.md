---
name: pbrt
description: "pbrt-v4, referencyjny renderer fizyczny na CPU bez okna: scena w tekstowym pliku .pbrt, spektralny transport światła, prawdziwe kaustyki, metale z danymi widmowymi (złoto, srebro, miedź, aluminium), szkło i lakier warstwowy, wynik PNG albo EXR, diagnostyka materiału w pikselu, statystyki renderu, wycinek kadru i przepisywanie scen bez renderu. Sięgaj po ten skill przy zleceniach: render fizycznie poprawny szkła, biżuterii albo metalu, kaustyki, porównanie materiałów pod kątem realizmu optycznego, wzorcowy render do porównania z Cycles, scena generowana skryptem w czystym tekście, konwersja sceny pbrt-v3. Zwykły render produktu z modelu klienta robi szybciej blender lub blender-produkt, obróbkę EXR po renderze pbrt-imgtool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0025
  program: pbrt
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "pbrt-v4 b4ce968"
---

# pbrt — referencyjny renderer fizyczny

`pbrt` (pbrt-v4) renderuje scenę opisaną w pliku tekstowym `.pbrt` metodą path tracing ze
spektralnym próbkowaniem światła. Priorytetem jest poprawność fizyczna, nie wygoda: metale mają
prawdziwe widma współczynnika załamania, szkło daje kaustyki bez trików, a scenę łatwo generować
skryptem i porównywać w gicie. Modele klienta trzeba najpierw przenieść do PLY.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pbrt` → `3d/pbrt-v4/program/pbrt` (pbrt version 4, kompilacja z 28.09.2026) |
| wersja | brak `--version` („argument "--version" unknown”); wersję podaje pierwszy wiersz logu renderu |
| wątki | bez `--nthreads` bierze wszystkie 32 — podawaj 4–8 |
| scena wzorcowa | `assets/scena-kula.pbrt`: 160×120, 16 spp, render około 0,5 s |
| obróbka wyniku | `pbrt-imgtool` (EXR → PNG z ACES, despike, diff, info) |

## Kiedy pbrt, a kiedy inny program

| Zadanie | Program |
|---|---|
| wzorcowy, fizycznie poprawny render szkła, metalu, kaustyk | `pbrt` |
| drugi renderer fizyczny do porównania, różniczkowalny | `python-mitsuba` |
| render produktu z modelu klienta, materiały z biblioteki, odszumianie | `blender`, `blender-produkt` |
| szybki podgląd modelu bez śledzenia ścieżek | `f3d` |
| EXR → PNG, porównanie renderów, usuwanie świetlików | `pbrt-imgtool` |
| kompozycja wyniku z tłem | `magick`, `NatronRenderer` |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `--nthreads N` | liczba wątków |
| `--spp N` | nadpisuje liczbę próbek ze sceny |
| `--outfile plik.png\|plik.exr` | nadpisuje nazwę i format wyniku ze sceny (ostrzeżenie w logu jest informacją) |
| `--quick` | obniża ustawienia jakości do podglądu |
| `--cropwindow x0,x1,y0,y1` | wycinek kadru we współrzędnych 0–1, y liczone od góry |
| `--pixelbounds x0,x1,y0,y1` | wycinek w pikselach |
| `--pixelmaterial x,y` | wypisuje materiał i widma widoczne w pikselu (bez renderu obrazu) |
| `--stats` | statystyki po renderze: promienie, przecięcia, pamięć, czasy |
| `--seed N` | ziarno; ta sama scena i ziarno dają ten sam obraz |
| `--write-partial-images` | zapisuje obraz częściowy w trakcie długiego renderu |
| `--format`, `--toply`, `--upgrade` | przepisanie sceny bez renderu (jednolity zapis, siatki do PLY, scena v3 na v4) |

Budowa pliku, materiały, światła i geometria: `references/scena-i-materialy.md`.

## Przepisy

Przepisy kopiują scenę wzorcową do pustego katalogu; wynik trafia do pliku nazwanego w `Film`
albo w `--outfile`.

### Render sceny wzorcowej i kontrola obrazu

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 scena-kula.pbrt > render.log 2>&1
head -1 render.log
python3 -c 'import struct; d = open("kula.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
# oczekiwane: pbrt version 4
# oczekiwane: png 160 120
```

### Złoto z danymi widmowymi i kontrola materiału w pikselu

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
sed 's/Material "conductor".*/Material "conductor" "spectrum eta" "metal-Au-eta" "spectrum k" "metal-Au-k" "float roughness" [0.02]/' scena-kula.pbrt > zloto.pbrt
pbrt --pixelmaterial 80,60 zloto.pbrt > piksel.log 2>&1
grep -o -m1 'metal-Au-eta' piksel.log
pbrt --nthreads 4 --outfile zloto.png zloto.pbrt > /dev/null 2>&1 && test -s zloto.png && echo render-zloto
# oczekiwane: metal-Au-eta
# oczekiwane: render-zloto
```

`conductor` bez `eta` i `k` to miedź (`metal-Cu-*`); `--pixelmaterial` rozstrzyga, co renderer
naprawdę widzi, zanim poświęcisz czas na finał.

### Szkło ze statystykami renderu

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
sed 's/Material "conductor".*/Material "dielectric"/' scena-kula.pbrt > szklo.pbrt
pbrt --nthreads 4 --stats --outfile szklo.png szklo.pbrt > statystyki.log 2>&1
grep 'Camera rays traced' statystyki.log
# oczekiwane: 307200
```

160×120 pikseli × 16 próbek = 307 200 promieni kamery. Statystyki pokazują, co w scenie jest
drogie (przecięcia, głębokość ścieżek), zanim zwiększysz rozdzielczość.

### Wynik EXR i wycinek kadru

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 --spp 4 --outfile kula.exr scena-kula.pbrt > /dev/null 2>&1
pbrt-imgtool info kula.exr > info.txt 2>&1; grep resolution info.txt | head -1
pbrt --nthreads 4 --cropwindow 0,0.5,0,0.5 --outfile rog.png scena-kula.pbrt > /dev/null 2>&1
python3 -c 'import struct; d = open("rog.png", "rb").read(24); print("wycinek", *struct.unpack(">II", d[16:24]))'
# oczekiwane: resolution (160, 120)
# oczekiwane: wycinek 80 60
```

EXR zachowuje wartości powyżej 1 do kompozycji i mapowania tonów (`pbrt-imgtool convert
--aces-filmic`). `--cropwindow 0,0.5,0,0.5` to lewa górna ćwiartka.

### Warianty materiału w pętli i jednolity zapis sceny

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
for m in diffuse conductor dielectric coateddiffuse; do
  sed "s/Material \"conductor\".*/Material \"$m\"/" scena-kula.pbrt > "w-$m.pbrt"
  pbrt --nthreads 4 --spp 8 --outfile "w-$m.png" "w-$m.pbrt" > /dev/null 2>&1
done
ls w-*.png | wc -l
pbrt --format scena-kula.pbrt | grep -c '"integer pixelsamples"'
# oczekiwane: 4
# oczekiwane: 1
```

### Finał w wyższej rozdzielczości

```bash przepis-bez-uruchomienia
# powód: render 1920×1080 przy 256 spp trwa minuty na CPU
sed 's/xresolution" \[160\]/xresolution" [1920]/; s/yresolution" \[120\]/yresolution" [1080]/' scena-kula.pbrt > final.pbrt
nice -n 10 timeout 3600 pbrt --nthreads 8 --spp 256 --write-partial-images --outfile final.exr final.pbrt
pbrt-imgtool convert --aces-filmic --despike 8 --outfile final.png final.exr
```

Czas finału szacuj liniowo z małego renderu (piksele × próbki); próg szumu i tabela pomiarów:
`references/zbieznosc-i-czas.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| render zajmuje cały serwer | brak `--nthreads` | `--nthreads 4` do 8 i `nice` |
| materiał lub przesunięcie dotyczy wszystkich obiektów | brak `AttributeBegin`/`AttributeEnd` | każdy obiekt w osobnym bloku |
| scena się nie wczytuje | kamera lub film po `WorldBegin` | dyrektywy globalne przed `WorldBegin` |
| metal wygląda jak miedź | `conductor` bez `eta` i `k` | `"spectrum eta" "metal-Au-eta"` itd. |
| PNG wygląda płasko albo przepalone | zapis 8 bitów bez mapowania tonów | wynik do EXR, potem `pbrt-imgtool convert --aces-filmic` |
| „out of gamut pixel channels clamped” w logu | nasycone barwy w świetle punktowym | informacja, nie błąd; HDR zachowa EXR |
| świetliki nie znikają mimo wyższego spp | rzadkie ścieżki o dużej energii | `pbrt-imgtool convert --despike`, integrator `bdpt` |
| model klienta nie do wczytania | pbrt nie czyta glTF, OBJ ani FBX | eksport do PLY w Blenderze, `Shape "plymesh"` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `assets/scena-kula.pbrt` | punkt wyjścia każdej sceny i przepisów: kamera, światła, podłoga, kula |
| `references/scena-i-materialy.md` | piszesz lub zmieniasz scenę: kolejność dyrektyw, materiały, widma metali, światła, PLY |
| `references/zbieznosc-i-czas.md` | dobierasz spp do finału, szacujesz czas, walczysz z szumem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt` · danaco-id-0025 · plik `SKILL.md`
