---
skill: qrencode
danaco-id: danaco-id-0603
program: qrencode
plik: references/opcje-i-druk.md
temat: "Opcje qrencode: format -t, moduł -s, DPI -d, korekcja -l, margines -m, kolory, SVG i svgo, Micro QR, przezroczystość, rozmiary zmierzone"
---

# Opcje qrencode, druk i formaty

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz format wyjścia (PNG, SVG, EPS, terminal), rozmiar i rozdzielczość kodu do druku, poziom korekcji błędów, margines lub kolory, albo
gdy wynik jest nieskanowalny lub w złym formacie. Treści specjalne (Wi-Fi, vCard) i pojemność opisuje `references/tresci-i-pojemnosc.md`, a weryfikację odczytem
i alternatywne generatory `references/weryfikacja-i-alternatywy.md`.

## Składnia

```
qrencode [OPCJE] -o PLIK "TREŚĆ"
echo -n "TREŚĆ" | qrencode [OPCJE] -o PLIK -
qrencode -r plik_z_trescia.txt [OPCJE] -o PLIK
```

## Opcje

| Flaga | Działanie |
|---|---|
| `-o PLIK` | plik wyjściowy; `-` oznacza standardowe wyjście. Rozszerzenie nie decyduje o formacie, decyduje `-t` |
| `-t FORMAT` | `PNG` (domyślny), `PNG32`, `SVG`, `EPS`, `XPM` oraz terminalowe: `ANSI`, `ANSI256`, `ASCII`, `ASCIIi`, `UTF8`, `UTF8i`, `ANSIUTF8` |
| `-s N` | rozmiar pojedynczego modułu w pikselach (domyślnie 3) |
| `-l {L,M,Q,H}` | poziom korekcji błędów; domyślnie `L` (7%), `M` 15%, `Q` 25%, `H` 30% |
| `-m N` | margines w modułach (domyślnie 4, dla Micro QR 2) |
| `-d N` | DPI zapisywane w PNG (domyślnie 72) |
| `-v N` | minimalna wersja symbolu (siatka 1–40); domyślnie automat |
| `-r PLIK` | czyta treść z pliku |
| `--foreground=RRGGBB`, `--background=RRGGBB` | kolory modułów i tła (szesnastkowo, bez `#`) |
| `-S` | symbole strukturalne: dane rozbite na kilka kodów (wymaga `-v`) |
| `-8` | całość w trybie 8-bitowym |
| `-M` | Micro QR |

Domyślny poziom korekcji to `L`, a nie `M`: `--help` podaje `default=L`. Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy programu.

## Format decyduje opcja -t

Zapis `-o kod.svg` bez `-t SVG` tworzy plik PNG o nazwie `kod.svg`, który nie otwiera się jako SVG. Zawsze podawaj `-t SVG` lub `-t EPS`. Bez `-o` program wypisuje
binarny PNG na standardowe wyjście, więc zawsze podawaj `-o plik` albo użyj `-t UTF8` do podglądu.

## Poziom korekcji a rozmiar

Pomiar dla adresu `https://danaco-group.pl/oferta`:

| Poziom | Rozmiar obrazu |
|---|---|
| `L` (domyślny) | 99x99 |
| `M` | 111x111 |
| `Q` | 111x111 |
| `H` | 123x123 |

Wyższa korekcja daje więcej danych nadmiarowych, więc kod jest gęstszy i większy, ale odporny na zabrudzenie, zagięcie i zasłonięcie części modułów logiem. Do zwykłego
papieru wystarczy `L` lub `M`; na opakowanie, naklejkę zewnętrzną i pod logo użyj `H`.

## Margines

Margines ("quiet zone") jest częścią specyfikacji QR i skanery używają go do odróżnienia kodu od otoczenia. Pomiar: `-m 0` dla treści "test" dał 63x63, a domyślne `-m 4`
87x87. Kod z `-m 0` bywa nieskanowalny w realnych warunkach mimo poprawnej struktury. Zmniejszaj margines tylko wtedy, gdy kompozycja materiału zapewnia jasne, puste
otoczenie.

## Rozmiar i DPI do druku

```bash
qrencode -d 300 -s 10 -o dpi300.png "https://danaco-group.pl/oferta"
identify -format 'dpi=%x\n' dpi300.png
```

Opcja `-s 10` powiększa moduł dziesięciokrotnie (rozmiar obrazu rośnie proporcjonalnie do `-s`), a `-d 300` zapisuje w PNG rozdzielczość 300 DPI (`identify` pokazuje 118,11
px/cm). Program DTP osadzi wtedy kod w poprawnym rozmiarze fizycznym. Rachunek: przy 300 DPI kod 3x3 cm potrzebuje około 350x350 pikseli.

## Kolory

```bash
qrencode -o kod_kolor.png --foreground=6C5CE7 --background=FFFFFF "https://danaco-group.pl/oferta"
```

Kontrast decyduje o czytelności: jasny kolor na jasnym tle psuje odczyt mimo poprawnej struktury. Zawsze testuj realnym telefonem przed drukiem masowym. Kod odwrócony (biały
na ciemnym) nie jest bezpieczny: `zbarimg` go nie odczytuje (kod wyjścia 4), a część skanerów telefonów też nie obsługuje inwersji. Do koloru marki z logo służy `qr-marka`.

## SVG i optymalizacja

Surowy SVG z `qrencode` ma każdy moduł jako osobny `<rect>` (pomiar: 19 256 B). Przed publikacją przepuść go przez `svgo` (`svgo kod.svg -o kod.min.svg`, pomiar: 4 322 B, czyli
o 77% mniej). Do druku wybieraj SVG lub zwiększ `-s`, bo domyślny moduł PNG ma tylko 3 piksele.

## EPS i podgląd w terminalu

`-t EPS` daje plik do Scribusa i starszych przepływów DTP. `-t UTF8` (z opcjonalnym `-m 1`) wypisuje kod znakami blokowymi w terminalu, co daje szybki podgląd struktury bez pliku;
`ANSI` i `ANSI256` dają wersje kolorowe.

## Przezroczyste tło

```bash
qrencode -t PNG32 --background=FFFFFF00 -o alpha.png "https://danaco-group.pl/oferta"
```

Format `PNG32` z ośmioznakowym kolorem tła (ostatnie `00` oznacza alfa) daje kod z przezroczystym tłem, a `identify -format '%[channels]'` pokazuje `srgba`. Pod modułami musi być jasne
tło w miejscu docelowym; przezroczystość nie gwarantuje czytelności. Nałożony na jasne tło materiału kod zachował skanowalność, a na ciemnym tle trzeba dać jasną "poduszkę".

## Micro QR

`qrencode -M -o micro.png "12345"` daje obraz 45x45 pikseli (zwykły kod z krótkim tekstem: 87x87). Micro QR mieści mało danych. `zbarimg` (ZBar 0.23) nie odczytał tego kodu, więc Micro QR
sprawdzaj fizycznie telefonem albo generatorem `segno --micro`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qrencode` · danaco-id-0603 · plik `references/opcje-i-druk.md`
