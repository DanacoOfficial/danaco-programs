---
name: caesiumclt
description: "Kompresuje wsadowo całe katalogi zdjęć i grafik JPEG, PNG, WebP, GIF i TIFF (caesiumclt 1.5.0, libcaesium 0.21.2, Rust, wielowątkowo): do zadanej jakości -q, do docelowego rozmiaru pliku --max-size albo bezstratnie, z jednoczesnym skalowaniem (--long-edge, --width), konwersją formatu (--format webp), zachowaniem struktury katalogów i raportem JSON. Używaj zawsze, gdy zlecenie dotyczy wielu plików naraz: „przygotuj katalog zdjęć klienta na stronę”, „zmniejsz wszystkie zdjęcia do 200 KB”, „przerób paczkę na WebP i 1600 px”, także przy mieszance formatów. Pojedynczy plik z pełną kontrolą kodera robią mozjpeg-cjpeg, jpegoptim, pngquant i cwebp; AVIF i JPEG XL — avifenc, cjxl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0951"
  program: "caesiumclt"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "1.5.0"
---

# caesiumclt

Wsadowy kompresor obrazów z projektu Caesium: jedno polecenie przetwarza katalog (także
rekurencyjnie) z mieszanką JPEG, PNG, WebP, GIF i TIFF, skaluje, zmienia format i zapisuje wynik
do osobnego katalogu. Pracuje równolegle na wszystkich rdzeniach. Koduje sam (libcaesium):
w binarium są wbudowane mozjpeg (JPEG), libimagequant 4.4.1 i oxipng 10.2.1 (PNG), zopfli 0.8.3,
biblioteki WebP i TIFF (sprawdzone `strings` na binarium).

## Kiedy `caesiumclt`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| katalog zdjęć klienta na stronę: jakość, wymiary, WebP, jedno polecenie | `caesiumclt` |
| limit rozmiaru dla każdego pliku (CMS, załącznik) | `caesiumclt --max-size` albo `jpegoptim -S` |
| pojedynczy JPEG z kontrolą progu ssimulacra2 | `mozjpeg-cjpeg`, `jpegoptim -m` |
| PNG z grafiką płaską, kontrola jakości palety | `pngquant` + `oxipng` (caesiumclt kwantyzuje agresywniej) |
| bezstratny JPEG, obroty | `mozjpeg-jpegtran`, `jpegoptim` |
| AVIF, JPEG XL | `avifenc`, `cjxl`, `vips` |
| obróbka treści (kadr, napis, kolor) | `magick`, `vips` przed caesiumclt |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `caesiumclt` (nakładka `/danaco-nexus/danaco-programs/bin/caesiumclt`) |
| binarium | `/danaco-nexus/danaco-programs/grafika/caesium/program/caesiumclt` |
| wersja | `caesiumclt --version` → `caesiumclt 1.5.0` |
| tryb | CPU, wielowątkowo (`--threads 0` = wszystkie rdzenie), bez okna i sieci |

```bash
caesiumclt <-q N | --lossless | --max-size R> <-o KATALOG | --same-folder-as-input> [opcje] PLIKI_LUB_KATALOGI...
caesiumclt -q 80 --long-edge 1600 -R -S -o web zdjecia/
```

