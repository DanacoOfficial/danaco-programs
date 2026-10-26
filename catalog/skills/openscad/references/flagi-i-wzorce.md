---
skill: openscad
danaco-id: danaco-id-0024
program: openscad
plik: references/flagi-i-wzorce.md
temat: "OpenSCAD — pełna tabela flag i wzorce kodu"
---
# OpenSCAD — pełna tabela flag i wzorce kodu

Kiedy czytać ten plik: gdy potrzebujesz flagi spoza tabeli w `SKILL.md`, wybierasz format eksportu,
piszesz plik `.scad` przeznaczony do wariantów przez `-D` albo rozstrzygasz, czy zadanie należy do
OpenSCAD, czy do innego programu CAD i 3D. Opcje sprawdzone w `openscad --help` wersji 2026.09.23.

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
| `--hardwarnings` | przerwij na pierwszym ostrzeżeniu | kontrola jakości przed automatycznym dopuszczeniem modelu |
| `--check-parameters=true\|false`, `--check-parameter-ranges=true\|false` | kontrola parametrów modułów użytkownika i zakresów modułów wbudowanych | zostaw `true` (domyślne) w produkcji |
| `--animate_sharding K/N` | tylko K-ta z N części klatek animacji | równoległe liczenie długiej animacji |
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

## Wzorzec: kontrola jakości w automatyzacji

Skrypt `scripts/kontrola-modelu.sh model.scad wynik.stl [SZER GL WYS] [-- -D 'x=1']` najpierw
wykonuje przebieg `echo` z `--hardwarnings` (ostrzeżenia trafiają do pliku eksportu, przy `-q` znikają),
potem eksportuje binarny STL z `--summary all` i porównuje obwiednię z oczekiwanymi wymiarami
(tolerancja 0,01 mm). Kod 0 — model poprawny, 1 — ostrzeżenie albo niezgodne wymiary.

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
| `pov` | 3D | scena dla POV-Ray (rzadko potrzebna) |

## Porównanie z alternatywami CAD/3D na serwerze

| Zadanie | Najlepsze narzędzie | Dlaczego nie OpenSCAD |
|---|---|---|
| Model organiczny/rzeźbiarski, materiały fotorealistyczne | `blender` | OpenSCAD to bryły parametryczne, nie swobodna siatka ani PBR |
| Mockup produktu, logo 3D w scenie studyjnej | `blender-produkt`, `logo3d` | gotowe sceny i światło studyjne |
| Model 3D ze zdjęć | `colmap` + `openmvs` | fotogrametria, nie modelowanie z kodu |
| CAD z pełnią Pythona, integracja z danymi zewnętrznymi | `python-3d` (build123d/CadQuery) | ten sam duch co OpenSCAD, ale język Python zamiast DSL |
| Złożenia, tolerancje, natywny STEP | `freecadcmd` | OpenSCAD nie ma pojęcia asemblacji ani STEP |
| Szybki podgląd gotowego pliku bez modyfikacji | `f3d` | szybszy start, nie modeluje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openscad` · danaco-id-0024 · plik `references/flagi-i-wzorce.md`
