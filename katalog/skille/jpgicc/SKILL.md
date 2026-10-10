---
name: jpgicc
description: "Przelicza kolory zdjęcia JPEG między profilami ICC (jpgicc z LittleCMS 2.17): separacja sRGB do CMYK według profilu drukarni z osadzeniem profilu, powrót z CMYK do RGB, miękka próba wydruku na ekranie (jak zdjęcie wyjdzie na kredzie albo papierze offsetowym) i zaznaczenie kolorów poza gamutem druku. Używaj zawsze, gdy pada: JPEG do drukarni w CMYK, zdjęcie do druku z profilem, jak to wyjdzie na papierze, które kolory się nie wydrukują, podgląd wydruku, CMYK z powrotem do RGB na stronę — także gdy użytkownik nie wymienia jpgicc. TIFF: tificc; pojedynczy kolor marki: transicc; PDF: gs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0574
  program: jpgicc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "LittleCMS 2.17 (jpgicc 3.4)"
---

# jpgicc — zdjęcie JPEG między profilami ICC

`jpgicc` stosuje transformację ICC do każdego piksela JPEG. Najczęstsze zastosowania: zdjęcie dla
drukarni w CMYK z osadzonym profilem, powrót z CMYK do sRGB na stronę i miękka próba — RGB, które
pokazuje na ekranie, jak zdjęcie wyjdzie na danym papierze, z zaznaczeniem kolorów, których druk nie
odda.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jpgicc` (pakiet systemowy), `Little CMS ICC profile applier for JPEG - v3.4 [LittleCMS 2.17]` |
| profile | `/usr/share/color/icc` (ISO Coated v2, PSO Uncoated, gazeta — tabela w skillu `transicc`) i wbudowane `*sRGB`, `*Lab` |
| kody wyjścia | 0 sukces; 1 nieczytelny profil („Output profile couldn't be read”) |

## Opcje

Wszystkie opcje sklejone z wartością, bez spacji (`-i/usr/…/sRGB.icc`, `-t1`, `-q95`).

| Opcja | Działanie |
|---|---|
| `-i<profil>`, `-o<profil>` | profil wejściowy i wyjściowy — **pełna ścieżka** albo wbudowany `*sRGB` |
| `-t<n>` | intencja: 0 percepcyjna, 1 kolorymetryczna względna, 2 nasycenie, 3 absolutna; 10–15 z zachowaniem czerni (wejście CMYK) |
| `-b` | kompensacja czarnego punktu |
| `-e` | osadza profil docelowy — **wymagane** dla pliku do drukarni |
| `-n` | ignoruje profil osadzony w wejściu (domyślnie ma on pierwszeństwo przed `-i`) |
| `-q<0..100>` | jakość JPEG wyniku |
| `-p<profil> -m<n>` | miękka próba: symulacja urządzenia `-p` z intencją `-m` |
| `-g`, `-!r,g,b` | w miękkiej próbie zaznacza kolory poza gamutem kolorem `r,g,b` |
| `-s<plik>` | zapisuje profil osadzony we wejściu do pliku |

## Przepisy

### 1. Zdjęcie do drukarni: CMYK z osadzonym profilem

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
I=/usr/share/color/icc
jpgicc -e -b -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_300_bas.ICC -q95 foto.jpg foto-cmyk.jpg 2>/dev/null
magick identify -format '%[colorspace] %[icc:description] %wx%h\n' foto-cmyk.jpg
magick foto-cmyk.jpg -separate -evaluate-sequence mean -format 'TAC %[fx:round(maxima*400)]%%\n' info:
# oczekiwane: CMYK ISO Coated v2 300% (basICColor) 640x427
# oczekiwane: TAC 30
```

Suma farb w najciemniejszym miejscu zgadza się z limitem profilu (300%, zaokrąglenie 8-bitowe daje
kilka procent więcej). Bez `-e` plik CMYK nie ma profilu i drukarnia zgaduje, w jakiej przestrzeni jest.

### 2. Miękka próba z zaznaczeniem kolorów poza gamutem

```bash przepis
magick -size 300x100 xc:'#4B3BFF' -size 300x100 xc:'#00A651' +append marka.jpg
P=/usr/share/color/icc/ISOcoated_v2_bas.ICC
jpgicc -i'*sRGB' -o'*sRGB' -p$P -m1 marka.jpg podglad-druku.jpg 2>/dev/null
jpgicc -i'*sRGB' -o'*sRGB' -p$P -m1 -g '-!255,0,255' marka.jpg poza-gamutem.jpg 2>/dev/null
magick podglad-druku.jpg -format 'po druku: %[hex:p{50,50}] %[hex:p{350,50}]\n' info:
magick poza-gamutem.jpg -format 'gamut: %[hex:p{50,50}] %[hex:p{350,50}]\n' info:
# oczekiwane: po druku: 4255A1 2AA759
# oczekiwane: gamut: FF00FE 2AA759
```

Fiolet marki `#4B3BFF` na kredzie wyjdzie jako przygaszony `#4255A1` i jest zaznaczony jako poza
gamutem; zieleń `#00A651` drukuje się prawie bez zmian. Obie plansze pokaż klientowi przed drukiem —
to tańsze niż proof papierowy i wystarcza do decyzji o kolorze dodatkowym. Liczbowo (ΔE) to samo
policzy skrypt palety w skillu `transicc`.

### 3. CMYK od klienta z powrotem do sRGB na stronę

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
I=/usr/share/color/icc
jpgicc -e -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC foto.jpg cmyk.jpg 2>/dev/null
jpgicc -e -t0 -o$I/sRGB.icc cmyk.jpg www.jpg 2>/dev/null
magick identify -format '%[colorspace] %[icc:description]\n' www.jpg
jpgicc -o nie-ma.icc foto.jpg x.jpg 2>&1 | grep -o "couldn't be read" || true
# oczekiwane: sRGB
# oczekiwane: couldn't be read
```

Wejście CMYK z osadzonym profilem nie wymaga `-i` — program bierze profil z pliku. Do strony intencja
percepcyjna (`-t0`) daje łagodniejsze przejścia niż kolorymetryczna.

## Pułapki

- Profil podawaj pełną ścieżką; sama nazwa pliku daje „profile couldn't be read”.
- Profil osadzony we wejściu wygrywa z `-i` — przy błędnie oznaczonych plikach dodaj `-n`.
- Każda konwersja to ponowna kompresja JPEG — z jednego źródła rób jedną konwersję, `-q95` i więcej.
- Kanał alfa i PNG nie wchodzą w grę: najpierw `magick plik.png -background white -alpha remove plik.jpg`
  albo pracuj na TIFF (`tificc`).
- `magick -colorspace CMYK` to nie to samo: liczy wzorem bez farby i papieru, wynik odbiega od profilu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jpgicc` · danaco-id-0574 · plik `SKILL.md`
