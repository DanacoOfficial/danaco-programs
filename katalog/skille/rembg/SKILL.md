---
name: rembg
description: "Usuwa tło ze zdjęć z wiersza poleceń lokalnymi modelami ONNX na CPU (rembg 2.0.84): domyślnie bria-rmbg (najmniej błędów w porównaniu), szybki isnet-general-use, portretowy birefnet-portrait, lekkie u2net; pojedynczy plik, cały katalog, strumień albo serwer HTTP; przezroczystość, sama maska, kolor tła zamiast alfy, dopracowanie krawędzi alpha matting. Używaj zawsze, gdy pada „usuń tło”, „produkt na przezroczystym tle”, „wytnij osobę ze zdjęcia”, „maska obiektu”, „zdjęcia produktów do sklepu na białym tle”, także gdy użytkownik nie wymienia rembg. Własne skrypty Pythona obsługuje python-rembg, ręczną trimapę pymatting, włosy i szkło transparent-background, wideo rvm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0991
  program: rembg
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "2.0.84"
---

# rembg

Model segmentacji wycina obiekt pierwszego planu i zwraca PNG z kanałem alfa. Wszystko liczy się
lokalnie na CPU — bez usług zewnętrznych i limitów liczby zdjęć. Główny koszt to wczytanie modelu,
dlatego wiele plików przetwarzaj jednym wywołaniem `rembg p`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rembg` → nakładka `/danaco-nexus/danaco-programs/bin/rembg` (Python środowiska `obraz/rembg/srodowisko`) |
| wersja | `rembg, version 2.0.84`; onnxruntime 1.30 |
| model domyślny | nakładka bez `-m` podstawia `bria-rmbg` (najlepszy w porównaniu 09.10.2026) |
| modele | `/danaco-nexus/danaco-programs/modele/rembg/models` (`U2NET_HOME` z `/etc/environment`) |
| koszt | `bria-rmbg` około 16 s na obraz 1024 px i 9,4 GB RAM (więcej przy obciążonym serwerze); `isnet-general-use` 8 s i 1,3 GB |

Kiedy co innego: skrypt z własną logiką — `python-rembg`; poprawa krawędzi z ręczną trimapą —
`pymatting`; włosy, szkło, cienkie elementy — `transparent-background`; maska obiektu wskazanego
punktem — `sam3`; osoba w filmie — `rvm`; jednolity green screen — `magick` (chroma key).

## Polecenia i opcje

| Wywołanie | Działanie |
|---|---|
| `rembg i WE WY` | jeden plik |
| `rembg p KATALOG_WE KATALOG_WY` | cały katalog, model wczytany raz |
| `rembg b`, `rembg s` | strumień bajtów; serwer HTTP |
| `-m MODEL` | model (lista i porównanie: `references/wybor-modelu.md`) |
| `-om` | sama maska w skali szarości |
| `-bgc R G B A` | kolor tła zamiast przezroczystości |
| `-a` (`-af`, `-ab`, `-ae`), `-vm` | dopracowanie krawędzi: alpha matting z automatyczną trimapą, ViTMatte |
| `-ppm`, `-dc` | wygładzenie maski; usunięcie obwódki koloru starego tła |

## Przepisy

### Szybkie wycięcie i kontrola alfy

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
OMP_NUM_THREADS=4 nice -n 10 rembg i -m isnet-general-use foto.jpg wyciety.png 2>/dev/null
magick identify -format '%[channels] %wx%h\n' wyciety.png
magick wyciety.png -alpha extract -format 'obiekt %[fx:round(mean*100)]%% kadru\n' info:
# oczekiwane: srgba 4.0 320x480
# oczekiwane: obiekt 20% kadru
```

Na tym zdjęciu (mężczyzna na polu) sylwetka zajmuje 20% kadru. Wynik obejrzyj na kontrastowym
tle (`magick wyciety.png -background '#3366cc' -flatten kontrola.jpg`) — na białym błędy krawędzi
są niewidoczne.

### Maska i kolor tła

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
OMP_NUM_THREADS=4 nice -n 10 rembg i -m isnet-general-use -om foto.jpg maska.png 2>/dev/null
magick identify -format '%[type]\n' maska.png
OMP_NUM_THREADS=4 nice -n 10 rembg i -m isnet-general-use -bgc 255 255 255 255 foto.jpg biale.png 2>/dev/null
magick biale.png -format 'naroznik %[fx:p{2,2}.r]\n' info:
# oczekiwane: Grayscale
# oczekiwane: naroznik 1
```

Maska trafia jako warstwa do GIMP, Kirty, Blendera albo jako trimapa dla `pymatting`.

### Wsad katalogu

```bash przepis
# limit: 300
mkdir we wy
for n in a b c; do magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 256x we/$n.jpg; done
OMP_NUM_THREADS=4 nice -n 10 rembg p -m u2netp we wy 2>/dev/null
find wy -name '*.png' | sort
# oczekiwane: wy/a.png
# oczekiwane: wy/c.png
```

`rembg p` wczytuje model raz na przebieg — szybciej niż pętla `rembg i`. Na współdzielonym serwerze
ogranicz wątki i dodaj `nice -n 10`; dla setek zdjęć wysokiej rozdzielczości dziel wsad na partie.

### Model domyślny i nazwy modeli

```bash przepis
grep -o '"-m", "[a-z-]*"' /danaco-nexus/danaco-programs/bin/rembg
find /danaco-nexus/danaco-programs/modele/rembg/models -mindepth 1 -maxdepth 1 -printf '%f\n' | sort | tr '\n' ' '; echo
rembg i -m nieistnieje x.jpg y.png 2>&1 | grep -o 'is not one of' || true
# oczekiwane: "-m", "bria-rmbg"
# oczekiwane: isnet-general-use
# oczekiwane: is not one of
```

Model spoza katalogu na dysku (np. `birefnet-hrsod`) CLI przyjmie, ale próba pobrania zakończy się
`PermissionError`. Model domyślny zajmuje około 9,4 GB RAM i wczytuje się raz na wywołanie — do podglądów
używaj `-m isnet-general-use`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| bardzo długi czas i 9–10 GB RAM | domyślny `bria-rmbg` (albo `birefnet-general`) | do prób `-m isnet-general-use`; wiele plików jednym `rembg p` |
| `Failed to persist telemetry device ID` na stderr | ostrzeżenie onnxruntime | nieszkodliwe; oceniaj kod wyjścia |
| `PermissionError … Pooch could not create data` | model spoza dysku | wybierz model z `modele/rembg/models` |
| naturalny cień na stole zniknął | usuwany razem z tłem | cień dodaj w `magick` (`references/zdjecia-produktowe.md`) |
| `-a` nie poprawił złego wycięcia | matting poprawia tylko krawędzie | zmień model |
| plik `:memory:.ses` w katalogu roboczym | ślad sesji onnxruntime | usuń przy sprzątaniu |

## Pliki paczki

- `references/wybor-modelu.md` — czytaj, gdy wynik domyślnego modelu jest zły, liczy się czas wsadu,
  albo zlecenie dotyczy portretów lub szkła.
- `references/zdjecia-produktowe.md` — czytaj przy zdjęciach do sklepu (białe tło, cień, kwadrat
  1000×1000), składaniu wycinka na nowym tle i kontroli krawędzi.

## Powiązane programy

`python-rembg`, `pymatting`, `transparent-background`, `sam3`, `rvm`, `iopaint`, `magick`, `vips`,
`realesrgan`, `oxipng`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rembg` · danaco-id-0991 · plik `SKILL.md`
