---
name: optipng
description: "Bezstratnie zmniejsza pliki PNG (optipng 7.9.1): dobiera filtry i parametry kompresji DEFLATE, redukuje RGB do palety, głębię bitową i kanał alfa, gdy obraz na to pozwala, odczytuje też BMP, GIF, PNM i TIFF, naprawia uszkodzone strumienie (-fix), próbuje zapis na sucho (-simulate). Używaj zawsze, gdy PNG ma zostać piksel w piksel taki sam, a ma ważyć mniej: zrzuty ekranu, ikony, grafiki UI i logo do repozytorium albo na stronę, także gdy zlecenie mówi tylko „zoptymalizuj PNG” albo „odchudź obraz bez straty”. Stratne zmniejszenie do palety robi pngquant, bezstratny wielowątkowy odpowiednik to oxipng, a zdjęcia zapisuj w JPEG, WebP lub AVIF."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-1269"
  program: "optipng"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "7.9.1"
---

# optipng — bezstratna optymalizacja PNG

`optipng` przepakowuje PNG tak, by piksele zostały identyczne, a plik był mniejszy. Próbuje kombinacji
filtrów wierszy i ustawień DEFLATE, a przed tym upraszcza zapis obrazu: pełny kolor RGB z kilkudziesięcioma
barwami zamienia na paletę, zbędny kanał alfa usuwa, nadmiarową głębię bitową zmniejsza. Przy grafice
płaskiej (zrzuty ekranu, ikony, interfejsy) zysk bywa większy niż połowa pliku, przy zdjęciach — kilka procent.

## Kiedy `optipng`, a kiedy inny program

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| PNG ma być piksel w piksel taki sam, ale mniejszy | `optipng` albo `oxipng` | obie metody są bezstratne |
| duży wsad PNG, liczy się czas | `oxipng` | wielowątkowy |
| naprawa uszkodzonego PNG, zapis na sucho, odczyt BMP, GIF, PNM, TIFF | `optipng` | ma `-fix`, `-simulate` i własne czytniki formatów |
| PNG może stracić kolory (zrzut, UI, logo z alfą) i ma być kilka razy mniejszy | `pngquant`, potem `optipng` albo `oxipng` | kwantyzacja jest stratna |
| zdjęcie | `mozjpeg-cjpeg`, `cwebp`, `avifenc` | PNG nie nadaje się do zdjęć |
| zmiana wymiarów, przycięcie, konwersja koloru | `magick` | `optipng` nie przetwarza pikseli |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `optipng` → `/danaco-nexus/danaco-programs/bin/optipng` → `/usr/bin/optipng` (pakiet systemowy) |
| wersja | `OptiPNG version 7.9.1` |
| tryb | CPU, jeden wątek, bez okna |
| domyślne zachowanie | **nadpisuje plik wejściowy** (bez kopii); `-out`, `-dir` kierują wynik gdzie indziej |
| kody wyjścia | 0 sukces, także „już zoptymalizowany”; 1 błąd pliku wejściowego albo wywołania |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-o0` … `-o7` | poziom wysiłku (domyślnie `-o2`); `-o0` tylko przepisuje plik, wyższe próbują więcej kombinacji |
| `-out PLIK` | zapis wyniku do wskazanego pliku; jedno wejście |
| `-dir KATALOG` | zapis wyników do katalogu (musi istnieć), nazwy bez zmian |
| `-clobber` | pozwala nadpisać istniejący plik wyjściowy |
| `-simulate` | próba bez zapisu; pokazuje, ile plik by stracił |
| `-fix` | naprawia odzyskiwalne błędy w wejściu |
| `-preserve` | zachowuje atrybuty pliku (czas, prawa) |
| `-quiet` | tylko błędy; w skryptach |
| `-nx`, `-nc`, `-np`, `-nb` | wyłączają redukcje: wszystkie, kolorów, palety, głębi bitowej |
| `-snip` | wycina pierwszą klatkę z animowanych formatów |

## Zasady

1. **Domyślnie plik jest nadpisywany.** Pracuj na kopii albo podaj `-out` lub `-dir`; po nadpisaniu nie ma
   drogi powrotu poza kosz katalogu lub git.
2. **`-o2` wystarcza.** Na grafice testowej `-o5` i `-o7` dały dokładnie ten sam rozmiar co `-o2`, a trwały
   kilkukrotnie dłużej. Wyższy poziom ma sens dopiero przy dużych, złożonych obrazach — zmierz na swoim pliku
   z `-simulate`.
3. **Redukcja do palety to główne źródło zysku.** Obraz RGB z 54 kolorami zszedł z 6071 do 2665 bajtów (−56%);
   z `-nx` tylko do 4501. Nie wyłączaj redukcji bez powodu — dopiero gdy odbiorca wymaga zapisu RGB.
4. **Powtórne uruchomienie jest bezpieczne.** Komunikat `is already optimized` i kod 0 oznaczają brak zysku.
5. **`-fix` zmienia obraz.** Na uciętym pliku naprawa zwraca poprawny, ale okrojony PNG (w próbie 353 bajty
   z jednym kolorem). Po `-fix` zawsze obejrzyj wynik.
6. **Wynik `-out` wymaga jednego wejścia.** Dla wielu plików użyj `-dir` albo pętli.
7. **Lepsza kompresja po stracie.** Gdy strata jest dozwolona, najpierw `pngquant`, potem `optipng` lub `oxipng`.

## Przepisy

Obrazy testowe powstają przez `magick`: niebieski pasek, pomarańczowy prostokąt i zielone koło na białym tle.

### 1. Bezstratna optymalizacja i redukcja do palety

```bash przepis
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' -fill '#e0662a' \
  -draw 'roundrectangle 40,120 360,360 12,12' -fill '#22aa66' -draw 'circle 480,260 480,170' PNG24:ui.png
