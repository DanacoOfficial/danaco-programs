---
name: reconstructmesh
description: "Buduje siatkę trójkątów z gęstej chmury punktów OpenMVS (scena_dense.mvs po DensifyPointCloud) i czyści ją: usuwa odstające ściany i kolce, domyka małe dziury, wygładza, decymuje do zadanej liczby ścian; zapis PLY albo OBJ. Trzeci etap gęstej fotogrametrii na CPU, przed RefineMesh i TextureMesh. Używaj zawsze, gdy z chmury punktów ma powstać powierzchnia, gdy siatka jest za ciężka do dalszej pracy albo strony, gdy trzeba ustalić docelową liczbę trójkątów albo gdy model ze zdjęć ma dziury i kolce."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0003
  program: ReconstructMesh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# ReconstructMesh — siatka z gęstej chmury

Gęsta chmura to punkty bez połączeń. `ReconstructMesh` buduje z nich zamkniętą powierzchnię
(triangulacja Delaunaya z wagami widoczności), a potem ją porządkuje. Siatka surowa jest gęsta
i zwykle cięższa, niż trzeba: decymacja tutaj oszczędza czas w `RefineMesh` i `TextureMesh`.

## Miejsce w potoku

`colmap` → `InterfaceCOLMAP` → `DensifyPointCloud` → **`ReconstructMesh`** → `RefineMesh`
(opcjonalnie) → `TextureMesh`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ReconstructMesh` (OpenMVS x64 v2.4.0, CPU) |
| czas | chmura 52,7 tys. punktów: ok. 2 s; 575 tys. punktów (48 zdjęć 1200×900): 18,6 s |
| wynik zestawu próbnego | 30 518 wierzchołków, 61 032 ściany (powtarzalnie) |
| nazwa wyniku | domyślnie `<wejście>_mesh.ply`; `-o nazwa.mvs` daje `nazwa.ply` (bez pliku `.mvs`) |
| dziennik | `ReconstructMesh-<znacznik>.log` w katalogu roboczym |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs` |

## Opcje

| Opcja | Działanie |
|---|---|
| `scena_dense.mvs` | projekt z `DensifyPointCloud` (chmura `scena_dense.ply` obok) |
| `-o nazwa.mvs` | nazwa wyniku (zapisuje siatkę `nazwa.ply`) |
| `--export-type ply\|obj` | format siatki |
| `--decimate 0.5` | zostawia podany ułamek ścian (1 — bez decymacji) |
| `--target-face-num N` | docelowa liczba ścian (pierwszeństwo przed `--decimate`) |
| `-d 1.5` (`--min-point-distance`) | minimalna odległość punktów w pikselach; większa = rzadsza siatka |
| `--remove-spurious 20`, `--remove-spikes 1` | usuwanie ścian odstających i kolców |
| `--close-holes 30` | domykanie dziur do podanej liczby krawędzi (0 — wyłączone) |
| `--smooth 2` | liczba przebiegów wygładzania |
| `-f 1` (`--free-space-support`) | lepsze cienkie elementy, dłuższe liczenie |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

### Wersja OpenMVS

```bash przepis
ReconstructMesh --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
grep -o -- '--target-face-num' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
# oczekiwane: --target-face-num
```

### Siatka z gęstej chmury

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" . && cp -r "$F/images" .
ReconstructMesh scena_dense.mvs --max-threads 4 > siatka.log 2>&1
grep -o "Mesh 'scena_dense_mesh.ply' saved: [0-9]* vertices, [0-9]* faces" siatka.log
# oczekiwane: saved: 30518 vertices, 61032 faces
```

### Decymacja: ułamek i docelowa liczba ścian

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" . && cp -r "$F/images" .
ReconstructMesh scena_dense.mvs --decimate 0.5 -o polowa.mvs --max-threads 4 > a.log 2>&1
ReconstructMesh scena_dense.mvs --target-face-num 10000 -o lekka.mvs --max-threads 4 > b.log 2>&1
grep -o 'saved: [0-9]* vertices, [0-9]* faces' a.log b.log
ls polowa.ply lekka.ply
# oczekiwane: a.log:saved: 15261 vertices, 30518 faces
# oczekiwane: b.log:saved: 5004 vertices, 10004 faces
```

`-o polowa.mvs` zapisuje `polowa.ply` — projekt `.mvs` nie powstaje, a do `RefineMesh`
i `TextureMesh` podajesz `scena_dense.mvs` i siatkę przez `--mesh-file`.

### Eksport OBJ i podgląd

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" . && cp -r "$F/images" .
ReconstructMesh scena_dense.mvs --export-type obj --target-face-num 20000 -o siatka.mvs --max-threads 4 > s.log 2>&1
f3d --verbose=quiet --output=podglad.png --resolution=400,300 siatka.obj && test -s podglad.png && echo podglad-gotowy
# oczekiwane: podglad-gotowy
```

## Dobór liczby ścian

| Cel | Ściany | Uwagi |
|---|---|---|
| podgląd i szybka tekstura | 10–20 tys. | `--target-face-num 20000`, pomiń `RefineMesh` |
| model na stronę | 20–100 tys. | dalej `gltf-transform` z kompresją |
| zbliżenia, druk 3D | pełna siatka + `RefineMesh` | `RefineMesh` sam decymuje i dopasowuje do zdjęć |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ściana tła (podłoga, ściana) doklejona do obiektu | ROI obejmuje otoczenie | `--crop-to-roi 1` (domyślne), węższe ujęcia albo przycięcie w Blenderze |
| model w dziwnej orientacji, skala umowna | układ współrzędnych z COLMAP | prostowanie i skala w `blender` przed publikacją |
| dziury w miejscach odblasków | brak punktów na powierzchniach lustrzanych | matowanie obiektu przy sesji; `--close-holes` domyka tylko małe |
| siatka zbyt ciężka dla `RefineMesh` | brak decymacji | `--target-face-num` albo `--decimate` |
| przybywa plików `ReconstructMesh-*.log` | dziennik każdego uruchomienia | katalog roboczy zadania, sprzątanie po pracy |

## Pliki paczki

Paczka nie ma plików dodatkowych: przepisy korzystają z zestawu
`/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reconstructmesh` · danaco-id-0003 · plik `SKILL.md`
