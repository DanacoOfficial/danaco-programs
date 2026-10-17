---
name: openscad
description: "Modeluje bryły 3D z kodu (OpenSCAD 2026.09.23, parametryczny CAD tekstowy, backend Manifold) bez okna i eksportuje STL, 3MF, OFF do druku 3D, DXF, SVG, PDF profili 2D do cięcia laserowego oraz PNG podglądu. Używaj zawsze, gdy trzeba zbudować precyzyjny model z wymiarów i parametrów: obudowę, uchwyt, pudełko, plakietkę z napisem, wkładkę, element do druku 3D albo profil do lasera i CNC, także rodzinę wariantów przez -D i automatyczną kontrolę wymiarów modelu. Nie do rzeźby i renderu fotorealistycznego (blender) ani do złożeń i STEP (freecadcmd)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0024"
  program: "openscad"
  dziedzina: "3d"
  plik: "SKILL.md"
  wersja-programu: "2026.09.23"
---

# openscad

OpenSCAD opisuje model kodem: bryły podstawowe, operacje boolowskie (`union`, `difference`,
`intersection`, `hull`, `minkowski`), transformacje, pętle i moduły z parametrami. Ten sam plik `.scad`
z tymi samymi parametrami zawsze daje tę samą geometrię, dlatego program dobrze nadaje się do
generowania modeli przez agenta i do kontroli regresji wymiarów.

## Kiedy `openscad`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| bryła z wymiarów: obudowa, pudełko, uchwyt, plakietka, element do druku 3D | `openscad` |
| profil 2D do lasera, plotera, CNC (DXF, SVG) | `openscad` |
| złożenia, tolerancje, rysunek techniczny, eksport STEP | `freecadcmd` |
| CAD w Pythonie z logiką i danymi zewnętrznymi, analiza siatki (`trimesh`) | `python-3d` |
| model organiczny, materiały PBR, render fotorealistyczny | `blender` (mockup produktu: `blender-produkt`) |
| logo albo napis jako obiekt 3D w scenie studyjnej | `logo3d` |
| szybki podgląd gotowego pliku STL, glTF, OBJ | `f3d` |

PNG z OpenSCAD to podgląd techniczny (jednolity kolor, cieniowanie bez materiałów), nie materiał
sprzedażowy. Do marketingu eksportuj STL albo 3MF i renderuj w Blenderze.

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `openscad` → `/danaco-nexus/danaco-programs/3d/openscad/program/app/usr/bin/openscad` (rozpakowany AppImage) |
| wersja | 2026.09.23 (`openscad --version`, numeracja według daty kompilacji) |
| tryb | CPU, bez okna, gdy podano `-o`; bez sieci i modeli |

```bash
openscad [opcje] -o wynik.EXT model.scad
```

