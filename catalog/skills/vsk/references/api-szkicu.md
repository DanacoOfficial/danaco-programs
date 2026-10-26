---
skill: vsk
danaco-id: danaco-id-0624
program: vsk
plik: references/api-szkicu.md
temat: "API szkicu vsketch: rysowanie, transformacje, jednostki i warstwy"
---

# API szkicu vsketch: rysowanie, transformacje, jednostki i warstwy

## Kiedy czytać ten plik

Czytaj go, gdy piszesz lub poprawiasz plik `sketch_NAZWA.py`: dobór prymitywów, jednostki, kumulujące się transformacje, warstwy pisaków,
losowość i szum, parametry sterowane z wiersza poleceń oraz potok `vpype` w metodzie `finalize`.

## Spis treści

- Szkielet pliku
- Prymitywy i transformacje
- Jednostki i rozmiar strony
- Warstwy, kolory i pisaki
- Losowość i szum
- Parametry
- Metoda finalize

## Szkielet pliku

Plik nazywa się `sketch_NAZWA.py`, klasa `NazwaSketch` dziedziczy po `vsketch.SketchClass` (camel case z pierwszą wielką literą), metody `draw` i `finalize`, na
końcu `NazwaSketch.display()` w bloku `if __name__ == "__main__"`. Gotowy wzór: `assets/sketch_szablon.py`, tworzony przez `scripts/nowy-szkic.sh`.

## Prymitywy i transformacje

`vsk.circle(x, y, r, mode="radius")`, `vsk.rect`, `vsk.line`, `vsk.polygon`, `vsk.text`. Transformacje `translate`, `rotate` (radiany) i `scale` kumulują się w ramach
`draw()`: bez pary `vsk.pushMatrix()` i `vsk.popMatrix()` wokół lokalnych przekształceń wzór po kilku iteracjach ucieka w nieoczekiwaną stronę.

## Jednostki i rozmiar strony

`vsk.size("a5", landscape=False)` ustawia stronę (`tight`, `a6`–`a0`, `letter`, `legal`, `executive`, `tabloid` albo własny `20x30cm`; bez jednostki to px). `vsk.scale("cm")` lub
`vsk.scale("mm")` na początku `draw()` przelicza wszystkie kolejne współrzędne na tę jednostkę; bez tego obowiązują piksele SVG (96 DPI), co przy pracy „w centymetrach papieru” łatwo
pomylić. Ustal jednostkę raz, na starcie szkicu.

## Warstwy, kolory i pisaki

`vsk.stroke(n)` i `vsk.fill(n)` przyjmują numer warstwy, nie kolor RGB; kolory nadaje się później w SVG albo przez `vpype color`. Każdy pisak to osobna warstwa
(`vsk.stroke(1)`, `vsk.stroke(2)`), a sortowanie robi się per warstwa (`forlayer linesort end`), żeby zmiana pisaka nie psuła optymalizacji trasy. Linie bliżej niż szerokość pisaka
(0,3–0,5 mm) zlewają się i rozmiękczają papier: przy kreskowaniu odstęp co najmniej 1,5 razy szerokość pisaka.

## Losowość i szum

`vsk.random(a, b)` i `vsk.noise(x, y)` (szum Perlina) używają generatora z ziarnem sterowanym opcją `-s`. Bez `-s` każde uruchomienie daje inny wynik; z tym samym ziarnem geometria jest
bitowo identyczna, różni się wyłącznie znacznik `<dc:date>` w metadanych.

## Parametry

`n = vsketch.Param(24, 1, 200)` (wartość domyślna, minimum, maksimum) staje się opcją `--param n …` w `vsk save`. Pojedyncza wartość, lista `10,40,80` albo zakres `0..100..10`
(jeden plik na wartość); wiele `--param` naraz daje iloczyn kartezjański.

## Metoda finalize

`vsk.vpype("linemerge linesimplify reloop linesort")` uruchamia potok `vpype` po `draw()`. Dla lasera i plotera tnącego linie muszą być zamknięte (`reloop`, `linemerge`), a nakładające się
odcinki usunięte, inaczej laser tnie dwa razy w tym samym miejscu. Gęste wzory (setki tysięcy segmentów) upraszczaj `linesimplify` z większą tolerancją. Dalsza obróbka gotowych SVG:
program `vpype-vsketch`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vsk` · danaco-id-0624 · plik `references/api-szkicu.md`
