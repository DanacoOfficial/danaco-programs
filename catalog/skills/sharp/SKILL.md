---
name: sharp
description: "Szybka obróbka obrazów libvips 8.18 z wiersza poleceń (sharp-cli 6.1) i w skryptach Node (biblioteka sharp 0.35): zmiana rozmiaru i kadrowanie z wyborem najciekawszego obszaru, obrót według EXIF, konwersja do WebP, AVIF, JPEG, PNG, TIFF i GIF z jakością i wysiłkiem kodera, łańcuchy operacji, znak wodny, płótno i przycięcie marginesów, animacje, usuwanie metadanych z GPS, zestawy srcset, placeholdery LQIP, obrazy Open Graph i wsad katalogów. Używaj zawsze, gdy pada „zmniejsz zdjęcia na stronę”, „zrób WebP albo AVIF”, „miniatury kwadratowe”, „srcset do picture”, „znak wodny”, „usuń GPS ze zdjęć”, „obróbka obrazów w Node”. Wsad bez Node i bardzo duże obrazy robi vips, najmniejszy AVIF jednego pliku avifenc, metadane szczegółowo exiftool, tekst i efekty magick."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0993
  program: sharp
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "sharp-cli 6.1.0, sharp 0.35.4, libvips 8.18.6"
---

# sharp — obróbka obrazów w powłoce i w Node

Każdy potok zdjęć na stronę ma trzy stałe elementy: `rotate` przed `resize` (orientacja z EXIF),
brak `--withMetadata` (prywatność) i brak powiększania małych plików. Format, jakość i szerokości
dobierasz do strony i mierzysz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sharp` → `/danaco-nexus/danaco-programs/code/node/lib/node_modules/sharp-cli/bin/cli.js` (Node 26.8) |
| wersje | sharp-cli 6.1.0, biblioteka sharp 0.35.4, libvips 8.18.6, libwebp 1.6, libheif 1.23 (AVIF przez aom) |
| biblioteka w skryptach | `NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules/sharp-cli/node_modules` |
| wyjście | ścieżkę każdego zapisanego pliku polecenie wypisuje na stdout |

Kiedy co innego: tysiące miniatur bez Node, obrazy ponad 100 Mpx, kafelki — `vips`; najmniejszy AVIF
z rozmiarem docelowym — `avifenc`; JPEG XL — `cjxl`; edycja metadanych — `exiftool`; tekst, efekty,
warstwy — `magick`; tło i powiększanie AI — `rembg`, `realesrgan`; odchudzanie bez zmiany wymiarów —
`oxipng`, `jpegoptim`.

## Budowa wywołania

```
sharp [opcje] -i WEJŚCIE -o WYJŚCIE [opcje zapisu] polecenie argumenty [-- polecenie …]
```

- `-i` plik albo wzorzec w apostrofach (`'zdjecia/*.jpg'`, rozwija go sharp); `-o` plik, katalog albo
  szablon z `{name}`, `{ext}`, `{dir}`; bez `-i` i `-o` czyta stdin i pisze stdout.
- `-f` avif, gif, heif, jpeg, png, tiff, webp; `-q` 1–100; `--effort` (WebP 0–6, AVIF 0–9);
  `--mozjpeg`, `--progressive`, `--lossless`, `--nearLossless`, `--animated`, `--withMetadata`.
- Bezpieczeństwo wsadu: `--limitInputPixels N`, `--failOn none|warning|error`, `--timeout s`.
- Polecenia: `resize`, `rotate`, `extract`, `extend`, `flatten`, `composite`, `trim`, `sharpen`, `blur`,
  `modulate`, `greyscale`, `normalise`, `clahe`, `threshold`… — `sharp resize --help` opisuje jedno.

| Format | Jakość startowa | Uwagi |
|---|---|---|
| WebP | `-q 75–82`, `--effort 4` | domyślny na stronę, przezroczystość |
| AVIF | `-q 45–60`, `--effort 4` | mniejszy plik, kodowanie kilkanaście razy dłuższe |
| JPEG | `-q 78–85`, `--mozjpeg --progressive` | e-mail, dokumenty, zgodność |
| PNG | `--palette -q 80` | grafiki o małej liczbie kolorów; zdjęć w PNG nie publikuj |

Skale jakości formatów nie są porównywalne (AVIF 50 ≈ WebP 75 ≈ JPEG 80); dobieraj pomiarem
`ssimulacra2` (cel ≥ 70 dla zdjęć na stronę).

## Przepisy

### Przepis 1. Orientacja z EXIF: `rotate` przed `resize`

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg foto.jpg
exiftool -q -overwrite_original -Orientation#=6 foto.jpg
sharp -i foto.jpg -o lezy.webp -f webp -q 78 resize 400 >/dev/null
sharp -i foto.jpg -o dobrze.webp -f webp -q 78 rotate -- resize 400 >/dev/null
vipsheader lezy.webp dobrze.webp
# oczekiwane: lezy.webp: 400x533
# oczekiwane: dobrze.webp: 400x300
```

sharp domyślnie usuwa metadane razem ze znacznikiem orientacji, a pikseli nie obraca — zdjęcie
z telefonu po samym `resize` leży na boku. `rotate` bez kąta obraca według EXIF.

