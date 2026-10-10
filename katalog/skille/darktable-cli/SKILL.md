---
name: darktable-cli
description: "Wywołuje zdjęcia RAW (NEF, CR2, CR3, ARW, RAF, ORF, RW2, DNG) i inne obrazy bez okna silnikiem darktable 5.6.1: odtwarza edycję z pliku XMP albo stylu, wybiera potok (scene-referred sigmoid, display-referred, none), skaluje, zapisuje JPEG, PNG, TIFF 16-bit, WebP, AVIF z profilem ICC (sRGB, Adobe RGB, Display P3) i obsługuje wsad całego katalogu. Używaj zawsze, gdy pada „wywołaj RAW-y z sesji”, „zdjęcia z aparatu do JPEG na stronę”, „seria RAW pod druk w Adobe RGB”, „nałóż jeden wygląd na całą sesję”, „dlaczego RAW wyszedł prześwietlony”. Wsad z tekstowym profilem .pp3 robi rawtherapee-cli, zwykłe JPEG i PNG bez korekty koloru skaluje vips albo magick, a sesję z oknem dla agenta prowadzi darktable-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0957
  program: darktable-cli
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "5.6.1"
---

# darktable-cli

Silnik darktable bez interfejsu: wczytuje RAW albo zwykły obraz, odtwarza historię edycji (domyślną,
z XMP albo ze stylu), renderuje i zapisuje wynik. Plik źródłowy nigdy nie jest zmieniany. Wszystko,
co w oknie robi się suwakiem, tu robi się wyborem potoku (`--conf`), stylem (`--style`) albo gotowym XMP.

## Kiedy `darktable-cli`, a kiedy inny program

| Sytuacja | Wybór |
|---|---|
| seria RAW do JPEG, WebP, AVIF na stronę albo do TIFF pod druk | `darktable-cli` |
| jeden wygląd na setki zdjęć, edycja z XMP od fotografa | `darktable-cli` (`--style`, XMP) |
| wsad z każdą wartością wpisaną tekstem (`.pp3`) | `rawtherapee-cli` |
| JPEG i PNG bez korekty koloru | `vips`, `magick` |
| fuzja ekspozycji, stos ostrości | `enfuse` po wywołaniu klatek tutaj |
| oceny, tagi, biblioteka w żywej sesji | `darktable-mcp` z `darktable` na wirtualnym ekranie |
| kompresja gotowych plików pod budżet bajtów | `jpegoptim`, `cwebp`, `avifenc` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `darktable-cli` → `grafika/darktable/program/app/usr/bin/darktable-cli` (AppImage rozpakowany) |
| wersja | `darktable-cli --version` → `darktable 5.6.1` |
| wzorzec | `darktable-cli WEJŚCIE [PLIK.xmp] WYJŚCIE [opcje] --core --configdir KATALOG [--conf klucz=wartość]` |
| konfiguracja | bez `--configdir` baza trafia do `~/.config/darktable` — na tym serwerze zawsze własny katalog w `$TMPDIR` albo w projekcie |
| style | pierwsze uruchomienie z nowym katalogiem importuje do `data.db` 534 style z wydania |
| czas | DNG 640×426: około 1–5 s (start silnika); RAW 24 Mpx: około 2–4 s; ustaw `OMP_NUM_THREADS=4` |

`--core` stoi po opcjach darktable-cli; wszystko za nim idzie do silnika (`--configdir`, `--conf`, `-d pipe`).

## Potok i jasność

darktable 5.x domyślnie używa potoku `scene-referred (sigmoid)`: moduł `exposure` podnosi ekspozycję
o +0,7 EV i dodatkowo kompensuje korektę ekspozycji zapisaną w EXIF, potem `sigmoid` mapuje tony.

| `--conf plugins/darkroom/workflow=…` | Średnia jasność próbki (źródło 133) | Kiedy |
|---|---|---|
| `scene-referred (sigmoid)` (domyślnie) | 169 | zdjęcia naświetlone normalnie |
| `display-referred (legacy)` | 176 | wygląd jak JPEG z aparatu |
| `none` | 133 | materiał do dalszej gradacji |

