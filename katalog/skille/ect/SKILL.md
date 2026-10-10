---
name: ect
description: "Bezstratnie zmniejsza pliki PNG, JPEG, GZIP i ZIP jednym poleceniem (Efficient Compression Tool 0.9.5): mocniejszy deflate niż zlib przy PNG, optymalizacja Huffmana i progresja JPEG bez ponownego kodowania, usuwanie metadanych, całe katalogi rekurencyjnie, pliki .gz dla serwera WWW. Używaj zawsze, gdy pada „zmniejsz grafiki bez utraty jakości”, „zoptymalizuj obrazy przed publikacją”, „ostatni krok przed wdrożeniem”, „przygotuj pliki .gz”, a także gdy w jednym katalogu są i PNG, i JPEG do zmniejszenia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1261
  program: ect
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.9.5"
---

# ect — bezstratna kompresja PNG, JPEG, GZIP i ZIP

Efficient Compression Tool 0.9.5, zbudowany na tym serwerze ze źródeł clangiem
(`/danaco-nexus/danaco-programs/grafika/ect/program/ect`). Pliki zmienia **w miejscu** i nigdy nie
zmienia pikseli: PNG dostaje lepszy deflate i filtry, JPEG optymalizację tablic Huffmana (opcjonalnie
progresję), bez dekodowania i ponownego kodowania obrazu.

## Kiedy ect, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| PNG i JPEG w jednym katalogu, ostatni krok przed publikacją | `ect` |
| najszybsza bezstratna optymalizacja PNG, wiele wątków, APNG | `oxipng` |
| stratna redukcja palety PNG (duży zysk, zmiana kolorów) | `pngquant`, potem `ect` albo `oxipng` |
| stratna rekompresja zdjęć, nowe formaty | `cjpegli`, `cwebp`, `avifenc`, `cjxl` |
| plik `.gz` do serwowania statycznego | `ect -gzip` (mniejszy niż `gzip -9`) albo `zopfli` |

Wyniki wobec `oxipng -o max -s` są mieszane (pomiar 10.10.2026): ikona z kołem 4096 B wobec 4320 B
(lepszy `ect`), gradient z napisem 10266 B wobec 8534 B (lepszy `oxipng`), szum — remis. Przy ważnym
zestawie przepuść plik przez oba i zostaw mniejszy. Przy `-gzip` przewaga jest wyraźna: tekst
z `seq 1 20000` — 19880 B wobec 43771 B z `gzip -9`.

## Opcje, których używasz

| Opcja | Działanie |
|---|---|
| `-1` … `-9` | poziom (domyślnie 3); `-9` jest kilkukrotnie wolniejszy od `-3` |
| `-strip` | usuwa metadane (EXIF, tekst, profile) — przed publikacją; przy druku zostaw profil ICC, czyli bez `-strip` |
| `-progressive` | JPEG progresywny (zwykle mniejszy przy zdjęciach ponad 10 kB) |
| `-recurse` | katalogi z podkatalogami |
| `-keep` | zachowuje datę modyfikacji (ważne dla `make`, rsync i pamięci podręcznych) |
| `-gzip`, `-zip` | tworzy obok `plik.gz` albo archiwum ZIP; oryginał zostaje |
| `-quiet` | tylko błędy; bez niej wypisuje oszczędność |
| `--mt-file=N` | N plików naraz (wsady katalogów); `--mt-deflate=N` — wątki w jednym dużym pliku |
| `--strict` | ścisła bezstratność (zachowuje też dane w pikselach w pełni przezroczystych) |

Opcje pojedyncze mają **jeden myślnik** (`-strip`, nie `--strip`); zaawansowane — dwa.

## Przepisy

### PNG bez zmiany pikseli

```bash przepis
magick -size 600x400 gradient:navy-orange -fill white -pointsize 40 -annotate +40+200 'Próba' a.png
cp a.png oryginal.png
ect -9 -strip -quiet a.png
[ "$(stat -c %s a.png)" -lt "$(stat -c %s oryginal.png)" ] && echo mniejszy
magick compare -metric AE oryginal.png a.png null: 2>&1; echo
# oczekiwane: mniejszy
# oczekiwane: 0 (0)
```

`magick compare -metric AE` = 0 to dowód, że żaden piksel się nie zmienił. Plik jest nadpisywany —
gdy oryginał ma zostać, pracuj na kopii.

### JPEG progresywny bez ponownego kodowania

```bash przepis
magick -size 800x600 plasma:fractal -seed 3 -quality 95 z.jpg
cp z.jpg oryginal.jpg
ect -strip -progressive -quiet z.jpg
[ "$(stat -c %s z.jpg)" -lt "$(stat -c %s oryginal.jpg)" ] && echo mniejszy
magick compare -metric AE oryginal.jpg z.jpg null: 2>&1; echo
# oczekiwane: mniejszy
# oczekiwane: 0 (0)
```

ECT nie obniża jakości JPEG — zysk bierze się z tablic Huffmana, progresji i usunięcia metadanych.
Zdjęcie zapisane z jakością 100 zmniejszysz naprawdę dopiero stratnie (`cjpegli`).

### Katalog strony z zachowaniem dat

```bash przepis
magick -size 300x200 gradient:white-teal x.png
mkdir -p strona/img/ikony && cp x.png strona/img/a.png && cp x.png strona/img/ikony/b.png
touch -d 2020-01-01 strona/img/a.png
ect -5 -strip -recurse -keep -quiet --mt-file=4 strona
date -r strona/img/a.png +%Y
[ "$(stat -c %s strona/img/ikony/b.png)" -lt "$(stat -c %s x.png)" ] && echo podkatalog-zmniejszony
# oczekiwane: 2020
# oczekiwane: podkatalog-zmniejszony
```

### Plik .gz dla serwera WWW

```bash przepis
seq 1 20000 > dane.txt
ect -gzip -9 -quiet dane.txt
ls dane.txt dane.txt.gz
python3 -c "import gzip; print(gzip.open('dane.txt.gz').read().split()[-1].decode())"
# oczekiwane: dane.txt.gz
# oczekiwane: 20000
```

Oryginał zostaje obok; serwer (Caddy `precompressed gzip`, nginx `gzip_static on`) poda gotowy `.gz`.

### Brak pasujących plików

```bash przepis
ect -9 nie-ma.png 2>&1 || echo "kod=$?"
# oczekiwane: No compatible files found
# oczekiwane: kod=1
```

W skrypcie z `set -e` pusty katalog przerwie przebieg — sprawdź wcześniej, czy są pliki.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał nadpisany | ECT zawsze pisze w miejscu | kopia przed wywołaniem albo praca w katalogu wynikowym |
| `-9` na tysiącach plików trwa godzinami | poziom 9 przeszukuje wiele strategii | `-3`…`-5` z `--mt-file`; `-9` tylko dla małych, często serwowanych plików |
| znikł profil koloru w grafice do druku | `-strip` usuwa ICC | bez `-strip` |
| `--strip` nie działa | opcje proste mają jeden myślnik | `-strip`, `-recurse`, `-quiet` |
| SIGSEGV (kod 139) przy `-2` i wyższych | stara binarka zbudowana gcc 15 (błąd wyrównania) | wymieniona 10.10.2026 na wersję z clang; przy ponownej budowie używaj `-DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ect` · danaco-id-1261 · plik `SKILL.md`
