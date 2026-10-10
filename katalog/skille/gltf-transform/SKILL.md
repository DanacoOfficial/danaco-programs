---
name: gltf-transform
description: "Inspekcja, walidacja i optymalizacja modeli 3D w formacie glTF i GLB poleceniem gltf-transform (glTF Transform, Node): raport zawartości modelu, kompresja geometrii Draco albo Meshopt, tekstury WebP i AVIF, zmniejszanie rozdzielczości tekstur, upraszczanie siatki, deduplikacja, scalanie modeli, gzip. OBOWIĄZKOWO sięgnij po ten skill przy każdym pliku .glb lub .gltf, który ma trafić na stronę, do konfiguratora albo do przeglądarki, oraz gdy zlecenie brzmi: mniejszy model 3D, kompresja draco, kompresja meshopt, tekstury modelu do WebP, co zawiera model GLB, dlaczego optymalizacja powiększyła plik. Tekstur KTX2 to polecenie nie robi (brak toktx) — wtedy gltfpack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0017
  program: gltf-transform
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "4.5.1"
---

# gltf-transform

## Do czego służy i kiedy go użyć

`gltf-transform` to wiersz poleceń biblioteki glTF Transform (wersja 4.5.1, środowisko Node). Pracuje
na gotowych plikach glTF 2.0 (`.gltf` z plikami obok oraz binarne `.glb`) i nie wymaga okna ani GPU:
przekształca dane zapisane w pliku. Trzy rodzaje zadań:

- **Diagnoza** — `inspect` pokazuje, co jest w modelu i gdzie leży jego waga; `validate` sprawdza
  zgodność ze specyfikacją.
- **Optymalizacja pod stronę** — `optimize` łączy w jedno wywołanie najważniejsze kroki: spłaszczenie
  hierarchii, łączenie siatek, scalanie wierzchołków, upraszczanie, usuwanie nieużywanych danych,
  kompresję tekstur i geometrii.
- **Pojedyncze przekształcenia** — `dedup`, `prune`, `weld`, `resize`, `webp`, `draco`, `merge`,
  `gzip`, `center`, `instance`, `simplify`, `copy`, gdy trzeba zmienić jedną rzecz i zmierzyć jej wpływ.

Sięgnij po to polecenie, gdy:

- model 3D ma trafić na stronę i ma być mniejszy;
- trzeba zamienić geometrię na Draco albo Meshopt;
- tekstury modelu mają być w WebP albo AVIF;
- ktoś pyta, co zawiera model GLB, ile ma wierzchołków i tekstur;
- trzeba połączyć kilka modeli w jeden plik;
- optymalizacja „nie zadziałała”, bo plik urósł.

### Kiedy inny program z serwera

| Zadanie | Program |
|---|---|
| tekstury KTX2 (BasisU) | `gltfpack` — `gltf-transform` nie ma `toktx`, więc tekstur KTX2 nie wytworzy |
| sama kontrola zgodności ze specyfikacją, osobny raport | `gltf-waliduj` |
| podgląd i render do PNG oryginału | `f3d` |
| render modelu skompresowanego (Draco, Meshopt, WebP, AVIF) do porównania | `model-viewer-kadr` |
| tworzenie i edycja geometrii, UV, szkielety | `blender` |
| model ze zdjęć | `colmap` i narzędzia OpenMVS |

`gltf-transform` nie tworzy geometrii od zera i nie czyta formatów CAD ani OBJ; zakłada, że plik
glTF już istnieje.

## Instalacja i ścieżki na serwerze

- Polecenie: `gltf-transform` w `/danaco-nexus/danaco-programs/bin/gltf-transform`; uruchamiasz je po nazwie.
- Wersja: 4.5.1 (`gltf-transform --version`, sprawdzone 10.10.2026).
- Program działa wyłącznie na danaco-nexus; z innych serwerów przez serwer MCP `danaco-programy`.
- Praca tylko na CPU. Wyniki zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym
  ani w `/danaco-nexus/danaco-programs`.
- Dekoder Draco po stronie przeglądarki ładuje strona (w three.js `DRACOLoader`), dekoder Meshopt
  też musi dostarczyć odbiorca (w three.js `MeshoptDecoder`). Plik skompresowany bez dekodera
  po stronie odbiorcy się nie wczyta.

