---
name: jpegoptim
description: "jpegoptim 1.4.7 na serwerze Danaco: optymalizacja istniejących plików JPEG bez zmiany formatu, bezstratnie (tablice Huffmana, zapis progresywny) albo do maksymalnej jakości -m lub docelowego rozmiaru -S, oraz usuwanie EXIF, GPS, IPTC i XMP. Zawiera zmierzone SSIM dla poziomów jakości, porównanie z cjpegli, WebP i AVIF, pracę równoległą przez xargs i pułapki: --strip-all bez -f nie działa przy braku zysku, utrata orientacji EXIF, blade kolory bez profilu Adobe RGB, niekompletny katalog -d. Sięgaj, gdy pada: zmniejsz JPEG, kompresja zdjęć, usuń EXIF i GPS, limit rozmiaru zdjęcia, jpegoptim."
license: jpegoptim — GNU GPL v2 lub nowsza (według /usr/share/doc/jpegoptim/copyright); użycie jako narzędzia
  bez ograniczeń.
---

# jpegoptim 1.4.7 — optymalizacja istniejących plików JPEG

jpegoptim zmniejsza pliki JPEG, nie zmieniając formatu. Działa w dwóch trybach:

- **Bezstratny** (domyślny): przebudowuje tablice Huffmana, opcjonalnie zapisuje plik jako progresywny
  i usuwa wybrane metadane. Piksele zostają bez zmian.
- **Stratny**: `-m` ustawia maksymalną jakość, a `-S` docelowy rozmiar. Obraz jest wtedy kodowany
  ponownie.

