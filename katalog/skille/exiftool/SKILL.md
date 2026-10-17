---
name: exiftool
description: "Odczytuje, zapisuje i usuwa metadane EXIF, IPTC, XMP, GPS i ICC w zdjęciach (także RAW), PDF, MP4, MOV i plikach audio (ExifTool 13.50): autor, prawa, opis, słowa kluczowe, daty, geolokalizacja, miniatura, sidecar XMP, wyjście JSON i CSV. Używaj zawsze, gdy zlecenie brzmi: wyczyść metadane przed publikacją, usuń lokalizację GPS, dopisz autora lub prawa autorskie, przemianuj zdjęcia według daty wykonania, przesuń daty o strefę czasową, skopiuj metadane z pliku na plik, sprawdź, skąd pochodzi plik klienta. Przy tysiącach samych JPEG szybszy jest exiv2, ale tylko exiftool zapisze HEIC, PDF i wideo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0964"
  program: "exiftool"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "13.50"
---

# exiftool

Uniwersalny czytnik i edytor metadanych: obsługuje kilkaset formatów (JPEG, PNG, TIFF, WebP, HEIC,
RAW aparatów, PDF, MP4, MOV, WAV, MP3) i wszystkie popularne standardy (EXIF, IPTC, XMP, GPS, dane
producenta, ICC). Nie zmienia pikseli — przepisuje wyłącznie metadane, więc nadaje się na ostatni
krok przed publikacją albo do audytu pliku od klienta.

## Kiedy `exiftool`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| prywatność przed publikacją: GPS, numer seryjny, miniatura sprzed kadrowania | `exiftool '-gps*='` albo `-all=` |
| metadane PDF, MP4, MOV, HEIC, AVIF | `exiftool` (exiv2 nie zapisze HEIC ani wideo) |
| tysiące JPEG, jeden tag naraz, liczy się czas | `exiv2` (100 plików: 0,1 s wobec 1,5 s) |
| kodek, bitrate, liczba klatek wideo | `ffprobe` — exiftool czyta kontener, nie strumień |
| metadane dokumentów biurowych przed wysyłką | `mat2` |
| podpisany manifest pochodzenia (Content Credentials) | `c2patool` |
| zmiana rozmiaru, kadru, formatu | `magick`, `vips` — potem exiftool |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `exiftool` → `/usr/bin/exiftool` (pakiet systemowy, Perl; w `bin/` dowiązanie) |
| wersja | 13.50 (`exiftool -ver`) |
| tryb | CPU, bez okna, bez sieci |
| zachowanie domyślne | zapis tworzy kopię `plik.jpg_original` obok pliku |

```bash
exiftool [OPCJE] [-TAG...] [-TAG=WARTOŚĆ...] PLIK|KATALOG...
exiftool -G1 -s -a plik.jpg          # wszystko, z grupą i krótką nazwą tagu
```

