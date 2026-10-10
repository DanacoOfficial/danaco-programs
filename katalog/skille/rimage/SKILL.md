---
name: rimage
description: "rimage 0.14.0 optymalizuje i skaluje zdjęcia wsadowo jednym poleceniem koderami MozJPEG, WebP, AVIF, JPEG XL i OxiPNG: zmiana rozmiaru, kwantyzacja palety, usuwanie metadanych, katalog wynikowy, przyrostki nazw i kopia @backup oryginału. Używaj zawsze, gdy zdjęcia klienta mają trafić na stronę w mniejszych plikach (JPEG, WebP, AVIF w kilku szerokościach do elementu picture), gdy trzeba dobrać jakość do progu dssim albo gdy rimage nadpisał oryginał. Pełną kontrolę jednego kodera dają avifenc, cwebp i cjpegli, a wsad do docelowego rozmiaru pliku caesiumclt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0992
  program: rimage
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.14.0"
---

# rimage

rimage zamienia obrazy wejściowe na jeden z wybranych formatów, skalując je w tym samym przebiegu. Najczęstsze
zlecenie to zdjęcia klienta na stronę: mniejsze pliki w kilku szerokościach i w formatach nowej generacji. Dwie rzeczy
decydują o wyniku: dobór jakości do progu, który da się zmierzyć (a nie do liczby „na oko"), oraz bezpieczne zapisywanie, bo
rimage domyślnie potrafi nadpisać oryginał.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rimage` 0.14.0 → `/danaco-nexus/danaco-programs/bin/rimage` |
| kodery (pierwszy argument) | `mozjpeg` (zalecany), `jpeg`, `webp`, `avif`, `jpeg_xl`, `oxipng`, `png`, `qoi`, `ppm`, `farbfeld` |
| czas | zdjęcie 1200 × 800: MozJPEG i WebP poniżej 0,4 s, AVIF 1,2 s, JPEG XL 0,3 s, OxiPNG 1,1 s |
| `jpeg_xl` | domyślnie bezstratny: 4,47 MB → 3,68 MB (−17,8%), nie służy do ostrej redukcji rozmiaru |
| EXIF | dla PNG ostrzeżenie `failed to read EXIF metadata: No metadata found!` jest nieszkodliwe |
| ocena jakości | `dssim` (0 = identyczne, wyżej = gorzej), dekodowanie WebP i AVIF przez `magick` |

## Zasady bezpieczeństwa

- **Zapis w miejscu**: koder o tym samym rozszerzeniu co wejście bez `-d` nadpisuje plik (zmierzone: `a.jpg` 232 082 B → 47 269 B bez pytania).
  Zawsze podawaj `-d KATALOG`.
- `-b` (`--backup`) zachowuje oryginał jako `nazwa@backup.jpg`; `--suffix=PRZYROSTEK` dopisuje przyrostek do nazwy wyniku (`--suffix=-800` daje `foto-800.webp`; przy wartości z `-` konieczny jest znak `=`).
- Lista plików z pliku działa tylko pod nazwą dokładnie `file.list`; inna nazwa (`lista.txt`) daje błąd formatu.
- `-t N` przetwarza N obrazów naraz (domyślnie 1); na współdzielonym serwerze najwyżej 4.

## Droga pracy

1. Ustal formaty i szerokości (`references/formaty-i-jakosc.md`): zwykle AVIF, WebP i JPEG w 2–4 szerokościach.
2. Dobierz jakość pod próg: `scripts/dobierz-jakosc.sh oryginal.png webp 0.0025` zwraca najniższą jakość, która mieści się w progu dssim.
3. Przetwórz wsad: `scripts/optymalizuj-zdjecia.sh wejscie/ wyjscie/ --szerokosci 800,1600 --formaty avif,webp,jpg`.
4. Sprawdź raport (rozmiary, oszczędność) i obejrzyj jedno zdjęcie z każdego formatu (powiększenie 100%).
5. Opublikuj z `<picture>` i `srcset` według `references/formaty-i-jakosc.md`.

## Przepisy

### Wersja

```bash przepis
rimage --version
# oczekiwane: rimage 0.14.0
```

### Zmiana rozmiaru i kodowanie MozJPEG z raportem oszczędności

```bash przepis
magick -size 1200x800 plasma:fractal -blur 0x1 foto.png
mkdir wynik
rimage mozjpeg -q 78 --resize 800w -d wynik --no-progress foto.png 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^Total'
identify -format '%wx%h\n' wynik/foto.jpg
# oczekiwane: Total:
# oczekiwane: 800x533
```

### Wsad: kilka szerokości i formatów jednym skryptem

```bash przepis
mkdir wejscie
magick -size 1600x1000 plasma:fractal -blur 0x1 wejscie/foto.png
bash "$SKILL_DIR/scripts/optymalizuj-zdjecia.sh" wejscie wyjscie --szerokosci 400,800 --formaty webp,jpg > raport.txt
ls wyjscie
grep -c 'foto' raport.txt
# oczekiwane: foto-400.jpg
# oczekiwane: foto-800.webp
```

### Nadpisanie oryginału i kopia @backup

```bash przepis
magick -size 1200x800 plasma:fractal -blur 0x1 a.png
magick a.png a.jpg
przed=$(stat -c %s a.jpg)
rimage mozjpeg -q 70 -b --no-progress a.jpg > /dev/null 2>&1
test "$(stat -c %s a.jpg)" -lt "$przed" && echo "oryginał nadpisany mniejszym plikiem"
test "$(stat -c %s 'a@backup.jpg')" -eq "$przed" && echo "kopia zachowana"
# oczekiwane: oryginał nadpisany mniejszym plikiem
# oczekiwane: kopia zachowana
```

### Dobór jakości do progu dssim

```bash przepis
magick -size 1000x700 plasma:fractal -blur 0x1 zrodlo.png
bash "$SKILL_DIR/scripts/dobierz-jakosc.sh" zrodlo.png jpg 0.003
# oczekiwane: najniższa jakość
# oczekiwane: dssim
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał zniknął | koder o tym samym rozszerzeniu bez `-d` | `-d katalog` albo `-b`; skrypty paczki zawsze używają `-d` |
| `is a image file, but no decoder` lub błąd formatu dla listy | plik z listą nie nazywa się `file.list` | zmień nazwę na `file.list` |
| AVIF trwa wielokrotnie dłużej | niski `--speed` (domyślnie 6) | `--speed 8` dla dużych wsadów, kosztem rozmiaru |
| za duże pliki mimo `-q` | `-q` ma inną skalę w każdym koderze (AVIF domyślnie 50, MozJPEG 75) | dobieraj jakość pomiarem (`dobierz-jakosc.sh`) |
| bladsze kolory na logo | podpróbkowanie 4:2:0 w MozJPEG | `--subsample 1` albo format bezstratny dla grafiki |
| animacja zmienia się w jedną klatkę | AVIF i WebP tylko statyczne | `ffmpeg` lub `gifsicle` dla animacji |
| `jpeg_xl` prawie nie zmniejsza | tryb domyślnie bezstratny | użyj jakości stratnej albo innego kodera |
| za dużo wątków | `-t` powyżej liczby rdzeni | `-t 4` na wspólnym serwerze |
| `dssim` odmawia | inne wymiary obrazów lub format WebP, AVIF | dekoduj `magick plik.webp plik.png`, nie skaluj wyniku |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/formaty-i-jakosc.md` | wybór formatu i jakości, zmierzone zależności dssim od `-q`, szablon `<picture>` |
| `references/wsad-i-opcje.md` | opcje ogólne i preprocesory: `--resize`, `--quantization`, `--strip`, `--metadata`, `-r`, `--filter` |
| `scripts/optymalizuj-zdjecia.sh` | wsad katalogu do kilku szerokości i formatów z raportem rozmiarów |
| `scripts/dobierz-jakosc.sh` | wyszukiwanie najniższej jakości spełniającej próg dssim |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rimage` · danaco-id-0992 · plik `SKILL.md`
