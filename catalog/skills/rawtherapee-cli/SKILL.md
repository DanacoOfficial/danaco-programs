---
name: rawtherapee-cli
description: "Wsadowe wywoływanie zdjęć RAW (NEF, CR2, CR3, ARW, RAF X-Trans, DNG) i korekta JPEG oraz TIFF bez okna programem RawTherapee 5.13, sterowane tekstowymi profilami .pp3: krzywa dopasowana do JPEG z aparatu, ekspozycja, balans bieli, odszumianie według ISO, korekcja obiektywu, wyostrzanie, zmiana rozmiaru, profil ICC, TIFF 16 bit. Używaj zawsze, gdy pada „wywołaj RAW-y”, „zdjęcia z aparatu wyglądają płasko albo ciemno”, „seria RAW na stronę albo do druku”, „profil pp3”, „wsad zdjęć z jednym wyglądem”. Skill uczy składania profili częściowych, kontroli jasności i świateł liczbami i pułapek: konfiguracja w HOME, ciche pomijanie istniejących plików, .tif zamiast .tiff. Style i edycja z XMP to darktable-cli, okno i podgląd rawtherapee, skalowanie gotowych JPEG vips."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0989
  program: rawtherapee-cli
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "5.13"
---

# rawtherapee-cli — wywoływanie RAW z profilem tekstowym

Wszystkie ustawienia RawTherapee są w tekstowym profilu `.pp3` — można go napisać ręcznie,
wygenerować skryptem i złożyć z kilku części. To przewaga nad darktable, którego parametry modułów
są binarne. Profil bazowy decyduje o wyglądzie: bez `-p` wynik jest neutralny, ciemniejszy i płaski.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rawtherapee-cli` → `/danaco-nexus/danaco-programs/graphics/rawtherapee/program/app/usr/bin/rawtherapee-cli` |
| wersja | `RawTherapee, version 5.13, command line.` |
| profile z wydania | `/danaco-nexus/danaco-programs/graphics/rawtherapee/program/app/usr/bin/profiles/` |
| konfiguracja | `$XDG_CONFIG_HOME/RawTherapee-AppImage/` — musi być zapisywalna, inaczej kod 254 |
| czas | DNG 0,3 Mpx 0,5 s; NEF 6 Mpx 0,7–1,5 s; RAF 24 Mpx 2,7–4,7 s, do 1,3 GB RAM |

```bash
export XDG_CONFIG_HOME=$TMPDIR/rt/konf XDG_CACHE_HOME=$TMPDIR/rt/cache OMP_NUM_THREADS=4
P=/danaco-nexus/danaco-programs/graphics/rawtherapee/program/app/usr/bin/profiles
```

| Zadanie | Program |
|---|---|
| seria RAW z jednym wyglądem, TIFF 16 bit do druku | `rawtherapee-cli` |
| podgląd w oknie, ręczne strojenie profilu | `rawtherapee` (xvfb) |
| style z biblioteki, edycja z XMP, oceny | `darktable-cli`, `darktable-mcp` |
| fuzja ekspozycji, stos ostrości | `enfuse` (po wywołaniu do TIFF 16 bit) |
| skalowanie i konwersja gotowych JPEG | `vips`, `sharp` |
| kompresja na stronę z pomiarem jakości | `avifenc`, `cwebp`, `jpegoptim` |

## Opcje

`rawtherapee-cli [-o PLIK|KATALOG | -O KATALOG] [-p profil.pp3 …] [-s|-S] [-j[1-100] -js1..3 | -t[z] | -n] [-b8|16|16f|32] [-Y] -c WEJŚCIE…`
— **`-c` zawsze na końcu**, za nim tylko pliki i katalogi.

| Opcja | Działanie |
|---|---|
| `-o` / `-O` | wyjście (katalog musi istnieć); `-O` zapisuje też pełny `.pp3` obok wyniku |
| `-p plik.pp3` | profil; kolejne `-p` nadpisują tylko podane klucze |
| `-s` / `-S` | profil obok wejścia (`zdjecie.nef.pp3`); `-S` pomija pliki bez niego |
| `-j[q]`, `-js1\|2\|3` | JPEG, jakość (domyślnie 92), próbkowanie chromy |
| `-t`, `-tz`, `-n` | TIFF, TIFF z deflate, PNG |
| `-b8\|16\|16f\|32` | głębia (16f i 32 tylko TIFF) |
| `-Y` | nadpisz istniejący plik — bez tego plik jest pomijany z kodem 0 |
| `-a` | także rozszerzenia spoza listy obsługiwanych |

Wybór profilu bazowego: *Auto-Matched Curve* (krzywa jak JPEG z aparatu) w wariancie według ISO —
pomiary i sekcje profilu w `references/profile-pp3.md`.

## Przepisy

Przepisy tworzą próbny DNG skryptem `scripts/dng-z-obrazu.py` (mozaika Bayera z obrazu PPM).

### Przepis 1. Wywołanie i ślad profilu

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache OMP_NUM_THREADS=4
P=/danaco-nexus/danaco-programs/graphics/rawtherapee/program/app/usr/bin/profiles
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng
mkdir dostawa
rawtherapee-cli -O dostawa -p "$P/Auto-Matched Curve - ISO Low.pp3" -j90 -Y -c zdjecie.dng > log.txt 2>&1
ls dostawa; vipsheader dostawa/zdjecie.jpg
# oczekiwane: DNG 640x426 RGGB 16 bit
# oczekiwane: zdjecie.jpg.pp3
# oczekiwane: dostawa/zdjecie.jpg: 632x418 uchar, 3 bands
```