### Przepis 2. Prywatność: GPS usuwany, `--withMetadata` go zostawia

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg foto.jpg
exiftool -q -overwrite_original -GPSLatitude=50.06 -GPSLatitudeRef=N -Artist=Klient foto.jpg
sharp -i foto.jpg -o czysty.jpg rotate -- resize 200 >/dev/null
sharp -i foto.jpg -o z-metadanymi.jpg --withMetadata resize 200 >/dev/null
echo "czysty: $(exiftool -s3 -GPSLatitude czysty.jpg | wc -c)"; exiftool -s3 -GPSLatitude z-metadanymi.jpg
# oczekiwane: czysty: 0
# oczekiwane: 50 deg 3' 36.00" N
```

Do publikacji nigdy `--withMetadata`. Kontrola wsadu: `exiftool -q -if '$GPSLatitude' -p '$FileName' web/`
(ma być pusto).

### Przepis 3. Miniatura kwadratowa z najciekawszym obszarem

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg foto.jpg
# opcja-spoza-pomocy: --fit — sharp resize --help
# opcja-spoza-pomocy: --position — sharp resize --help
sharp -i foto.jpg -o miniatura.jpg -q 82 rotate -- resize 200 200 --fit cover --position attention >/dev/null
vipsheader miniatura.jpg
# oczekiwane: miniatura.jpg: 200x200 uchar, 3 bands
```

`--fit`: `cover` (wypełnij i przytnij), `contain` (zmieść z tłem), `inside` (bez powiększania),
`fill` (rozciągnij). `--position`: `centre`, `entropy` (najwięcej detali), `attention` (jasne,
nasycone obszary, skóra). `--withoutEnlargement` nie powiększa małych zdjęć.

### Przepis 4. Płótno, przycięcie marginesów, znak wodny

```bash przepis
magick -size 300x150 xc:none -fill '#e0662a' -draw 'circle 150,75 150,30' logo.png
sharp -i logo.png -o przyciete.png trim >/dev/null
# opcja-spoza-pomocy: --background — sharp resize --help
sharp -i logo.png -o kwadrat.png resize 200 200 --fit contain --background '#ffffff00' >/dev/null
sharp -i /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg -o znak.jpg composite logo.png --gravity southeast >/dev/null
vipsheader przyciete.png kwadrat.png znak.jpg
# oczekiwane: przyciete.png: 91x91 uchar, 4 bands
# oczekiwane: kwadrat.png: 200x200 uchar, 4 bands
# oczekiwane: znak.jpg: 640x853
```

Nakładki `composite` sharp nie skaluje — przygotuj znak w rozmiarze dopasowanym do wyniku.
`flatten --background '#ffffff'` zamienia przezroczystość na tło (przed JPEG).

### Przepis 5. Animacja: `--animated` zachowuje klatki

```bash przepis
magick -size 40x40 xc:red xc:blue xc:green -set delay 20 anim.gif
sharp -i anim.gif -o anim.webp -f webp -q 75 --animated resize 20 >/dev/null
sharp -i anim.gif -o pierwsza.webp -f webp -q 75 resize 20 >/dev/null
webpmux -info anim.webp | grep -o 'animation'; webpmux -info pierwsza.webp | grep -o 'No features'
# oczekiwane: animation
# oczekiwane: No features
```

### Przepis 6. Wsad katalogu w Node z listą błędów

```bash przepis
mkdir we
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg we/a.jpg
echo uszkodzony > we/zly.jpg
kod=0; NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules/sharp-cli/node_modules \
  node "$SKILL_DIR/scripts/wsad.js" we web 300 78 > wynik.txt 2> bledy.txt || kod=$?
cat wynik.txt; echo "kod=$kod"; vipsheader web/a.webp
# oczekiwane: gotowe 1/2
# oczekiwane: kod=1
# oczekiwane: web/a.webp: 300x400
```

Uszkodzony plik trafia na listę błędów (stderr, kod 1), reszta wsadu się wykonuje.

### Zestaw szerokości w powłoce

```bash
# opcja-spoza-pomocy: --withoutEnlargement — sharp resize --help
for w in 480 960 1600; do
  sharp -i foto.jpg -o "web/foto-$w.webp" -f webp -q 78 rotate -- resize $w --withoutEnlargement
  sharp -i foto.jpg -o "web/foto-$w.avif" -f avif -q 55 --effort 4 rotate -- resize $w --withoutEnlargement
done
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zdjęcie leży na boku | brak `rotate` przed `resize` | `rotate -- resize` |
| GPS w opublikowanym zdjęciu | `--withMetadata` | bez tej opcji; kontrola `exiftool` |
| wyniki nadpisują się | `-o` jako plik przy wielu wejściach | katalog albo `{name}` |
| glob rozwinięty przez powłokę | wzorzec bez apostrofów | `-i 'zdjecia/*.jpg'` |
| `Cannot find module 'sharp'` | biblioteka wewnątrz sharp-cli | `NODE_PATH` z tabeli albo `pnpm add sharp` |
| animacja ma jedną klatkę | brak `--animated` | `--animated` |
| AVIF koduje się bardzo długo | wysoki `--effort` | `--effort 2–4`, mniejsze wymiary |
| `Input image exceeds pixel limit` | ochrona przed obrazem-bombą | świadomie `--limitInputPixels` |
| proces rośnie w pamięci | pamięć podręczna libvips | `sharp.cache(false)` w Node |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/wsad.js` | wsad katalogu na stronę w jednym procesie Node: orientacja, bez metadanych, WebP, lista błędów (przepis „Wsad katalogu w Node z listą błędów”) |
| `references/node-and-pages.md` | gdy obrazy powstają w kodzie Node: `srcset` i `<picture>`, LQIP i kolor dominujący, Open Graph z tytułem, bezpieczne uploady |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sharp` · danaco-id-0993 · plik `SKILL.md`
