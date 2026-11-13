---
name: avifenc
description: "Koduje PNG, JPEG i klatki Y4M do AVIF (libavif 1.3.0, koder aom 3.13.1) i dekoduje je avifdec: najmniejsze zdjęcia na strony przy tej samej jakości (około 36% mniej niż WebP), przezroczystość z osobną jakością alfy, 10 i 12 bitów, animacje zamiast GIF, siatki kafli, docelowy rozmiar pliku, kontrola metadanych (EXIF z GPS przechodzi domyślnie). Używaj zawsze, gdy pada „przekonwertuj zdjęcia do AVIF”, „najmniejszy plik obrazu na stronę”, „AVIF z przezroczystością zamiast PNG”, „animacja lżejsza niż GIF”, „obraz nie większy niż 20 KB”, „usuń GPS przed publikacją”, także gdy użytkownik nie wymienia AVIF. Miniatury ze skalowaniem robi vips, najszerszą zgodność daje cwebp albo cjpegli, archiwum bezstratne cjxl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0947
  program: avifenc
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.3.0"
---

# avifenc

AVIF to obraz zakodowany kodekiem wideo AV1 w kontenerze HEIF. `avifenc` nie skaluje i nie kadruje —
przygotuj piksele wcześniej (`vips`), a jego używaj, gdy potrzebujesz opcji, których `vips` nie ma:
docelowego rozmiaru, animacji, osobnej jakości alfy, parametrów aom i właściwości kontenera.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `avifenc`, `avifdec`, `avifgainmaputil` (pakiet `libavif-bin`, `/usr/bin`) |
| wersja | `Version: 1.3.0 (dav1d [dec]:1.5.3, libgav1 [dec]:0.20.0, aom [enc/dec]:v3.13.1)` |
| wejście | tylko PNG, JPEG, Y4M — TIFF, WebP, HEIC najpierw `vips copy we.tif we.png` |
| wątki | domyślnie `-j all` (32) — na wspólnym serwerze `-j 4` |
| odczyt AVIF | `avifdec`, `vipsheader`, `magick identify`, `ffprobe` |

Kiedy co innego: miniatury i wsady ze skalowaniem — `vips`/`vipsthumbnail` (`'x.avif[Q=60]'`, ten
sam koder); najszersza zgodność — `cwebp`, `cjpegli`; archiwum bezstratne zdjęć — `cjxl`
(bezstratny AVIF zdjęcia bywa większy od PNG); druk — TIFF.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-q Q` (`--qcolor`) | jakość koloru 0–100, 100 bezstratnie; strony zwykle 55–70 |
| `--qalpha Q` | jakość alfy; ostre krawędzie wycięć — 100 |
| `-s S` | szybkość 0–10, domyślnie 6; `-s 4` daje do 6% mniej przy 4–7 razy dłuższym czasie |
| `-j J` | wątki |
| `-l` | bezstratnie |
| `-d 8\|10\|12`, `-y auto\|444\|422\|420\|400`, `--sharpyuv` | głębia, próbkowanie chrominancji |
| `--target-size B` | dobór jakości do rozmiaru w bajtach (kilka przebiegów) |
| `--fps V`, `--repetition-count N\|infinite` | animacje z kilku plików wejściowych |
| `-g MxN` | siatka kafli |
| `--ignore-exif`, `--ignore-xmp`, `--ignore-icc` | pomiń osadzone metadane |
| `--irot`, `--imir`, `--crop` | właściwości kontenera (nie zmieniają pikseli) |
| `-a klucz=wartość` | opcje aom (`tune=ssim`, `sharpness`) — `references/additions.md` |

`avifdec we.avif wy.png`: `-i`/`--info` (budowa bez zapisu), `-d 8|16`, `-q` dla JPEG, `--index N`
(klatka animacji).

## Przepisy

### Konwersja zdjęcia i kontrola wyniku

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
avifenc -q 60 -j 4 z.jpg z.avif | tail -1
echo "JPEG $(stat -c%s z.jpg) B -> AVIF $(stat -c%s z.avif) B"
avifdec --info z.avif | grep -E 'Resolution|Format|ICC'
# oczekiwane: Wrote AVIF: z.avif
# oczekiwane: Resolution     : 640x480
# oczekiwane: ICC Profile    : Present (3144 bytes)
```

Log `avifenc` pokazuje użyte ustawienia (koder, szybkość, jakość, liczba wątków) — czytaj go przy
wątpliwościach. Jakość dobieraj na próbce serii; `references/measurements.md` ma krzywe jakości i rozmiaru.