## Składnia ogólna

```
gltf-transform <polecenie> <wejście> <wyjście> [opcje]
```

Większość poleceń przyjmuje plik wejściowy i wyjściowy jako dwa pierwsze argumenty; wyjątki to
`inspect` i `validate` (jeden plik, bez zapisu) oraz `merge` (kilka wejść i jedno wyjście na końcu).
Rozszerzenie wyjścia wybiera format: `.glb` daje plik binarny, `.gltf` plik z zasobami obok.
Pełny wykaz poleceń i opcji z opisem: `references/opcje-wiersza-polecen.md`.

## Najważniejsze polecenia

| Polecenie | Działanie |
|---|---|
| `gltf-transform inspect model.glb` | raport: sceny, siatki, materiały, tekstury, animacje, liczba wierzchołków, rozmiary |
| `gltf-transform validate model.glb` | zgodność ze specyfikacją glTF 2.0: błędy, ostrzeżenia, informacje |
| `gltf-transform optimize we.glb wy.glb` | łańcuch optymalizacji w jednym kroku |
| `gltf-transform copy we.glb wy.glb` | przepisanie pliku z minimalnymi zmianami (konwersja `.gltf` na `.glb`, normalizacja) |
| `gltf-transform dedup we.glb wy.glb` | scala identyczne akcesory, materiały i tekstury |
| `gltf-transform prune we.glb wy.glb` | usuwa nieużywane węzły, materiały i tekstury |
| `gltf-transform weld we.glb wy.glb` | scala identyczne wierzchołki |
| `gltf-transform simplify we.glb wy.glb --ratio 0.5 --error 0.001` | zmniejsza liczbę trójkątów |
| `gltf-transform resize we.glb wy.glb --width 1024 --height 1024` | zmniejsza rozdzielczość tekstur |
| `gltf-transform webp we.glb wy.glb` | sama konwersja tekstur do WebP |
| `gltf-transform draco we.glb wy.glb` | sama kompresja geometrii Draco |
| `gltf-transform merge a.glb b.glb wy.glb` | łączy modele w jeden plik |
| `gltf-transform gzip we.glb` | bezstratny gzip całego pliku, wynik `we.glb.gz` obok (jeden argument) |
| `gltf-transform center we.glb wy.glb` | przesuwa scenę do początku układu współrzędnych |
| `gltf-transform instance we.glb wy.glb` | zamienia powtórzone siatki na instancje |

## Najważniejsze opcje polecenia optimize

| Opcja | Znaczenie |
|---|---|
| `--compress draco` | kompresja geometrii Draco: zwykle najmniejszy plik, dekoder WASM w przeglądarce |
| `--compress meshopt` | kompresja geometrii Meshopt: szybsza dekompresja, nieco większy plik |
| `--texture-compress webp` | tekstury do WebP: domyślny, bezpieczny wybór |
| `--texture-compress avif` | tekstury do AVIF: mniejsze pliki, ale kodowanie wielokrotnie wolniejsze |
| `--texture-size 1024` | ogranicza dłuższy bok tekstur do podanej liczby pikseli |
| `--simplify-ratio 0.25`, `--simplify-error 0.001` | docelowy udział wierzchołków i dopuszczalny błąd upraszczania |
| `--simplify false` | wyłącza upraszczanie siatki (domyślnie jest włączone) |

Opcje podawaj jawnie. Samo `optimize` bez `--compress` i `--texture-compress` nie kompresuje ani
tekstur, ani geometrii, a na bardzo małych modelach potrafi powiększyć plik (patrz pułapki).

## Jak podejść do zadania

1. Zacznij od `gltf-transform inspect`. Raport mówi, czy waga siedzi w siatkach (`MESHES`), czy w
   teksturach (`TEXTURES`). Optymalizowanie na ślepo wszystkiego naraz marnuje czas.
2. `gltf-transform validate` przed zmianami — żeby wiedzieć, czy ewentualne błędy zostały
   po wejściu, a nie powstały po wyjściu.
3. Wybierz opcje według miejsca wagi: przy ciężkich teksturach `--texture-compress` i
   `--texture-size`, przy gęstej geometrii `--compress` i `simplify`.