Pomoc `exiftool -h` jest szczątkowa; pełny opis opcji daje `perldoc exiftool` albo `man exiftool`.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-TAG`, `-GRUPA:TAG` | odczyt tagu (`-Artist`, `-XMP-dc:Creator`) |
| `-TAG=WART`, `-TAG=` | zapis, usunięcie jednego tagu; `+=`, `-=` dla list i przesunięć dat |
| `-all=` | usuwa wszystkie metadane, także ICC i orientację |
| `'-gps*='` | usuwa każdy tag o nazwie zaczynającej się od GPS we wszystkich grupach (EXIF i XMP) |
| `-overwrite_original` | zapis w miejscu bez kopii `_original` |
| `-o PLIK`, `-o KAT/%f.%e` | wynik do nowego pliku, oryginał nietknięty |
| `-G1 -s -a` | grupa szczegółowa, krótkie nazwy, także duplikaty — nazwy do zapisu bierz stąd |
| `-j`, `-csv`, `-X`, `-p SZABLON` | wyjście JSON, CSV, RDF/XML, własny format |
| `-r`, `-ext jpg`, `-if 'WARUNEK'` | rekurencja, filtr rozszerzeń, warunek Perla (`$ISO > 800`) |
| `-TagsFromFile ŹRÓDŁO` | kopia tagów z innego pliku (`@` = ten sam plik) |
| `'-FileName<TAG' -d FORMAT` | zmiana nazwy pliku według tagu daty |
| `-b` | surowe dane binarne (miniatura, profil ICC, podgląd z RAW) |
| `-@ PLIK`, `-stay_open True` | argumenty z pliku, tryb serwera dla ogromnych wsadów |

## Zasady i pułapki

1. **Zawsze `-overwrite_original` albo `-o`** we wsadach — bez nich każdy plik zostawia kopię
   `_original`, co podwaja zajętość katalogu i myli dalsze skrypty.
2. **`-gps:all=` nie usuwa GPS z XMP.** Sprawdzone 2026-10-10: po `-gps:all=` w pliku został
   `[XMP-exif] GPS Latitude`. Grupa `gps` to tylko blok EXIF GPS; pewne usunięcie lokalizacji daje
   `'-gps*='` (wszystkie grupy) — kontrola `exiftool -a -G1 plik | grep -ci gps` musi dać 0.
3. **`-all=` usuwa też profil ICC i orientację** — zdjęcie w Display P3 wyblaknie, a portret obróci
   się na bok. Zachowaj je: `-all= -tagsfromfile @ -icc_profile -orientation`.
4. **Polskie znaki zapisuj do XMP** (`-XMP-dc:Creator`, `-XMP-dc:Description`), bo pola EXIF są
   formalnie ASCII i inne programy pokażą „krzaki”.
5. **Jedno wywołanie na cały wsad.** Każde wywołanie to start interpretera Perla: 100 plików jednym
   poleceniem 1,5 s, pętlą po pliku 62 s (pomiar 2026-10-10 przy obciążonym serwerze).
6. Zapis przepisuje cały plik — dla wideo > 2 GB dodaj `-api LargeFileSupport=1` i miejsce na kopię.
7. `Warning: ... doesn't exist or isn't writable` oznacza złą nazwę tagu lub grupy — nazwę weź z
   `-G1 -s`, nie z pamięci.
8. Przesunięcie dat: `-AllDates+='0:0:0 2:0:0'` (rok:mies:dzień godz:min:sek). `=` nadpisałby datę.

## Przepisy

Przepisy kopiują zdjęcie z zasobów serwera (640×853, bez EXIF) i same dopisują metadane.

### 1. Pełne usunięcie lokalizacji (EXIF i XMP) przed publikacją

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg foto.jpg
exiftool -q -overwrite_original -GPSLatitude=52.23 -GPSLatitudeRef=N -GPSLongitude=21.01 -GPSLongitudeRef=E -XMP-exif:GPSLatitude=52.23 -Artist="Jan Kowalski" foto.jpg
exiftool -q -overwrite_original -gps:all= foto.jpg
echo "po -gps:all= zostalo: $(exiftool -a -G1 foto.jpg | grep -ci gps)"
exiftool -q -overwrite_original '-gps*=' foto.jpg
echo "po -gps*= zostalo: $(exiftool -a -G1 foto.jpg | grep -ci gps || true)"
exiftool -s3 -Artist foto.jpg
# oczekiwane: po -gps*= zostalo: 0
# oczekiwane: Jan Kowalski
```

Pierwsza kontrola pokaże 2 (pozostałości w XMP), druga 0; autor zostaje.

### 2. Autor, prawa i opis z polskimi znakami, bez kopii `_original`

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--6JlGcHl-w.jpg foto.jpg
exiftool -q -overwrite_original -Artist="Studio Danaco" -Copyright="(c) 2026 Danaco" \
  -XMP-dc:Creator="Zofia Łęcka" -XMP-dc:Rights="© 2026 Danaco" -XMP-dc:Description="Żółta łódź" foto.jpg
exiftool -s -Artist -Creator -Description foto.jpg
ls
# oczekiwane: Zofia Łęcka
# oczekiwane: Żółta łódź
```

`ls` wypisze tylko `foto.jpg` — bez kopii.

### 3. Zmiana nazw według daty wykonania i korekta strefy czasowej

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Jy_8mvs4E.jpg a.jpg
exiftool -q -overwrite_original -DateTimeOriginal="2026:09:29 14:30:00" -CreateDate="2026:09:29 14:30:00" a.jpg
exiftool -q -overwrite_original -AllDates+='0:0:0 2:0:0' a.jpg
exiftool '-FileName<DateTimeOriginal' -d '%Y%m%d_%H%M%S.%%e' a.jpg
ls
# oczekiwane: 20260929_163000.jpg
```

