---
name: oxipng
description: "Bezstratnie optymalizuje pliki PNG i APNG (oxipng 10.2.1, Rust, wielowątkowy): lepsza kompresja DEFLATE albo Zopfli, redukcja palety i głębi bez zmiany pikseli, usuwanie zbędnych metadanych, całe katalogi rekurencyjnie. Używaj zawsze, gdy PNG opuszcza serwer (strona, aplikacja, dokumentacja, druk wymagający PNG) albo kończy łańcuch po magick, vips, Blenderze, resvg czy zrzucie ekranu, a utrata jakości jest niedopuszczalna; także przy naprawie PNG z błędną sumą CRC. Gdy dopuszczalna jest strata (paleta), najpierw pngquant, potem oxipng."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0982"
  program: "oxipng"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "10.2.1"
---

# oxipng

Bezstratna optymalizacja PNG: program przepakowuje dane obrazu, próbując wielu filtrów predykcji
i ustawień kompresora, i zapisuje najmniejszy wynik. Odczytany obraz jest pikselowo identyczny
z oryginałem, więc `oxipng` można bezpiecznie wstawić na koniec każdego łańcucha grafiki.

## Kiedy `oxipng`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| PNG z grafiką płaską (UI, logo, ikony, zrzuty, diagramy) przed wdrożeniem | `oxipng -o 4 -s` |
| PNG ze zdjęciem albo szumem, format PNG wymagany | `pngquant`, potem `oxipng` (przepis 4) |
| zdjęcie, format dowolny | `cwebp`, `avifenc`, `cjxl` — PNG nie skompresuje szumu |
| skalowanie, kadrowanie, zmiana formatu | `magick`, `vips`, `sharp`, a `oxipng` na końcu |
| ostatnie procenty kosztem minut | `oxipng -o max -z` na małych plikach |

Na zdjęciu z szumem `oxipng` oszczędza ułamek procenta (próba 2,44 MiB, zysk 0,54%), bo dane bez
powtarzalnej struktury mają twardy sufit bezstratnej kompresji. Nie podnoś wtedy poziomu — zmień metodę.

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `oxipng` (`/danaco-nexus/danaco-programs/bin/oxipng`) |
| wersja | 10.2.1 |
| tryb | CPU, wielowątkowo (wątki = rdzenie), bez okna, bez modeli |
| zachowanie domyślne | **nadpisuje plik wejściowy w miejscu** |

```bash
oxipng [opcje] PLIK... | KATALOG
oxipng -o 4 -s --out wynik.png wejscie.png
```

