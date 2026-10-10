---
name: pngquant
description: "Stratnie zmniejsza pliki PNG przez redukcję do palety najwyżej 256 kolorów z pełną przezroczystością i ditheringiem (pngquant 4.0.3, libimagequant 4.4.1): zwykle 3–6 razy mniejsze pliki przy ssimulacra2 powyżej 90 na grafice płaskiej, kontrola jakości --quality (kod 99), ochrona przed pogorszeniem --skip-if-larger (kod 98), wsady --ext i potoki stdin. Używaj zawsze, gdy PNG ma zostać PNG-iem, a może stracić niewidoczne kolory: zrzuty ekranu, grafiki UI, ikony, ilustracje i logo z przezroczystością na stronę lub do aplikacji, także gdy zlecenie mówi tylko „zmniejsz PNG” albo „PNG za ciężki”. Zawsze kończ łańcuch bezstratnym oxipng; gdy strata jest niedopuszczalna — sam oxipng, a zdjęć nie trzymaj w PNG (JPEG, WebP, AVIF)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0983"
  program: "pngquant"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "4.0.3"
---

# pngquant

Kwantyzator PNG: zamienia obraz 24- i 32-bitowy na paletę do 256 kolorów (typ `Palette` albo
`PaletteAlpha`), dobierając kolory i rozpraszając błąd ditheringiem. To metoda **stratna** — piksele
się zmieniają, ale przy grafice płaskiej różnicy nie widać. pngquant słabo kompresuje strumień
DEFLATE, więc po nim zawsze uruchom bezstratny `oxipng`, który zabiera kolejne 6–36%.

## Kiedy `pngquant`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zrzut ekranu, grafika UI, ilustracja, ikona, logo z alfą — PNG ma zostać | `pngquant`, potem `oxipng -o 4 -s` |
| PNG musi zostać piksel w piksel (dowód, źródło do edycji) | tylko `oxipng` |
| logo z kilkoma płaskimi kolorami (już paleta) | tylko `oxipng` — pngquant nic nie da |
| zdjęcie | JPEG (`mozjpeg-cjpeg`, `jpegoptim`), WebP, AVIF — PNG z paletą jest 2,5–6 razy większy |
| katalog wielu formatów naraz | `caesiumclt` (PNG z `-q` też kwantyzuje, ale agresywniej — patrz niżej) |
| ostatnie procenty bezstratnie | `oxipng -o max -z` po pngquant |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `pngquant` (`/danaco-nexus/danaco-programs/bin/pngquant` → `/usr/bin/pngquant`) |
| wersja | `pngquant --version` → `4.0.3 (January 2023)`; pakiet Ubuntu `pngquant` 2.18.0-1build3 (numer pakietu jest starszy niż wersja programu), biblioteka `libimagequant0` 4.4.1 |
| tryb | CPU, bez okna, bez plików tymczasowych |

```bash
pngquant [opcje] [liczba-kolorow] -- plik.png...
pngquant --quality=65-90 --skip-if-larger --force --output wynik.png -- wejscie.png
```

Bez `--output` i `--ext` wynik dostaje sufiks `-fs8.png` (albo `-or8.png` z `--nofs`).

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `LICZBA` (2–256) | maksymalna liczba kolorów (domyślnie 256); zamiast niej używaj `--quality` |
| `--quality MIN-MAX` | 0–100; MAX ogranicza kolory (mniej = mniejszy plik), poniżej MIN pliku nie ma (kod 99) |
| `--skip-if-larger` | nie zapisuj, gdy wynik nie jest mniejszy (kod 98) |
| `-o`, `--output PLIK` | wynik jednego pliku; nie łączy się z `--ext` |
| `--ext SUFIKS` | wsad: `-min.png` obok oryginału, `.png` z `--force` nadpisuje |
| `-f`, `--force` | nadpisz istniejący plik (bez niej kod 15) |
| `-s`, `--speed 1…11` | domyślnie 4; 10 i więcej dają pliki o 12–48% większe |
| `--nofs`, `--floyd=0…1` | bez ditheringu / jego siła |
| `--posterize N` | mniej bitów na kanał (ekrany RGB565, ARGB4444) |
| `--strip` | usuń profil ICC i komentarze |
| `-` | stdin → stdout |
| `--` | koniec opcji; nazwy zaczynające się od `-` nie zostaną wzięte za opcję |

Kody wyjścia: 0 sukces, 15 plik istnieje bez `--force`, 98 `--skip-if-larger`, 99 nieosiągalne
minimum `--quality`. Przy wsadzie kod dotyczy całego wywołania — w skryptach traktuj 98 i 99 jako
„pominięto”, nie jako awarię.