optipng -o2 -out wynik.png ui.png > log.txt 2>&1
grep -o 'Reducing image to 8 bits/pixel, [0-9]* colors in palette' log.txt
przed=$(stat -c %s ui.png)
po=$(stat -c %s wynik.png)
echo "przed=$przed po=$po"
test "$po" -lt "$przed" && echo "mniejszy"
# oczekiwane: Reducing image to 8 bits/pixel, 54 colors in palette
# oczekiwane: mniejszy
```

### 2. Wyłączenie redukcji: zapis RGB zostaje większy

```bash przepis
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' -fill '#e0662a' \
  -draw 'roundrectangle 40,120 360,360 12,12' -fill '#22aa66' -draw 'circle 480,260 480,170' PNG24:ui.png
optipng -quiet -o2 -out z-redukcja.png ui.png
optipng -quiet -o2 -nx -out bez-redukcji.png ui.png
test "$(stat -c %s z-redukcja.png)" -lt "$(stat -c %s bez-redukcji.png)" && echo "paleta-mniejsza"
# oczekiwane: paleta-mniejsza
```

### 3. Domyślne nadpisanie, powtórka i zapis na sucho

```bash przepis
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' PNG24:a.png
przed=$(stat -c %s a.png)
optipng -simulate -o2 a.png > sym.txt 2>&1
grep -o 'No output: simulation mode.' sym.txt
test "$(stat -c %s a.png)" -eq "$przed" && echo "plik-bez-zmian"
optipng -quiet -o2 a.png
test "$(stat -c %s a.png)" -lt "$przed" && echo "nadpisany-mniejszy"
optipng -o2 a.png 2>&1 | grep -o 'is already optimized'
# oczekiwane: No output: simulation mode.
# oczekiwane: plik-bez-zmian
# oczekiwane: nadpisany-mniejszy
# oczekiwane: is already optimized
```

### 4. Poziomy wysiłku

```bash przepis
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' -fill '#e0662a' \
  -draw 'roundrectangle 40,120 360,360 12,12' -fill '#22aa66' -draw 'circle 480,260 480,170' PNG24:ui.png
optipng -quiet -o0 -out o0.png ui.png
optipng -quiet -o2 -out o2.png ui.png
optipng -quiet -o7 -out o7.png ui.png
test "$(stat -c %s o0.png)" -gt "$(stat -c %s o2.png)" && echo "o0-wieksze-od-o2"
test "$(stat -c %s o2.png)" -eq "$(stat -c %s o7.png)" && echo "o7-bez-dodatkowego-zysku"
# oczekiwane: o0-wieksze-od-o2
# oczekiwane: o7-bez-dodatkowego-zysku
```

`-o0` tylko przepisuje plik bez prób, więc ma rozmiar bliski oryginału. Na tej grafice `-o7` nie dał zysku nad `-o2`.

### 5. Uszkodzony plik: błąd, kod 1 i naprawa -fix

```bash przepis
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' -fill '#e0662a' \
  -draw 'roundrectangle 40,120 360,360 12,12' -fill '#22aa66' -draw 'circle 480,260 480,170' PNG24:ui.png
