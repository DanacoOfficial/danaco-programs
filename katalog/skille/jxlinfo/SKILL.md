---
name: jxlinfo
description: "Wypisuje parametry pliku JPEG XL bez dekodowania pikseli (jxlinfo z libjxl 0.12.0): wymiary, tryb stratny lub bezstratny, głębię bitową, kanał alfa, przestrzeń barw i profil ICC, klatki animacji, kontener i — najważniejsze — czy plik zawiera dane do odtworzenia oryginalnego JPEG-a bit w bit. Używaj zawsze, gdy trzeba sprawdzić plik .jxl, zweryfikować archiwum JPEG XL przed usunięciem oryginalnych JPEG-ów, policzyć pliki stratne i bezstratne w katalogu albo potwierdzić wynik cjxl w skrypcie, także gdy zlecenie mówi tylko „co to za plik jxl”. Dekodowanie robi djxl, metadane EXIF i XMP czyta exiftool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0974
  program: jxlinfo
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.12.0"
---

# jxlinfo

Czyta nagłówek i pudełka kontenera JPEG XL, bez dekodowania obrazu, więc działa natychmiast nawet
na dużych plikach. Jedyne opcje: `-v` (dodatkowo pudełka kontenera: `JXL `, `ftyp`, `jbrd`, `Exif`)
i `-h`. Przyjmuje kilka plików naraz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jxlinfo` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/jxlinfo` |
| wersja | libjxl 0.12.0 (program nie ma `--version`; wersję pokazuje `djxl --version`) |
| kod wyjścia | **0 także przy błędzie** odczytu (`Decoder error`) — sprawdzaj tekst, nie kod |

## Jak czytać wynik

| Wiersz | Znaczenie |
|---|---|
| `JPEG XL file format container (ISO/IEC 18181-2)` | plik w kontenerze (metadane, dane rekonstrukcji); bez tego wiersza — goły strumień |
| `JPEG XL image, 640x480, lossy, 8-bit RGB` | wymiary, tryb, głębia, kanały (`RGB+Alpha`, `Grayscale`) |
| `(possibly) lossless` | strumień modularny bez strat — prawdopodobnie bezstratny |
| `JPEG XL animation, …`, `Layer: …, duration: …` | animacja i jej klatki |
| `3144-byte ICC profile, …` albo `Color space: RGB`, `Primaries: sRGB` | profil wbudowany albo opis przestrzeni |
| `JPEG bitstream reconstruction data available` | `djxl plik.jxl wynik.jpg` odtworzy oryginalny JPEG bit w bit |

## Przepisy

### Przepakowany JPEG kontra plik stratny

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
cjxl z.jpg archiwum.jxl --quiet
magick z.jpg -resize 75% w.png
cjxl w.png stratny.jxl -d 1 --quiet
jxlinfo archiwum.jxl
jxlinfo stratny.jxl | head -1
# oczekiwane: JPEG bitstream reconstruction data available
# oczekiwane: 3144-byte ICC profile
# oczekiwane: JPEG XL image, 480x360, lossy, 8-bit RGB
```

### Kontrola archiwum przed usunięciem oryginałów

```bash przepis
mkdir arch
for i in 1 2; do cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z$i.jpg; cjxl z$i.jpg arch/z$i.jxl --quiet; done
magick -size 64x64 xc:gray g.png && cjxl g.png arch/g.jxl -d 1 --quiet
for f in arch/*.jxl; do
  if jxlinfo "$f" | grep -q 'reconstruction data available'; then echo "OK $f"; else echo "BEZ-JPEG $f"; fi
done
# oczekiwane: OK arch/z1.jxl
# oczekiwane: BEZ-JPEG arch/g.jxl
```

Oryginalny JPEG usuń dopiero, gdy jego `.jxl` ma wiersz rekonstrukcji, a najlepiej po próbnym
`djxl … -J` i `cmp` na kilku plikach.

### Alfa, animacja i błąd na pliku innym niż JXL

```bash przepis
magick -size 200x200 radial-gradient:'#e0662a'-none alfa.png && cjxl alfa.png alfa.jxl --quiet
magick -size 100x100 xc:red xc:blue -loop 0 -delay 50 anim.gif && cjxl anim.gif anim.jxl --quiet
jxlinfo alfa.jxl anim.jxl | grep -E '^JPEG XL'
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
jxlinfo z.jpg 2>&1; echo "kod=$?"
# oczekiwane: 8-bit RGB+Alpha
# oczekiwane: JPEG XL animation, 100x100
# oczekiwane: Decoder error
# oczekiwane: kod=0
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt uznał zwykły JPEG za poprawny JXL | kod wyjścia 0 przy `Decoder error` | sprawdzaj `grep -q '^JPEG XL'` w wyniku albo najpierw `file` |
| brak wiersza rekonstrukcji mimo wejścia JPEG | plik kodowany z `--lossless_jpeg=0` albo po edycji | nie usuwaj oryginału; zakoduj ponownie `cjxl zdjecie.jpg …` |
| `(possibly) lossless` przy pliku z JPEG-a | przepakowanie JPEG jest bezstratne względem JPEG-a, nie oryginalnej sceny | to poprawne |
| brak EXIF w wyniku | `jxlinfo` nie wypisuje treści metadanych | `exiftool plik.jxl` |

## Powiązane programy

`cjxl`, `djxl`, `exiftool`, `vips` (`vipsheader` dla innych formatów), `magick identify`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jxlinfo` · danaco-id-0974 · plik `SKILL.md`
