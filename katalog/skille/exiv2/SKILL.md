---
name: exiv2
description: "Odczytuje, zapisuje i usuwa metadane Exif, IPTC i XMP zdjęć JPEG, PNG, TIFF, WebP, DNG i RAW aparatów (exiv2 0.28.8, C++), szybko na tysiącach plików: prawa autorskie i autor w serii, usunięcie lokalizacji GPS, przesunięcie dat, zmiana nazw według daty, wyciągnięcie sidecara XMP, miniatury i podglądu JPEG z RAW. Używaj zawsze, gdy zlecenie dotyczy metadanych dużej serii zdjęć i liczy się czas albo gdy trzeba wyciągnąć podgląd z pliku RAW. Do HEIC, AVIF, PDF i wideo użyj exiftool, bo exiv2 ich nie zapisze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0965"
  program: "exiv2"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "0.28.8"
---

# exiv2

Biblioteka i narzędzie metadanych zdjęć napisane w C++. Robi mniej niż `exiftool`, ale na zwykłych
zdjęciach jest o rząd wielkości szybsza, bo nie uruchamia interpretera przy każdym pliku. Zapisuje
w miejscu, bez kopii, i nie dotyka pikseli.

## Kiedy `exiv2`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ten sam tag na setkach lub tysiącach JPEG, TIFF, PNG, WebP | `exiv2 -M` (100 plików: 0,1 s) |
| podgląd JPEG albo TIFF osadzony w RAW i DNG | `exiv2 -ep N` |
| zapis do HEIC, AVIF, PDF, MP4, MOV | `exiftool` — exiv2 kończy się `Writing to BMFF images is not supported` |
| warunki, przemianowanie z dowolnym szablonem, JSON | `exiftool` |
| podpisany manifest pochodzenia | `c2patool` |
| metadane dokumentów biurowych | `mat2` |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `exiv2` → nakładka `/danaco-nexus/danaco-programs/bin/exiv2` (pakiet Ubuntu w `grafika/exiv2/program`, własne `LD_LIBRARY_PATH`) |
| wersja | 0.28.8 (`exiv2 -V`) |
| tryb | CPU, bez okna; zapis w miejscu bez kopii zapasowej |

```bash
exiv2 [opcje] [akcja] PLIK...
exiv2 -pa zdjecie.jpg                     # wszystkie tagi Exif, IPTC, XMP
exiv2 -M"set Exif.Image.Artist Studio" *.jpg
```