`.pp3` z `-O` to pełny profil — dołącz go do dostawy, by powtórzyć wywołanie za rok. Wymiary są
o kilka pikseli mniejsze od matrycy (brzeg demozaikowania).

### Przepis 2. Profil częściowy na wierzchu i kontrola liczbami

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache OMP_NUM_THREADS=4
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng > /dev/null
printf '[Exposure]\nCompensation=-1\n' > ekspo.pp3
rawtherapee-cli -o zwykle.jpg -Y -c zdjecie.dng > /dev/null 2>&1
rawtherapee-cli -o ciemniej.jpg -p ekspo.pp3 -Y -c zdjecie.dng > /dev/null 2>&1
sh "$SKILL_DIR/scripts/kontrola.sh" zwykle.jpg ciemniej.jpg
# oczekiwane: zwykle.jpg jasnosc=131
# oczekiwane: ciemniej.jpg jasnosc=95
```

Drugi `-p` zmienia tylko podane klucze — reszta zostaje z pierwszego profilu. Kryteria dostawy:
jasność bliska podglądowi z aparatu (różnica ≤ ok. 10), prawie białych ≤ ok. 1% (poza białym tłem),
średnie R, G, B na neutralnej szarości bliskie sobie.

### Przepis 3. Na stronę: dłuższy bok w profilu

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache OMP_NUM_THREADS=4
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng > /dev/null
printf '[Resize]\nEnabled=true\nAppliesTo=Full image\nMethod=Lanczos\nDataSpecified=4\nLongEdge=300\nAllowUpscaling=false\n\n[PostResizeSharpening]\nEnabled=true\n' > web.pp3
rawtherapee-cli -o web.jpg -p web.pp3 -j82 -js2 -Y -c zdjecie.dng > /dev/null 2>&1
vipsheader web.jpg
# oczekiwane: web.jpg: 300x198
```

Rozmiaru nie ma wśród flag — tylko w `[Resize]`. `DataSpecified=4` (dłuższy bok) obsługuje kadry
pionowe i poziome naraz. AVIF i WebP: TIFF lub PNG z RawTherapee, potem `avifenc`, `cwebp`.

