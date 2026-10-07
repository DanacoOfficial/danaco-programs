---
skill: autotrace
danaco-id: danaco-id-0538
program: autotrace
plik: references/opcje-wiersza-polecen.md
temat: "Opcje autotrace: zakresy, znaczenie i zmierzone skutki na rastrze testowym 300×200"
---

# Opcje wiersza poleceń autotrace

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz parametry wektoryzacji: chcesz zmniejszyć złożoność wyniku, zachować ostre narożniki,
zmienić format wyjścia albo zrozumieć, dlaczego dana opcja zmieniła rozmiar pliku. Wartości liczbowe pochodzą
z pomiarów z 02.10.2026 na rastrze testowym 300×200 z antyaliasingiem (niebieskie koło i pomarańczowy
prostokąt zapisane programem `magick`) oraz na szkicu z trzema czarnymi liniami, na serwerze ns341156.

## Spis treści

1. Składnia i wejście
2. Format i cel zapisu
3. Tryb linii środkowej
4. Redukcja kolorów i tło
5. Odszumianie
6. Narożniki i wygładzanie
7. Diagnostyka formatów
8. Tabela pomiarów

## 1. Składnia i wejście

`autotrace [opcje] plik_wejściowy`. Plik wejściowy to ostatni argument. Czytane formaty: PNG, BMP,
PNM/PBM/PGM/PPM, TGA i GF. Jeśli wejście jest w JPEG, program kończy się komunikatem „Unsupported input
format”, więc skonwertuj je poleceniem `magick we.jpg we.png`. Opcja `-input-format` pozwala wskazać format
wejścia jawnie, a `-list-input-formats` wypisuje obsługiwane formaty.

## 2. Format i cel zapisu

| Opcja | Wartość | Działanie |
|---|---|---|
| `-output-format` | `svg`, `eps`, `pdf`, `ai`, `dxf`, `plt` i inne | wybór formatu wyniku |
| `-output-file` | ścieżka | plik wyniku; bez niej wynik trafia na standardowe wyjście |

Zalecenia:

- Do materiałów cyfrowych i na strony: `svg`.
- Do druku i DTP: `eps` albo `pdf`. EPS powstaje tym samym silnikiem, bez pośredniego SVG; polecenie `file`
  rozpoznaje wynik jako `PostScript document text conforming DSC level 3.0, type EPS`, a na rastrze
  testowym plik miał 18 137 B.
- Do wycinarek i ploterów: `dxf` albo `plt`.
- Pełna lista formatów wyjścia: `ai`, `cgm`, `dr2d`, `dxf`, `emf`, `epd`, `eps`, `er`, `fig`, `ild`, `mif`,
  `p2e`, `pdf`, `plt`, `pov`, `sk`, `svg`, `ugs`. Szersza niż samo SVG i EPS.

Gdy nie podasz `-output-file`, wynik trafia na standardowe wyjście, co ułatwia łączenie w potok, ale
łatwo wtedy przypadkiem zalać terminal długim SVG. W skryptach podawaj plik jawnie.

## 3. Tryb linii środkowej

Opcja `-centerline` przełącza z konturu na linię środkową. Tryb jest przeznaczony wyłącznie dla materiału
z natury kreskowego: szkice odręczne, podpisy, rysunki o mniej więcej stałej grubości linii.

Pomiary na szkicu z trzema liniami:

| Wywołanie | Czas | Rozmiar | Wynik |
|---|---|---|---|
| `-centerline` | 0,041 s | 453 B | trzy ścieżki typu `stroke`, odwzorowujące środek każdej linii |
| `-centerline -preserve-width` | — | 629 B | jak wyżej, z informacją o zmiennej szerokości oryginalnej kreski |
| bez `-centerline` (kontur) | — | 12 591 B | obrys obu krawędzi każdej kreski, niepotrzebnie złożony |

Opcja `-preserve-width` jest przydatna, gdy szkic ma świadomie zróżnicowaną grubość (na przykład szkic
architektoniczny z liniami konstrukcyjnymi cieńszymi niż kontury główne), a ta informacja ma znaczenie w dalszej
obróbce wektora. Do podpisów i prostych szkiców zwykle wystarcza jednolita, cienka linia.

Dla wypełnionych kształtów tryb centerline daje zdegenerowany wynik: na kole i prostokącie plik miał
377 B wobec 18 815 B w trybie konturowym. Plama koloru nie ma jednoznacznej osi, a program nie zgłasza
błędu, więc zawsze sprawdzaj zawartość wyniku.

## 4. Redukcja kolorów i tło

| Opcja | Zakres | Działanie |
|---|---|---|
| `-color-count N` | 1–256; 0 = bez redukcji | kwantyzacja palety przed wektoryzacją |
| `-background-color HEX` | kolor szesnastkowy, na przykład `FFFFFF` | kolor tła pomijany przy wektoryzacji |