## Zasady

1. **Kolejność łańcucha:** skalowanie (`magick`, `vips`, `rsvg-convert`) → `pngquant` → `oxipng`.
   Skalowanie po kwantyzacji przywraca tysiące kolorów i marnuje pracę; `oxipng` przed pngquant
   nic nie daje, bo pngquant i tak zapisze plik od nowa.
2. **Jakość mierz `ssimulacra2`.** Metryka uwzględnia kanał alfa i ignoruje kolor pod pikselami
   całkowicie przezroczystymi (pngquant je zmienia), więc nadaje się wprost do PNG z alfą.
   `ffmpeg -lavfi ssim` na RGBA dawał tu fałszywe 0,58 i wymagał spłaszczania na tło.
3. **`--quality` zamiast liczby kolorów.** Mało kolorów z ditheringiem daje szum, który gorzej się
   kompresuje: 32 kolory potrafią dać większy plik niż 64. `--quality` samo dobiera liczbę kolorów;
   na logo z alfą `--quality=80-95` zszedł do mniejszej palety i ssimulacra2 spadło z 92,7 do 80,9,
   więc przy materiałach marki zostaw domyślne (bez `--quality`) albo podaj wysokie MAX.
4. **Nie kwantyzuj dwa razy.** Plik `Palette`/`PaletteAlpha` już przeszedł kwantyzację; druga
   tylko go pogorszy albo powiększy. `--skip-if-larger` chroni przed tym w powtarzanych wsadach.
5. **Dithering:** na grafice płaskiej `--nofs` daje mniejszy plik i czyste krawędzie; na gradientach
   bez ditheringu pojawiają się pasy, których metryki nie wychwytują — obejrzyj powiększenie.
6. **Profil ICC:** pngquant nie przelicza kolorów. Domyślnie zachowuje profil; z `--strip` usuwa go,
   więc obraz Adobe RGB najpierw przelicz do sRGB.

## Przepisy

### 1. Grafika interfejsu: pngquant, potem oxipng, kontrola jakości

```bash przepis
set -eo pipefail
magick -size 800x500 gradient:'#f4f6fb'-'#dfe6f3' -fill '#1a2b6d' -draw 'rectangle 0,0 800,60' \
  -fill white -font DejaVu-Sans -pointsize 28 -annotate +20+42 'Panel klienta' \
  -fill '#e0662a' -draw 'roundrectangle 40,160 360,420 12,12' -fill '#2a6' -draw 'circle 600,290 600,170' ui.png
oxipng -q -o 4 -s --out tylko-oxipng.png ui.png
pngquant --force --output ui-min.png -- ui.png
oxipng -q -o 4 -s ui-min.png
stat -c '%n %s' ui.png tylko-oxipng.png ui-min.png
s=$(ssimulacra2 ui.png ui-min.png); echo "ssimulacra2=$s"
awk -v s="$s" 'BEGIN{if (s>=90) print "jakosc-ok"}'
# oczekiwane: jakosc-ok
```

Wynik próby: 34 576 B → `oxipng` 22 979 B → `pngquant` 6150 B → z `oxipng` 5742 B (−83%),
ssimulacra2 92,1, butteraugli 0,96.

### 2. Logo z przezroczystością

```bash przepis
magick -size 512x512 radial-gradient:'#e0662a'-none -fill '#1a2b6dc0' -draw 'roundrectangle 96,96 416,416 40,40' logo.png
pngquant --force --output logo-min.png -- logo.png
oxipng -q -o 4 -s logo-min.png
magick identify -format '%f %[type]\n' logo.png logo-min.png
echo "ssimulacra2=$(ssimulacra2 logo.png logo-min.png)"
# oczekiwane: logo-min.png PaletteAlpha
# oczekiwane: ssimulacra2=9
```

Wynik próby: 323 634 B → 24 965 B przed `oxipng`, ssimulacra2 92,7. Krawędzie półprzezroczyste
obejrzyj na jasnym i ciemnym tle (`magick montage`).

### 3. Próg jakości nieosiągalny: kod 99

Obraz z szumem (plazma) ma za dużo kolorów, by paleta osiągnęła jakość 97. Zdjęcie `podglad`
zdekodowane z JPEG-a ten próg osiągnęło (kod 0), więc nie zakładaj kodu 99 z góry — obsłuż oba.

