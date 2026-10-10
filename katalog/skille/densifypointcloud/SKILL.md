---
name: densifypointcloud
description: "Liczy gęstą chmurę punktów z projektu OpenMVS (.mvs po InterfaceCOLMAP): mapy głębi dla każdego zdjęcia metodą patch-match, ich fuzja i zapis scena_dense.mvs oraz scena_dense.ply z kolorami i normalnymi. Najdroższy etap fotogrametrii na CPU, między importem z COLMAP a budową siatki. Używaj zawsze, gdy z serii zdjęć ma powstać gęsta chmura albo model 3D, gdy trzeba dobrać rozdzielczość map głębi do czasu i pamięci, gdy chmura ma za mało punktów albo gdy katalog roboczy zapełniają pliki depth*.dmap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0001
  program: DensifyPointCloud
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# DensifyPointCloud — gęsta chmura punktów

Rzadka chmura z COLMAP ma setki albo tysiące punktów — za mało na powierzchnię. `DensifyPointCloud`
liczy dla każdego zdjęcia mapę głębi (patch-match względem sąsiednich ujęć), łączy je i zapisuje
gęstą chmurę z kolorami i normalnymi. Od jej jakości zależy siatka i tekstura w kolejnych etapach.

## Miejsce w potoku

`colmap` → `colmap image_undistorter` → `InterfaceCOLMAP` → **`DensifyPointCloud`** →
`ReconstructMesh` → `RefineMesh` (opcjonalnie) → `TextureMesh`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `DensifyPointCloud` (OpenMVS x64 v2.4.0, CPU) |
| czas i pamięć | 36 zdjęć 480×360: 35–40 s przy 4 wątkach, ok. 2,8 GB; 48 zdjęć 1200×900: 129 s, ok. 3,9 GB |
| wynik zestawu próbnego | ok. 52–53 tys. punktów (liczba waha się między przebiegami o kilkaset) |
| pliki pośrednie | `depthNNNN.dmap` po ok. 3,4 MB na zdjęcie przy 480×360 (więcej przy większych zdjęciach) |
| dziennik | `DensifyPointCloud-<znacznik>.log` w katalogu roboczym |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs` |

## Opcje

| Opcja | Działanie |
|---|---|
| `scena.mvs` (albo `-i`) | projekt z `InterfaceCOLMAP`; zdjęcia szukane względem niego |
| `-o plik.mvs` | nazwa wyniku (domyślnie `<wejście>_dense.mvs` i `.ply`) |
| `--resolution-level N` | zmniejszenie zdjęć 2^N razy (domyślnie 1); główny regulator czasu przy zdjęciach 12–24 Mpx |
| `--min-resolution 640`, `--max-resolution 2560` | granice zmniejszania; zdjęć mniejszych niż 640 px poziom nie zmniejsza |
| `--number-views 5` | liczba sąsiadów do mapy głębi; więcej = dokładniej i wolniej |
| `--number-views-fuse 2` | minimalna liczba zgodnych widoków dla punktu; więcej = mniej szumu i mniej punktów |
| `--remove-dmaps 1` | usuwa mapy głębi po fuzji (oszczędza dziesiątki MB) |
| `--estimate-roi`, `--crop-to-roi` | obszar zainteresowania z położeń kamer i przycięcie do niego (domyślnie włączone) |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

### Wersja OpenMVS

```bash przepis
DensifyPointCloud --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
grep -o -- '--resolution-level' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
# oczekiwane: --resolution-level
```

### Gęsta chmura z projektu, bez zostawiania map głębi

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena.mvs" . && cp -r "$F/images" .
DensifyPointCloud scena.mvs --remove-dmaps 1 --max-threads 4 > gesta.log 2>&1
grep -o 'Densifying point-cloud completed: [0-9]* points' gesta.log
find . -maxdepth 1 -name 'depth*.dmap' | wc -l
head -c 120 scena_dense.ply | grep -a -o 'element vertex [0-9]*'
# oczekiwane: Densifying point-cloud completed:
# oczekiwane: element vertex
```

Bez `--remove-dmaps 1` w katalogu zostaje po jednym `depthNNNN.dmap` na zdjęcie z mapą (tu 20
plików, 68 MB). Mapy przydają się tylko do ponownej fuzji z innymi progami.

### Kontrola wyniku przed budową siatki

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
head -c 300 "$F/scena_dense.ply" | grep -a -E -o 'element vertex [0-9]+|property uint8 red|property float32 nx'
f3d --verbose=quiet --output=chmura.png --resolution=400,300 "$F/scena_dense.ply" && test -s chmura.png && echo podglad-gotowy
# oczekiwane: element vertex 52749
# oczekiwane: property uint8 red
# oczekiwane: podglad-gotowy
```

Gęsta chmura powinna mieć dziesiątki do setek tysięcy punktów dla obiektu; kilka tysięcy oznacza
słabe pokrycie zdjęciami albo za mało faktury. Kolory punktów (`red`, `green`, `blue`) i normalne
(`nx`) są potrzebne kolejnym etapom.

## Dobór ustawień

1. Zdjęcia do ok. 2 Mpx: zostaw `--resolution-level 1`; przy zdjęciach 12–24 Mpx zacznij od 2.
2. Za mało punktów: sprawdź w COLMAP liczbę zarejestrowanych zdjęć i pokrycie; dopiero potem
   `--number-views 7`.
3. Szum i „mgiełka” wokół obiektu: `--number-views-fuse 3` albo ROI (`--roi-border`).
4. Pamięć: ok. 3–4 GB przy kilkudziesięciu zdjęciach ~1 Mpx; uruchamiaj jeden proces naraz,
   z `nice -n 19` i `--max-threads 4`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed loading image` | projekt przeniesiony bez `images/` | kopiuj `scena.mvs` razem z `images/` albo `-w` |
| katalog rośnie o dziesiątki MB | mapy `depth*.dmap` | `--remove-dmaps 1` |
| `--resolution-level 2` nic nie zmienia | zdjęcia poniżej `--min-resolution 640` | to oczekiwane; poziom działa przy dużych zdjęciach |
| chmura ma tylko część obiektu | COLMAP zarejestrował część zdjęć, jeden pierścień ujęć | popraw sesję: trzy wysokości, 60–80% nakładania |
| proces zabiera cały serwer | domyślnie wszystkie rdzenie | `--max-threads 4` |
| liczba punktów różni się między przebiegami | losowość patch-match | porównuj rząd wielkości, nie dokładną liczbę |

## Pliki paczki

Paczka nie ma plików dodatkowych: przepisy korzystają z zestawu
`/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `densifypointcloud` · danaco-id-0001 · plik `SKILL.md`