4. Zmierz rozmiar przed i po (`wc -c`). Nie zakładaj, że `optimize` zmniejsza plik.
5. `gltf-transform validate` po zmianach i kontrola wizualna renderu przed i po (przepis 7).

Liczby z pomiaru na realnym modelu oraz strategie dla produktu, sceny i skanu fotogrametrycznego
z kolejnością operacji: `references/strategie-i-kolejnosc.md`. Dobór Draco albo Meshopt:
`references/kompresja-geometrii.md`. Dobór formatu i rozmiaru tekstur: `references/tekstury.md`.

## Przepisy sprawdzalne

Każdy przepis działa w pustym katalogu i tworzy model wejściowy skryptem
`$SKILL_DIR/scripts/generuj-model.py` (kula UV z teksturą PNG, bez zależności spoza biblioteki
standardowej Pythona). Domyślnie 24 segmenty i tekstura 256 px: 625 wierzchołków, 186 KB.

### 1. Wersja programu

```bash przepis
gltf-transform --version
# oczekiwane: 4.5.1
```

### 2. Inspekcja: wierzchołki i tekstury w CSV

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-model.py" kula.glb > /dev/null
gltf-transform inspect kula.glb --format csv > raport.csv
grep -A3 '^ SCENES' raport.csv | tail -n 1
grep -A3 '^ TEXTURES' raport.csv | tail -n 1
# oczekiwane: kula-0,"-1, -1, -1","1, 1, 1",3456,625,625
# oczekiwane: image/png,,256x256
```

### 3. Optymalizacja z Draco i WebP, walidacja wyniku

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-model.py" kula.glb --tekstura 1024 > /dev/null
gltf-transform optimize kula.glb kula-web.glb --compress draco --texture-compress webp > /dev/null
gltf-transform inspect kula-web.glb --format csv > raport.csv
grep -o 'KHR_draco_mesh_compression' raport.csv | head -n 1
grep -o 'image/webp' raport.csv | head -n 1
gltf-transform validate kula-web.glb > walidacja.txt 2>&1; grep -c 'error' walidacja.txt || true
# oczekiwane: KHR_draco_mesh_compression
# oczekiwane: image/webp
```

### 4. Zmniejszenie tekstur i upraszczanie siatki

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-model.py" kula.glb > /dev/null
gltf-transform resize kula.glb male.glb --width 64 --height 64 > /dev/null
gltf-transform simplify male.glb prosta.glb --ratio 0.25 --error 0.01 > /dev/null
gltf-transform inspect prosta.glb --format csv > raport.csv
grep -A3 '^ TEXTURES' raport.csv | tail -n 1
grep -A3 '^ SCENES' raport.csv | tail -n 1
# oczekiwane: 64x64
# oczekiwane: 1413,260,260
```

`resize` zmniejsza pamięć GPU (tu `gpuSize` 21 844 B zamiast 349 524 B), czego sama kompresja
WebP nie robi. `simplify --ratio 0.25` zostawił 260 z 625 wierzchołków — `--error` hamuje redukcję.

### 5. Meshopt zamiast Draco

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-model.py" kula.glb > /dev/null
gltf-transform optimize kula.glb kula-meshopt.glb --compress meshopt --texture-compress webp > /dev/null
gltf-transform inspect kula-meshopt.glb --format csv > raport.csv
grep -o 'EXT_meshopt_compression' raport.csv | head -n 1
# oczekiwane: EXT_meshopt_compression
```

