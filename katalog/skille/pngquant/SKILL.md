---
name: pngquant
description: "pngquant 4.0.3 na serwerze Danaco: stratna kompresja PNG przez paletę do 256 kolorów z przezroczystością i ditheringiem, zwykle 2–4 razy mniejsze pliki; --quality min-max (kod 99), --skip-if-larger (kod 98), --ext do wsadów, stdin/stdout. Zawiera pomiary SSIM dla zrzutów, ilustracji, mockupów i zdjęć, łańcuch pngquant z oxipng (kolejne 6–36%), porównanie z WebP i AVIF, ocenę jakości obrazów z alfą oraz obsługę profili ICC i --strip. Sięgaj, gdy pada: zmniejsz PNG, kompresja PNG, PNG z przezroczystością na stronę, pngquant, optymalizacja zrzutów ekranu."
---

# pngquant 4.0.3 — stratna kompresja PNG przez paletę do 256 kolorów

pngquant zamienia 24- i 32-bitowy PNG na PNG z paletą do 256 kolorów, także z przezroczystością
(typ `PaletteAlpha`). Dobiera kolory i rozprasza błąd ditheringiem, dzięki czemu plik jest zwykle
2–4 razy mniejszy, a przy normalnym oglądaniu różnicy nie widać. To metoda **stratna**. Bezstratne
narzędzia (`oxipng`) tylko przepakowują te same piksele.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`)
w `$TMPDIR/rozb/pq`. Materiał testowy pochodzi z zasobów serwera:

| Plik | Rozmiar | Kolorów | Źródło |
|---|---|---|---|
| `zrzut.png` | 640x400, 138 397 B | 982 | zrzut ekranu z katalogu skilli |
| `ilustracja.png` | 2368x1296, 838 838 B | 113 929 | zestaw ilustracji `zasoby/grafika` |
| `mockup.png` | 1600x1067, 1 552 091 B | 31 501 | render wizytówki `zasoby/sceny-mockupow` |
| `zdjecie.png` | 1200x800, 1 514 111 B | 81 759 | zdjęcie z `zasoby/zdjecia` |
| `logo-alfa.png` | 512x512 z kanałem alfa, 104 539 B | — | render SVG z gradientem i półprzezroczystością |

## Do czego służy i kiedy sięgać

- zrzuty ekranu, grafiki UI, ilustracje i ikony w PNG na stronę albo do aplikacji, gdy PNG ma zostać PNG-iem
  (przezroczystość, ostre krawędzie tekstu, zgodność);
- PNG z przezroczystością, którego nie można zamienić na JPEG;
- pierwszy, stratny krok przed `oxipng`, który po pngquant zmniejsza pliki o kolejne 6–36% (przepis 3);
- pakiety grafik z kontrolą jakości (`--quality`) i ochroną przed pogorszeniem (`--skip-if-larger`).

### Kiedy nie używać i czym zastąpić

Wyniki tego samego pliku po `pngquant` z `oxipng` zestawione z formatami stratnymi. SSIM liczony przez
`ffmpeg9 -lavfi ssim` względem oryginału:

| Plik | pngquant i oxipng | WebP `cwebp -q 85` | AVIF `avifenc -q 70` | Wniosek |
|---|---|---|---|---|
| zrzut ekranu | 34 542 B, SSIM **0,997** | 8 160 B, SSIM 0,963 | 5 743 B, SSIM 0,966 | PNG z paletą zachowuje ostry tekst; WebP i AVIF są mniejsze, ale rozmywają litery |
| ilustracja | 294 758 B, SSIM 0,991 | 85 684 B, SSIM 0,987 | 62 198 B, SSIM **0,995** | lepszy jest AVIF albo WebP |
| zdjęcie | 668 333 B, SSIM 0,990 | 202 064 B | 185 154 B | zdjęć nie trzymaj w PNG: JPEG (`jpegoptim`, `cjpegli`), WebP, AVIF |

Kwantyzację potrafi też ImageMagick (`magick we.png -colors 256 PNG8:wy.png`):

| Plik | `magick … PNG8` | pngquant |
|---|---|---|
| zrzut | 40 279 B, SSIM 0,984, 0,16 s | 54 104 B, SSIM **0,997**, 0,03 s |
| ilustracja | 306 664 B, SSIM 0,988, 0,95 s | 319 002 B, SSIM **0,991**, 0,38 s |

pngquant jest kilka razy szybszy i daje lepszą jakość. Plik z magick jest trochę mniejszy, bo jakość
jest niższa. Po `oxipng` przewaga rozmiaru magick znika (przepis 3).

Kiedy nie używać:

- materiał musi zostać piksel w piksel identyczny (dowód, źródło do edycji); wtedy tylko `oxipng`;
- logo i ikony z kilkoma płaskimi kolorami są i tak małe; wystarczy `oxipng`, a pngquant może nie dać
  zysku (przepis 8);
- zdjęcia (tabela wyżej).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/usr/bin/pngquant`, **nie w `/danaco-nexus/danaco-programs/bin`**, ale w standardowym PATH |
| Wersja | `pngquant --version` → `4.0.3 (January 2023)`. Pakiet Ubuntu ma numer `2.18.0-1build3`, a program korzysta z systemowej biblioteki `libimagequant0` 4.4.1 |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, status „dziala”, zweryfikowano 2026-09-29, wywołanie `pngquant --quality=65-85 --skip-if-larger --output logo-min.png logo.png` |
| Towarzyszące | `oxipng` (`/danaco-nexus/danaco-programs/bin/oxipng`), `cwebp`/`dwebp`, `avifenc`, `magick`, `ffmpeg9` (SSIM) |

