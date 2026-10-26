---
skill: fonttools
danaco-id: danaco-id-0562
program: fonttools
plik: references/podzbiory-i-webfonty.md
temat: "Webfonty z fontTools: warianty WOFF2 z pomiarami, reguły doboru, cechy OpenType po podzbiorze, kontrola pokrycia, @font-face"
---

# Podzbiory i webfonty

Kiedy czytać ten plik: gdy krój marki ma trafić na stronę WWW (WOFF2), gdy trzeba wybrać między krojem
zmiennym a statycznymi instancjami albo gdy po podzbiorze zniknęły cyfry tabelaryczne lub wariant `ss01`.

## Warianty i ich waga (pomiar 01.10.2026)

Krój `Inter[opsz,wght].ttf` (876 576 B), lista znaków: polski alfabet, cyfry, interpunkcja typograficzna
(„ ” – — … « » ’ € © ® ° ×), wszystko jako WOFF2 przez `pyftsubset` z `bin/`.

| Wariant | WOFF2 | Kiedy wybrać |
|---|---|---|
| zmienny, pełne osie, domyślne cechy | 38 812 B | strona używa 3+ grubości albo animuje `font-weight` |
| zmienny zawężony `wght=400:700`, potem podzbiór | 26 968 B | 3+ grubości w wąskim zakresie |
| statyczny Regular (`wght=400 opsz=14`) | 10 088 B | 1–2 grubości: dwa pliki statyczne są lżejsze niż jeden zmienny |
| statyczny Bold (`wght=700 opsz=14`) | 10 444 B | jw. |
| zmienny + `--layout-features='*'` | 68 592 B | prawie nigdy: +77% za cechy, których strona nie używa |
| zmienny + `--layout-features+=tnum,case,ss01` | 42 932 B | gdy CSS używa tych cech |
| `--no-hinting` / `--desubroutinize` | 38 896 B | bez zysku dla TTF zmiennego |

## Reguły

1. Policz grubości faktycznie użyte w CSS (`grep -o 'font-weight:[^;]*' -r src | sort -u`).
   1–2 grubości: statyczne instancje; 3 i więcej: zmienny z osią zawężoną do używanego zakresu.
2. Lista znaków = tekst strony + interpunkcja typograficzna + znaki z CMS. Dla treści redakcyjnej bierz
   cały polski alfabet z interpunkcją, dla statycznego landingu `--text-file` z wyrenderowanego HTML.
3. Domyślny podzbiór wyrzuca `tnum`, `case`, `ss01…`, `cv01…`, `zero` (po podzbiorze Inter zostają
   `calt frac numr dnom`). Kolumny cen przestają się wyrównywać bez żadnego błędu — dopisz
   `--layout-features+=…` dla cech używanych w CSS.
4. Nie dziel polskiego tekstu na `unicode-range` latin i latin-ext: ą ć ę ł ń ś ź ż leżą w latin-ext, więc
   polska strona i tak pobierze oba pliki. Jeden plik z polskim zestawem to mniej żądań.
5. Budżet: 10–30 KB na plik WOFF2 kroju tekstowego, cały zestaw krojów strony poniżej 100 KB. Plik
   powyżej 50 KB po podzbiorze zwykle oznacza nieprzycięte cechy albo pełne osie.
6. Kolejność: `varLib.instancer` (osie), potem `subset` (znaki), na końcu kontrola w `hb-view`.

## Kontrola po podzbiorze

- Liczba glifów: `fonttools ttx -q -t maxp -o - wynik.woff2 | grep numGlyphs`.
- Pokrycie tekstu strony: znaki spoza `cmap` wypisze krótki skrypt Pythona w środowisku fonttools
  (`TTFont(plik).getBestCmap()` porównany ze zbiorem znaków tekstu).
- Wizualnie: `hb-view wynik.woff2 "Zażółć gęślą jaźń" -o podglad.png` — HarfBuzz czyta WOFF2 wprost.
- Ostrzeżenie `meta NOT subset; don't know how to subset; dropped` jest nieszkodliwe.

## Wzorzec @font-face

```css
@font-face {
  font-family: "Inter";
  src: url("/fonty/inter-pl-400.woff2") format("woff2");
  font-weight: 400; font-style: normal;
  font-display: swap;
}
@font-face { font-family: "Inter"; src: url("/fonty/inter-pl-var.woff2") format("woff2");
  font-weight: 400 700; font-display: swap; }
```

Krój pierwszego ekranu dołącz z wyprzedzeniem: `<link rel="preload" href="/fonty/inter-pl-400.woff2"
as="font" type="font/woff2" crossorigin>` — bez `crossorigin` przeglądarka pobierze plik dwa razy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fonttools` · danaco-id-0562 · plik `references/podzbiory-i-webfonty.md`