Akcja domyślna to `print` (podsumowanie). Akcje: `pr` (wydruk), `mo` (zmiana, z `-M`/`-m`),
`rm` (usuwanie, z `-d`), `ex` i `in` (wyciągnięcie, wstawienie), `mv` (zmiana nazwy), `ad` (przesunięcie
dat). Klucze tagów mają postać `Rodzina.Grupa.Nazwa` (`Exif.Image.Copyright`, `Xmp.dc.rights`,
`Iptc.Application2.Byline`).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-pa`, `-pe`, `-pi`, `-px`, `-pS`, `-pp`, `-pC` | wydruk: wszystkie, Exif, IPTC, XMP, struktura pliku, lista podglądów, profil ICC |
| `-Pk`, `-Pv`, `-K KLUCZ`, `-g WZORZEC` | same klucze, same wartości, jeden klucz, filtr (`/i` bez wielkości liter) |
| `-M"set KLUCZ WARTOŚĆ"`, `-M"del KLUCZ"` | zmiana i usunięcie tagu (wielokrotnie w jednym wywołaniu) |
| `-m PLIK` | polecenia `set`, `add`, `del` z pliku, po jednym w wierszu |
| `-d a\|e\|i\|x\|c\|C\|t` | z akcją `rm`: wszystko (bez ICC), Exif, IPTC, XMP, komentarz, ICC, miniatura |
| `-e X`, `-e pN`, `-e t`, `-e C` | z akcją `ex`: sidecar `.xmp`, podgląd nr N, miniatura, profil ICC |
| `-a ±HH:MM`, `-Y`, `-O`, `-D` | z akcją `ad`: przesunięcie godzin, lat, miesięcy, dni |
| `-r FORMAT`, `-t`, `-k` | z akcją `mv`: szablon strftime nazwy, czas pliku z EXIF, zachowanie czasu pliku |
| `-f`, `-F`, `-q` | bez pytań przy nadpisaniu i zmianie nazwy, bez ostrzeżeń |

## Zasady i pułapki

1. **Zapis jest w miejscu i bez kopii.** Pracuj na kopii oryginałów klienta — błędne `-M` albo `-da`
   na jedynym egzemplarzu jest nieodwracalne.
2. **Ta sama informacja żyje w trzech rodzinach.** Prawa autorskie wpisuj do `Exif.Image.Copyright`,
   `Iptc.Application2.Copyright` i `Xmp.dc.rights`, autora do `Exif.Image.Artist`,
   `Iptc.Application2.Byline` i `Xmp.dc.creator` — różne programy czytają różne rodziny.
3. **GPS bywa także w XMP** (`Xmp.exif.GPSLatitude`). `-d e` nie przyjmuje filtra, a usunięcie tylko
   `Exif.GPSInfo.*` zostawia lokalizację. Usuń wszystkie klucze pasujące do `GPS` (przepis 2) i sprawdź
   niezależnie: `exiftool -a -G1 plik | grep -ci gps` = 0.
4. **`-da` nie usuwa profilu ICC** (sprawdzone 2026-10-10: segment `APP2` został) — i tak ma być, bo
   zdjęcie w szerokiej gamie bez profilu wyblaknie. Profil usuwa dopiero `-dC`.
5. **Miniatura Exif** (`IFD1`) bywa obrazem sprzed kadrowania. Przed publikacją wrażliwych zdjęć: `-dt`.
6. Argumenty `-M` budowane w napisie łamią się na spacjach (`Error parsing -M option`) — dłuższe listy
   zapisuj do pliku poleceń `-m`.
7. Klucz spoza schematu nie zostanie zapisany; poprawne nazwy daje `exiv2 -pa` na pliku wzorcowym.
8. Wyciąganie (`ex`) do istniejącego pliku bez `-f` pyta o zgodę, a bez terminala kończy się
   wyjątkiem `basic_string::at` — w skryptach zawsze `-f`.
9. `exiv2 -pa` na pliku bez metadanych nic nie wypisuje i kończy się kodem 0 — to nie błąd.

## Przepisy

Przepisy kopiują zdjęcie z zasobów serwera (640×853, bez EXIF) i same dopisują metadane.

### 1. Prawa autorskie w trzech rodzinach na całej serii

```bash przepis
for f in --2IBUMom1I --6JlGcHl-w --SDX4KWIbA; do cp "/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/$f.jpg" "z$f.jpg"; done
exiv2 -M"set Exif.Image.Copyright (c) 2026 Danaco" -M"set Exif.Image.Artist Studio Danaco" \
  -M"set Iptc.Application2.Copyright (c) 2026 Danaco" -M"set Xmp.dc.rights © 2026 Danaco" z*.jpg
exiv2 -pa z--SDX4KWIbA.jpg | grep -E 'Copyright|rights'
exiftool -s3 -XMP-dc:Rights z--2IBUMom1I.jpg
# oczekiwane: Iptc.Application2.Copyright
# oczekiwane: © 2026 Danaco
```

### 2. Usunięcie lokalizacji z Exif i XMP, z kontrolą niezależnym programem

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg a.jpg
exiv2 -M"set Exif.Photo.DateTimeOriginal 2026:09:29 14:30:00" -M"set Exif.GPSInfo.GPSLatitudeRef N" \
  -M"set Exif.GPSInfo.GPSLatitude 52/1 13/1 0/1" -M"set Xmp.exif.GPSLatitude 52,13.5N" a.jpg
exiv2 -Pk -g GPS a.jpg | sed 's/ *$//; s/^/del /' > usun-gps.txt
cat usun-gps.txt
exiv2 -m usun-gps.txt a.jpg
echo "tagi GPS wedlug exiftool: $(exiftool -a -G1 a.jpg | grep -ci gps || true)"
exiv2 -K Exif.Photo.DateTimeOriginal -Pv a.jpg
# oczekiwane: del Xmp.exif.GPSLatitude
# oczekiwane: tagi GPS wedlug exiftool: 0
# oczekiwane: 2026:09:29 14:30:00
```