### Przepis 4. Druk: AdobeRGB, TIFF 16 bit, rozszerzenie `.tif`

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache OMP_NUM_THREADS=4
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng > /dev/null
printf '[Color Management]\nOutputProfile=RTv4_Medium\nOutputProfileIntent=Relative\n' > adobe.pp3
rawtherapee-cli -o druk.tiff -p adobe.pp3 -tz -b16 -Y -c zdjecie.dng > /dev/null 2>&1
ls druk.*; exiftool -s -s -s -ProfileDescription -BitsPerSample druk.tif
# oczekiwane: druk.tif
# oczekiwane: RTv4_Medium
# oczekiwane: 16 16 16
```

`-o druk.tiff` zapisuje `druk.tif` — w skryptach sprawdzaj realną nazwę. `RTv4_Medium` to odpowiednik
AdobeRGB (1998); `-tz` kompresuje bezstratnie. CMYK robi się w następnym kroku (`gs`, `transicc`).

### Przepis 5. Ciche pominięcie i błędy profilu oraz konfiguracji

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache OMP_NUM_THREADS=4
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng > /dev/null
rawtherapee-cli -o w.jpg -Y -c zdjecie.dng > /dev/null 2>&1
rawtherapee-cli -o w.jpg -c zdjecie.dng 2>&1 | grep -o 'This image has been skipped'
kod=0; rawtherapee-cli -o x.jpg -p brak.pp3 -Y -c zdjecie.dng > a.log 2>&1 || kod=$?; echo "brak profilu kod=$kod"
kod=0; XDG_CONFIG_HOME=/proc/brak rawtherapee-cli -o y.jpg -Y -c zdjecie.dng > b.log 2>&1 || kod=$?; echo "konfiguracja kod=$kod"
# oczekiwane: This image has been skipped
# oczekiwane: brak profilu kod=253
# oczekiwane: konfiguracja kod=254
```

Bez `-Y` istniejący plik jest pomijany, a kod wyjścia to 0 — skrypt „przechodzi”, wynik jest stary.
W automatyzacji zawsze `-Y` albo pusty katalog wyjściowy.

### Wsad katalogu według ISO

```bash
mkdir -p wynik
exiftool -q -if '$ISO>=1600' -p '$FileName' sesja      # te pliki wywołaj wariantem ISO High
OMP_NUM_THREADS=4 nice -n 10 rawtherapee-cli -o wynik -p "$P/Auto-Matched Curve - ISO Low.pp3" -j85 -Y -c sesja
cp korekta.pp3 sesja/DSC_0001.NEF.pp3
rawtherapee-cli -o wynik -S -Y -c sesja                  # tylko pliki z własnym .pp3
```

Przed: `exiftool -s -Model -ISO -ExposureCompensation -LensID sesja/*` i podgląd z aparatu
(`exiftool -b -JpgFromRaw` dla Nikona, `-PreviewImage` dla innych) jako wzorzec jasności. Po:
`scripts/kontrola.sh` na wyniku i podglądzie, wycinek 100% (`vips crop`) do oceny szumu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0, wynik stary | istniejący plik pominięty bez `-Y` | `-Y` |
| `FATAL ERROR`, kod 254 | niezapisywalny katalog konfiguracji | `XDG_CONFIG_HOME` zadania |
| `Error: "…" not found.`, kod 253 | brak pliku `.pp3` | ścieżka profilu |
| `.tif` zamiast `.tiff` | rozszerzenie z formatu | sprawdzaj `ls` |
| opcje po `-c` traktowane jak pliki | `-c` nie na końcu | `-c` ostatnie |
| zdjęcie ciemne i płaskie | profil neutralny (Fuji 94 wobec 122 z aparatu) | *Auto-Matched Curve* |
| pliki w katalogu pominięte bez komunikatu | rozszerzenie spoza listy | `-a` |
| GPS w opublikowanym zdjęciu | EXIF przechodzi do wyniku | `exiftool -gps:all= -overwrite_original` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/dng-z-obrazu.py` | próbny DNG z mozaiką Bayera do testu potoku bez prawdziwego RAW |
| `scripts/kontrola.sh` | jasność, odsetek prawie białych i średnie R, G, B wyniku i podglądu z aparatu |
| `references/profile-pp3.md` | wybór profilu bazowego i wariantu ISO, pomiary na prawdziwych RAW, sekcje i klucze `.pp3`, korekcja obiektywu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rawtherapee-cli` · danaco-id-0989 · plik `SKILL.md`
