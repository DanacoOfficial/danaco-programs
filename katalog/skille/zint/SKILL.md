---
name: zint
description: "Generuje ponad 100 rodzajów kodów kreskowych i 2D (Zint 2.15): EAN-13 i EAN-8 z cyfrą kontrolną, UPC, ITF-14, Code 128, Code 39, GS1-128 i GS1 DataMatrix z identyfikatorami aplikacji, DataMatrix, PDF417, Aztec, QR, kody pocztowe i farmaceutyczne; wynik SVG, EPS (także CMYK), PNG z DPI, EMF, TIF. Używaj zawsze, gdy trzeba zrobić kod kreskowy na opakowanie, etykietę logistyczną, paletę, numer partii i datę ważności, kod na małej etykiecie albo serię etykiet z listy, także gdy użytkownik mówi tylko „kod EAN”, „kod GS1” czy „DataMatrix”. Kod QR w kolorach marki z logo robi qr-marka, wektorowy QR z kolorami warstw segno, prosty QR qrencode; odczyt i kontrola gotowego kodu: zbarimg albo skrypt paczki."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/usr/bin/zint, pakiet systemowy 2.15.0); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0626
  program: zint
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.15.0"
---

# zint — kody kreskowe i 2D do druku

`zint` koduje dane w jedną ze 100+ symbologii (`zint -t` wypisuje tabelę numerów i nazw), sam
liczy i sprawdza cyfry kontrolne, waliduje dane GS1 i zapisuje wynik wektorowo albo rastrowo.
Działa w milisekundach, bez sieci.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| EAN-13/EAN-8/UPC na opakowanie, ITF-14 na karton zbiorczy | **zint** |
| GS1-128 z GTIN, partią i datą ważności; GS1 DataMatrix (farmacja, żywność) | **zint** |
| Code 128 lub Code 39 na etykietę magazynową, DataMatrix na małą część | **zint** |
| seria etykiet z listy (`--batch --mirror`) | **zint** |
| kod QR w kolorach marki, z logo, zaokrąglony | `qr-marka` |
| kod QR wektorowy z osobnym kolorem warstw, Wi-Fi, wizytówka | `segno` |
| prosty QR i podgląd w terminalu | `qrencode` |
| odczyt kodu ze zdjęcia | `zbarimg`; DataMatrix, Aztec, PDF417: `scripts/odczytaj-kody.sh` |

Numer EAN (prefiks GS1 Polska 590) nadaje firmie organizacja GS1 — `zint` tylko koduje podany
numer. Nie wymyślaj numerów do materiałów, które trafią do sklepu.

## Najważniejsze opcje

`zint -b TYP -d 'DANE' -o plik.svg|png|eps [opcje]` — format z rozszerzenia `-o` albo `--filetype`.

| Opcja | Znaczenie |
|---|---|
| `-b EANX` / `CODE128` / `GS1_128` / `DATAMATRIX` / `ITF14` / `QRCODE` / `PDF417` | typ (nazwa albo numer z `zint -t`; nazwy są pewniejsze niż numery) |
| `--gs1`, `--gs1parens` | dane GS1; domyślnie AI w `[01]`, z `--gs1parens` w `(01)` |
| `--scalexdimdp=0.33mm,300dpi` | moduł o wymiarze fizycznym przy danej rozdzielczości (PNG z zapisanym DPI) |
| `--scale N`, `--height N` | mnożnik modułu, wysokość w modułach |
| `--quietzones`, `--guardwhitespace` | strefy ciszy zgodne z normą, znaczniki `<` `>` przy cyfrach EAN |
| `--fg`, `--bg` | kolor `RRGGBB[AA]` albo `C,M,Y,K`; `--nobackground` |
| `--cmyk` | EPS/TIF w CMYK dla drukarni |
| `--notext`, `--bold`, `--small` | tekst pod kodem (HRT) |
| `--eci=26` | jawne UTF-8 dla polskich znaków w kodach 2D |
| `--batch -i lista.txt --mirror` | jeden kod na wiersz, plik nazwany treścią |
| `--direct` | wynik na standardowe wyjście |
| `--werror` | ostrzeżenia jako błędy — w potokach produkcyjnych |

## Przepisy

Odczyt kontrolny: `zbarimg` czyta kody liniowe i QR, a skrypt `scripts/odczytaj-kody.sh`
(zxing-cpp z `python-formaty`) także DataMatrix, GS1 DataMatrix, Aztec i PDF417.

### 1. EAN-13 z 12 cyfr — cyfrę kontrolną liczy zint

```bash przepis
zint -b EANX -d 590123412345 -o ean.svg
zint -b EANX -d 590123412345 -o ean.png
zbarimg -q --raw ean.png
zint -b EANX -d 5901234123450 -o zly.png 2>&1 || true
# oczekiwane: 5901234123457
# oczekiwane: Error 275: Invalid check digit '0', expecting '7'
```

Podaj 12 cyfr albo 13 z poprawną cyfrą kontrolną; błędna kończy się kodem 7 i plik nie powstaje,
więc w skryptach sprawdzaj kod wyjścia. 7 cyfr w `-b EANX` daje EAN-8, a `-b ITF14` z 13 cyframi
dolicza czternastą.

### 2. EAN-13 w wymiarze druku: moduł 0,33 mm przy 300 dpi

