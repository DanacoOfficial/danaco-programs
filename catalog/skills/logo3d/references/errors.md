---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/errors.md
temat: "Objaw, przyczyna i naprawa dla logo3d"
---

# logo3d – objaw → przyczyna → naprawa

## Kiedy czytać ten plik

Czytaj, gdy render logo wychodzi płaski, prześwietlony, ciemny, migocze albo polecenie kończy się błędem — tabela objaw, przyczyna, naprawa.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TypeError: … enum "BOTH" not found in ('FULL','BACK','FRONT','HALF')` przy `--svg` | Blender 5.2 importuje SVG jako krzywe 3D | naprawione 01.10.2026 w `logo3d.py` (krzywe → 2D); jeśli wróci po aktualizacji Blendera, sprawdź konwersję krzywych na 2D w funkcji importu SVG |
| `Add-on not loaded: "io_import_curve_svg"` w logu | skrypt próbuje dwóch nazw dodatku | nieszkodliwe, gdy render powstaje (działa `io_curve_svg`) |
| `SVG nie zawiera sciezek` | tekst albo same obrysy | `scripts/przygotuj-svg-3d.sh` |
| plastik/mat prześwietlony (biały, różowy) | moce świateł dobrane pod metal | naprawione mnożnikiem `LOGO3D_DIELEKTRYK` (0,05); zbyt ciemno → 0,08–0,12 |
| szkło ciemne, niewidoczne | szkło potrzebuje jasnych odbić | szkło nie podlega mnożnikowi; `--probki 512`, `--hdri interior` w scenie przezroczystej |
| czoła metalu płaskie, jednolite | odbijają jednolitą powierzchnię | scena studio (blenda), kamera 3/4; w przezroczystej obrót/zmiana HDRI |
| lico metalu prawie białe w `--kamera front` | odbija środek blendy | 3/4 albo `nisko` |
| migoczące krawędzie, „brud” na licu | nakładające się kształty → współpłaszczyznowe ściany | path-union / path-difference (`przygotuj-svg-3d.sh` ostrzega) |
| litery nachodzą na siebie | 3/4 + mały odstęp / wysoki deskryptor | `--odstep 1.2`, `--kamera front`, usuń deskryptor |
| logo ucięte | głęboka bryła, ciasny kadr | `--margines 1.4` |
| złoto „musztardowe” | szare otoczenie, za ciemno | `--ekspozycja 0.5`, `--hdri interior` |
| szum, kropki | za mało próbek | `--probki 384–512`; szkło 512–1024 |
| `Permission denied ~/.config/blender` | Blender bez nakładki | `logo3d` / `scripts/l3d.sh` (ustawiają katalogi w /danaco-nexus/danaco-cache) |
| render zajmuje cały serwer | nakładka bez `-t` → 32 wątki | `scripts/l3d.sh` (8 wątków, nice, timeout) |
| GLB 2,6 MB, w podglądzie ciemny prostokąt nad logo | eksport `--glb` zawiera panel/cykloramę i pełną siatkę (113 tys. trójkątów) | `scripts/glb-web.sh` (sama bryła, uproszczenie, meshopt: 59–232 kB) |
| `f3d`: „No files loaded” dla GLB z gltfpack | f3d nie czyta EXT_meshopt_compression ani KHR_mesh_quantization | podgląd z wersji `gltfpack -noq` (robi to `glb-web.sh`) |
| JPG bez przezroczystości | format | PNG albo `--tlo #kolor` |
| `EEVEE` nie renderuje | brak GPU/OpenGL | CYCLES |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/errors.md`
