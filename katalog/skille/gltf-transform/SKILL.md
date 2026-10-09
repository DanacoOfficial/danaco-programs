---
name: gltf-transform
description: "Inspekcja, walidacja i optymalizacja modeli 3D w formacie glTF i GLB poleceniem gltf-transform (glTF Transform, Node): raport zawartości modelu, kompresja geometrii Draco albo Meshopt, tekstury WebP i AVIF, zmniejszanie rozdzielczości tekstur, upraszczanie siatki, deduplikacja, scalanie modeli, gzip. OBOWIĄZKOWO sięgnij po ten skill przy każdym pliku .glb lub .gltf, który ma trafić na stronę, do konfiguratora albo do przeglądarki, oraz gdy zlecenie brzmi: mniejszy model 3D, kompresja draco, kompresja meshopt, tekstury modelu do WebP, co zawiera model GLB, dlaczego optymalizacja powiększyła plik. Tekstur KTX2 to polecenie nie robi (brak toktx) — wtedy gltfpack."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program gltf-transform: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-3d, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0017
  program: gltf-transform
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "4.5"
---

# gltf-transform

## Do czego służy i kiedy go użyć

`gltf-transform` to wiersz poleceń biblioteki glTF Transform (wersja 4.5, środowisko Node). Pracuje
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
- Wersja zweryfikowana w rejestrze: 4.5 (wpis z 2026-10-01, status: działa).
- Program działa wyłącznie na danaco-nexus. Na innych serwerach wywołujesz go przez serwer MCP
  dziedziny `3d` (narzędzie `uruchom`).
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
| `gltf-transform gzip we.glb wy.glb.gz` | bezstratny gzip całego pliku |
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
5. `gltf-transform validate` po zmianach i kontrola wizualna renderu przed i po
   (`references/kontrola-wizualna.md`).

Liczby z pomiaru na realnym modelu (plik, czas, VRAM, PSNR) i orientacyjny budżet strony są w
`references/pomiary-na-realnym-modelu.md`. Dobór Draco albo Meshopt: `references/kompresja-geometrii.md`.
Dobór formatu i rozmiaru tekstur: `references/tekstury.md`. Strategie dla produktu, sceny i skanu
fotogrametrycznego oraz kolejność operacji: `references/strategie-per-typ-modelu.md`.

## Przepisy sprawdzalne

Każdy przepis działa w pustym katalogu i sam tworzy model wejściowy skryptem
`$SKILL_DIR/scripts/utworz-model-probny.sh` (jeden trójkąt zapisany w pliku `.gltf`). To model
najmniejszy z możliwych, więc przepisy sprawdzają, że polecenia przechodzą i zapisują plik, a nie
dają obserwacji o proporcjach oszczędności (te są w `references/pomiary-na-realnym-modelu.md`).

### 1. Wersja programu

```bash przepis
gltf-transform --version
# oczekiwane: 4.5
```

### 2. Konwersja glTF na GLB

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
test -s model.glb && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 3. Walidacja modelu

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform validate model.glb
echo walidacja-zakonczona
# oczekiwane: walidacja-zakonczona
```

### 4. Inspekcja modelu do pliku raportu

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform inspect model.glb > raport.txt
test -s raport.txt && echo raport-utworzony
# oczekiwane: raport-utworzony
```

### 5. Optymalizacja z kompresją Draco i teksturami WebP

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform optimize model.glb model-web.glb --compress draco --texture-compress webp
test -s model-web.glb && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 6. Optymalizacja z kompresją Meshopt

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform optimize model.glb model-meshopt.glb --compress meshopt --texture-compress webp
test -s model-meshopt.glb && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 7. Łańcuch bezstratnego porządkowania: prune, dedup

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform prune model.glb po-prune.glb
gltf-transform dedup po-prune.glb po-dedup.glb
test -s po-dedup.glb && echo lancuch-gotowy
# oczekiwane: lancuch-gotowy
```

### 8. Scalanie dwóch modeli w jeden plik

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" a.gltf wariant-a
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" b.gltf wariant-b
gltf-transform copy a.gltf a.glb
gltf-transform copy b.gltf b.glb
gltf-transform merge a.glb b.glb polaczony.glb
test -s polaczony.glb && echo modele-polaczone
# oczekiwane: modele-polaczone
```