Data wykonania zostaje — usuwane są tylko klucze z `GPS` w nazwie. Na całym katalogu powtórz dwa
ostatnie polecenia w pętli po plikach (każdy plik ma inną listę kluczy).

### 3. Przesunięcie godziny i zmiana nazwy według daty wykonania

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Jy_8mvs4E.jpg b.jpg
exiv2 -M"set Exif.Photo.DateTimeOriginal 2026:09:29 14:30:00" b.jpg
exiv2 -a +02:00 ad b.jpg
exiv2 -r 'sesja_%Y%m%d_%H%M%S' mv b.jpg
ls
# oczekiwane: sesja_20260929_163000.jpg
```

Zdjęcia bez `DateTimeOriginal` (zrzuty ekranu, pliki z komunikatorów) nie zmienią nazwy — sprawdź
wcześniej `exiv2 -K Exif.Photo.DateTimeOriginal -Pv *.jpg`.

### 4. Pełne czyszczenie przed publikacją z zachowaniem profilu ICC

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg c.jpg
exiv2 -M"set Exif.Image.Model EOS 550D" -M"set Exif.Photo.BodySerialNumber 12345" -M"set Xmp.dc.creator Jan" c.jpg
exiv2 -da c.jpg
echo "tagow po -da: $(exiv2 -pa c.jpg | wc -l)"
exiv2 -pS c.jpg | grep -c APP2
# oczekiwane: tagow po -da: 0
# oczekiwane: 1
```

Segment `APP2` to profil ICC — zostaje. Sam profil usunąłby `exiv2 -dC c.jpg`.

### 5. Miniatura, podgląd i sidecar XMP

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Tn3E5ZtfQ.jpg zdjecie.jpg
exiv2 -M"set Exif.Image.Artist Jan Nowak" zdjecie.jpg
magick zdjecie.jpg -resize 160x zdjecie-thumb.jpg
exiv2 -it in zdjecie.jpg
exiv2 -pp zdjecie.jpg
mkdir wyciete
exiv2 -f -ep1 -l wyciete ex zdjecie.jpg
exiv2 -f -eX -l wyciete ex zdjecie.jpg
ls wyciete
grep -o 'Jan Nowak' wyciete/zdjecie.xmp
# oczekiwane: Preview 1: image/jpeg, 160x
# oczekiwane: zdjecie-preview1.jpg
# oczekiwane: Jan Nowak
```

`-it` wstawia miniaturę z pliku `<nazwa>-thumb.jpg`, `-l` wskazuje katalog wyników. Bez `-f` program
pyta o nadpisanie istniejącego pliku, a bez terminala kończy się wyjątkiem `basic_string::at` —
w skryptach zawsze dawaj `-f`. W prawdziwym RAW (NEF, CR2, ARW, DNG) `-pp` wypisuje kilka podglądów;
największy (ostatni na liście) to zwykle pełnowymiarowy JPEG z aparatu — szybka selekcja bez
wywoływania RAW.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (obciążenie ok. 110): ustawienie jednego tagu na 100 JPEG — 0,1 s
(`exiftool` jednym wywołaniem 1,5 s). Czas rośnie liniowo z liczbą plików, pamięć pomijalna.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym pliku.

## Powiązane programy

`exiftool` (HEIC, PDF, wideo, warunki, JSON — i niezależna kontrola wyniku exiv2), `c2patool`
(manifesty pochodzenia), `mat2` (dokumenty biurowe), `darktable-cli`, `rawtherapee-cli` (wywołanie
RAW zamiast samego podglądu), `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `exiv2` · danaco-id-0965 · plik `SKILL.md`