Tryb kompresji i miejsce zapisu są obowiązkowe; bez nich program kończy się kodem 2.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-q N` | jakość 0–100; dla PNG poniżej 100 oznacza kwantyzację palety (stratną) |
| `--max-size R` | cel rozmiaru każdego pliku (`30KB`, `0.5MB`); program sam szuka jakości |
| `--lossless` | bez straty (PNG: oxipng; JPEG: tylko przepakowanie) |
| `--format jpeg/png/webp/gif/tiff/original` | konwersja przy okazji |
| `--long-edge N`, `--short-edge N`, `--width`, `--height`, `--no-upscale` | skalowanie z zachowaniem proporcji |
| `-o KAT`, `--same-folder-as-input`, `--suffix=TEKST` | gdzie i pod jaką nazwą zapisać (`--suffix` tylko z `=`, bo wartość zaczyna się od `-`) |
| `-R`, `-S` | rekurencja; `-S` zachowuje strukturę podkatalogów (bez `-S` wynik jest płaski) |
| `-e`, `--keep-orientation`, `--keep-dates`, `--strip-icc` | metadane: EXIF, sam tag orientacji, daty plików, profil ICC |
| `--png-opt-level 0–6`, `--zopfli` | siła bezstratnej części PNG |
| `--jpeg-chroma-subsampling`, `--jpeg-baseline` | próbkowanie i zapis sekwencyjny JPEG |
| `-O all/never/bigger`, `--min-savings 5%` | nadpisywanie i minimalny zysk do zapisu |
| `--json`, `-d`, `--threads N`, `-Q` | raport JSON, symulacja, liczba wątków, cisza |

## Zasady

1. **Kod wyjścia nie mówi o błędach plików.** Uszkodzony JPEG wywołał w libcaesium komunikat
   `panicked … Internal JPEG error`, a wywołanie skończyło się kodem 0 z `1 errors` w podsumowaniu.
   Plik nie będący obrazem jest pomijany bez śladu (sprawdzanie sygnatury); z `--check-extension-only`
   liczy się jako błąd. W skryptach czytaj `summary.errors` z `--json` (przepis 5).
2. **`--max-size` potrafi powiększyć mały plik.** Zdjęcie 10 882 B przy celu 30 KB wyszło 17 992 B.
   Dodaj `--min-savings 1%` — wtedy plik jest pomijany i **nie trafia do katalogu wyniku**, więc
   katalog bywa niekompletny; przy publikacji uzupełnij go oryginałami.
3. **Orientacja i EXIF.** Domyślnie wszystkie metadane znikają, także tag `Orientation` — zdjęcie
   z telefonu wyświetli się bokiem (program nie obraca pikseli). Dodaj `--keep-orientation`, a gdy
   mają zostać autor i prawa — `-e`.
4. **`-R` bez `-S` spłaszcza drzewo.** Pliki o tej samej nazwie z różnych podkatalogów nadpiszą się
   (domyślne `-O all`). Struktura z `-S` jest liczona od najgłębszego wspólnego katalogu wejść.
5. **`--same-folder-as-input` bez `--suffix=` nadpisuje oryginały.** Pracuj z `-o` albo z sufiksem.
6. **PNG z `-q`** kwantyzuje mocno: grafika UI z 1942 kolorami po `-q 80` miała 10 kolorów
   (ssimulacra2 82,3, −68%). Gdy liczy się wygląd, użyj `pngquant` albo `--lossless`.
7. **`--dry-run` nie liczy kompresji** — rozmiary „po” są równe „przed”; służy tylko do sprawdzenia,
   które pliki zostaną objęte.
8. **Jakość sprawdzaj metryką** na próbce przed wsadem: `ssimulacra2 oryginal.png wynik.jpg`.

## Przepisy

### 1. Katalog zdjęć na stronę: WebP o dłuższym boku 400 px

```bash przepis
mkdir -p zdjecia
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecia/
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-_VxSSCJw8.jpg zdjecia/
caesiumclt -q 80 --format webp --long-edge 400 -o web zdjecia
magick identify -format '%f %m %wx%h\n' web/*
# oczekiwane: 2 success
# oczekiwane: a-53lXH3huw.webp WEBP 400x300
```

Wynik próby: 126,3 KiB → 41,8 KiB (−67%).

### 2. Limit rozmiaru bez powiększania małych plików

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg duze.jpg
magick duze.jpg -resize 50% -quality 70 male.jpg
caesiumclt --max-size 30KB --min-savings 1% -o cms duze.jpg male.jpg
ls cms
# oczekiwane: 1 success, 1 skipped
# oczekiwane: duze.jpg
```

`male.jpg` nie trafił do `cms/` — przy publikacji skopiuj go z oryginałów.

### 3. Struktura katalogów i orientacja z telefonu

```bash przepis
mkdir -p sesja/dzien1 sesja/dzien2
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg sesja/dzien1/tel.jpg
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-_VxSSCJw8.jpg sesja/dzien2/tel.jpg
exiftool -q -overwrite_original -Orientation#=6 -Artist='Jan Kowalski' sesja/dzien1/tel.jpg
caesiumclt -q 80 -R -S --keep-orientation -o web sesja
find web -type f | sort
exiftool -s3 -Orientation web/dzien1/tel.jpg
echo "autor: [$(exiftool -s3 -Artist web/dzien1/tel.jpg)]"
# oczekiwane: web/dzien1/tel.jpg
# oczekiwane: web/dzien2/tel.jpg
# oczekiwane: Rotate 90 CW
# oczekiwane: autor: []
```

Bez `-S` oba pliki `tel.jpg` trafiłyby do `web/` pod tą samą nazwą.

### 4. PNG: bezstratnie albo z paletą

```bash przepis
magick -size 800x500 gradient:'#f4f6fb'-'#dfe6f3' -fill '#1a2b6d' -draw 'rectangle 0,0 800,60' \
  -fill '#e0662a' -draw 'roundrectangle 40,160 360,420 12,12' ui.png
caesiumclt --lossless -o bez-straty ui.png
caesiumclt -q 80 -o paleta ui.png
magick compare -metric AE ui.png bez-straty/ui.png null: 2>&1; echo
magick identify -format 'paleta: %[type]\n' paleta/ui.png
# oczekiwane: 0 (0)
# oczekiwane: paleta: Palette
```

### 5. Kontrola w skrypcie: błędy z raportu JSON

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg dobry.jpg
head -c 20000 dobry.jpg > uciety.jpg
caesiumclt -q 80 --json -o wynik dobry.jpg uciety.jpg 2>/dev/null > raport.json; echo "kod=$?"
python3 -c "import json;s=json.load(open('raport.json'))['summary'];print('bledy=%d sukces=%d'%(s['errors'],s['success']))"
# oczekiwane: kod=0
# oczekiwane: bledy=1 sukces=1
```

## Wyniki prób i wydajność (2026-10-10, danaco-nexus, 32 rdzenie, serwer obciążony)

| Próba | Wynik |
|---|---|
| 60 zdjęć `podglad` 640 px (4,46 MB), `-q 80` | 3,0 MB (−29,5%) w 2,0 s; `--threads 1` 7,3 s |
| 7 zdjęć, `-q 80` | −27,6%, ssimulacra2 średnio 79,4 (74,8–83,2) |
| ta sama siódemka, `jpegoptim -m80` | −15,7%, ssimulacra2 84,6 — caesium tnie mocniej |
| 7 zdjęć, `--max-size 30KB` | 0,7 s, pliki 29,4–29,8 KB; mały plik powiększony (zasada 2) |
| PNG zdjęcie 480×640, `--lossless` | 304 300 → 283 514 B (−6,8%) |
| `--format webp`, zdjęcie 640×853 JPEG | 81 139 → 43 202 B |

`-q 80` daje ssimulacra2 około 75–83, czyli jakość „na stronę”; dla zdjęć marki zacznij od
`-q 85–90` i sprawdź próbkę metryką (≥ 85). Przy wsadach na współdzielonym serwerze ogranicz
`--threads 8` i dodaj `nice -n 10`.

## Powiązane programy

`mozjpeg-cjpeg`, `jpegoptim`, `mozjpeg-jpegtran` (JPEG z pełną kontrolą), `pngquant`, `oxipng`
(PNG), `cwebp`, `avifenc`, `cjxl` (formaty nowej generacji), `ssimulacra2`, `butteraugli` (pomiar
jakości), `exiftool` (metadane), `magick`, `vips` (obróbka przed kompresją).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caesiumclt` · danaco-id-0951 · plik `SKILL.md`