Ustawienie z `--conf` działa tylko w danym wywołaniu (następne bez `--conf` wróciło do 169).
Przed serią odczytaj `exiftool -s -ExposureCompensation sesja/*`: fotograf chroniący światła
(−1…−3 EV) dostanie z potoku domyślnego jasne, wyblakłe zdjęcia — wtedy `display-referred` albo
styl z ujemnym EV (`scripts/styl-ekspozycji.py`).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `--width N`, `--height N` | maksymalne wymiary z zachowaniem proporcji |
| `--out-ext jpg\|png\|tif\|webp\|avif\|jxl\|exr` | format niezależnie od nazwy |
| `--style "PEŁNA NAZWA"`, `--style-overwrite` | styl z `data.db`; bez `-overwrite` dopisywany do historii |
| `--icc-type SRGB\|ADOBERGB\|DISPLAY_P3\|…`, `--icc-file`, `--icc-intent` | profil wyjścia |
| `--apply-custom-presets 0` | bez własnych presetów z bazy |
| `--core --conf plugins/imageio/format/jpeg/quality=N` | jakość JPEG (domyślnie 95) |
| `--core --conf plugins/imageio/format/tiff/bpp=16` | TIFF 16-bit (domyślnie 8) |
| `--core -d pipe` | lista modułów potoku — diagnostyka |

## Zasady

1. **Jeden `--configdir` na proces.** Drugi proces z tym samym katalogiem kończy się
   `ERROR: can't acquire database lock, aborting.` i kodem 1, bez pliku.
2. **Istniejący plik nie jest nadpisywany** — powstaje `nazwa_01.jpg`. Pisz do pustego katalogu.
3. **Nazwa stylu to pełna nazwa z bazy**, np. `_l10n_darktable|_l10n_examples|_l10n_colors|_l10n_faded`;
   samo `faded` daje kod 1 i komunikat `please check that you have imported this style`.
   Listę zwraca `sqlite3`/Python na `KATALOG/data.db` (przepis 3).
4. **Style aparatów** (`…|_l10n_camera styles|…`) mają własne `exposure` i mapper tonów — podawaj je
   z `--style-overwrite`, inaczej obraz wychodzi prawie biały.
5. **Wynik nie ma EXIF** (marka, model, data). Gdy potrzebne, skopiuj wybrane pola
   `exiftool -tagsFromFile zrodlo.nef -Make -Model -DateTimeOriginal wynik.jpg`, GPS świadomie pomiń.
6. **Katalog wyjściowy musi istnieć**; nieistniejąca nazwa staje się wzorcem pliku
   (`nazwa_0001.jpg`, `nazwa_0002.jpg`). Zmienne wzorca (`$(FILE_NAME)`, `$(SEQUENCE)`) w apostrofach.
7. **Kontroluj kod i wiersz `exported to`** — to jedyne potwierdzenie zapisu.

## Przepisy

Przepisy tworzą plik DNG z próbnego zdjęcia skryptem `scripts/dng-z-obrazu.py` (mozaika Bayera
RGGB, 16 bit, znaczniki koloru), bo zasoby serwera nie zawierają plików RAW.

### 1. Pierwszy eksport z własną konfiguracją

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng
mkdir -p konf
OMP_NUM_THREADS=4 nice -n 10 darktable-cli zdjecie.dng wynik.jpg --core --configdir "$PWD/konf" 2>&1 | grep -o 'exported to.*'
magick identify -format '%m %wx%h jasnosc=%[fx:round(mean*255)]\n' wynik.jpg
# oczekiwane: DNG 640x426 RGGB 16 bit
# oczekiwane: exported to `wynik.jpg'
# oczekiwane: JPEG 640x426
# limit: 300
```

### 2. Wybór potoku dla serii

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng >/dev/null
mkdir -p konf
for potok in 'scene-referred (sigmoid)' 'display-referred (legacy)' 'none'; do
  OMP_NUM_THREADS=4 darktable-cli zdjecie.dng "w-${potok%% *}.jpg" --core --configdir "$PWD/konf" \
    --conf "plugins/darkroom/workflow=$potok" >/dev/null 2>&1
  echo "$potok: $(magick "w-${potok%% *}.jpg" -colorspace Gray -format '%[fx:round(mean*255)]' info:)"
done
# oczekiwane: scene-referred (sigmoid): 169
# oczekiwane: none: 133
# limit: 400
```