head -c 5000 ui.png > obciety.png
optipng -o2 -out n1.png obciety.png > blad.txt 2>&1 || echo "kod=$?"
grep -o 'Rerun OptiPNG with -fix enabled' blad.txt
optipng -fix -quiet -o2 -out n2.png obciety.png && echo "naprawiono"
test "$(stat -c %s n2.png)" -lt 1000 && echo "wynik-okrojony-obejrzyj"
# oczekiwane: kod=1
# oczekiwane: Rerun OptiPNG with -fix enabled
# oczekiwane: naprawiono
# oczekiwane: wynik-okrojony-obejrzyj
```

### 6. Brak pliku i błędne wywołanie

```bash przepis
optipng nie-ma.png > brak.txt 2>&1 || echo "kod=$?"
grep -o "Can't open the input file" brak.txt
magick -size 8x8 xc:red PNG24:a.png
magick -size 8x8 xc:blue PNG24:b.png
optipng -quiet -out razem.png a.png b.png 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: Can't open the input file
# oczekiwane: -out requires one input file
```

### 7. Wsad do osobnego katalogu skryptem paczki

```bash przepis
mkdir -p we
magick -size 600x400 xc:white -fill '#1a2b6d' -draw 'rectangle 0,0 600,60' -fill '#e0662a' \
  -draw 'roundrectangle 40,120 360,360 12,12' PNG24:we/ui.png
magick -size 64x64 xc:white -fill '#d33' -draw 'circle 32,32 32,4' PNG24:we/ikona.png
sh "$SKILL_DIR/scripts/optymalizuj-katalog.sh" we wy
ls wy
# oczekiwane: razem
# oczekiwane: błędów: 0
# oczekiwane: ikona.png
# oczekiwane: ui.png
```

## Łańcuchy z innymi programami

- **Stratnie, potem bezstratnie:** skalowanie (`magick`) → `pngquant --quality=65-95` → `optipng -o2`
  albo `oxipng -o 4`. Kwantyzacja przed `optipng` daje największy zysk.
- **Weryfikacja bez straty:** `magick compare -metric AE przed.png po.png null:` zwraca 0 dla identycznych pikseli.
- **Zdjęcia:** nie trzymaj w PNG; `cwebp`, `avifenc`, `mozjpeg-cjpeg`.
- **Wsad wielu plików w czasie:** `oxipng` korzysta z kilku wątków.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał zniknął, plik jest mniejszy | domyślne nadpisanie | `-out` albo `-dir`, kopia przed uruchomieniem |
| `The option -out requires one input file` | kilka plików z `-out` | `-dir KATALOG` albo pętla |
| `Recoverable errors … Rerun with -fix`, kod 1 | uszkodzony strumień | `-fix`, potem obejrzyj wynik |
| `Can't open the input file`, kod 1 | zła ścieżka | sprawdź nazwę i prawa |
| zysk 0 przy dużym zdjęciu | PNG zdjęcia jest już gęsty | zmień format na JPEG, WebP, AVIF |
| `-dir` bez efektu | katalog wynikowy nie istnieje | `mkdir -p` przed uruchomieniem |
| wiele minut na jednym pliku | `-o7` na dużym obrazie | wróć do `-o2`, sprawdź `-simulate` |

## Pliki paczki

- `scripts/optymalizuj-katalog.sh` — uruchom, gdy cały katalog PNG ma trafić zoptymalizowany do osobnego
  katalogu z tabelą rozmiarów przed i po; oryginały zostają nietknięte.

## Powiązane programy

`oxipng` (wielowątkowy odpowiednik), `pngquant` (stratna kwantyzacja przed optymalizacją), `magick`
(przygotowanie i porównanie obrazów), `cwebp`, `avifenc`, `mozjpeg-cjpeg` (formaty dla zdjęć),
`ssimulacra2` (miara jakości po stratnej obróbce).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `optipng` · danaco-id-1269 · plik `SKILL.md`