### Prywatność: EXIF z położeniem GPS

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
exiftool -q -overwrite_original -GPSLatitude=52.23 -GPSLatitudeRef=N z.jpg
avifenc -q 60 -j 4 z.jpg z-gps.avif >/dev/null
avifenc -q 60 -j 4 --ignore-exif --ignore-xmp z.jpg z-czysty.avif >/dev/null
echo "domyslnie: $(exiftool -s3 -GPSLatitude z-gps.avif)"
echo "czysty: [$(exiftool -s3 -GPSLatitude z-czysty.avif)]"
# oczekiwane: domyslnie: 52 deg 13' 48.00" N
# oczekiwane: czysty: []
```

EXIF przechodzi do AVIF domyślnie. Przy zdjęciach z telefonów do publikacji dodawaj
`--ignore-exif --ignore-xmp`; profil ICC zostaw, bo bez niego kolory mogą się przesunąć.

### Przezroczystość i animacja

```bash przepis
magick -size 300x200 radial-gradient:'#e0662a'-none logo.png
avifenc -q 60 --qalpha 100 -j 4 logo.png logo.avif >/dev/null
avifdec --info logo.avif | grep -i 'alpha'
magick -size 100x100 xc:red k1.png; magick -size 100x100 xc:blue k2.png; magick -size 50x50 xc:green maly.png
avifenc --fps 2 --repetition-count infinite -q 60 -j 4 k1.png k2.png anim.avif >/dev/null
avifdec --info anim.avif | grep -E 'frames$'
avifenc -q 60 k1.png maly.png zle.avif >/dev/null 2>&1 || echo "kod=$? rozne wymiary klatek"
# oczekiwane: Alpha          : Not premultiplied
# oczekiwane: 2 frames
# oczekiwane: kod=1 rozne wymiary klatek
```

Wszystkie klatki animacji muszą mieć te same wymiary (`ERROR: Image sequence dimensions mismatch`).

### Limit rozmiaru pliku

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
avifenc --target-size 14000 -j 4 z.jpg t.avif >/dev/null
s=$(stat -c%s t.avif); echo "rozmiar $s"
[ "$s" -le 15000 ] && echo "miesci sie w limicie 15000"
# oczekiwane: miesci sie w limicie 15000
```

`--target-size` może przekroczyć cel o kilka procent (15 000 → 15 215 B), dlatego przy twardym
limicie podaj cel około 5% niższy i sprawdź rozmiar.

### Obraz na stronę z zapasowymi formatami

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg hero.jpg
avifenc -q 60 -j 4 --ignore-exif hero.jpg hero.avif >/dev/null
cwebp -quiet -q 80 -metadata icc hero.jpg -o hero.webp
ls hero.avif hero.webp
# oczekiwane: hero.avif
# oczekiwane: hero.webp
```

```html
<picture>
  <source srcset="hero.avif" type="image/avif">
  <source srcset="hero.webp" type="image/webp">
  <img src="hero.jpg" alt="Opis zdjęcia" width="640" height="480">
</picture>
```

Przeglądarka wybiera pierwszy obsługiwany format; wymiary w `<img>` zapobiegają przesunięciom układu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| AVIF większy niż źródłowy JPEG | zbyt wysokie `-q` na skompresowanym JPEG-u albo drobna faktura | `-q` 60–70, pomiar na próbce |
| bezstratny AVIF większy od PNG | zdjęcie w trybie `-l` | archiwum w PNG albo `cjxl`, AVIF stratnie do publikacji |
| opublikowane zdjęcie ma współrzędne GPS | EXIF przenoszony domyślnie | `--ignore-exif --ignore-xmp` |
| serwer obciążony przy wsadzie | `-j all` w każdym procesie | `-j 4`, ograniczona liczba procesów, `nice -n 10` |
| obraz obrócony w jednym programie, prosty w drugim | `--irot`/`--imir` to opis kontenera (vips je stosuje, avifdec nie) | obróć piksele przed kodowaniem (`vips rot`, `vips autorot`) |
| rozmyte kolorowe krawędzie grafiki | próbkowanie 4:2:0 | `-y 444` albo `--sharpyuv` |
| pasma w gradientach nieba | 8 bitów | `-d 10` |

## Pliki paczki

- `references/measurements.md` — czytaj przy doborze `-q` i `-s` dla serii albo planowaniu wsadu: krzywe
  jakości, porównanie z WebP i PNG, czasy przy różnej liczbie wątków.
- `references/additions.md` — czytaj przy strojeniu aom (`-a tune=ssim`, `sharpness`, ziarno filmowe),
  kodowaniu klatki z wideo przez Y4M i podmianie profilu ICC.

## Powiązane programy

`cwebp`, `cjpegli`, `cjxl`, `vips`, `ssimulacra2`, `exiftool`, `ffmpeg`, `heif-dec`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `avifenc` · danaco-id-0947 · plik `SKILL.md`
