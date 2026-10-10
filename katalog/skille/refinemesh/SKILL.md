---
name: refinemesh
description: "Dopasowuje siatkę z ReconstructMesh do zdjęć źródłowych optymalizacją fotometryczną w kilku skalach (OpenMVS RefineMesh): ostrzejsze krawędzie i drobne detale, przy okazji decymacja siatki. Czwarty, opcjonalny etap gęstej fotogrametrii na CPU, najdłuższy obok DensifyPointCloud, przed TextureMesh. Używaj, gdy model ze zdjęć ma być oglądany z bliska albo drukowany, gdy siatka po ReconstructMesh jest rozmyta, gdy trzeba zdecydować, czy pominąć ten etap dla szybkiego podglądu, albo ustawić decymację i liczbę skal."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0004
  program: RefineMesh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# RefineMesh — dopasowanie siatki do zdjęć

Siatka z `ReconstructMesh` wynika z chmury punktów i bywa miękka na krawędziach. `RefineMesh`
przesuwa jej wierzchołki tak, by rzuty na pary zdjęć były ze sobą zgodne (optymalizacja
fotometryczna), zaczynając od zmniejszonych zdjęć i przechodząc do pełnych. Najpierw decymuje
siatkę, więc wynik jest zarazem lżejszy.

## Miejsce w potoku

`colmap` → `InterfaceCOLMAP` → `DensifyPointCloud` → `ReconstructMesh` → **`RefineMesh`**
(opcjonalnie) → `TextureMesh`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `RefineMesh` (OpenMVS x64 v2.4.0, CPU) |
| czas | zestaw próbny (36 zdjęć 480×360, siatka 61 tys. ścian): ok. 30 s przy 4 wątkach; 48 zdjęć 1200×900: 236 s |
| wynik domyślny | `--decimate 0` = decymacja automatyczna: 30 518 → 4 920 wierzchołków (9 836 ścian) |
| nazwa wyniku | `-o nazwa.mvs` zapisuje siatkę `nazwa.ply` |
| dziennik | `RefineMesh-<znacznik>.log` w katalogu roboczym |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs` |

## Opcje

| Opcja | Działanie |
|---|---|
| `scena_dense.mvs` | projekt z kamerami i zdjęciami (ten sam, który czytał `ReconstructMesh`) |
| `-m`, `--mesh-file siatka.ply` | siatka do dopasowania |
| `-o nazwa.mvs` | nazwa wyniku (`nazwa.ply`) |
| `--decimate 0` | 0 — automatycznie, 1 — bez decymacji, ułamek — zostawia tyle ścian |
| `--scales 2`, `--scale-step 0.5` | liczba skal i zmniejszenie zdjęć między nimi; mniej skal = szybciej |
| `--resolution-level 0`, `--min-resolution 640` | zmniejszenie zdjęć przed dopasowaniem |
| `--max-views 8` | liczba sąsiednich zdjęć |
| `--close-holes 30` | domykanie małych dziur przed dopasowaniem |
| `--export-type ply\|obj` | format wyniku |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

### Wersja OpenMVS

```bash przepis
RefineMesh --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
grep -o -- '--scale-step' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
# oczekiwane: --scale-step
```

### Dopasowanie z decymacją automatyczną

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply -o dopasowana.mvs --max-threads 4 > a.log 2>&1
grep -o "Mesh 'dopasowana.ply' saved: [0-9]* vertices, [0-9]* faces" a.log
# oczekiwane: saved: 4920 vertices, 9836 faces
```

### Więcej geometrii: decymacja do połowy, jedna skala

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply --decimate 0.5 --scales 1 -o gesta.mvs --max-threads 4 > b.log 2>&1
grep -o "Mesh 'gesta.ply' saved: [0-9]* vertices, [0-9]* faces" b.log
# oczekiwane: saved: 14767 vertices, 29530 faces
```

Decymacja automatyczna zostawia mało ścian (tu 1/6) — dobre dla strony, za mało dla zbliżeń.
Gdy liczy się detal, podaj ułamek `--decimate` albo `1`.

## Kiedy pominąć RefineMesh

| Cel | Decyzja |
|---|---|
| szybki podgląd, model na stronę po decymacji | pomiń: `TextureMesh` na siatce z `ReconstructMesh --target-face-num 20000` |
| zbliżenia, druk 3D, pomiary kształtu | zostaw `RefineMesh`, decymacja ułamkiem albo `1` |
| zdjęcia z niestałym światłem | wynik dopasowania gorszy — popraw sesję zamiast podkręcać parametry |

Pomiar na 48 zdjęciach 1200×900: teksturowanie surowej siatki trwało 20 s zamiast 236 + 4,5 s
i dało wizualnie podobny model, ale sześć razy cięższy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik ma kilka tysięcy wierzchołków | `--decimate 0` (automatycznie) | `--decimate 0.5` albo `1` |
| bardzo długi czas | duże zdjęcia, wiele skal | `--resolution-level 1`, `--scales 1`, mniejsza siatka wejściowa |
| `failed loading image` | projekt bez `images/` obok | kopiuj `scena_dense.mvs` z `images/` |
| szum na gładkich powierzchniach | mała faktura na zdjęciach | większe `--regularity-weight` albo pominięcie etapu |
| przybywa plików `RefineMesh-*.log` | dziennik każdego uruchomienia | katalog roboczy zadania, sprzątanie po pracy |

## Pliki paczki

Paczka nie ma plików dodatkowych: przepisy korzystają z zestawu
`/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `refinemesh` · danaco-id-0004 · plik `SKILL.md`
