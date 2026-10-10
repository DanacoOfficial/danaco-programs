---
name: cjpegli
description: "Koduje obrazy do zwykłego JPEG koderem jpegli z libjxl: przy tej samej jakości percepcyjnej pliki mniejsze o około 10–20% od klasycznego JPEG, jakość sterowana odległością Butteraugli (-d 1 wizualnie bezstratnie) albo skalą -q zgodną z libjpeg, docelowy rozmiar pliku (--target_size), pełna chrominancja 4:4:4 domyślnie przy wysokiej jakości, JPEG progresywny. Używaj zawsze, gdy trzeba wyeksportować nowy JPEG na stronę, do sklepu, e-maila albo dla klienta z PNG, TIFF lub 16-bitowego źródła, zmieścić zdjęcie w limicie rozmiaru albo uzyskać mniejszy JPEG czytany przez każdy program, także gdy użytkownik nie wymienia jpegli. Bezstratną optymalizację istniejących JPEG-ów robią jpegoptim i mozjpeg-jpegtran, archiwum JPEG XL cjxl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0952
  program: cjpegli
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "libjxl 0.12.0"
---

# cjpegli

Koder JPEG z projektu JPEG XL. Wynik to standardowy plik `.jpg` (baseline albo progresywny), który
otworzy każda przeglądarka i każdy program — zysk bierze się z lepszej kwantyzacji adaptacyjnej, nie
z nowego formatu. Dlatego to pierwszy wybór, gdy odbiorca wymaga JPEG-a.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cjpegli` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/cjpegli` |
| wersja | ta sama kompilacja libjxl 0.12.0 co `cjxl` (28.09.2026); program nie ma `--version` (`Unknown argument`) |
| wejście | PNG, APNG, PPM, PFM, PAM, PGX, GIF, JPEG, JXL (także 16 bit) |
| wątki | jeden wątek; około 50 Mpx/s |

Kiedy co innego: istniejący JPEG bez ponownego kodowania — `jpegoptim`, `mozjpeg-jpegtran`;
alternatywny koder JPEG z tabelami MozJPEG — `mozjpeg-cjpeg`; najmniejszy plik do archiwum — `cjxl`;
publikacja w nowym formacie — `avifenc`, `cwebp`; dekodowanie do 16 bitów — `djpegli`.

## Opcje (pełna lista: `cjpegli -h -v -v`)

| Opcja | Znaczenie |
|---|---|
| `-d D`, `--distance=D` | odległość Butteraugli: 1,0 wizualnie bezstratnie (domyślnie), zalecane 0,5–3,0 |
| `-q Q`, `--quality=Q` | skala jak w libjpeg; `-q 90` dało ten sam plik co `-d 1` |
| `--target_size=N` | dobierz jakość do rozmiaru w bajtach (30 000 → 30 016 B) |
| `--chroma_subsampling=444\|440\|422\|420` | domyślnie przy `-d 1` pełna chrominancja 4:4:4; 420 o około 10% mniejsze |
| `-p N`, `--progressive_level=N` | 0 sekwencyjny, 2 (domyślnie) najwięcej przebiegów progresywnych |
| `--xyb` | JPEG w przestrzeni XYB z profilem ICC `XYB_Per` — mniejszy, ale tylko dla czytników z ICC |
| `--quiet` | bez komunikatów |

`-d`, `-q` i `--target_size` wykluczają się (`Only one of --distance, --quality, or --target_size can be set.`).

## Przepisy

### Eksport z PNG i porównanie z klasycznym JPEG

```bash przepis
# opcja-spoza-pomocy: --quiet, --xyb, --target_size — pełna pomoc `cjpegli -h -v -v`
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
magick z.jpg -resize 75% wzorzec.png
cjpegli wzorzec.png jpegli.jpg -d 1 --quiet
magick wzorzec.png -quality 90 magick90.jpg
for f in jpegli.jpg magick90.jpg; do echo "$f $(stat -c%s $f) B ssimulacra2=$(ssimulacra2 wzorzec.png $f)"; done
magick identify -format '%m %[jpeg:sampling-factor]\n' jpegli.jpg
# oczekiwane: jpegli.jpg
# oczekiwane: JPEG 1x1,1x1,1x1
```

Na zdjęciu 480×360: `cjpegli -d 1` 40 903 B i ssimulacra2 88,3; `magick -quality 85` 38 204 B
i 85,7. Porównuj przy równej jakości (pomiarem), nie przy równej liczbie `-q` — skale koderów się
różnią. Wzorzec jest przeskalowany, bo zdekodowany JPEG tej samej siatki zawyża wyniki koderów JPEG.

### Zmieszczenie zdjęcia w limicie rozmiaru

```bash przepis
# opcja-spoza-pomocy: --quiet, --xyb, --target_size — pełna pomoc `cjpegli -h -v -v`
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
magick z.jpg wzorzec.png
cjpegli wzorzec.png limit.jpg --target_size=30000 --quiet
s=$(stat -c%s limit.jpg); echo "rozmiar $s"
[ "$s" -le 31000 ] && echo "miesci sie w limicie"
# oczekiwane: miesci sie w limicie
```

`--target_size` trafia w rozmiar z dokładnością do kilkudziesięciu bajtów; jakość sprawdź potem
`ssimulacra2`, bo przy zbyt ciasnym limicie spadnie poniżej akceptowalnej.

### Chrominancja, tryb progresywny i pułapka XYB

```bash przepis
# opcja-spoza-pomocy: --quiet, --xyb, --target_size — pełna pomoc `cjpegli -h -v -v`
magick -size 400x300 gradient:'#d00000'-'#0030c0' -fill white -pointsize 36 -annotate +30+160 'Danaco' grafika.png
cjpegli grafika.png g444.jpg -d 1 --quiet
cjpegli grafika.png g420.jpg -d 1 --chroma_subsampling=420 --quiet
cjpegli grafika.png gseq.jpg -d 1 -p 0 --quiet
magick identify -format '%f %[jpeg:sampling-factor] %[interlace]\n' g444.jpg g420.jpg gseq.jpg
cjpegli grafika.png xyb.jpg --xyb --quiet
magick identify -format 'profil %[icc:description]\n' xyb.jpg
# oczekiwane: g420.jpg 2x2,1x1,1x1
# oczekiwane: gseq.jpg 1x1,1x1,1x1 None
# oczekiwane: profil XYB_Per
```

Przy logo i grafice z nasyconymi kolorami zostaw 4:4:4. Plik `--xyb` wygląda poprawnie tylko
w programie, który stosuje profil ICC — na stronę i do druku nie używaj tej opcji.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po `cjpegli` istniejącego JPEG-a prawie nie mniejszy (63 590 → 62 031 B) i gorszy | drugie kodowanie stratne | istniejące JPEG-i optymalizuj `jpegoptim` albo `mozjpeg-jpegtran` |
| złe, zielonkawe kolory u odbiorcy | `--xyb` w czytniku bez ICC | koduj bez `--xyb` |
| `Unknown argument: --version` | brak tej opcji | wersję podaje `cjxl --version` (ta sama kompilacja) |
| `Only one of --distance, --quality, or --target_size can be set.` | dwie metody jakości naraz | wybierz jedną |

## Powiązane programy

`djpegli`, `mozjpeg-cjpeg`, `jpegoptim`, `mozjpeg-jpegtran`, `cjxl`, `ssimulacra2`, `butteraugli`,
`benchmark_xl`, `magick`, `vips`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cjpegli` · danaco-id-0952 · plik `SKILL.md`