```bash przepis
magick -seed 7 -size 400x300 plasma:fractal szum.png
pngquant --quality=97-100 --force --output q.png -- szum.png || echo "kod=$?"
test -e q.png || echo "pliku-nie-ma"
# oczekiwane: kod=99
# oczekiwane: pliku-nie-ma
```

### 4. Plik już zoptymalizowany: `--skip-if-larger` i kod 98

```bash przepis
magick -size 400x300 gradient:'#f4f6fb'-'#1a2b6d' -fill '#e0662a' -draw 'circle 200,150 200,60' a.png
pngquant --force --output a-min.png -- a.png
oxipng -q -o 4 a-min.png
pngquant --skip-if-larger --output drugi.png -- a-min.png || echo "kod=$?"
test -e drugi.png || echo "nie-pogorszono"
# oczekiwane: kod=98
# oczekiwane: nie-pogorszono
```

### 5. Zdjęcie w PNG przegrywa z JPEG

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
pngquant --force --output paleta.png -- wzorzec.png
oxipng -q -o 4 paleta.png
mozjpeg-cjpeg -quality 85 -outfile zdjecie-85.jpg wzorzec.png
echo "png-paleta $(stat -c%s paleta.png) B ($(ssimulacra2 wzorzec.png paleta.png))"
echo "jpeg $(stat -c%s zdjecie-85.jpg) B ($(ssimulacra2 wzorzec.png zdjecie-85.jpg))"
test "$(stat -c%s zdjecie-85.jpg)" -lt "$(stat -c%s paleta.png)" && echo "jpeg-mniejszy"
# oczekiwane: jpeg-mniejszy
```

Na siedmiu zdjęciach `podglad` paleta z `oxipng` ważyła 2,2–6 razy więcej niż JPEG przy zbliżonym
ssimulacra2 (np. 108 627 B wobec 48 435 B przy 83,0 i 81,6).

### 6. Wsad katalogu z bezpiecznymi nazwami

```bash przepis
mkdir -p grafiki
magick -size 300x200 gradient:red-blue grafiki/baner.png
magick -size 64x64 xc:none -fill '#d33' -draw 'circle 32,32 32,4' grafiki/ikona.png
pngquant --skip-if-larger --ext -min.png --quality=65-95 -- grafiki/*.png || test $? -eq 98
oxipng -q -o 4 grafiki/*-min.png
ls grafiki
# oczekiwane: baner-min.png
# oczekiwane: ikona-min.png
```

`--ext .png --force` zamiast `-min.png` zastępuje oryginały — tylko na kopii katalogu.

## Wyniki prób i wydajność (2026-10-10, danaco-nexus)

| Materiał | Przed | pngquant | z oxipng | ssimulacra2 | czas pngquant |
|---|---|---|---|---|---|
| grafika UI 800×500 | 34 576 B | 6150 B | 5742 B | 92,1 | 0,02 s |
| logo z alfą 512×512 | 323 634 B | 24 965 B | — | 92,7 | 0,05 s |
| zdjęcie 480×640 | 304 300 B | 121 491 B | 108 627 B | 83,0 | 0,15 s |
| zdjęcie 480×320 | 239 768 B | 100 978 B | 90 086 B | 79,2 | 0,27 s |

`--speed`: 1 → 121 375 B, 4 → 121 491 B, 10 → 136 734 B (+12,5%) — zostaw domyślne 4.
`--nofs` na zdjęciu: 116 525 B przy ssimulacra2 83,6 (wyżej niż z ditheringiem, bo metryka karze szum).
`caesiumclt -q 80` na tej samej grafice UI zostawił 10 kolorów (ssimulacra2 82,3) — pngquant daje
lepszą kontrolę jakości. Program jest szybki; przy tysiącach plików uruchamiaj kilka procesów.

Progi ssimulacra2 dla grafiki: ≥ 90 bez widocznej różnicy (cel dla UI i logo), 80–90 różnice
widoczne tylko przy przełączaniu obrazów, < 80 sprawdź krawędzie i gradienty wzrokiem.

## Powiązane programy

`oxipng` (zawsze po pngquant — bezstratne dociśnięcie, paczka `oxipng`), `caesiumclt` (wsady wielu
formatów), `cwebp`, `avifenc` (ilustracje i zdjęcia w nowych formatach), `mozjpeg-cjpeg`,
`jpegoptim` (zdjęcia w JPEG), `ssimulacra2`, `butteraugli` (pomiar jakości), `magick`, `vips`,
`rsvg-convert` (przygotowanie obrazu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pngquant` · danaco-id-0983 · plik `SKILL.md`