Skaner mierzy szerokość modułu w milimetrach, a moduł musi zajmować całkowitą liczbę punktów
drukarki. `--scalexdimdp` dobiera skalę i zapisuje DPI w PNG, więc program DTP wstawi kod we właściwym
rozmiarze bez ręcznego skalowania.

```bash przepis
zint -b EANX -d 5901234123457 --scalexdimdp=0.33mm,300dpi --quietzones -o ean-300.png
magick identify -units PixelsPerInch -format '%wx%h %x\n' ean-300.png
zbarimg -q --raw ean-300.png
# oczekiwane: 300
# oczekiwane: 5901234123457
```

Bez tej opcji PNG ma 2 px na moduł i rozmiar w druku zależy od tego, kto przeskaluje obraz.

### 3. GS1-128 i GS1 DataMatrix: GTIN, data ważności, partia

```bash przepis
zint -b GS1_128 --gs1parens -d '(01)05901234123457(17)261231(10)LOT7A' -o gs1.png
zint -b DATAMATRIX --gs1 --gs1parens -d '(01)05901234123457(10)LOT7A' -o gs1-dm.png
"$SKILL_DIR/scripts/odczytaj-kody.sh" gs1.png gs1-dm.png
# oczekiwane: gs1.png	Code 128	(01)05901234123457(17)261231(10)LOT7A
# oczekiwane: gs1-dm.png	Data Matrix	(01)05901234123457(10)LOT7A
```

Systemy ERP i dokumentacja GS1 piszą identyfikatory w nawiasach okrągłych; bez `--gs1parens`
takie dane kończą się `Error 252: Data does not start with an AI`. `zbarimg` zwraca GS1-128 bez
nawiasów (`0105901234123457172612...`) — do porównania z danymi używaj skryptu.

### 4. Seria etykiet z listy, każdy kod w osobnym pliku

```bash przepis
printf '5901234123457\n4006381333931\n' > lista.txt
zint -b EANX --batch -i lista.txt --mirror --filetype=png
for f in 5901234123457.png 4006381333931.png; do [ "$(zbarimg -q --raw "$f")" = "${f%.png}" ] && echo "zgodny $f"; done
# oczekiwane: zgodny 5901234123457.png
# oczekiwane: zgodny 4006381333931.png
```

Bez `--mirror` każdy wiersz nadpisuje ten sam plik `out.png` i zostaje tylko ostatni kod.

### 5. Kod do drukarni w CMYK i kod w kolorze

```bash przepis
zint -b EANX -d 5901234123457 --cmyk -o ean-cmyk.eps
grep -m1 -o '0 0 0 1 setcmykcolor' ean-cmyk.eps
zint -b CODE128 -d 'PALETA-2026-000123' --fg=1A2B6D -o paleta.png
zbarimg -q --raw paleta.png
# oczekiwane: 0 0 0 1 setcmykcolor
# oczekiwane: PALETA-2026-000123
```

Czarny w EPS CMYK to czysty K (`0 0 0 1`), więc kreski nie rozjadą się na czterech płytach.

## Pułapki

- Skanery laserowe świecą na czerwono: kreski czerwone, pomarańczowe i żółte są dla nich
  niewidoczne, choć `zbarimg` (kamera) je odczyta. Kreski ciemne (czarny, granat, ciemna zieleń)
  na jasnym tle.
- Kod odwrócony (jasny na ciemnym) — `zbarimg` go nie czyta (kod 4), zxing-cpp tak; skanery
  kasowe zwykle nie. Na ciemnym opakowaniu daj jasną plakietkę pod kodem.
- Nie przycinaj stref ciszy (EAN-13: 11 modułów z lewej, 7 z prawej) — najczęstsza przyczyna
  nieczytelnego kodu na opakowaniu. `--guardwhitespace` pokazuje ich granicę.
- Polskie znaki w kodzie 2D: zint wybiera ECI 4 (ISO-8859-2) z ostrzeżeniem `Warning 222`;
  `--eci=26` daje UTF-8. Code 39 nie przyjmuje małych liter ani polskich znaków — użyj Code 128.
- Numery `-b` zmieniały się między wersjami; w skryptach używaj nazw (`EANX`, `GS1_128`).
- `EAN8` nie jest nazwą typu (`Error 119`) — EAN-8 to `EANX` z 7 cyframi.
- Domyślny plik wyniku to `out.png` w bieżącym katalogu — zawsze podawaj `-o`.

## Miejsce w materiałach marki

Kod kreskowy nie jest elementem identyfikacji: kolor marki tylko wtedy, gdy jest ciemny,
a rozmiar wynika z normy, nie z układu. Kody QR w stylu marki należą do `qr-marka`.

## Pliki paczki

- `scripts/odczytaj-kody.sh` — odczyt kontrolny wielu plików przez zxing-cpp (DataMatrix, GS1,
  Aztec, PDF417, QR); użyj przy każdym kodzie 2D innym niż QR i przy porównaniu danych GS1.
- `references/druk-i-symbologie.md` — dobór symbologii do zastosowania, wymiary modułu i strefy
  ciszy, kontrast, ECI, pełniejsza lista opcji; sięgnij przy projektowaniu opakowania lub etykiety.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zint` · danaco-id-0626 · plik `SKILL.md`