`%%e` zachowuje rozszerzenie; z `-r KATALOG` działa na całej sesji. Plik bez `DateTimeOriginal`
zostaje z dotychczasową nazwą (komunikat `Warning: No writable tags set`).

### 4. Wsad katalogu, JSON do dalszej obróbki i kontrola „żaden plik nie ma GPS”

```bash przepis
mkdir wsad
for f in --2IBUMom1I --6JlGcHl-w --SDX4KWIbA; do cp "/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/$f.jpg" wsad/; done
exiftool -q -overwrite_original -GPSLatitude=50.06 -GPSLatitudeRef=N wsad/--6JlGcHl-w.jpg
exiftool -q -overwrite_original -r -ext jpg -Copyright="(c) 2026 Danaco" wsad
exiftool -j -Copyright wsad/--SDX4KWIbA.jpg | jq -r '.[0].Copyright'
echo "z GPS: $(exiftool -q -r -if '$gpslatitude' -p '$filename' wsad)"
exiftool -q -overwrite_original -r '-gps*=' wsad
echo "z GPS po czyszczeniu: [$(exiftool -q -r -if '$gpslatitude' -p '$filename' wsad || true)]"
# oczekiwane: (c) 2026 Danaco
# oczekiwane: z GPS: --6JlGcHl-w.jpg
# oczekiwane: z GPS po czyszczeniu: []
```

`-if` z `-p '$filename'` to kontrola prywatności: pusta lista znaczy, że żaden plik nie wynosi
lokalizacji. Gdy żaden plik nie spełnia warunku, exiftool kończy się kodem 1 — stąd `|| true`.

### 5. Czyszczenie do nowych plików z zachowaniem profilu ICC

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg foto.jpg
exiftool -q -overwrite_original -Artist=X -Model="EOS 550D" -SerialNumber=12345 foto.jpg
mkdir czyste
exiftool -q -all= -tagsfromfile @ -icc_profile -o czyste/%f.%e foto.jpg
exiftool -s -Model -SerialNumber -ProfileDescription czyste/foto.jpg
exiftool -s3 -Model foto.jpg
# oczekiwane: ProfileDescription
# oczekiwane: EOS 550D
```

W `czyste/` zostaje tylko profil barw; oryginał zachowuje model aparatu.

### 6. Metadane PDF i sidecar XMP dla pliku, którego nie wolno zmieniać

```bash przepis
magick -size 400x200 xc:white raport.pdf
exiftool -q -overwrite_original -Title="Raport kwartalny" -Author="Danaco" raport.pdf
exiftool -s -Title -Author raport.pdf
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Tn3E5ZtfQ.jpg zdj.jpg
exiftool -q -overwrite_original -Artist="Jan Nowak" -Model="X-T20" zdj.jpg
exiftool -q -o zdj.xmp zdj.jpg
exiftool -s -Artist -Model zdj.xmp
# oczekiwane: Raport kwartalny
# oczekiwane: X-T20
```

Sidecar `.xmp` (dla RAW: `zdjecie.nef.xmp` albo `zdjecie.xmp` — zależnie od programu) przechowuje
opis obok pliku źródłowego, który ma zostać bajtowo nietknięty.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (obciążenie ok. 110): 100 JPEG 640 px, zapis dwóch tagów jednym
wywołaniem — 1,5 s; ten sam wsad pętlą po pliku — 62 s; `exiv2` — 0,1 s. Przy dziesiątkach tysięcy
plików używaj `-stay_open True -@ -` (jeden proces czyta polecenia z potoku) albo `exiv2`.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym pliku.

## Powiązane programy

`exiv2` (szybki wsad JPEG, TIFF, RAW), `c2patool` (podpisane manifesty pochodzenia — `exiftool`
zachowuje je przy edycji zwykłych tagów, `magick` je usuwa), `mat2` (dokumenty biurowe), `ffprobe`
(analiza strumieni wideo), `jq` (obróbka `-j`), `magick`, `vips` (piksele).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `exiftool` · danaco-id-0964 · plik `SKILL.md`
