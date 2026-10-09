# OpenSCAD — pełna tabela flag i wzorce kodu

Materiał uzupełniający do `SKILL.md`. Wersja: 2026.09.23.

## Pełna tabela flag CLI istotnych w automatyzacji

| Flaga | Znaczenie | Uwaga praktyczna |
|---|---|---|
| `-o plik.EXT` | plik wyjściowy, format wg rozszerzenia | powtarzalna — kilka `-o` w jednym wywołaniu |
| `--export-format arg` | nadpisuje format niezależnie od rozszerzenia | użyj `binstl` zamiast domyślnego ASCII STL |
| `-D 'zmienna=wartość'` | nadpisz zmienną globalną z CLI | działa tylko gdy zmienna ma jedno przypisanie w pliku (ostatnie przypisanie tekstowe wygrywa) |
| `-p plik.json -P zestaw` | wczytaj zestaw parametrów z customizera | ten sam format co panel Customizer w GUI |
| `--enable arg` | włącz funkcję eksperymentalną (`roof`, `textmetrics`, `python-engine` itd.) | `--enable all` włącza wszystkie na raz — nieprzewidywalne w produkcji, włączaj pojedynczo |
| `--camera` | pozycja kamery przy eksporcie PNG | dwa warianty składni: translate+rotate+dist, albo eye+center |
| `--autocenter` / `--viewall` | automatyczne kadrowanie | dobre domyślne dla podglądu bez ręcznego strojenia kamery |
| `--backend Manifold\|CGAL` | silnik geometrii | domyślnie Manifold (szybszy), CGAL do starszych/niestandardowych przypadków |
| `--imgsize=W,H` | rozmiar PNG | bez spacji wokół `=` i przecinka |
| `--render=true` | pełne przeliczenie geometrii przed PNG | **wymaga jawnej wartości**, goły `--render` psuje parser opcji |
| `--preview=throwntogether` | szybki podgląd bez pełnego CSG | szybszy, ale może pokazywać artefakty nakładających się brył — nie do finalnej kontroli |
| `--animate N` | eksport N klatek animacji | pliki `nazwa00000.png`…, w kodzie dostępna `$t` (0–1) |
| `--view axes,edges,crosshairs,scales` | elementy pomocnicze widoku | rozdzielone przecinkami, bez spacji |
| `--projection o\|p` | ortho / perspektywa | ortho do dokumentacji technicznej, perspektywa do prezentacji |
| `--colorscheme "Nazwa"` | schemat kolorów renderu | 16 gotowych, ciemne: `Nord Dark`, `DeepOcean`, `Starnight`, `Solarized` |
| `--summary all` + `--summary-file plik\|-` | statystyki JSON | jedyny wiarygodny sposób odczytu wymiarów bez otwierania pliku wynikowego |
| `-q` / `--quiet` | wycisz wszystko poza błędami | do skryptów, gdzie interesuje tylko kod wyjścia |
| `--hardwarnings` | przerwij na pierwszym ostrzeżeniu | bramka jakości przed automatycznym dopuszczeniem modelu |
| `--check-parameter-ranges=true\|false` | kontrola zakresów parametrów wbudowanych | zostaw `true` (domyślne) w produkcji |
| `-d plik.deps` | plik zależności make | do budowania potoków `make` z wieloma modelami zależnymi od wspólnych bibliotek `.scad` |

## Wzorzec: model z bezpiecznymi parametrami do nadpisania przez `-D`

```openscad
// Wszystkie parametry produktu — pojedyncze przypisanie, bezpieczne dla -D
szerokosc = 40;
glebokosc = 25;
wysokosc = 15;
promien_zaokraglenia = 3;

// UWAGA: nie przypisuj tych zmiennych ponownie niżej w pliku —
// każde kolejne przypisanie tekstowe nadpisze wartość z -D.

$fn = 48;
```

Antywzorzec (łamie `-D`):
```openscad
szerokosc = 40;
// ... 50 linii dalej ...
szerokosc = szerokosc * 2;  // to przypisanie ZAWSZE wygrywa, -D nie ma znaczenia
```

## Wzorzec: bramka jakości w skrypcie powłoki

```bash
#!/usr/bin/env bash
set -euo pipefail
OSC=/danaco-nexus/danaco-programs/bin/openscad

"$OSC" -o model.stl --export-format binstl \
       --summary all --summary-file wymiary.json \
       --hardwarnings \
       -D "szerokosc=${1:-40}" model.scad

python3 - "$@" <<'PY'
import json, sys
d = json.load(open("wymiary.json"))
g = d["geometry"]
assert g["simple"], "geometria niepoprawna (samoprzecięcia)"
assert g["dimensions"] == 3, "oczekiwano bryły 3D"
w, gl, wy = g["bounding_box"]["size"]
assert w > 0 and gl > 0 and wy > 0, "zerowy wymiar — model pusty"
print(f"OK: {w:.1f} x {gl:.1f} x {wy:.1f} mm, {g['facets']} scian")
PY
```

## Formaty eksportu — pełna lista i zastosowanie

| Format | Wymiar | Zastosowanie |
|---|---|---|
| `stl` (`asciistl`/`binstl`) | 3D | druk 3D, wymiana z większością slicerów; zawsze wybieraj `binstl` jawnie |
| `3mf` | 3D | nowoczesny format druku 3D z metadanymi (kolor, jednostki, wiele obiektów) |
| `off` | 3D | prosty format tekstowy siatki, wygodny do wczytania w `trimesh`/PyMeshLab |
| `wrl` (VRML) | 3D | starszy format wymiany, rzadko potrzebny |
| `csg` | — | zapis drzewa CSG OpenSCAD, do debugowania/cache, nie do produkcji |
| `dxf` | 2D | profile do cięcia laserowego/CNC/frezowania |
| `svg` | 2D | profile do dalszej obróbki wektorowej (resvg/inkscape) |
| `pdf` | 2D | dokumentacja techniczna z wymiarowaniem (`-O export-pdf/paper-size=a3`) |
| `png` | render | podgląd, wymaga `--imgsize`, opcjonalnie `--render=true` |
| `echo`/`ast`/`term` | tekst | diagnostyka wartości zmiennych (`echo()`) i struktury kodu, nie geometria |
| `nef3`/`nefdbg` | 3D | wewnętrzna reprezentacja CGAL Nef, do zaawansowanego debugowania geometrii |
| `param` | — | eksport zestawu parametrów do pliku customizera |
| `pov` | 3D | scena dla POV-Ray (rzadko potrzebne na tym serwerze, brak POV-Ray w rejestrze) |

## Porównanie z alternatywami CAD/3D na serwerze

| Zadanie | Najlepsze narzędzie | Dlaczego nie OpenSCAD |
|---|---|---|
| Model organiczny/rzeźbiarski, materiały fotorealistyczne | `blender` | OpenSCAD to bryły parametryczne, nie swobodna siatka ani PBR |
| Model 3D ze zdjęć | `colmap` + `openmvs` | fotogrametria, nie modelowanie z kodu |
| CAD z pełnią Pythona, integracja z danymi zewnętrznymi | `python-3d` (build123d/CadQuery) | ten sam duch co OpenSCAD, ale język Python zamiast DSL |
| Złożenia, tolerancje, natywny STEP | `freecadcmd` | OpenSCAD nie ma pojęcia asemblacji ani STEP |
| Szybki podgląd gotowego pliku bez modyfikacji | `f3d` | szybszy start, nie modeluje |
