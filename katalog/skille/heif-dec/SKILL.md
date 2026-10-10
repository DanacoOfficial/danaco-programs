---
name: heif-dec
description: "Dekoduje zdjęcia HEIC i HEIF (domyślny format aparatu iPhone'a) oraz obrazy AVIF do JPEG, PNG, TIFF albo Y4M (heif-dec z libheif 1.21.2, dekodery libde265 i AOM): orientacja z telefonu zostaje utrwalona w pikselach, EXIF przechodzi do JPEG-a, kanał alfa do PNG, opcjonalnie zapisuje sidecar EXIF i XMP, mapę głębi i kafle. Używaj zawsze, gdy klient przysłał pliki .HEIC albo .heif z telefonu, gdy trzeba otworzyć AVIF w programie, który go nie czyta, albo gdy zlecenie mówi „zamień zdjęcia z iPhone'a na JPG”, „nie mogę otworzyć HEIC”, „przekonwertuj HEIC do PNG”. Skalowanie i obróbkę po dekodowaniu rób w vips albo magick, kompresję na stronę w caesiumclt, nowy AVIF w avifenc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0969
  program: heif-dec
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.21.2"
---

# heif-dec

Dekoder z biblioteki libheif. Czyta kontener HEIF (HEIC z kodekiem HEVC, AVIF z kodekiem AV1)
i zapisuje obraz główny w formacie wynikającym z rozszerzenia pliku wyjściowego. Pracuje na CPU,
bez okna i sieci; zdjęcie 640×853 dekoduje w około 0,03 s.

## Kiedy `heif-dec`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zdjęcia `.HEIC` z iPhone'a do JPEG albo PNG | `heif-dec` |
| AVIF do PNG dla programu, który AVIF nie czyta | `heif-dec` |
| dekodowanie i od razu skalowanie, kadr, wsad z obróbką | `vips` (czyta HEIC przez libheif) albo `magick` |
| zdjęcia po dekodowaniu na stronę (jakość, WebP, limit KB) | `caesiumclt`, `mozjpeg-cjpeg` |
| nowy AVIF na stronę | `avifenc` (pełna kontrola kodera AV1) |
| odczyt i edycja metadanych HEIC | `exiftool` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `heif-dec` → `/danaco-nexus/danaco-programs/bin/heif-dec` → `/usr/bin/heif-dec` (pakiet `libheif-examples`) |
| wersja | `heif-dec --version` → `1.21.2` |
| dekodery | HEIC: libde265 1.0.16; AVIF: aom 3.13.1 (`heif-dec --list-decoders`) |
| pokrewne | `heif-enc` i `heif-info` z tego samego pakietu w `/usr/bin` (poza katalogiem programów); przepisy używają `heif-enc` tylko do wytworzenia pliku testowego |

```bash
heif-dec [opcje] wejscie.heic [wyjscie.jpg|png|tif|y4m]
```

Bez nazwy wyjścia zapisuje `wejscie.jpg` obok pliku wejściowego (sprawdzone: `heif-dec e.heic` → `e.jpg`).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-q N` | jakość JPEG; ustaw jawnie (85–90 na dalszą obróbkę) |
| `-o PLIK` | nazwa wyjścia zamiast drugiego argumentu |
| `--with-exif`, `--with-xmp` | dodatkowo surowy EXIF lub XMP w pliku obok (`wynik.exif`, `wynik.xmp`) |
| `--with-aux` | zapisuje też obrazy pomocnicze (mapa głębi z trybu portretowego) |
| `--tiles` | każdy kafel siatki jako osobny obraz (diagnostyka) |
| `-S`, `--sequence` | dekoduje sekwencję (zdjęcie seryjne, animacja) zamiast obrazu głównego |
| `--transparency-composition-mode white/black/checkerboard` | czym wypełnić przezroczystość |
| `--png-compression-level 0–9` | szybkość kontra rozmiar PNG |
| `--quiet` | bez komunikatu `Written to …` |
| `--list-decoders` | dostępne dekodery |

## Zasady

1. **Orientacja trafia do pikseli.** Zdjęcie z tagiem `Orientation=6` po `heif-enc` i `heif-dec`
   wyszło jako 853×640 z tagiem `Horizontal (normal)` — nie obracaj go drugi raz.
2. **EXIF przechodzi do JPEG-a i PNG** (sprawdzone na tagu `Artist`), XMP do sidecara tylko z
   `--with-xmp`. GPS z telefonu też przechodzi — przed publikacją usuń go `exiftool '-gps*='`.
3. **Przezroczystość tylko w PNG i TIFF.** AVIF z alfą do PNG daje RGBA; JPEG kanału alfa nie ma.
4. **Kody wyjścia:** uszkodzony plik (np. ucięty przy pobieraniu) — kod 1 i komunikat
   `Could not read HEIF/AVIF file: … No 'meta' box`; brak pliku — kod 10. W pętli sprawdzaj kod.
5. **Obraz główny to jeden obraz.** Zdjęcia seryjne i Live Photo mają więcej obrazów — `heif-info`
   pokazuje ich liczbę, `-S` dekoduje sekwencję.
6. **Kolejność w potoku:** `heif-dec` → obróbka (`vips`, `magick`) → kompresja (`caesiumclt`,
   `mozjpeg-cjpeg`) → czyszczenie metadanych (`exiftool`). Pośredni format to PNG albo JPEG `-q 95`,
   żeby nie tracić jakości dwa razy.

## Przepisy

Przepisy tworzą plik HEIC z próbnego zdjęcia serwera (`/danaco-nexus/danaco-programs/zasoby`)
koderem `heif-enc`, bo zasoby nie zawierają zdjęć z iPhone'a.

### 1. Zdjęcie z telefonu do JPEG z utrwaloną orientacją

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg z.jpg
exiftool -q -overwrite_original -Artist='Jan Kowalski' -Orientation#=6 z.jpg
heif-enc -q 60 z.jpg -o IMG_0001.heic
heif-dec -q 88 IMG_0001.heic IMG_0001.jpg
exiftool -s3 -ImageSize -Orientation -Artist IMG_0001.jpg
# oczekiwane: Written to IMG_0001.jpg
# oczekiwane: 853x640
# oczekiwane: Horizontal (normal)
# oczekiwane: Jan Kowalski
```

