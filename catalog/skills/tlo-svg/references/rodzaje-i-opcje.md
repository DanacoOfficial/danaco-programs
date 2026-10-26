---
skill: tlo-svg
danaco-id: danaco-id-0617
program: tlo-svg
plik: references/rodzaje-i-opcje.md
temat: "Rodzaje teł, opcje i palety tlo-svg"
---

# Rodzaje teł, opcje i palety tlo-svg

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz rodzaj tła do konkretnego miejsca strony, dobierasz opcje (wymiary, ziarno, szum, proporcje, PNG, CSS) albo szukasz palety w kolekcjach. Wywołanie ogólne:
`tlo-svg RODZAJ [opcje] [-o plik.svg|plik.png]`; bez `-o` SVG idzie na stdout.

## Spis treści

- Rodzaje
- Opcje wspólne
- Opcje rodzajów
- Palety
- Powtarzalność i warianty

## Rodzaje

| Rodzaj | Co daje | Gdzie użyć |
|---|---|---|
| `fale` | jedna fala przy dolnej lub górnej krawędzi | przekładka między sekcjami, stopka |
| `warstwy` | kilka nakładających się fal w odcieniach palety | tło hero, nagłówek |
| `szczyty` | jak warstwy, ale ostre wierzchołki | motyw górski lub techniczny |
| `blob` | jeden organiczny kształt z gradientem, domyślnie przezroczyste tło | plama za ilustracją |
| `bloby` | scena kilku blobów na tle | sekcje marketingowe, karty |
| `siatka` | siatka gradientowa z miękkich plam radialnych (mesh gradient) | tło SaaS, grafika social |
| `rozmyte` | rozmyte kolorowe koła (aurora) | tło ekranu powitalnego |

Domyślne wymiary: 1600×900, a dla fal 1600×400.

## Opcje wspólne

| Opcja | Znaczenie |
|---|---|
| `--szer 1600 --wys 900` | wymiary viewBox |
| `--kolory "#tło,#k1,#k2"` | paleta; pierwszy kolor to tło, jeśli nie ma `--tlo`; w cudzysłowie, bo `#` zaczyna komentarz powłoki |
| `--paleta zrodlo:nazwa` | paleta z kolekcji (`webgradients:"Night Fade"`, `webgradients:001`, `uigradients:Kyoto`, `coolhue:12`, `nice:37`) |
| `--tlo "#fff"\|brak` | kolor tła; `brak` daje przezroczyste |
| `--ziarno tekst` | ten sam tekst daje ten sam obraz; domyślne ziarno to `danaco` |
| `--szum 0.06` | warstwa ziarna 0–0,3 (zdejmuje wrażenie plastiku) |
| `--proporcje rozciagnij\|zachowaj` | `rozciagnij` to `preserveAspectRatio="none"` (domyślne dla fal), `zachowaj` to `xMidYMid slice` (jak `background-size: cover`) |
| `-o plik` | zapis `.svg` albo `.png` (PNG przez resvg) |
| `--png-szer 1920` | szerokość PNG |
| `--css` | zamiast SVG reguła `.tlo-svg { background-image: url("data:image/svg+xml,…") }` |

## Opcje rodzajów

`fale`, `warstwy`, `szczyty`: `--pozycja dol|gora --wysokosc 0.3|0.55 --amplituda 0.1|0.06 --punkty 5 --warstwy 1|5`; `blob`: `--punkty 8 --losowosc 0.35 --rozmiar 0.8`; `bloby`: `--liczba 6 --rozmycie 0`;
`siatka`: `--plamy 5`; `rozmyte`: `--plamy 4 --rozmycie 120`.

## Palety

`tlo-svg palety [fraza] [--zrodlo webgradients|uigradients|coolhue|nice] [--limit 30]` wypisuje nazwy i kolory z czterech kolekcji (180 gradientów WebGradients, uiGradients, 60 CoolHue, Nice Color Palettes).
Przykład: `tlo-svg palety ocean` zwraca `uigradients:Red Ocean`, `uigradients:Slight Ocean View`, `uigradients:Dark Ocean` z kodami kolorów. Nazwy z odstępami podawaj w cudzysłowie
(`--paleta webgradients:"Night Fade"`); nieznane źródło kończy się komunikatem `nieznane źródło palety` z listą dozwolonych.

## Powtarzalność i warianty

`--ziarno marka` daje zawsze ten sam obraz (skrót MD5 pliku jest identyczny między wywołaniami), inne ziarno inny wariant tego samego rodzaju. Domyślne ziarno `danaco` sprawia, że każde wywołanie bez
ziarna wygląda tak samo, więc dla stron kilku klientów podawaj ziarno z nazwy marki. Gotowe warianty z poleceniami: `/danaco-nexus/danaco-programs/assets/web/wzory/galeria-tla` (`indeks.tsv`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tlo-svg` · danaco-id-0617 · plik `references/rodzaje-i-opcje.md`