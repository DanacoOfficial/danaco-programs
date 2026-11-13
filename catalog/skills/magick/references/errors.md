---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/errors.md
temat: "magick i obrazy – objaw → przyczyna → naprawa"
---
# magick i obrazy – objaw → przyczyna → naprawa

Kiedy czytać ten plik: wynik `magick` jest obrócony, wyblakły, za duży, rozciągnięty albo polecenie
kończy się błędem — tabela prowadzi od objawu do naprawy.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `-crop` dziwne płótno/offset | brak `+repage` | `+repage` po każdym `-crop` |
| zdjęcie obrócone po publikacji | `-strip` przed `-auto-orient` albo brak `-auto-orient` | `-auto-orient -strip` |
| `mogrify` nadpisał oryginały | brak `-format`/`-path` | zawsze `-format` lub kopia katalogu |
| barwy wyblakłe/przekłamane na stronie | CMYK albo profil P3/Adobe bez konwersji | `-profile sRGB.icc` (`kontrola-obrazu.sh` ostrzega) |
| CMYK do druku daje inne barwy niż na ekranie | `-colorspace CMYK` bez profilu | `-profile` źródła i docelowy (`references/color-and-print.md`) |
| `printf: nieprawidłowa liczba` w skryptach | polska lokalizacja (przecinek dziesiętny) | `export LC_ALL=C` |
| WebP nie osiąga jakości przy q95 | 4:2:0 bez `-sharp_yuv` | `cwebp -sharp_yuv` |
| JPEG „q85” z widocznymi artefaktami | jakość zależy od treści | `obrazy-www.sh` z progiem ssimulacra2 |
| `ssimulacra2: Could not decode distorted image` | AVIF/WebP na wejściu | dekoduj do PNG |
| tekst na grafice nieczytelny | kontrast średni zamiast najgorszego | `social-grafiki.sh` |
| grafika rozciągnięta w mockupie | proporcje czworokąta ≠ grafiki | `wstaw-w-perspektywe.sh` dopełnia proporcje |
| GPS/autor w metadanych opublikowanego zdjęcia | brak czyszczenia | `kontrola-obrazu.sh`, `-strip` lub `exiftool -gps:all=` |
| PNG 2× większy niż oczekiwano | 16 bit/kanał | `-depth 8` |
| `magick: no images defined` przy `magick plik.svg` bez wyjścia | brak pliku wyjściowego (magick wypisuje pomoc) | podaj wyjście |
| przetwarzanie ogromnego pliku się wlecze | limit 256 MP / 1 GiB | `vips` |
| `cache resources exhausted` | limit pamięci lub dysku polityki przy wielu procesach | mniej procesów naraz, `vips` |
| plik `.jxl` jest w rzeczywistości PNG | brak kodera JPEG XL w pakiecie | `MAGICK_CONFIGURE_PATH=$SKILL_DIR/assets` (delegat `cjxl`) |
| `no decode delegate for this image format` przy `.jxl` | jak wyżej | jak wyżej albo `djxl plik.jxl plik.png` |
| `compare` przerywa skrypt z `set -e` | kod 1 oznacza „obrazy różne” | `magick compare … \|\| true` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/errors.md`