### 2. Wsad katalogu `.HEIC` z kontrolą błędów

```bash przepis
mkdir -p telefon jpg
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--6JlGcHl-w.jpg a.jpg
heif-enc -q 60 a.jpg -o telefon/IMG_0002.HEIC
head -c 3000 telefon/IMG_0002.HEIC > telefon/IMG_0003.HEIC
bledy=0
for f in telefon/*.HEIC; do
  n=$(basename "${f%.*}")
  heif-dec --quiet -q 88 "$f" "jpg/$n.jpg" 2>/dev/null || { echo "blad: $f"; bledy=$((bledy+1)); }
done
ls jpg; echo "bledy=$bledy"
# oczekiwane: IMG_0002.jpg
# oczekiwane: blad: telefon/IMG_0003.HEIC
# oczekiwane: bledy=1
```

Ucięty plik daje kod 1; pętla notuje go i jedzie dalej.

### 3. AVIF z przezroczystością do PNG

```bash przepis
python3 - <<'EOF'
import struct, zlib
w, h = 64, 48
wiersz = lambda y: b"\x00" + b"".join(bytes((x * 4, y * 5, 128, 0 if x < 32 else 255)) for x in range(w))
dane = b"".join(wiersz(y) for y in range(h))
def blok(t, d):
    return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
open("alfa.png", "wb").write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                              + blok(b"IDAT", zlib.compress(dane)) + blok(b"IEND", b""))
EOF
heif-enc -A -q 70 alfa.png -o logo.avif
heif-dec --quiet logo.avif logo.png
file logo.png
# oczekiwane: 64 x 48, 8-bit/color RGBA
```

### 4. Metadane do plików obok i diagnostyka dekoderów

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Jy_8mvs4E.jpg z.jpg
exiftool -q -overwrite_original -Artist='Anna Nowak' z.jpg
heif-enc -q 60 z.jpg -o z.heic
heif-dec --quiet --with-exif z.heic wynik.jpg
ls
heif-dec --list-decoders | grep -A1 'HEIC decoders'
# oczekiwane: wynik.exif
# oczekiwane: libde265
```

### 5. Brak pliku i kod wyjścia

```bash przepis
heif-dec nie-ma.heic wynik.jpg 2>&1 || echo "kod=$?"
# oczekiwane: Input file does not exist.
# oczekiwane: kod=10
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik JPEG ma kilka MB | `-q` niepodane | `-q 85`–`90`, a na stronę potem `caesiumclt` |
| zdjęcie obrócone dwa razy | ręczny obrót po `heif-dec` | orientacja jest już w pikselach |
| GPS w opublikowanym zdjęciu | EXIF przeszedł z HEIC | `exiftool '-gps*='` na końcu potoku |
| czarne tło logo | zapis przezroczystego AVIF do JPEG | zapisuj do PNG |
| `No 'meta' box` | plik ucięty albo to nie HEIF | pobierz ponownie; `file` pokaże prawdziwy typ |
| jeden obraz z serii | domyślnie tylko obraz główny | `-S` albo `heif-info` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `heif-dec` · danaco-id-0969 · plik `SKILL.md`