Domyślnie **nadpisuje oryginały**, a z `-d` zapisuje do innego katalogu.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`)
w `$TMPDIR/rozb/jpg`. Źródłem testów były zdjęcia z kolekcji serwera
`/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920` (24 997 plików, 14 GB). Kopię trzeba zrobić przed
testami, bo katalog jest tylko do odczytu.

## Do czego służy i kiedy sięgać

- JPEG na stronę albo do CMS, gdy format ma zostać JPEG-iem (zgodność, wymogi klienta, systemy
  bez WebP i AVIF);
- zdjęcia dociśnięte do twardego limitu rozmiaru (`-S200` = około 200 KB);
- usuwanie EXIF, GPS, autora i komentarzy przed publikacją (`--strip-*`, zawsze z `-f`, przepis 6);
- bezstratne odchudzenie plików z aparatów, skanerów i starych eksportów (przepis 2);
- zamiana na JPEG progresywny (`--all-progressive`).

### Czym różni się od podobnych narzędzi na serwerze

Zestawienie dla zdjęcia 1920x1280 o wadze około 300 KB. SSIM (All) liczony przez `ffmpeg9 -lavfi ssim`
względem oryginału:

| Narzędzie | Wynik | Różnica wobec jpegoptim |
|---|---|---|
| `jpegoptim -m70` | 315 578 B, SSIM 0,935 | punkt odniesienia; pracuje na gotowych JPEG-ach, pilnuje metadanych |
| `cjpegli -q 70` (`/danaco-nexus/danaco-programs/bin/cjpegli`, koder jpegli) | 337 727 B, SSIM 0,949, 0,07 s | lepsza jakość przy podobnym rozmiarze; koduje z pikseli (PNG), nie optymalizuje istniejącego JPEG-a |
| `cwebp -q 75` | 296 750 B, SSIM 0,943, 0,22 s | inny format (WebP) |
| `avifenc -q 60 -s 6` | 321 584 B, **SSIM 0,966** | najlepsza jakość na bajt, ale inny format i wolniejsze kodowanie |
| `jpegtran -optimize` (libjpeg-turbo 2.1.5) | bez `-progressive` zapisuje baseline | 5 zdjęć progresywnych **urosło** z 5 254 351 B do 5 577 796 B; ma bezstratne obroty (przepis 7) |
| `magick -quality` | pełna obróbka (skalowanie, kadrowanie, konwersja) | przed jpegoptim, nie zamiast niego |
| `exiftool`, `exiv2` | dopisywanie i edycja metadanych | jpegoptim metadane tylko usuwa albo zachowuje |
| `oxipng`, `pngquant` | PNG | inny format |

Kiedy nie używać:

- plik nie jest JPEG-iem (najpierw `magick`);
- trzeba zmienić wymiary (`magick`, `vips`);
- liczy się najmniejszy plik przy dowolnym formacie (`avifenc`, `cwebp`);
- nowa kompresja z pliku bezstratnego (lepszy jest `cjpegli`).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/usr/bin/jpegoptim` (pakiet `jpegoptim` 1.4.7-1build1), **nie w `/danaco-nexus/danaco-programs/bin`**, ale w standardowym PATH |
| Wersja | `jpegoptim --version` → `jpegoptim v1.4.7 x86_64-pc-linux-gnu (Dec 15 2025)`; biblioteka libjpeg-turbo (API `libjpeg version: 8d`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, status „dziala”, zweryfikowano 2026-09-29, wywołanie `jpegoptim --max=82 --strip-all --all-progressive -d wynik/ zdjecia/*.jpg` |
| Wersja 1.4.7 nie ma | wbudowanej równoległości (`-w`), więc używaj `xargs -P` (przepis 9) |

## Pliki tymczasowe i bezpieczeństwo danych

- Przy pracy w miejscu jpegoptim zapisuje plik pośredni `jpegoptim-<uid>-<pid>.XXXXXX.tmp` w katalogu
  docelowym (strace: `t8/jpegoptim-1001-3309969.RUnqGK.tmp`) i przez `rename` podmienia nim oryginał.
  Katalog musi więc być zapisywalny, a wolne miejsce musi wystarczyć na drugą kopię pliku.
  **Kopii zapasowej nie tworzy.** Na materiałach klienta pracuj na kopii albo z `-d KATALOG`.
- Katalog `-d` musi istnieć: `invalid destination directory: /nie/ma/katalogu` kończy się kodem 3.
  Istniejący plik docelowy bez `-o` daje `(target file already exists) [ERROR]`.
- **Z `-d` pliki „skipped” nie trafiają do katalogu wyniku.** Przy `-m90` na zdjęciu o jakości 87 katalog
  został pusty. Katalog wyniku bywa więc niekompletny. Sprawdź liczbę plików albo dodaj `-f`.
- Próby rób w `$TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, a wyniki zapisuj w projekcie, nigdy w `~`.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| (bez `-m`/`-S`) | tryb bezstratny: tablice Huffmana; piksele bez zmian |
| `-m N`, `--max=N` | maksymalna jakość 0–100. Plik o niższej jakości przechodzi tylko optymalizację bezstratną |
| `-S N`, `-S N%`, `--size=` | docelowy rozmiar w KB albo w procentach oryginału |
| `-T N`, `--threshold=N` | zachowaj stary plik, gdy zysk < N% |
| `-f`, `--force` | wymuś zapis, także bez zysku (potrzebne do pewnego `--strip-*`) |
| `-n`, `--noaction` | tylko raport |
| `-d KAT`, `--dest=KAT`; `-o`, `--overwrite` | katalog wyniku; nadpisywanie istniejących plików w nim |
| `-p`, `--preserve`; `-P`, `--preserve-perms` | zachowanie daty modyfikacji i uprawnień |
| `-s`, `--strip-all`; `--strip-none` | usuń wszystkie markery albo żadnego |
| `--strip-exif/-icc/-iptc/-xmp/-com/-adobe/-jfxx` | usuń wybrany typ |
| `--keep-exif/-icc/-iptc/-xmp/-com/-adobe/-jfxx` | zachowaj wybrany typ mimo `--strip-all` |
| `--all-progressive`, `--all-normal` | wymuś JPEG progresywny albo sekwencyjny (baseline) |
| `--stdin`, `--stdout` | strumienie; w 1.4.7 wymagają nazwy-zaślepki (przepis 11) |
| `--nofix` | pomiń uszkodzone pliki zamiast próbować je naprawić |
| `-b`, `--csv`; `-t`, `--totals`; `-q`; `-v` | CSV z wynikami, podsumowanie, cisza, gadatliwość |

Wiersz wyniku ma postać: `plik WxH 24bit P ICC JFIF [OK] przed --> po bytes (procent%), optimized|skipped`.
`P` oznacza plik progresywny, `N` sekwencyjny. Znaczniki ICC, Exif i JFIF mówią, jakie markery ma
wejście.

### Kody wyjścia (sprawdzone)

| Sytuacja | Komunikat | Kod |
|---|---|---|
| optymalizacja albo pominięcie | `optimized` / `skipped` | 0 |
| plik nie jest JPEG-iem | `t8/zly.jpg  [ERROR]` | 1 |
| `--stdin` bez argumentu | `file argument(s) missing` | 1 |
| brak katalogu `-d` | `invalid destination directory` | 3 |
| **brak pliku wejściowego** | `file not found: t8/nie-ma.jpg` | **0** (sprawdzaj stderr albo listę plików) |

## Przepisy krok po kroku

### 1. Zdjęcia już zoptymalizowane: bezstratnie nic nie zyskasz

```bash
jpegoptim -t *.jpg
```

Na 5 zdjęciach z kolekcji Unsplash (progresywne, profile ICC) każdy plik wyszedł od −0,13% do −0,19%
(większy), więc wszystkie dostały `skipped`, a oryginały zostały nietknięte:
`Average compression (5 files): 0.00%`. Czas 0,57 s. To poprawny wynik, a nie błąd: nowoczesne
eksporty mają już zoptymalizowane tablice.

### 2. Plik z aparatu albo starego eksportu: realny zysk bez zmiany pikseli

```bash
djpeg zdjecie.jpg | cjpeg -quality 92 > aparat.jpg     # baseline, standardowe tablice
cp aparat.jpg kopia.jpg
jpegoptim aparat.jpg                                     # 761956 --> 688889 bytes (9.59%)
magick compare -metric AE aparat.jpg kopia.jpg null:     # 0 różnych pikseli
jpegoptim --all-progressive kopia.jpg                    # 761956 --> 659076 bytes (13.50%)
```

Tryb bezstratny zmniejszył plik o 9,6% przy zerowej różnicy pikseli, a z `--all-progressive` o 13,5%.
`exiftool -EncodingProcess` pokazał potem `Progressive DCT`, a `magick identify -format '%[interlace]'`
wartość `JPEG`.

### 3. Jakość a rozmiar: wybór `-m`

```bash
jpegoptim -q -m80 -d wyniki -o zdjecie.jpg
ffmpeg9 -hide_banner -i zdjecie.jpg -i wyniki/zdjecie.jpg -lavfi ssim -f null - 2>&1 | grep -o 'All:[0-9.]*'
```

Wyniki dla zdjęcia 1920x1280 (oryginał 577 330 B, jakość 87 według `magick identify -format %Q`):

| Ustawienie | Rozmiar | SSIM (All) |
|---|---|---|
| `-m85` | 560 323 B | 0,9957 |
| `-m80` | 498 820 B | 0,9802 |
| `-m70` | 315 578 B | 0,9352 |
| `-m60` | 277 006 B | 0,9293 |
| `-S200` | 206 263 B | 0,9031 |
| `-m90` | — | plik pominięty (jakość już niższa niż 90) |

Do materiałów marki i zdjęć hero nie schodź poniżej `-m80`. Niższe wartości sprawdzaj wzrokiem na
powiększeniu. `-S` zostaw na twarde limity. Do SSIM używaj filtra `ssim` z ffmpeg: `magick compare -metric
SSIM` w IM 7.1.2 zwraca miarę odległości (0 dla identycznych plików), a nie SSIM.

### 4. Twardy limit rozmiaru

```bash
jpegoptim -S200 -d do-cms zdjecie.jpg      # KB
jpegoptim -S70% -d do-cms zdjecie.jpg      # procent oryginału
```

`-S200` dał 206 263 B w 0,30 s. Wynik bywa kilka procent powyżej celu, bo jakość dobierana jest
skokowo. Jeśli limit jest twardy, podaj cel z zapasem (np. `-S190`).

### 5. Podgląd bez zmian i próg zysku

```bash
jpegoptim -n -v zdjecie.jpg      # ta sama linia wyniku, plik bez zmian
jpegoptim -T5 *.jpg              # pomija pliki, gdzie zysk < 5%
```

Na partii plików zacznij od `-n`, bo domyślnie jpegoptim nadpisuje oryginały.

### 6. Metadane: prywatność i pułapka „skipped”

```bash
jpegoptim --strip-all zdjecie.jpg          # ryzyko: przy braku zysku nic nie zmieni
jpegoptim -f --strip-all zdjecie.jpg       # zawsze zapisuje, metadane usunięte
exiftool -s -GPSPosition -Artist -ProfileDescription zdjecie.jpg
```

Na zdjęciu z profilem Adobe RGB `--strip-all` dało
`1336277 --> 1337885 bytes (-0.12%), skipped.` i **profil został w pliku**. Z `-f` wynik miał status
`optimized` i już bez profilu. Na pliku z dopisanym `Artist` i zyskiem 0,44% metadane zniknęły bez `-f`.
Przy danych osobowych (GPS, autor, numer seryjny aparatu) **zawsze używaj `-f`** i sprawdzaj wynik
`exiftool`.

### 7. Orientacja z EXIF znika razem z metadanymi

```bash
exiftool -s -Orientation tel.jpg                   # Orientation: Rotate 90 CW
jpegoptim -q --strip-all tel.jpg                   # tag usunięty, zdjęcie wyświetli się bokiem
jpegtran -copy none -perfect -rotate 90 tel.jpg > tel-obrocony.jpg && jpegoptim -f --strip-all tel-obrocony.jpg
```

Zdjęcia z telefonów często zapisują obrót tylko w tagu `Orientation`. Po `--strip-all` przeglądarka
pokaże zdjęcie przekręcone. Najpierw obróć piksele bezstratnie przez `jpegtran -perfect -rotate 90`
(wynik: 1280x1920 zamiast 1920x1280), a dopiero potem usuń metadane. `-perfect` odmawia, gdy wymiary
nie są wielokrotnością bloku 16 px. Wtedy użyj `magick -auto-orient`, co oznacza ponowne kodowanie.
`exiftran` nie jest zainstalowany.

### 8. Profil kolorów: Adobe RGB bez ICC traci nasycenie

```bash
jpegoptim -f --strip-all --keep-icc zdjecie-adobergb.jpg
exiftool -s3 -ProfileDescription zdjecie-adobergb.jpg      # Adobe RGB (1998)
```

Zdjęcie `8aVweLML8Xg.jpg` ma profil Adobe RGB (1998). Porównano dwie wersje: prawidłowo przeliczoną do
sRGB (`magick … -profile sRGB-v2-magic.icc`) i wersję bez profilu, którą program traktuje jak sRGB.
Średnie nasycenie w HSL spadło z 45,5 do 29,7, a RMSE wyniósł 3,1%. Bez profilu zdjęcie jest wyraźnie
blade. Przy `--strip-all` zachowuj ICC przez `--keep-icc`, chyba że wiesz, że zdjęcie jest w sRGB.
Osadzony profil sRGB z tych zdjęć ma 3144 B (`exiftool -b -ICC_Profile`). Kolejność `--strip-all --keep-icc` i `--keep-icc --strip-all`
dała ten sam wynik.

### 9. Setki plików równolegle z raportem

```bash
mkdir -p web
ls zrodla/*.jpg | xargs -P 16 -n 4 jpegoptim -q -m80 --strip-all --keep-icc -f -d web
jpegoptim -b -m80 -d raport -o $(ls zrodla/*.jpg | head -3)
```

60 zdjęć (37 MB) zajęło sekwencyjnie 5,00 s, a przez `xargs -P 16` 0,59 s (8,5 raza szybciej). Wynik
ważył 32 MB (−13,5%, bo zdjęcia miały już jakość około 80–87). Format CSV to
`plik,1920x2560,24bit,P,493990,431700,12.61,optimized`, czyli wymiary, tryb, bajty przed i po, procent
i status. `-t` dopisuje na końcu `Average compression (3 files): 13.44% (333k)`. Nazwy ze spacjami
podawaj przez `find -print0 | xargs -0`.

### 10. Zachowanie dat i uprawnień przy pracy w miejscu

```bash
jpegoptim -p -P -m85 zdjecie.jpg
```

`-p` zachowuje datę modyfikacji, więc synchronizacja i CMS nie uznają pliku za zmieniony, a `-P`
zachowuje uprawnienia. Bez tych opcji plik ma nową datę i domyślne uprawnienia procesu.

### 11. Potok stdin → stdout

```bash
jpegoptim --stdin --stdout -m75 - < zdjecie.jpg > mniejsze.jpg
```

W wersji 1.4.7 samo `--stdin --stdout` kończy się błędem `file argument(s) missing` (kod 1).
Potrzebna jest nazwa-zaślepka (`-` albo dowolna). Linia wyniku (`stdin 1920x1280 … 577330 --> 452137
bytes (21.68%)`) trafia na stderr, a obraz na stdout. Przydaje się w skryptach i przy obróbce z curl.

### 12. Najpierw rozmiar w pikselach, potem jakość

```bash
magick zdjecie.jpg -resize 1200x -quality 92 w1200.jpg
jpegoptim -f -m80 --strip-all --keep-icc w1200.jpg
```

| Wariant tego samego zdjęcia | Rozmiar |
|---|---|
| oryginał 1920x1280 | 577 330 B |
| 1920x1280 i `-m80` | 498 820 B |
| 1200 px szerokości, `-quality 92` | 327 732 B |
| 1200 px szerokości i `-m80` | **177 615 B** |

Zmiana wymiarów do faktycznej szerokości wyświetlania daje więcej niż obniżanie jakości. Przy
miniaturach 200 px zapis progresywny prawie nic nie zmienia: 11 534 B wobec 11 594 B dla baseline.

### 13. Wykrywanie uszkodzonych plików przed publikacją

```bash
jpegoptim -n --nofix -b zdjecia/*.jpg > kontrola.csv; echo "kod=$?"
grep ',error$' kontrola.csv
```

Plik ucięty na 300 000 bajcie bez `--nofix` dostał `[WARNING] … 300000 --> 356921 bytes (-18.97%), skipped`.
jpegoptim próbował go „naprawić”, dopełniając brakujące dane, i kod wyjścia był 0. Z `--nofix -n`
dostał `[WARNING] [ERROR]`, w CSV `t9/uciety2.jpg,1920x1280,24bit,P,,,,,,error`, a kod całego wywołania
to 1. `-n` gwarantuje, że żaden plik nie zostanie zmieniony, więc to szybka kontrola paczki od klienta.

### 14. JPEG w CMYK (pliki do druku)

```bash
magick zdjecie.jpg -colorspace CMYK -quality 90 cmyk.jpg
jpegoptim -f -m80 cmyk.jpg               # 800x533 32bit N Adobe JFIF … (7.09%), optimized
jpegoptim -f --strip-all cmyk.jpg
exiftool -T -ColorComponents -ColorTransform cmyk.jpg   # 4  YCCK
```

jpegoptim obsługuje 4-kanałowe JPEG-i (`32bit`). Marker Adobe z `ColorTransform YCCK` został po
`--strip-all`, a render do sRGB przed i po był identyczny (RMSE 0). Pliki CMYK są dla drukarni. Na
stronę konwertuj je do sRGB przez `magick -colorspace sRGB` albo z profilem ICC.

### 15. Raport oszczędności dla klienta

```bash
jpegoptim -b -f -m80 --strip-all --keep-icc -d web zdjecia/*.jpg > raport.csv
duckdb -c "select status, count(*) pliki, round(sum(przed)/1e6,1) mb_przed, round(sum(po)/1e6,1) mb_po,
  round(100-100*sum(po)/sum(przed),1) zysk_proc
  from read_csv('raport.csv', header=false, columns={'plik':'VARCHAR','wymiary':'VARCHAR','bity':'VARCHAR',
  'tryb':'VARCHAR','przed':'BIGINT','po':'BIGINT','proc':'DOUBLE','status':'VARCHAR'}) group by status"
```

Wynik dla 60 zdjęć: `optimized | 60 | 38.0 | 33.1 | 13.0`, czyli 38,0 MB przed, 33,1 MB po i 13% mniej.
Plik CSV nie ma nagłówka, więc kolumny trzeba nazwać w zapytaniu. Pliki z `error` (przepis 13) mają
puste liczby, więc filtruj je przed sumowaniem.

### 16. Najniższa jakość przy zadanym SSIM

```bash
#!/bin/bash
# dobierz.sh ZRODLO.jpg CEL_SSIM KATALOG_WYNIKU — najniższa jakość -m z SSIM >= CEL
zrodlo=$1 cel=${2:-0.98} wynik=${3:-wynik}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/dobierz.XXXXXX")
najlepsza=""
for q in 95 90 85 80 75 70 65 60; do
  jpegoptim -q -f -m"$q" --strip-all --keep-icc -d "$tmp" -o "$zrodlo" || continue
  s=$(ffmpeg9 -hide_banner -i "$zrodlo" -i "$tmp/$(basename "$zrodlo")" -lavfi ssim -f null - 2>&1 | grep -oE 'All:[0-9.]+' | cut -d: -f2)
  awk -v s="$s" -v c="$cel" 'BEGIN{exit !(s>=c)}' || break
  najlepsza=$q; cp "$tmp/$(basename "$zrodlo")" "$tmp/wybrany.jpg"
done
mkdir -p "$wynik"
[ -n "$najlepsza" ] && cp "$tmp/wybrany.jpg" "$wynik/$(basename "$zrodlo")" && echo "$(basename "$zrodlo"): -m$najlepsza"
rm -r "$tmp"
```

```bash
./dobierz.sh zdjecie.jpg 0.98 dobrane      # zdjecie.jpg: -m80 (1,17 s), wynik 498 820 B
```

Skrypt schodzi od `-m95` w dół i zatrzymuje się na pierwszej jakości, przy której SSIM spada poniżej
celu. `shellcheck -f gcc dobierz.sh` nie zgłosił uwag. Dla zdjęcia z przepisu 3 próg 0,98 wybrał
`-m80`. Sensowne progi to 0,99 dla zdjęć produktowych i 0,98 dla zdjęć poglądowych.

## Integracja z innymi programami serwera

- **Publikacja zdjęcia:** `magick zrodlo.tiff -resize 1600x -quality 92 posrednie.jpg` →
  `jpegoptim -f -m82 --strip-all --keep-icc --all-progressive posrednie.jpg` → kontrola `exiftool`
  i `magick identify`.
- **Warianty formatów na stronę:** ten sam plik źródłowy przez `cwebp` i `avifenc` do `<picture>`,
  a JPEG z jpegoptim jako zapasowy (tabela porównań wyżej).
- **Nowa kompresja z pliku bezstratnego:** `cjpegli` daje lepszy stosunek jakości do rozmiaru niż
  `magick -quality` i jpegoptim `-m`.
- **Metadane:** `exiftool` do dopisania praw autorskich (np. `-Copyright=`), a jpegoptim `--keep-exif`,
  żeby je zachować, albo `-f --strip-all` na końcu, jeśli publikacja ma być bez metadanych.
- **Kontrola jakości:** `ffmpeg9 -lavfi ssim` (liczby), `magick compare -metric AE` (0 = identyczne piksele).
- **Masowe zadania:** `xargs -P`, `parallel` (skill `shell-potoki-rownolegle`) oraz `-b` do raportu dla
  klienta.

## Wydajność

- Tryb bezstratny i stratny dla zdjęcia 1920x1280 to dziesiątki do setek milisekund; 60 zdjęć
  sekwencyjnie zajęło 5 s.
- Równolegle `xargs -P 16` jest około 8,5 raza szybszy, a na tej maszynie wystarczy 8–16 procesów.
- `-S` wykonuje kilka prób kodowania (0,30 s na zdjęcie), więc jest wolniejszy niż `-m`.
- Program jest lekki, więc `nice` jest potrzebne tylko przy tysiącach plików na obciążonym serwerze.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `skipped`, 0% zysku | plik już zoptymalizowany | to nie błąd (przepis 1); ewentualnie `-m` |
| metadane zostały po `--strip-all` | plik „skipped”, więc zapis nie nastąpił | `-f` (przepis 6) |
| pusty albo niepełny katalog `-d` | pominięte pliki nie są kopiowane | `-f` albo skopiuj brakujące |
| `(target file already exists) [ERROR]` | plik w `-d` już istnieje | `-o` |
| zdjęcie bokiem po publikacji | usunięto tag Orientation | `jpegtran -perfect -rotate …` przed stripem (przepis 7) |
| blade kolory po publikacji | usunięty profil Adobe RGB | `--keep-icc` albo konwersja do sRGB (przepis 8) |
| `-m90` nic nie robi | jakość pliku już ≤ 90 | niższe `-m` albo `-S` |
| wynik większy niż `-S` | skokowy dobór jakości | cel z zapasem |
| `file argument(s) missing` | `--stdin` bez nazwy | dodaj `-` (przepis 11) |
| `file not found`, a kod 0 | brak pliku nie zmienia kodu wyjścia | kontroluj listę i stderr |
| pliki urosły po `jpegtran -optimize` | zapis baseline zamiast progresywnego | jpegoptim albo `jpegtran -progressive` |
| `[WARNING]`, plik po „optymalizacji” większy | plik uszkodzony albo ucięty | `--nofix -n` do wykrycia, a potem nowa kopia od klienta (przepis 13) |

## Checklista

- [ ] Praca na kopii albo z `-d` (i sprawdzona kompletność katalogu wyniku).
- [ ] Najpierw `-n` na próbce; ustawienie `-m` dobrane porównaniem SSIM i wzrokowym.
- [ ] Przy czyszczeniu metadanych `-f`, `--keep-icc` dla zdjęć spoza sRGB, a orientacja wcześniej
  utrwalona w pikselach.
- [ ] Wynik sprawdzony: `exiftool` (GPS, autor, ICC), `magick identify` (wymiary), rozmiary i CSV.
- [ ] Przy wielu plikach `xargs -P`, a nazwy przez `-print0`.

## Ścieżka nauki

1. **Podstawy:** tryb bezstratny, `-n`, `-d`, odczyt linii wyniku (przepisy 1–2, 5).
2. **Jakość:** `-m`, `-S`, pomiar SSIM, progresywność (przepisy 3–4).
3. **Metadane:** `--strip-*`/`--keep-*`, `-f`, orientacja, ICC (przepisy 6–8).
4. **Produkcja:** partie równoległe, CSV, zachowanie dat i uprawnień, potoki, wymiary przed jakością,
   kontrola uszkodzeń, CMYK, raport w DuckDB, dobór jakości pod SSIM (przepisy 9–16).
5. **Szerzej:** porównanie z `cjpegli`, `cwebp` i `avifenc` oraz decyzja o formacie dla strony.

## Licencja

jpegoptim: **GNU GPL w wersji 2 lub nowszej** („either version 2 of the License, or (at your option)
any later version” w `/usr/share/doc/jpegoptim/copyright`). Uruchamianie go jako narzędzia nie nakłada
warunków na optymalizowane pliki. Prawa do zdjęć wynikają z ich licencji, np. warunków kolekcji
w `zasoby/zdjecia`.
