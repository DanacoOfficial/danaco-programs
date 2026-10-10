---
name: benchmark-xl
description: "Porównuje kodeki obrazu i ich ustawienia na zestawie plików (benchmark_xl z libjxl 0.12.0): JPEG XL (jxl:d1, jxl:d2, jxl:m:d0), JPEG jpegli z różnym podpróbkowaniem, sjpeg, WebP i PNG — rozmiar, bity na piksel, szybkość kodowania i dekodowania, maksimum Butteraugli, SSIMULACRA2, PSNR; tabela, Markdown, CSV albo raport HTML z mapami różnic. Używaj zawsze, gdy trzeba wybrać koder i jakość dla całej biblioteki zdjęć, uzasadnić klientowi wybór formatu liczbami, sprawdzić szybkość kodera albo zbadać, jak ustawienie wpływa na jakość na wielu obrazach naraz, także gdy zlecenie brzmi tylko „który format i jaka jakość”. Pojedynczą parę wzorzec–wynik mierzą ssimulacra2 i butteraugli; AVIF porównuj avifenc z ssimulacra2."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0948
  program: benchmark_xl
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.12.0"
---

# benchmark_xl

Narzędzie badawcze projektu JPEG XL: dla każdego obrazu i każdego kodeka koduje, dekoduje i liczy
metryki, a na końcu podaje wiersz `Aggregate` (średnie po obrazach). Zastępuje własną pętlę
„koduj → dekoduj → mierz”, gdy chodzi o wiele obrazów i wiele ustawień naraz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `benchmark_xl` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/benchmark_xl` |
| wersja | `benchmark_xl --version` → `benchmark_xl v0.12.0 4128790` |
| kodeki | `jxl`, `jpeg` (jpegli; `jpeg:sjpeg` — sjpeg), `webp`, `png`; **brak** `avif` (`Unknown image codec: avif`) i `jpeg:libjpeg` |
| wątki | `--num_threads` = obrazy naraz, `--inner_threads` = wątki kodeka; bez `--inner_threads` zajmuje 32 |

## Zapis kodeków

`kodek[:parametr[:parametr…]]`, kilka po przecinku: `jxl:d1` (odległość 1), `jxl:d2`, `jxl:m:d0`
(bezstratny tryb modularny), `jpeg:q85` (jpegli, jakość 85), `jpeg:q85:yuv420` (z podpróbkowaniem
4:2:0), `jpeg:sjpeg:q85`, `webp:q80`, `png`. Wzorzec plików w `--input` ujmij w apostrofy, żeby
rozwinął go program, a nie powłoka (powłoka podałaby kilka argumentów, a program wziąłby pierwszy).

## Kolumny wyniku

| Kolumna | Znaczenie |
|---|---|
| `Bytes`, `BPP` | rozmiar i bity na piksel (mniej = lepiej) |
| `E MP/s`, `D MP/s` | szybkość kodowania i dekodowania |
| `Max norm` | maksimum Butteraugli (niżej = lepiej; < 1 niewidoczne) |
| `SSIMULACRA2`, `PSNR` | jakość (wyżej = lepiej) |
| `pnorm`, `BPP*pnorm` | 3-norma Butteraugli i jej iloczyn z BPP — jedna liczba „koszt jakości” (niżej = lepiej) |

## Przepisy

### Porównanie JPEG XL i JPEG na kilku zdjęciach

```bash przepis
# opcja-spoza-pomocy: --inner_threads — `benchmark_xl --help` (lista opcji)
for n in a-53lXH3huw U6VJTsimGy4; do magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/$n.jpg -resize 50% $n.png; done
nice -n 10 benchmark_xl --input='*.png' --codec=jxl:d1,jxl:d2,jpeg:q85 --num_threads=2 --inner_threads=2 2>&1 | grep -E '^(jxl|jpeg|Aggregate|[0-9]+ images)'
# oczekiwane: 2 images
# oczekiwane: jxl:d1
# oczekiwane: Aggregate:
```

Na dwóch zdjęciach (pomiar 10.10.2026): `jxl:d1` 2,23 bpp i SSIMULACRA2 88,6; `jpeg:q85` 2,72 bpp
i 87,2; `jxl:d2` 1,52 bpp i 81,7. JPEG XL przy `d1` był o 18% mniejszy i lepszy.

### Wynik do arkusza (CSV) i wybór najlepszego ustawienia

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg -resize 50% a.png
nice -n 10 benchmark_xl --input='a.png' --codec=jxl:d1,jxl:d1.5,jxl:d2,jpeg:q90 --num_threads=1 --inner_threads=4 --print_details_csv 2>&1 | grep -E '^(method|jxl|jpeg)' > wyniki.csv
head -1 wyniki.csv
LC_ALL=C awk -F, 'NR>1 && $10>=85 && (best=="" || $4<min) {min=$4; best=$1} END{print "najmniejszy z ssimulacra2>=85:", best}' wyniki.csv
# oczekiwane: method,image,error,size,pixels
# oczekiwane: najmniejszy z ssimulacra2>=85:
```

Kolumny CSV: `method,image,error,size,pixels,enc_speed,dec_speed,bpp,maxnorm,ssimulacra2,psnr,pnorm,bppp,qabpp`.

### Raport HTML z mapami różnic i zapis wyników

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg -resize 40% a.png
mkdir raport
nice -n 10 benchmark_xl --input="$PWD/a.png" --codec=jxl:d1 --num_threads=1 --inner_threads=4 --write_html_report --save_compressed --save_decompressed --output_dir="$PWD/raport" >/dev/null 2>&1
ls raport
# oczekiwane: index.jxl_d1.html
# oczekiwane: a.png.d1.jxl.heatmap.png
```

Katalog `--output_dir` musi istnieć (inaczej `Error: No such file or directory`). Mapa
`heatmap.png` pokazuje rozkład błędu Butteraugli; raport HTML pozwala przełączać oryginał i wynik.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylko jeden obraz w wyniku | wzorzec bez apostrofów rozwinęła powłoka | `--input='katalog/*.png'` |
| `Unknown image codec: avif` | kodek AVIF nie jest wkompilowany | `avifenc` + `ssimulacra2` (pętla z przepisu skilla `ssimulacra2`) |
| serwer przeciążony mimo `--num_threads=1` | kodek używa 32 wątków wewnętrznych | dodaj `--inner_threads=4`, `nice -n 10` |
| `Error: No such file or directory` przy raporcie | brak katalogu wyjściowego | `mkdir` przed uruchomieniem |
| PNG z profilem ICC nie ma SSIMULACRA2 = 100 przy `png` | konwersja przestrzeni barw w potoku | traktuj wynik `png` jako kontrolę, nie wzorzec |
| długi czas na dużych zdjęciach | Butteraugli liczony dla każdego wariantu | zmniejsz obrazy do 1–2 Mpx albo `--skip_butteraugli` |

## Powiązane programy

`cjxl`, `cjpegli`, `ssimulacra2`, `butteraugli`, `avifenc`, `cwebp`, `djxl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `benchmark-xl` · danaco-id-0948 · plik `SKILL.md`