Pomiary: logo bez redukcji dało 18 815 B i 231 elementów `<path>`, a `-color-count 4` dało 3275 B, czyli ponad
pięć razy mniej. Powód: po kwantyzacji palety jest mniej odrębnych obszarów koloru do obrysowania. Dla logo o
znanej, ograniczonej liczbie kolorów marki ustaw `-color-count` dokładnie na tę liczbę; zapobiega to
wykrywaniu fałszywych, dodatkowych kolorów z antyaliasingu krawędzi.

Dla rysunku kreskowego zapisanego z antyaliasingiem (szare krawędzie linii) użyj pary
`-color-count 2 -background-color FFFFFF`. Sprawdzono to na PNG 200×200 z linią i okręgiem w trybie centerline:
wynik to SVG z jedną czarną ścieżką, a bez tych opcji powstaje kilka szarych ścieżek. Alternatywa to
wcześniejsza binaryzacja obrazu.

## 5. Odszumianie

Opcja `-despeckle-level N` (0–20) usuwa drobny szum i plamki jeszcze przed dopasowaniem krzywych. Na rastrze
testowym `-despeckle-level 5` dało 1775 B, mniej niż sama redukcja kolorów (3275 B), bo odszumianie usuwa też
najmniejsze, izolowane obszary, typowe dla szumu skanera i kompresji JPEG. Dla wejścia ze skanu lub zdjęcia
(a nie z czystej grafiki rastrowanej) zacznij od `-despeckle-level` w zakresie 3–8.

## 6. Narożniki i wygładzanie

`-corner-threshold KĄT` ustala próg w stopniach: wyższa wartość oznacza więcej wykrytych narożników, nie
mniej. To łatwa pomyłka interpretacyjna, bo intuicja sugeruje odwrotnie.

| Wywołanie | Rozmiar | Uwaga |
|---|---|---|
| `-corner-threshold 100` | 18 815 B | więcej ostrych załamań konturu |
| `-corner-threshold 60` | 19 067 B | minimalnie większy plik |

Niższy próg dał tu odrobinę większy plik: dopasowanie mniejszej liczby ostrych narożników bywa
kompensowane dłuższymi segmentami krzywych Béziera. Wniosek: opcja steruje jakością wizualną konturu (ile
ostrych załamań zachowuje), a nie rozmiarem pliku; ocena wizualna jest ważniejsza niż rozmiar.

`-filter-iterations N` ustala liczbę iteracji wygładzania przed dopasowaniem krzywej (domyślnie 4). Na
geometrycznym rastrze testowym 8 iteracji dało 18 815 B, a 1 iteracja 18 804 B: różnica minimalna, bo ostre
kształty (koło, prostokąt) niewiele zyskują na wygładzaniu. Na wejściu z rzeczywistym szumem konturu (skan
odręcznego rysunku) różnica bywa wyraźniejsza: mniej iteracji zachowuje drobne nierówności oryginału, więcej
wygładza je do czystszych krzywych kosztem wierności źródłu.

## 7. Diagnostyka formatów

- `autotrace -list-output-formats` wypisuje formaty wyjścia.
- `autotrace -list-input-formats` wypisuje formaty wejścia: `bmp`, `gf`, `pbm`, `pgm`, `png`, `pnm`, `ppm`, `tga`.
- `autotrace --version` to test działania programu (wersja 0.31.10).

Lista formatów wejścia nie gwarantuje, że każdy wariant pliku zostanie odczytany: PPM zapisany domyślnie przez
`magick` dał błąd `pnm filter: invalid maxval while loading` (opis w `references/pulapki-i-formaty.md`).

## 8. Tabela pomiarów

| Wywołanie | Wejście | Czas | Rozmiar |
|---|---|---|---|
| `-centerline`, SVG | szkic, 3 linie | 0,041 s | 453 B |
| kontur, SVG | logo | 0,017 s | 18 815 B (231 ścieżek) |
| kontur, EPS | logo | 0,011 s | 18 137 B |
| `-color-count 4`, SVG | logo | 0,020 s | 3275 B |
| `-despeckle-level 5`, SVG | logo | 0,010 s | 1775 B |
| `-corner-threshold 60`, SVG | logo | — | 19 067 B |
| `-centerline`, SVG | logo (wypełnienia) | — | 377 B (zdegenerowany) |
| kontur, SVG | szkic | — | 12 591 B |
| `-centerline -preserve-width`, SVG | szkic | — | 629 B |
| `-filter-iterations 1`, SVG | logo | — | 18 804 B |

Wszystkie przetestowane wywołania trwały 10–52 ms na obraz 300×200.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `references/opcje-wiersza-polecen.md`