## Pliki tymczasowe i bezpieczeństwo danych

- pngquant nie tworzy plików tymczasowych ani pamięci podręcznej.
- **Nie nadpisuje bez `--force`**: `error: 'q.png' exists; not overwriting` (kod 15). Przy wsadzie
  `--ext .png --force` zastępuje oryginały, więc pracuj na kopii albo z innym rozszerzeniem
  (`--ext -min.png`).
- Wyniki zapisuj w projekcie, a próby w `$TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, nie w `~`.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| `LICZBA` (2–256) | maksymalna liczba kolorów (domyślnie 256) |
| `-o`, `--output PLIK` | wynik dla jednego pliku |
| `--ext SUFIKS` | wsad: nazwa wyniku, np. `-min.png`, albo `.png` z `--force` do nadpisania; wyklucza się z `--output` |
| `-f`, `--force` | nadpisuj istniejące pliki |
| `--quality MIN-MAX` | zakres jakości 0–100; poniżej MIN plik nie powstaje (kod 99) |
| `--skip-if-larger` | nie zapisuj, gdy wynik nie jest mniejszy (kod 98) |
| `-s`, `--speed N` | 1 (najlepsza kompresja) … 11 (najszybciej); domyślnie 4 |
| `--nofs`, `--floyd=0…1` | bez ditheringu albo jego siła |
| `--posterize N` | mniej bitów na kanał (np. dla ekranów RGB565) |
| `--strip` | usuń metadane: profil ICC (iCCP) i komentarze (przepis 7) |
| `-` | stdin i stdout (`pngquant - < we.png > wy.png`) |
| `--` | koniec opcji; stosuj przed nazwami plików w skryptach |

### Kody wyjścia (sprawdzone)

| Kod | Kiedy | Plik |
|---|---|---|
| 0 | sukces | zapisany |
| 15 | plik docelowy istnieje, brak `--force` | nie |
| 98 | `--skip-if-larger`, a wynik nie jest mniejszy | nie |
| 99 | `--quality` z minimum, którego nie da się osiągnąć (np. `97-100` na zdjęciu) | nie |

Przy wsadzie kod dotyczy całego wywołania. Partia z `--skip-if-larger` zakończyła się kodem 98, choć
większość plików została skompresowana. W skryptach traktuj 98 i 99 jako „pominięto”, a nie jako
awarię.

## Przepisy krok po kroku

### 1. Domyślna kwantyzacja i pomiar jakości

```bash
pngquant --force --output d/zrzut.png -- we/zrzut.png
ffmpeg9 -hide_banner -i we/zrzut.png -i d/zrzut.png -lavfi ssim -f null - 2>&1 | grep -o 'All:[0-9.]*'
```

| Plik | Przed | Po | Rozmiar | Czas | SSIM |
|---|---|---|---|---|---|
| zrzut | 138 397 B | 54 104 B | 39% | 0,03 s | 0,997 |
| ilustracja | 838 838 B | 319 002 B | 38% | 0,38 s | 0,991 |
| mockup | 1 552 091 B | 896 025 B | 57% | 0,35 s | 0,996 |
| zdjęcie | 1 514 111 B | 831 140 B | 54% | 0,27 s | 0,990 |
| logo-alfa | 104 539 B | 30 533 B | 29% | 0,05 s | 0,9987 po spłaszczeniu na biel |

Do SSIM używaj ffmpeg. `magick compare -metric SSIM` w IM 7.1.2 podaje miarę różnicy (0 dla
identycznych obrazów), a nie SSIM.

### 2. Obraz z przezroczystością: jak mierzyć jakość

```bash
magick we/logo-alfa.png -background white -flatten fl-a.png
magick d/logo-alfa.png  -background white -flatten fl-b.png
ffmpeg9 -hide_banner -i fl-a.png -i fl-b.png -lavfi ssim -f null - 2>&1 | grep -o 'All:[0-9.]*'   # 0.998703
magick we/logo-alfa.png -alpha extract a1.png; magick d/logo-alfa.png -alpha extract a2.png         # kanał alfa: 0.999399
```

SSIM liczone wprost na RGBA wyszło 0,583, bo porównuje też kolory pikseli całkowicie przezroczystych, a
pngquant je zmienia. Oceniaj obraz spłaszczony na tle, na którym będzie wyświetlany, oraz osobno kanał
alfa. Wynik ma typ `PaletteAlpha` i 256 kolorów. Krawędzie półprzezroczyste obejrzyj na ciemnym i jasnym
tle (`magick montage`).

### 3. Pełny łańcuch: pngquant, potem oxipng

```bash
pngquant --force --output min.png -- we.png && oxipng -q -o 4 min.png
```

| Plik | Oryginał | tylko oxipng | tylko pngquant | pngquant i oxipng | czas oxipng |
|---|---|---|---|---|---|
| zrzut | 138 397 | 98 538 | 54 104 | **34 542** | 0,21 s |
| ilustracja | 838 838 | 711 717 | 319 002 | **294 758** | 1,70 s |
| mockup | 1 552 091 | 1 258 264 | 896 025 | **764 791** | 0,73 s |
| zdjęcie | 1 514 111 | 1 456 305 | 831 140 | **668 333** | 0,26 s |
| logo-alfa | 104 539 | 64 524 | 30 533 | **28 692** | 0,20 s |

pngquant słabo kompresuje strumień `deflate`, a `oxipng -o 4` odzyskuje z tego kolejne 6–36%. Kolejność
musi być taka: najpierw stratna paleta, potem bezstratne dociśnięcie. Odwrotnie pngquant i tak zapisze
plik od nowa.

### 4. Kontrola jakości: `--quality`

```bash
pngquant --quality=65-80 --force --output q.png -- we/zdjecie.png; echo "kod=$?"
```

| Zakres | Kod | Rozmiar | SSIM |
|---|---|---|---|
| `90-100` | 0 | 831 140 B | 0,990 |
| `80-95` | 0 | 739 026 B | 0,987 |
| `65-80` | 0 | 410 878 B | 0,956 |
| `40-60` | 0 | 304 368 B | 0,930 |
| `97-100`, `99-100` | **99** | brak pliku | — |

MAX ogranicza liczbę kolorów (mniej kolorów oznacza mniejszy plik), a MIN jest progiem, poniżej którego
plik nie powstaje. Skala pngquant nie jest SSIM-em, więc próg dobierz na próbce i sprawdź wzrokiem.
Dla materiałów marki zacznij od `80-95`, dla miniatur i teł od `65-80`.

### 5. Nie pogarszaj plików już zoptymalizowanych

```bash
cp d/zrzut.png z1.png && oxipng -q -o 4 z1.png            # 34 542 B
pngquant --skip-if-larger --output z2.png -- z1.png; echo "kod=$?"   # kod=98, z2.png nie powstał
pngquant --output z3.png -- z1.png                         # bez ochrony: 54 099 B (większy)
```

Ponowne przepuszczenie już skwantyzowanego i dociśniętego pliku dałoby 54 099 B zamiast 34 542 B.
`--skip-if-larger` chroni przed tym przy powtarzanych partiach (np. CI na całym katalogu `public/`).

### 6. Szybkość a rozmiar i dithering

```bash
pngquant --speed 1  --output s1.png -- we.png
pngquant --speed 10 --output s10.png -- we.png
pngquant --nofs --output bez-ditheringu.png -- we.png
```

| Plik | `--speed 1` | `--speed 4` (domyślnie) | `--speed 10` | `--nofs` |
|---|---|---|---|---|
| zrzut | 54 104 B, 0,08 s | 54 104 B, 0,03 s | 73 293 B, 0,02 s | 54 047 B, SSIM 0,99697 |
| ilustracja | 317 803 B, 0,47 s | 319 002 B, 0,34 s | 473 336 B, 0,17 s | 260 986 B, SSIM 0,9943 |

Wysokie `--speed` powiększa plik o 35–48% przy niewielkim zysku czasu, więc zostaw domyślne 4.

Bez ditheringu ilustracja wyszła mniejsza, a SSIM nawet wyższy (0,9943 wobec 0,9910). SSIM karze
szum, który dithering dodaje celowo. Na płynnych gradientach brak ditheringu daje jednak widoczne pasy,
czego SSIM nie wyłapuje. Decyduj po obejrzeniu powiększenia: przy grafice płaskiej `--nofs`, przy
gradientach dithering.

### 7. Profile ICC i metadane

```bash
magick we/zrzut.png -set comment "Autor: Danaco" -profile /usr/share/color/icc/AdobeCompat-v2.icc icc.png
pngquant --force --output icc-q.png -- icc.png;          exiftool -s -ProfileDescription -Comment icc-q.png
pngquant --force --strip --output icc-s.png -- icc.png;  exiftool -s -ProfileDescription -Comment icc-s.png
```

Domyślnie pngquant **zachował** profil (`ProfileDescription: A98C`) i komentarz, a z `--strip` usunął oba.
Kolorów między profilami pngquant nie przelicza. Wartości Adobe RGB bez profilu zostaną wyświetlone
jak sRGB, czyli blado. Przed `--strip` przelicz obraz do sRGB
(`magick in.png -profile /usr/share/color/icc/sRGB-v2-magic.icc out.png`) albo nie usuwaj profilu.

### 8. Mała grafika z kilkoma kolorami

```bash
magick -size 8x8 xc:red -define png:color-type=3 maly.png     # 312 B
pngquant --output maly-q.png -- maly.png                        # 233 B
```

Na małych i płaskich plikach zysk jest niewielki, a `oxipng` daje podobny wynik bez strat. pngquant ma
sens tam, gdzie kolorów jest dużo (gradienty, antyaliasing, zrzuty).

### 9. Wsad równoległy z bezpiecznymi nazwami

```bash
pngquant --skip-if-larger --force --ext .png --quality=65-90 wsad/*.png          # sekwencyjnie: 1,96 s
ls wsad2/*.png | xargs -P 16 -n 5 pngquant --skip-if-larger --force --ext .png --quality=65-90   # 0,46 s
```

27 PNG z katalogu skilli (3,0 MB) skurczyło się do 908 KB. Równolegle praca trwała 4 razy krócej.
Wywołanie sekwencyjne zwróciło 98, a `xargs` 123 (któryś proces zwrócił kod niezerowy), bo część plików
pominięto przez `--skip-if-larger`. `--ext` z `--output` kończy się błędem `--ext and --output options
can't be used at the same time`. Nazwy ze spacjami podawaj przez `find -print0 | xargs -0`.

### 10. Potoki: SVG → PNG → pngquant → oxipng

```bash
rsvg-convert -w 512 logo.svg | pngquant - > logo-q.png && oxipng -q -o 4 logo-q.png
```

pngquant czyta stdin i pisze stdout, więc nie trzeba plików pośrednich. `oxipng` pracuje na pliku, więc
stoi na końcu łańcucha.

### 11. Liczba kolorów: mniej nie znaczy mniejszy plik

```bash
for k in 256 128 64 32 16 8; do pngquant $k --force --output k.png -- we/zrzut.png; oxipng -q -o 2 k.png; done
```

| Kolorów | Rozmiar po oxipng | SSIM |
|---|---|---|
| 256 | 34 604 B | 0,997 |
| 128 | **23 629 B** | 0,992 |
| 64 | 21 400 B | 0,971 |
| 32 | 25 749 B | 0,894 |
| 16 | 21 047 B | 0,706 |
| 8 | 22 226 B | 0,456 |

Przy małej liczbie kolorów dithering dodaje szum, który gorzej się kompresuje. Dlatego 32 kolory dały
większy plik niż 64, a jakość spadła gwałtownie. Dla tego zrzutu najlepsze było 128. Zamiast zgadywać,
podawaj `--quality`, które samo dobiera liczbę kolorów. Liczbę wpisuj tylko przy wymaganiach
technicznych (np. favicon z 16 kolorami).

### 12. `--posterize` dla ekranów o obniżonej głębi

```bash
for p in 0 2 4; do pngquant --posterize $p --force --output p.png -- we/logo-alfa.png; done
```

Wyniki: 30 533 B (0), 29 196 B (2) i 41 006 B (4). `--posterize` zaokrągla kanały do mniejszej liczby
bitów, co przydaje się, gdy obraz trafi na wyświetlacz ARGB4444 albo RGB565 (urządzenia wbudowane, gry).
Do stron WWW nie jest potrzebne i może plik powiększyć.

### 13. Pomijanie plików, które już mają paletę

```bash
magick identify -format '%f: %[type]\n' we/zrzut.png d/zrzut.png     # TrueColor / Palette
for f in *.png; do case "$(magick identify -format '%[type]' "$f")" in TrueColor|TrueColorAlpha) echo "$f";; esac; done
```

Plik z typem `Palette` albo `PaletteAlpha` przeszedł już kwantyzację, bo pngquant zapisuje taki właśnie
typ. Druga kwantyzacja tylko go pogorszy albo powiększy (przepis 5). Do partii wybieraj pliki
`TrueColor` i `TrueColorAlpha`, a paletowe przepuszczaj tylko przez `oxipng`.

### 14. Wywołanie z Pythona z obsługą kodów 98 i 99

```python
import subprocess, pathlib

def kompresuj(we: str, wy: str, jakosc: str = "65-90") -> str:
    """Zwraca 'ok', 'pominieto-wiekszy' albo 'pominieto-jakosc'; inne kody podnoszą wyjątek."""
    r = subprocess.run(["pngquant", "--quality", jakosc, "--skip-if-larger", "--force",
                        "--output", wy, "--", we], capture_output=True, text=True)
    if r.returncode == 0:
        return "ok"
    if r.returncode == 98:
        return "pominieto-wiekszy"
    if r.returncode == 99:
        return "pominieto-jakosc"
    raise RuntimeError(f"pngquant {r.returncode}: {r.stderr.strip()}")
```

Wynik próby: `we/zrzut.png ok True`, `z1.png pominieto-wiekszy False` (plik już dociśnięty) i
`we/zdjecie.png pominieto-jakosc False` (`99-100` nieosiągalne). Kody 98 i 99 zwracaj jako normalny
wynik, a wyjątek podnoś tylko dla innych kodów (np. 15 bez `--force`, uszkodzony plik).

### 15. Zestaw rozmiarów dla `srcset`

```bash
for w in 1200 800 400; do
  magick we/ilustracja.png -resize ${w}x resp/ilu-$w.png
  pngquant --quality=70-90 --force --output resp/ilu-$w-q.png -- resp/ilu-$w.png
  oxipng -q -o 2 resp/ilu-$w-q.png
done
```

| Szerokość | Po skalowaniu | Po pngquant i oxipng |
|---|---|---|
| 1200 px | 352 595 B | 106 023 B |
| 800 px | 181 686 B | 62 625 B |
| 400 px | 60 123 B | 21 626 B |

Cały zestaw powstał w 1,32 s. Ilustracja 2368 px po samym pngquant ważyła 319 KB, a wersja 400 px dla
telefonu waży 22 KB. Skalowanie do rzeczywistej szerokości daje więcej niż jakiekolwiek ustawienia
kompresji. Kolejność ma znaczenie: najpierw skalowanie, potem kwantyzacja, na końcu oxipng. Sprawdzone:
`magick d/zrzut.png -resize 50%` na pliku z paletą dał `TrueColor` z 1439 kolorami, więc kwantyzacja
przed skalowaniem idzie na marne.

## Integracja z innymi programami serwera

- **oxipng:** zawsze po pngquant (przepis 3). **rsvg-convert, magick, vips:** przygotowanie obrazu
  (render, skalowanie, konwersja do sRGB) przed kwantyzacją.
- **cwebp, avifenc:** alternatywa dla ilustracji i zdjęć (tabela porównań). Na stronę można podać
  `<picture>` z AVIF/WebP i PNG z pngquant jako zapasowym.
- **jpegoptim, cjpegli:** zdjęcia zostają JPEG-ami.
- **ffmpeg9 (`-lavfi ssim`), magick (`-flatten`, `-alpha extract`, `montage`):** kontrola jakości
  (przepisy 1–2).
- **CI i hooki:** `pngquant --skip-if-larger --ext .png --force` na zmienionych plikach, potem `oxipng`.
  Kody 98 i 99 nie są błędem.

## Wydajność

- Pojedynczy plik: 0,03 s (640x400) do 0,38 s (2368x1296). `oxipng -o 4` bywa wolniejszy (do 1,7 s),
  więc w dużych partiach ustaw niższy poziom `-o` albo uruchamiaj równolegle.
- `xargs -P 16` skrócił partię 27 plików z 1,96 s do 0,46 s.
- `--speed` powyżej 4 przyspiesza kosztem rozmiaru, więc stosuj je tylko przy tysiącach plików.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: '…' exists; not overwriting`, kod 15 | plik docelowy istnieje | `--force` albo inna nazwa |
| brak pliku, kod 99 | nie da się osiągnąć MIN z `--quality` | niższe MIN albo inny format |
| brak pliku, kod 98 | `--skip-if-larger`, wynik nie mniejszy | plik już optymalny; zostaw oryginał |
| `--ext and --output options can't be used at the same time` | pomylone tryby | `--output` dla jednego pliku, `--ext` dla wielu |
| pasy na gradientach | `--nofs` albo za niskie MAX | dithering włączony, wyższe `--quality` |
| postrzępione krawędzie przezroczystości | kwantyzacja alfa | wyższe `--quality`, kontrola na ciemnym i jasnym tle |
| blade kolory po `--strip` | usunięty profil Adobe RGB | konwersja do sRGB przed `--strip` (przepis 7) |
| SSIM 0,58 dla dobrego obrazu z alfą | porównanie RGBA z pikselami niewidocznymi | porównuj po `-flatten` i osobno alfę (przepis 2) |
| plik po pngquant większy niż po oxipng | słaby `deflate` pngquant | `oxipng` na końcu (przepis 3) |
| nazwa zaczynająca się od `-` wzięta za opcję | brak `--` | `pngquant … -- plik.png` |
| po skalowaniu plik znów ma tysiące kolorów | skalowanie po kwantyzacji (`TrueColor`, 1439 kolorów) | najpierw `magick -resize`, potem pngquant (przepis 15) |
| „SSIM” z `magick compare` bliskie 0 dla dobrego obrazu | IM 7 podaje miarę różnicy, nie SSIM | `ffmpeg9 -lavfi ssim` (przepis 1) |
| 32 kolory dają większy plik niż 64 | szum ditheringu gorzej się kompresuje | `--quality` zamiast liczby kolorów (przepis 11) |

## Checklista

- [ ] Format jest właściwy: PNG dla zrzutów, UI i przezroczystości; zdjęcia jako JPEG, WebP albo AVIF.
- [ ] Obraz przeskalowany do docelowej szerokości przed kwantyzacją, a pliki już paletowe pominięte.
- [ ] `--quality` dobrane na próbce (SSIM z ffmpeg i ocena wzrokowa), a dla materiałów marki `80-95`.
- [ ] Po pngquant przeszedł `oxipng -o 4`.
- [ ] Przezroczystość sprawdzona po spłaszczeniu na docelowym tle.
- [ ] `--strip` tylko dla obrazów w sRGB.
- [ ] Skrypty traktują kody 98 i 99 jako „pominięto”, a oryginały są w kopii albo w gicie.

## Ścieżka nauki

1. **Podstawy:** `--output`, `--force`, `--`, pomiar SSIM (przepis 1).
2. **Jakość:** `--quality`, kody 98 i 99, dithering, `--speed` (przepisy 4–6).
3. **Przezroczystość i kolor:** ocena alfy, profile ICC, `--strip` (przepisy 2 i 7).
4. **Produkcja:** łańcuch z oxipng, wsad równoległy, potoki, dobór formatu (przepisy 3, 9–10, tabela
   porównań).
5. **Dopracowanie:** liczba kolorów, `--posterize`, pomijanie plików paletowych, Python, zestawy
   rozmiarów (przepisy 11–15).

## Licencja

Według `/usr/share/doc/pngquant/copyright` pliki programu `pngquant` mają licencję **BSD-2-clause**
(`rwpng.*`: BSD-3-clause). Silnik kwantyzacji `libimagequant0` 4.4.1 ma **GPL-3.0+**
(`/usr/share/doc/libimagequant0/copyright`), a autor sprzedaje też licencję komercyjną dla
zamkniętego oprogramowania, które chce ją wbudować. Uruchamianie
programu jako narzędzia na serwerze nie nakłada warunków na przetworzone obrazy.
