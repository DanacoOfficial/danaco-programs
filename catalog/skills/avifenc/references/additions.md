---
skill: avifenc
danaco-id: danaco-id-0947
program: avifenc
plik: references/additions.md
temat: "avifenc — materiały dodatkowe"
---

# avifenc — materiały dodatkowe

Kiedy czytać ten plik: stroisz koder aom pod konkretny materiał (`-a tune=ssim`, ostrość, ziarno), kodujesz klatkę z wideo przez Y4M, podmieniasz profil ICC albo dobierasz zakres `-q` do zastosowania.

## Parametry zaawansowane aom (`-a klucz=wartość`)

Przydatne przy strojeniu pod konkretny typ materiału Nexusa:

| Klucz | Zastosowanie |
|---|---|
| `tune=ssim` | optymalizacja pod metrykę SSIM zamiast domyślnego PSNR — bliższe percepcji człowieka, sensowne dla materiałów marketingowych ocenianych wzrokowo |
| `end-usage=q` + `cq-level=N` | tryb stałej jakości zamiast VBR — bardziej przewidywalny rozmiar przy serii podobnych obrazów (np. cała galeria produktowa) |
| `sharpness=S` (0–7) | bias w stronę ostrości kosztem artefaktów blokowych — przy grafice z tekstem/liniami podnieś do 3–4 |
| `enable-chroma-deltaq=1` | precyzyjniejsza kwantyzacja chrominancji — drobna poprawa jakości koloru kosztem czasu, warte przy `-y 444` |
| `film-grain-table=PLIK` | symulacja ziarna filmowego zamiast kodowania szumu — dla zdjęć z widocznym ziarnem/szumem ISO zmniejsza rozmiar bez utraty „filmowego” wyglądu |

Przykład zastosowania kilku naraz do materiału promocyjnego z tekstem:
```
avifenc -q 78 -s 3 -y 444 -a tune=ssim -a sharpness=3 zrodlo.png wynik_studyjny.avif
```

## Format Y4M — kodowanie z wideo bez pośredniego PNG

`avifenc` przyjmuje też surowe klatki Y4M (nagłówek + dane YUV), co pozwala wyciągnąć pojedynczą
klatkę z materiału wideo bez konwersji przez PNG (zachowuje oryginalną przestrzeń kolorów i zakres
bez podwójnej reprodukcji):
```bash
ffmpeg -i material.mp4 -vf "select=eq(n\,120)" -vframes 1 -pix_fmt yuv420p klatka.y4m
avifenc -q 80 klatka.y4m miniatura.avif
```
Dla Y4M głębia i zakres są dziedziczone z pliku wejściowego — flagi `-d`/`-r` są wtedy ignorowane
(dotyczą tylko wejścia PNG/JPEG), zgodnie z opisem w `--help`.

## Osadzanie metadanych (EXIF/XMP/ICC) z gotowych plików

`--exif`/`--xmp`/`--icc` przyjmują **surowy payload binarny**, nie plik obrazu źródłowego z
metadanymi — trzeba go najpierw wyciągnąć osobnym narzędziem:
```bash
exiftool -icc_profile -b zrodlo.jpg > profil.icc
avifenc -q 80 --icc profil.icc zrodlo.png z_profilem.avif
```
Jeśli wejściowy PNG/JPEG już ma osadzony ICC, `avifenc` **domyślnie go zachowuje** — flaga `--icc`
jest potrzebna tylko, gdy chcesz podmienić profil albo źródło (np. surowe dane Y4M) go nie niesie.
`--ignore-icc`/`--ignore-exif`/`--ignore-xmp` usuwają istniejące metadane, przydatne przy czyszczeniu
materiałów przed publikacją (dane geolokalizacji w EXIF ze zdjęć z aparatu).

## Tabela orientacyjna: jakość `-q` a typowy zastosowanie

| Zakres `-q` | Zastosowanie |
|---|---|
| 90–100 | archiwum, materiał źródłowy do dalszej obróbki, druk cyfrowy z ekranu |
| 70–85 | hero image, materiały marki (poziom studyjny — nie schodzić niżej dla brandingu) |
| 55–70 | zwykłe zdjęcia treści, galerie, blog |
| 35–50 | miniatury listowe, podglądy, lazy-load placeholder |
| poniżej 35 | tylko bardzo małe miniatury (favicony, awatary) — poniżej tego progu artefakty stają się widoczne nawet w małej skali |

Wartości orientacyjne — zawsze weryfikuj wizualnie na docelowym materiale (`avifdec` + porównanie
`magick compare -metric SSIM`, patrz sekcja 6 SKILL.md), bo optymalna wartość zależy silnie od
zawartości (płaska grafika znosi niższe `-q` niż zdjęcie z teksturą/szumem).

## Rozwiązywanie typowych błędów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERROR: Image sequence dimensions mismatch`, kod wyjścia 1 | niezgodne wymiary klatek animacji lub siatki | ujednolić przez `magick -resize WxH!` przed kodowaniem |
| Plik AVIF większy niż PNG źródłowy | źródło to prosta grafika wektorowa/mało szczegółów — PNG już blisko optimum | dla takiej grafiki zostań przy PNG (`oxipng`) albo SVG, AVIF/WebP wygrywają na zdjęciach |
| `--target-size` nie trafia dokładnie w limit | algorytm próbuje kilku jakości i wybiera najbliższą; wynik może przekroczyć limit o kilka procent (15 000 → 15 215 B) | przy twardym limicie podaj cel o 5% niższy i sprawdź `stat -c %s` |
| Obraz wygląda nieobrócony mimo `--irot` | odtwarzacz/przeglądarka nie honoruje metadanej orientacji | obróć piksele przed kodowaniem (`magick -rotate`) zamiast polegać na metadanej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `avifenc` · danaco-id-0947 · plik `references/additions.md`
