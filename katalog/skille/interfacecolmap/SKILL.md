---
name: interfacecolmap
description: "Importuje wynik COLMAP po image_undistorter (katalog z images/, sparse/, stereo/, kamery PINHOLE) do projektu OpenMVS .mvs i eksportuje projekt .mvs z powrotem do formatu COLMAP. Pierwszy krok części gęstej fotogrametrii na serwerze: po nim DensifyPointCloud, ReconstructMesh, RefineMesh i TextureMesh. Używaj zawsze, gdy wynik colmap ma przejść do OpenMVS, gdy import kończy się błędem kamer PINHOLE albo brakiem cameras.bin, gdy trzeba sprawdzić liczbę zdjęć i punktów w projekcie albo oddać scenę OpenMVS do narzędzi czytających format COLMAP."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0002
  program: InterfaceCOLMAP
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# InterfaceCOLMAP — z COLMAP do OpenMVS i z powrotem

COLMAP liczy położenia kamer i rzadką chmurę, ale na tym serwerze (bez CUDA) nie liczy fazy
gęstej. Tę robi OpenMVS, który pracuje na własnym projekcie `.mvs`. `InterfaceCOLMAP` przekłada
jedno na drugie: czyta kamery, zdjęcia i punkty COLMAP i zapisuje projekt, od którego zaczyna się
`DensifyPointCloud`.

## Miejsce w potoku

| Etap | Program | Wynik |
|---|---|---|
| 1 | `colmap` (cechy, dopasowanie, mapper) | `sparse/0/` — kamery i rzadka chmura |
| 2 | `colmap image_undistorter` | `undist/` z `images/`, `sparse/`, `stereo/` — kamery PINHOLE |
| **3** | **`InterfaceCOLMAP -i undist -o scena.mvs`** | **projekt OpenMVS** |
| 4 | `DensifyPointCloud scena.mvs` | `scena_dense.mvs`, `scena_dense.ply` |
| 5 | `ReconstructMesh`, `RefineMesh` | siatka |
| 6 | `TextureMesh` | model z teksturą (OBJ, PLY, GLB) |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `InterfaceCOLMAP` → `/danaco-nexus/danaco-programs/3d/openmvs/program` |
| wersja | OpenMVS x64 v2.4.0 (pierwszy wiersz wyjścia) |
| czas | 36 zdjęć i 1779 punktów: poniżej 1 s |
| dziennik | każde uruchomienie zapisuje `InterfaceCOLMAP-<znacznik>.log` w katalogu roboczym (`-w`) |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba` (36 zdjęć i wyniki etapów) |

## Opcje

| Opcja | Działanie |
|---|---|
| `-i KATALOG` | import: katalog po `image_undistorter` (w nim `sparse/cameras.bin` albo `.txt`) |
| `-i scena.mvs -o KATALOG/` | eksport projektu OpenMVS do formatu COLMAP (`sparse/*.bin`, `stereo/*.cfg`) |
| `-o scena.mvs` | plik projektu wynikowego |
| `--image-folder` | podkatalog zdjęć (domyślnie `images/`) |
| `-p chmura.ply` | gęsta chmura z widokami zamiast rzadkiej |
| `--binary 0` | eksport COLMAP w plikach tekstowych |
| `-w KATALOG` | katalog roboczy: względem niego liczą się ścieżki i tam trafia dziennik |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

Zmienna `F` wskazuje zestaw próbny, tylko do odczytu — przepisy kopiują z niego potrzebny etap.

### Wersja OpenMVS

```bash przepis
InterfaceCOLMAP --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
```

### Import wyniku image_undistorter

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba
mkdir -p undist && cp -r "$F/openmvs/images" "$F/openmvs/sparse" "$F/openmvs/stereo" undist/
InterfaceCOLMAP -i undist -o scena.mvs --max-threads 4 > import.log 2>&1
grep -o 'Exported data: 36 images, 1779 points' import.log
test -s scena.mvs && echo projekt-zapisany
# oczekiwane: Exported data: 36 images, 1779 points
# oczekiwane: projekt-zapisany
```

`scena.mvs` przechowuje ścieżki zdjęć względnie (`images/…`) — przenoś go razem z katalogiem `images/`.

### Surowy wynik mappera jest odrzucany

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba
mkdir -p surowy/sparse && cp "$F"/colmap/sparse/0/* surowy/sparse/ && cp -r "$F/zdjecia" surowy/images
InterfaceCOLMAP -i surowy -o s.mvs --max-threads 4 > s.log 2>&1 || echo "kod=$?"
grep -o 'no valid cameras (make sure they are in PINHOLE model)' s.log
# oczekiwane: kod=1
# oczekiwane: make sure they are in PINHOLE model
```

Mapper zapisuje kamery `SIMPLE_RADIAL` z dystorsją; OpenMVS przyjmuje tylko `PINHOLE`, więc
najpierw `colmap image_undistorter`. Wskazanie `-i` na katalog z `sparse/0/` (zamiast `sparse/`)
kończy się błędem `unable to open file '…/sparse/cameras.bin'`.

### Eksport projektu do formatu COLMAP

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba
cp "$F/openmvs/scena.mvs" . && cp -r "$F/openmvs/images" .
mkdir -p eksport
InterfaceCOLMAP -i scena.mvs -o eksport/ --max-threads 4 > eksport.log 2>&1
grep -o 'Input data exported: 36 images & 1779 vertices' eksport.log
ls eksport/sparse
# oczekiwane: Input data exported: 36 images & 1779 vertices
# oczekiwane: cameras.bin
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no valid cameras (make sure they are in PINHOLE model)` | wynik mappera bez `image_undistorter` | `colmap image_undistorter … --output_path undist`, potem `-i undist` |
| `unable to open file '…/sparse/cameras.bin'` | `-i` wskazuje katalog z `sparse/0/` | `-i` na katalog wyjściowy `image_undistorter` |
| `DensifyPointCloud` nie znajduje zdjęć | `scena.mvs` przeniesiony bez `images/` | trzymaj projekt i `images/` razem albo podaj `-w` |
| przybywa plików `InterfaceCOLMAP-*.log` | dziennik każdego uruchomienia | pracuj w katalogu roboczym zadania, usuń dzienniki po pracy |
| kilka modeli w `sparse/` | COLMAP rozdzielił serię | do `image_undistorter` weź model z największą liczbą zdjęć (`colmap model_analyzer`) |

## Pliki paczki

Paczka nie ma plików dodatkowych: przepisy korzystają z zestawu
`/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba`, a cały potok jednym skryptem opisuje
paczka `texturemesh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `interfacecolmap` · danaco-id-0002 · plik `SKILL.md`