Bez `-o` program próbuje otworzyć okno — na serwerze zawsze podawaj `-o`. Rozszerzenie pliku
wyjściowego wybiera format (`stl`, `3mf`, `off`, `wrl`, `dxf`, `svg`, `pdf`, `png`, `echo`, `csg`,
`ast`, `param`, `pov`); `--export-format` nadpisuje rozszerzenie.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-o PLIK` | eksport; można powtórzyć kilka razy — jedno przeliczenie geometrii, kilka plików |
| `--export-format binstl` | binarny STL; domyślny STL jest tekstowy (ASCII) i kilka razy większy |
| `-D 'zmienna=wartość'` | nadpisuje zmienną z pliku; powtarzalne |
| `-p plik.json -P zestaw` | zestaw parametrów customizera |
| `--summary all --summary-file PLIK` | JSON: obwiednia (`geometry.bounding_box.size`), ściany, wierzchołki, czas |
| `--hardwarnings` | kod wyjścia 1 przy pierwszym ostrzeżeniu |
| `--imgsize=W,H`, `--camera=…`, `--autocenter`, `--viewall` | kadr PNG |
| `--render=true` | pełne przeliczenie geometrii przed PNG (podgląd bez niej pokazuje artefakty CSG) |
| `--colorscheme "Nord Dark"` | schemat barw PNG (16 schematów, lista w `--help`) |
| `--projection=o` | rzut prostokątny do dokumentacji |
| `--animate N` | N klatek PNG ze zmienną `$t` od 0 do 1 |
| `--backend Manifold` / `CGAL` | silnik geometrii; domyślny Manifold jest około 2 razy szybszy |
| `-O export-pdf/paper-size=a3` | ustawienia eksportu; lista: `--help-export` |
| `-q` | tylko błędy |

Pełna tabela flag, formatów i wzorców kodu: `references/flagi-i-wzorce.md`.

## Zasady i pułapki

1. **Wymiary sprawdzaj w `--summary`, nie po rozmiarze pliku.** Binarny STL ma 50 bajtów na trójkąt
   niezależnie od skali, więc model 40 mm i 80 mm o tej samej topologii ma identyczny rozmiar pliku.
2. **`--render` wymaga wartości.** Samo `--render` przed nazwą pliku zjada argument i program kończy
   się kodem 1 z wypisaną pomocą. Pisz `--render=true`.
3. **`-D` działa, gdy zmienna ma w pliku jedno przypisanie.** Każde kolejne przypisanie tej samej
   zmiennej w kodzie wygrywa z wartością z wiersza poleceń (ostatnie przypisanie obowiązuje).
4. **Rozdzielczość łuków ustaw `$fa` i `$fs`, nie `$fn`.** Domyślne `$fa=12`, `$fs=2` dają walcowi
   r = 40 mm tylko 30 segmentów (widoczna kanciastość). Na początku pliku pisz `$fa = 1; $fs = 0.4;`
   (druk FDM; segment ≈ średnica dyszy), do prototypu `$fa = 6; $fs = 1;`. `$fn` zostaw dla celowej
   wielokątności, np. `$fn = 6` dla nakrętki.
5. **Kontrola drukowalności w logu:** `Top level object is a 3D object (manifold)` i `Status: NoError`.
   `Genus` liczy otwory przelotowe (pudełko z jednym otworem ma `Genus: 1`) — nieoczekiwanie duża
   wartość oznacza błąd operacji boolowskich.
6. **Krój w `text()` podawaj nazwą z `fc-list`**, np. `font="DejaVu Sans:style=Bold"` albo
   `font="Inter:style=Bold"` (kroje z `/danaco-nexus/danaco-programs/zasoby/kroje`). Nazwa nierozpoznana
   cicho podmienia krój. Polskie znaki działają.
7. **Ostrzeżenia z `--hardwarnings` trafiają do pliku eksportu `.echo`, nie na stderr** — przy kodzie 1
   czytaj ten plik; `-q` je wycisza. Z `--summary` program nie wypisuje w logu statystyk
   (`Status`, `Genus`) — gdy potrzebujesz obu, wywołaj eksport dwa razy.
8. **Brak STEP.** Do STEP buduj model w `freecadcmd` albo `python-3d`; konwersja STL → STEP traci
   parametryczność.

## Przepisy

Każdy przepis tworzy własny plik `.scad` i działa w pustym katalogu.

### 1. STL binarny do druku z kontrolą wymiarów

```bash przepis
cat > pudelko.scad <<'EOF'
$fa = 1; $fs = 0.4; szerokosc = 40; glebokosc = 25; wysokosc = 15; promien = 3; otwor = 6;
difference() {
  hull() for (x = [promien, szerokosc - promien], y = [promien, glebokosc - promien])
    translate([x, y, 0]) cylinder(r = promien, h = wysokosc);
  translate([szerokosc / 2, glebokosc / 2, -1]) cylinder(r = otwor, h = wysokosc + 2);
}
EOF
openscad -o pudelko.stl --export-format binstl pudelko.scad 2>&1 | grep -E 'Status|Genus'
openscad -q -o pudelko.3mf --summary all --summary-file s.json pudelko.scad
python3 -c "import json; print(json.load(open('s.json'))['geometry']['bounding_box']['size'])"
python3 "$SKILL_DIR/scripts/stl-wymiary.py" pudelko.stl --oczekiwane 40 25 15
# oczekiwane: Status:     NoError
# oczekiwane: [40.0, 25.0, 15.0]
# oczekiwane: "szczelna": true
```

### 2. Rodzina wariantów przez `-D` i eksport STL + 3MF jednym wywołaniem

```bash przepis
cat > pudelko.scad <<'EOF'
$fa = 1; $fs = 0.4;
szerokosc = 40; glebokosc = 25; wysokosc = 15;
difference() { cube([szerokosc, glebokosc, wysokosc]); translate([2, 2, 2]) cube([szerokosc - 4, glebokosc - 4, wysokosc]); }
EOF
for s in 60 80; do
  openscad -q -o "pudelko-$s.stl" --export-format binstl -o "pudelko-$s.3mf" -D "szerokosc=$s" -D 'wysokosc=30' \
    --summary all --summary-file "s-$s.json" pudelko.scad
  python3 -c "import json,sys; print(sys.argv[1], json.load(open(sys.argv[2]))['geometry']['bounding_box']['size'])" "$s" "s-$s.json"