### 9. Gzip gotowego pliku i sprawdzenie archiwum

```bash przepis
bash "$SKILL_DIR/scripts/utworz-model-probny.sh" model.gltf
gltf-transform copy model.gltf model.glb
gltf-transform gzip model.glb model.glb.gz
gzip -t model.glb.gz && echo gzip-poprawny
# oczekiwane: gzip-poprawny
```

### 10. Tekstury modelu do WebP (wymaga modelu z teksturami)

```bash przepis-bez-uruchomienia
# powód: wymaga modelu z teksturami; przepisy uruchamiane tworzą tylko model bez tekstur
gltf-transform webp model-z-teksturami.glb model-webp.glb
gltf-transform inspect model-webp.glb
```

### 11. Zmniejszenie rozdzielczości tekstur i upraszczanie siatki

```bash przepis-bez-uruchomienia
# powód: wymaga modelu z teksturami i gęstą siatką; skutku nie da się sprawdzić na trójkącie
gltf-transform resize model-z-teksturami.glb mniejsze-tekstury.glb --width 1024 --height 1024
gltf-transform simplify mniejsze-tekstury.glb uproszczony.glb --ratio 0.5 --error 0.001
```

### 12. Render do porównania przed i po kompresji

```bash przepis-bez-uruchomienia
# powód: wymaga przeglądarki bezgłowej programu model-viewer-kadr i modelu z oryginałem do porównania
env -u DISPLAY model-viewer-kadr oryginal.glb -o przed.png --szer 512 --wys 512
env -u DISPLAY model-viewer-kadr wynik.glb -o po.png --szer 512 --wys 512
magick compare -metric PSNR przed.png po.png null:
```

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
  łańcuchy układaj według `references/strategie-per-typ-modelu.md`.

Wszystkie pułapki wraz z diagnozą i naprawą: `references/pulapki.md`.

## Weryfikacja wyniku

1. `gltf-transform validate wynik.glb` — bez błędów.
2. `wc -c oryginal.glb wynik.glb` — plik mniejszy; jeśli większy, wróć do pułapki pierwszej.
3. `gltf-transform inspect wynik.glb` — sprawdź typ tekstur (`image/webp`), obecność rozszerzenia
   kompresji i liczbę wierzchołków.
4. Render oryginału i wyniku w tym samym kadrze oraz PSNR; próg akceptacji z pomiarów to 35 dB
   i brak widocznych zmian sylwetki (`references/kontrola-wizualna.md`).

## Licencja programu

glTF Transform (`@gltf-transform/cli` i pakiety biblioteki): licencja MIT, wolna do użytku
komercyjnego. Kodek Draco (Google): Apache 2.0. Meshopt: MIT.

## Pliki paczki

- `references/opcje-wiersza-polecen.md` — sięgnij po niego, gdy potrzebujesz pełnego wykazu poleceń
  i opcji z opisem działania każdego z nich.
- `references/kompresja-geometrii.md` — sięgnij po niego, gdy wybierasz między Draco a Meshopt albo
  tłumaczysz klientowi, dlaczego model wymaga dekodera.
- `references/tekstury.md` — sięgnij po niego, gdy dobierasz format (WebP, AVIF, KTX2) i
  rozdzielczość tekstur albo liczysz zużycie pamięci GPU.
- `references/strategie-per-typ-modelu.md` — sięgnij po niego, gdy model to produkt, scena albo skan
  fotogrametryczny, i gdy układasz własny łańcuch poleceń zamiast `optimize`.
- `references/pomiary-na-realnym-modelu.md` — sięgnij po niego, gdy potrzebujesz liczb: rozmiaru,
  czasu, VRAM i PSNR dla poszczególnych wariantów oraz budżetu strony.
- `references/kontrola-wizualna.md` — sięgnij po niego, gdy sprawdzasz jakość modelu po kompresji
  renderem i PSNR.
- `references/pulapki.md` — sięgnij po niego, gdy wynik jest większy, zdeformowany, rozmyty albo
  walidacja zgłasza błędy.
- `scripts/utworz-model-probny.sh` — sięgnij po niego, gdy potrzebujesz najmniejszego poprawnego
  modelu glTF do przepisu lub próby polecenia na pustym katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `SKILL.md`