### 6. Scalanie modeli, porządkowanie i gzip

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-model.py" a.glb > /dev/null
python3 "$SKILL_DIR/scripts/generuj-model.py" b.glb --segmenty 12 > /dev/null
gltf-transform merge a.glb b.glb razem.glb > /dev/null
gltf-transform dedup razem.glb po-dedup.glb > /dev/null
gltf-transform prune po-dedup.glb czysty.glb > /dev/null
gltf-transform gzip czysty.glb > /dev/null
python3 -c "import gzip; print('gzip-bajtow', len(gzip.open('czysty.glb.gz').read()))"
gltf-transform inspect czysty.glb --format csv > raport.csv
grep -A5 '^ SCENES' raport.csv | tail -n 2
grep -A4 '^ TEXTURES' raport.csv | tail -n 2
# oczekiwane: gzip-bajtow
# oczekiwane: 1,b,kula-0
# oczekiwane: 0,,,baseColorTexture,1,image/png
```

`merge` dokłada scenę drugiego pliku jako osobną scenę; `dedup` scala identyczne tekstury obu kul
w jedną (195,5 KB → 185,7 KB).

### 7. Render do porównania przed i po kompresji

```bash przepis-bez-uruchomienia
# powód: wymaga przeglądarki bezgłowej programu model-viewer-kadr i dłuższego czasu niż limit testu
env -u DISPLAY model-viewer-kadr oryginal.glb -o przed.png --szer 512 --wys 512
env -u DISPLAY model-viewer-kadr wynik.glb -o po.png --szer 512 --wys 512
magick compare -metric PSNR przed.png po.png null:
```

Próg akceptacji: PSNR co najmniej 35 dB i brak widocznych zmian sylwetki. `f3d` renderuje tylko
oryginał — modeli z Draco, Meshopt i WebP nie otwiera.

## Najczęstsze pułapki

- **`optimize` powiększa mały plik.** Na sześcianie 5,96 KB domyślne `optimize` dało 9,17 KB (plus
  54%), bo dodaje metadane rozszerzeń i strukturę akcesorów rzadkich, a oszczędności przy 24
  wierzchołkach nie ma z czego zrobić. Zawsze mierz `wc -c` przed i po.
- **Kompresja nie zmniejsza pamięci GPU.** WebP, AVIF i Draco zmniejszają plik do pobrania;
  zużycie VRAM po wczytaniu zależy od rozdzielczości tekstur. Zmniejsza je tylko `resize` albo
  `--texture-size`.
- **Brak `toktx`.** `--texture-compress ktx2` nie ma tu czym zadziałać; KTX2 robi `gltfpack`.
- **`f3d` nie otworzy skompresowanego modelu.** Pliki z Draco, Meshopt i teksturami WebP kończą
  się błędem wczytania sceny; renderuj nim tylko oryginał.
- **Draco i Meshopt są stratne dla pozycji wierzchołków.** Do druku 3D i pomiarów geometrii
  pomiń `--compress` albo porównaj wynik z oryginałem.
- **Dekoder po stronie odbiorcy.** Strona bez `DRACOLoader` albo `MeshoptDecoder` nie pokaże
  modelu.
- **Kolejność kroków.** Kompresja ma być ostatnia; `optimize` sam trzyma kolejność, ręczne
  łańcuchy układaj według `references/strategie-i-kolejnosc.md`.


## Weryfikacja wyniku

1. `gltf-transform validate wynik.glb` — bez błędów.
2. `wc -c oryginal.glb wynik.glb` — plik mniejszy; jeśli większy, wróć do pułapki pierwszej.
3. `gltf-transform inspect wynik.glb` — sprawdź typ tekstur (`image/webp`), obecność rozszerzenia
   kompresji i liczbę wierzchołków.
4. Render oryginału i wyniku w tym samym kadrze oraz PSNR (przepis 7); próg akceptacji 35 dB
   i brak widocznych zmian sylwetki.

## Pliki paczki

- `references/opcje-wiersza-polecen.md` — sięgnij po niego, gdy potrzebujesz pełnego wykazu poleceń
  i opcji z opisem działania każdego z nich.
- `references/kompresja-geometrii.md` — sięgnij po niego, gdy wybierasz między Draco a Meshopt albo
  tłumaczysz klientowi, dlaczego model wymaga dekodera.
- `references/tekstury.md` — sięgnij po niego, gdy dobierasz format (WebP, AVIF, KTX2) i
  rozdzielczość tekstur albo liczysz zużycie pamięci GPU.
- `references/strategie-i-kolejnosc.md` — sięgnij po niego, gdy model to produkt, scena albo skan
  fotogrametryczny, gdy układasz własny łańcuch poleceń zamiast `optimize` albo potrzebujesz liczb
  z pomiaru na realnym modelu.
- `scripts/generuj-model.py` — sięgnij po niego, gdy potrzebujesz modelu GLB z teksturą do przepisu
  albo próby polecenia (kula, liczba segmentów, rozmiar tekstury, węzły, animacja).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `SKILL.md`