done
ls pudelko-80.3mf
# oczekiwane: 80 [80.0, 25.0, 30.0]
# oczekiwane: pudelko-80.3mf
```

### 3. Podgląd PNG w ciemnym schemacie

```bash przepis
echo 'difference(){ cube([30,20,10], center=true); cylinder(r=5, h=12, center=true, $fn=64); }' > model.scad
openscad -q -o podglad.png --imgsize=640,480 --colorscheme "Nord Dark" --autocenter --viewall --render=true model.scad
python3 -c "import struct; d=open('podglad.png','rb').read(24); print('PNG', *struct.unpack('>II', d[16:24]))"
# oczekiwane: PNG 640 480
```

Na próbie 2026-10-10 pudełko 40×25×15 mm renderowało się do PNG 640×480 w 0,18 s.

### 4. Profil 2D do lasera: DXF i SVG

```bash przepis
echo 'difference(){ square([50,30], center=true); circle(r=8, $fn=64); }' > profil.scad
openscad -o profil.dxf -o profil.svg profil.scad 2>&1 | grep Contours | sort -u
grep -o 'width="52mm" height="32mm"' profil.svg
# oczekiwane: Contours:        2
# oczekiwane: width="52mm" height="32mm"
```

Dwa kontury to zewnętrzny prostokąt i otwór — szybka kontrola topologii profilu.

### 5. Plakietka z napisem z polskimi znakami

```bash przepis
cat > plakietka.scad <<'EOF'
$fa = 1; $fs = 0.4;
translate([-45, -12, 0]) cube([90, 24, 2]);
translate([0, 0, 2]) linear_extrude(height = 1.5)
  text("Żółć gęślą", size = 9, font = "DejaVu Sans:style=Bold", halign = "center", valign = "center");
EOF
openscad -q -o plakietka.stl --export-format binstl --summary all --summary-file s.json plakietka.scad
python3 -c "import json; g=json.load(open('s.json'))['geometry']; print('wysokosc', g['bounding_box']['size'][2])"
# oczekiwane: wysokosc 3.5
```

### 6. Kontrola jakości: przerwanie na ostrzeżeniu

```bash przepis
printf 'szerokosc = 10;\ncube([szerokosc, dlugosc, 5]);\n' > zly.scad
if openscad -o wynik.echo --hardwarnings zly.scad 2>/dev/null; then echo przepuszczono; else echo zatrzymano; fi
grep -o 'unknown variable "dlugosc"' wynik.echo
# oczekiwane: zatrzymano
# oczekiwane: unknown variable "dlugosc"
```

### 7. Klatki animacji obrotu

```bash przepis
echo 'rotate([0,0,360*$t]) cube([20,10,5], center=true);' > obrot.scad
openscad -q -o klatka.png --animate 6 --imgsize=200,200 --autocenter --viewall --render=true obrot.scad
ls klatka*.png | wc -l
# oczekiwane: 6
```

Klatki `klatka00000.png`… połącz w wideo: `ffmpeg9 -framerate 12 -i klatka%05d.png -c:v libx264 obrot.mp4`.
`--animate_sharding 2/4` dzieli długą animację na części do równoległego liczenia.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (obciążenie 128 przy 32 rdzeniach): pudełko z otworem
(588 ścian) do STL 0,07 s, do PNG 640×480 0,18 s; napis 10 znaków 0,2 s; cztery klatki animacji 0,34 s.
Płyta 80×50 mm ze 135 otworami: Manifold 0,5 s, CGAL 1,0 s. Czas rośnie gwałtownie z `minkowski`
i dużą liczbą segmentów — przy złożonych modelach dodaj `timeout`.

## Pliki paczki

- `references/flagi-i-wzorce.md` — czytaj, gdy potrzebujesz pełnej tabeli flag i formatów eksportu,
  wzorca pliku bezpiecznego dla `-D` albo porównania z innymi programami CAD.
- `scripts/stl-wymiary.py` — uruchamiaj, gdy trzeba niezależnie od OpenSCAD sprawdzić STL: wymiary,
  objętość, pole i szczelność (kod 1 przy niezgodności, tylko biblioteka standardowa Pythona).
- `scripts/kontrola-modelu.sh` — uruchamiaj w automatyzacji: eksport binarnego STL z `--hardwarnings`
  i kontrola obwiedni z `--summary` jednym poleceniem.

## Powiązane programy

`freecadcmd` (złożenia, STEP, rysunki), `python-3d` (CAD w Pythonie, `trimesh` do kontroli siatki),
`blender` i `blender-produkt` (render sprzedażowy modelu), `logo3d` (logo 3D w scenie studyjnej),
`f3d` (podgląd STL i 3MF), `ffmpeg9` (wideo z klatek animacji).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openscad` · danaco-id-0024 · plik `SKILL.md`