### 3. Styl z wydania i błąd skróconej nazwy

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng >/dev/null
mkdir -p konf
OMP_NUM_THREADS=4 darktable-cli zdjecie.dng zwykly.jpg --core --configdir "$PWD/konf" >/dev/null 2>&1
python3 -c "import sqlite3; print(sqlite3.connect('konf/data.db').execute(\"select name from styles where name like '%faded'\").fetchone()[0])"
OMP_NUM_THREADS=4 darktable-cli zdjecie.dng faded.jpg --style '_l10n_darktable|_l10n_examples|_l10n_colors|_l10n_faded' \
  --core --configdir "$PWD/konf" >/dev/null 2>&1
darktable-cli zdjecie.dng zle.jpg --style faded --core --configdir "$PWD/konf" >/dev/null 2>&1 || echo "skrocona nazwa: kod=$?"
for f in zwykly faded; do echo "$f nasycenie=$(magick $f.jpg -colorspace HSL -channel G -separate -format '%[fx:round(mean*100)]' info:)"; done
# oczekiwane: _l10n_darktable|_l10n_examples|_l10n_colors|_l10n_faded
# oczekiwane: skrocona nazwa: kod=1
# oczekiwane: faded nasycenie=22
# limit: 400
```

### 4. Korekta ekspozycji bez okna: własny styl

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng >/dev/null
mkdir -p konf
OMP_NUM_THREADS=4 darktable-cli zdjecie.dng przed.jpg --core --configdir "$PWD/konf" >/dev/null 2>&1
python3 -I "$SKILL_DIR/scripts/styl-ekspozycji.py" "$PWD/konf" -1.5
OMP_NUM_THREADS=4 darktable-cli zdjecie.dng po.jpg --style "ekspozycja -1.50 EV" --core --configdir "$PWD/konf" >/dev/null 2>&1
for f in przed po; do echo "$f $(magick $f.jpg -colorspace Gray -format '%[fx:round(mean*255)]' info:)"; done
# oczekiwane: ekspozycja -1.50 EV
# oczekiwane: przed 169
# oczekiwane: po 101
# limit: 400
```

Styl dokłada drugą instancję `exposure`, więc EV działa względem wyniku domyślnego. Do serii
z różną korektą przygotuj kilka stylów i przydziel je według `ExposureCompensation`.

### 5. Druk w Adobe RGB, wsad na stronę i blokada bazy

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
mkdir -p konf sesja web
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/a.dng >/dev/null
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/b.dng --ev -2 >/dev/null
export OMP_NUM_THREADS=4
darktable-cli sesja/a.dng druk.tif --icc-type ADOBERGB --core --configdir "$PWD/konf" --conf plugins/imageio/format/tiff/bpp=16 >/dev/null 2>&1
exiftool -s3 -ProfileDescription -BitsPerSample druk.tif
darktable-cli sesja 'web/$(FILE_NAME)-web' --width 320 --out-ext webp --core --configdir "$PWD/konf" 2>&1 | grep -c 'exported to'
darktable-cli sesja/a.dng r1.jpg --core --configdir "$PWD/konf" >/dev/null 2>&1 &
sleep 0.3; darktable-cli sesja/a.dng r2.jpg --core --configdir "$PWD/konf" 2>&1 | grep -o "can't acquire database lock" || true
wait
# oczekiwane: Adobe RGB (compatible)
# oczekiwane: 16 16 16
# oczekiwane: 2
# limit: 400
```

Ostatnia kontrola zależy od tego, czy pierwszy proces jeszcze trzyma bazę; wsad równoległy
prowadź na osobnych `--configdir` albo jednym procesem na cały katalog.

## Pliki paczki

- `scripts/dng-z-obrazu.py` — próbny DNG z obrazu PPM (`--ev` przesuwa ekspozycję); do przepisów
  i testów potoku bez prawdziwego pliku RAW.
- `scripts/styl-ekspozycji.py` — styl z korektą EV wpisany do `data.db`; sięgnij po niego, gdy seria
  wymaga rozjaśnienia albo przyciemnienia bez okna.

## Powiązane programy

`darktable` (okno na wirtualnym ekranie), `darktable-mcp` (agent i biblioteka), `rawtherapee-cli`
(profil `.pp3`), `exiftool` (korekta EV przed, metadane po), `enfuse` (fuzja klatek), `vips`,
`magick` (kontrola jasności, skalowanie), `cwebp`, `avifenc`, `jpegoptim` (kompresja na stronę).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `darktable-cli` · danaco-id-0957 · plik `SKILL.md`