Pracuj na kopii albo zapisuj obok (`--out PLIK`, `--dir KATALOG`), bo program nie robi kopii oryginału.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-o 0…6`, `-o max` | poziom; domyślny `2`. `3` i wyżej włączają przeszukiwanie (`--brute`), skok jakości między `2` a `4` jest duży i tani |
| `-s` (`--strip safe`) | usuwa komentarze, EXIF, `tIME`; zachowuje profil barw (`iCCP`, `sRGB`, `cICP`), `pHYs` i animację APNG |
| `--strip all` | usuwa też profil ICC i klatki APNG (animacja staje się obrazem statycznym) |
| `-a` (`--alpha`) | zmienia kolor w pełni przezroczystych pikseli; czasem mniejszy plik |
| `-z` (`--zopfli`) | kompresor Zopfli: o rząd wielkości wolniejszy, kilka procent mniej |
| `-d` (`--dry-run`) | raport bez zapisu |
| `--out PLIK`, `--dir KAT`, `--stdout` | wynik obok zamiast w miejscu |
| `-r` | katalogi rekurencyjnie; z `--dir` wyniki lądują **płasko** w jednym katalogu |
| `-t N`, `--timeout S`, `--max-raw-size R` | limity wątków, czasu i rozmiaru w automatyzacji |
| `--fix` | ignoruje błędne sumy CRC (naprawa uszkodzonego pliku) |
| `--force` | zapisuje nawet wynik większy od wejścia |

Pełna tabela poziomów z pomiarami i opis chunków PNG: `references/poziomy-i-chunki.md`.

## Zasady

1. Do produkcji używaj `-o 4 -s`; `-o max` testuj obok `-o 4`, bo wyższy poziom nie zawsze wygrywa
   (kompresja to przeszukiwanie heurystyczne, na próbce `-o 5` dał większy plik niż `-o 4`).
2. `-z` tylko na małych, często serwowanych plikach (favicon, logo w stopce). Na ikonie 64×64
   `-o max -z` trwa około 0,6 s, na dużych teksturach minuty.
3. `--strip all` zabiera profil ICC i animację. W materiałach do druku i dla APNG zostań przy `-s`.
4. Bez `--force` program nie zapisze wyniku większego od wejścia — to dobre zabezpieczenie.
5. `-r --dir` spłaszcza strukturę katalogów: pliki o tej samej nazwie z różnych podkatalogów nadpiszą się.
   Gdy nazwy się powtarzają, optymalizuj w miejscu na kopii drzewa.
6. Komunikat „Removing bKGD chunk as it no longer matches the image data” jest oczekiwany i nieszkodliwy.
7. W automatyzacji bez nadzoru ustaw `--timeout` albo `--max-raw-size`.
8. Bezstratność sprawdzisz `magick compare -metric AE przed.png po.png null:` — wynik `0`.

## Przepisy

Każdy przepis tworzy własne dane (ImageMagick) i działa w pustym katalogu. Kod 99 z `pngquant` oznacza,
że obraz nie mieści się w żądanym progu jakości `--quality` — obniż dolną granicę.

### 1. Optymalizacja grafiki płaskiej do wdrożenia i kontrola bezstratności

```bash przepis
magick -size 800x600 gradient:navy-white -font DejaVu-Sans -pointsize 60 -fill black -annotate +100+300 'Danaco test' plaski.png
oxipng -q -o 4 -s --out wynik.png plaski.png
test "$(stat -c %s wynik.png)" -lt "$(stat -c %s plaski.png)" && echo mniejszy
magick compare -metric AE plaski.png wynik.png null: 2>&1; echo
# oczekiwane: mniejszy
# oczekiwane: 0
```

Na tej próbie (800×600) `-o 2` daje 26,6% zysku w 0,17 s, `-o max -s` 36,7% w 0,33 s.

### 2. Próba na sucho przed nadpisaniem ważnego pliku

```bash przepis
magick -size 400x300 xc:white -fill '#2a6' -draw 'rectangle 50,50 350,250' plik.png
przed=$(md5sum < plik.png)
oxipng -o 4 -d plik.png 2>&1 | tail -1
test "$przed" = "$(md5sum < plik.png)" && echo plik-nietkniety
# oczekiwane: Dry run
# oczekiwane: plik-nietkniety
```

### 3. Wsad katalogu z wynikami w osobnym katalogu

```bash przepis
mkdir -p wejscie/pod wyjscie
magick -size 300x200 gradient:red-blue wejscie/a.png
magick -size 64x64 xc:none -fill '#d33' -draw 'circle 32,32 32,4' wejscie/pod/b.png
oxipng -q -o 2 -s -r --dir wyjscie wejscie
ls wyjscie
# oczekiwane: a.png
# oczekiwane: b.png
```

`b.png` trafia do `wyjscie/`, nie do `wyjscie/pod/` — wynik jest płaski.

### 4. Zdjęcie w PNG: najpierw pngquant, potem oxipng

```bash przepis
magick -size 600x400 plasma:fractal -seed 7 zdjecie.png
oxipng -q -o 2 --out tylko-oxipng.png zdjecie.png
pngquant --quality=50-85 --force --output paleta.png zdjecie.png
oxipng -q -o 4 -s paleta.png
a=$(stat -c %s tylko-oxipng.png); b=$(stat -c %s paleta.png)
test "$b" -lt "$a" && echo "lancuch-mniejszy $a -> $b"
# oczekiwane: lancuch-mniejszy
```

### 5. Naprawa PNG z uszkodzoną sumą CRC

```bash przepis
magick -size 120x80 xc:white -fill black -draw 'line 0,0 119,79' wzorzec.png
python3 -c "import sys;d=bytearray(open('wzorzec.png','rb').read());i=d.find(b'IDAT');n=int.from_bytes(d[i-4:i],'big');d[i+4+n]^=0xFF;open('zly.png','wb').write(d)"
oxipng -o 2 --out wynik.png zly.png 2>&1 | grep -o 'CRC mismatch' || true
oxipng -q -o 2 --fix --force --out naprawiony.png zly.png
magick compare -metric AE wzorzec.png naprawiony.png null: 2>&1; echo
# oczekiwane: CRC mismatch
# oczekiwane: 0
```

`--force` jest potrzebne, bo naprawiony plik bywa większy od uszkodzonego. Przy uciętych danych
obrazu `--fix` nie pomoże — obejrzyj wynik.

### 6. Favicon z kompresorem Zopfli

```bash przepis
magick -size 64x64 xc:none -fill '#d33' -draw 'circle 32,32 32,4' ikona.png
oxipng -o max -z --out ikona-min.png ikona.png 2>&1 | grep -o 'Total saved.*'
# oczekiwane: Total saved
```

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (32 rdzenie): grafika 800×600 — `-o 2` 0,17 s, `-o max -s`
0,33 s; ikona 64×64 z `-z` — 0,6 s. Na współdzielonym serwerze przy dużych wsadach dodaj `nice -n 10`
i `-t 8`.

## Pliki paczki

- `references/poziomy-i-chunki.md` — czytaj, gdy dobierasz poziom `-o` do typu grafiki albo musisz
  wiedzieć, które chunki PNG usuwa `-s`, a które `--strip all`.

## Powiązane programy

`pngquant` (stratna paleta przed `oxipng`), `cwebp`, `avifenc`, `cjxl` (formaty dla zdjęć),
`magick`, `vips` (przetwarzanie przed optymalizacją), `ect` (PNG i JPEG w jednym wsadzie, pliki `.gz`;
wyniki na PNG mieszane wobec `oxipng`, przy ważnych plikach porównaj oba). Program `optipng` wycofano
z rejestru 02.10.2026: `optipng -o2` był 3,4 raza wolniejszy i dawał większe pliki. Odpowiedniki opcji `optipng`: `-simulate` → `-d`, `-out`/`-dir` → `--out`/`--dir`,
`-fix` → `--fix`, `-preserve` → `-p`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oxipng` · danaco-id-0982 · plik `SKILL.md`
