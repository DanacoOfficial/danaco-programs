---
skill: pygmentize
danaco-id: danaco-id-0828
program: pygmentize
plik: references/formats-and-styles.md
temat: "Formaty wyjścia pygmentize (html, latex, rtf, svg, terminal), opcje -O, style i arkusze CSS, brak wyjścia PNG i JPG"
---

# Formaty wyjścia i style pygmentize

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz format wyjścia (HTML, LaTeX, RTF, SVG, terminal), dobierasz styl kolorowania,
generujesz arkusz CSS albo ktoś prosi o obraz PNG lub JPG z kolorowanym kodem.

## Spis treści

1. Czym jest pygmentize
2. Formaty opcją -f
3. Opcje formatera -O
4. Style i arkusz CSS
5. Pomiary rozmiarów
6. Brak PNG i JPG
7. Typowe błędy

## 1. Czym jest pygmentize

Polecenie `pygmentize` (Pygments 2.21.0, środowisko `narzedzia`) koloruje składnię kodu w ponad 600 językach.
Wynik trafia na standardowe wyjście albo do pliku wskazanego opcją `-o`. Kod wejściowy czyta z pliku podanego
jako argument albo ze standardowego wejścia.

## 2. Formaty opcją -f

| Format | Wynik |
|---|---|
| `html` | fragment HTML ze znacznikami klas, domyślnie bez stylów |
| `latex` | środowisko LaTeX do wklejenia w dokument |
| `rtf` | dokument RTF |
| `svg` | obraz wektorowy z kodem |
| `terminal` | kolory dla terminala (sekwencje ANSI) |

Przykład podstawowy: `echo 'x = 1' | pygmentize -l python -f html` daje fragment `<div class="highlight">` z
klasami `n`, `o` i `mi` (nazwa, operator, liczba całkowita).

## 3. Opcje formatera -O

Opcje formatera podaje się po przecinku w jednym argumencie `-O`:

| Opcja | Działanie |
|---|---|
| `full` | pełny dokument HTML ze stylami zamiast samego fragmentu |
| `style=monokai` | wybór stylu kolorowania |
| `cssclass=kod` | nazwa klasy otaczającej zamiast domyślnej `highlight` |
| `linenos=inline` | numery wierszy w treści |

Przykład: `pygmentize -l python -f html -O full,style=monokai -o przyklad.html przyklad.py`. Przykład z klasą i
numeracją: `-O cssclass=kod,linenos=inline`.

## 4. Style i arkusz CSS

Fragment HTML nie zawiera stylów. Arkusz CSS stylu tworzy `-S`:

```
pygmentize -S monokai -f html > styl.css
pygmentize -S monokai -f html -a .kod > styl.css
```

Opcja `-a .kod` dodaje prefiks selektora, aby reguły dotyczyły tylko elementów w klasie `kod`. Listę dostępnych
elementów daje `-L`:

```
pygmentize -L styles
pygmentize -L lexers
pygmentize -L formatters
```

Na serwerze dostępnych jest 50 stylów.

## 5. Pomiary rozmiarów

| Wynik | Rozmiar |
|---|---|
| strona z `-O full,style=monokai` dla krótkiego pliku | ok. 5712 bajtów |
| fragment z `cssclass=kod,linenos=inline` | 646 bajtów |
| arkusz CSS stylu `github-dark` | ok. 5 KB |

Strona pełna jest większa, bo zawiera arkusz stylu. Przy wielu fragmentach na jednej stronie wygodniej użyć jednego
arkusza CSS i fragmentów bez `full`.

## 6. Brak PNG i JPG

Formaty obrazów rastrowych (`-f png`, `-f jpg`) nie działają, bo w środowisku `narzedzia` nie ma biblioteki Pillow.
Gdy potrzebny jest obraz, wygeneruj SVG (`-f svg`) i zamień go na PNG osobnym narzędziem do grafiki wektorowej.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy `-f png` | brak Pillow | `-f svg` i konwersja |
| HTML bez kolorów | sam fragment bez stylów | `-O full,style=...` albo arkusz `-S` |
| style nie działają dla własnej klasy | arkusz bez prefiksu | `-a .kod` zgodnie z `cssclass=kod` |
| nieznany styl | literówka | `pygmentize -L styles` |
| nieznany format | literówka | `pygmentize -L formatters` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pygmentize` · danaco-id-0828 · plik `references/formats-and-styles.md`
