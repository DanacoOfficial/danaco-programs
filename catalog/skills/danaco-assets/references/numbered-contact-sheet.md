---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/numbered-contact-sheet.md
temat: "Arkusz z numerami: wybór gotowca z kategorii wzrokiem, zanim weźmiesz kod"
---

# Arkusz z numerami

## Kiedy czytać ten plik

Przed wyborem ikony, emoji 3D, kroju pisma, ilustracji, tła, wzoru, tekstury albo szablonu e-maila z kategorii
`zasoby/kategorie/`. Opis w katalogu mówi, czym gotowiec jest, nie jak wygląda; wybór rozstrzyga obraz.

## Jak to działa

`danaco-assets arkusz <rodzaj> <kategoria> [podkategoria] [--strona N] [--na-strone N]` składa siatkę miniatur.
Pod każdą miniaturą stoi numer i identyfikator. Obok pliku `arkusz-<kategoria>-<podkategoria>-<n>.webp` leży
`arkusz-<kategoria>-<podkategoria>-<n>.json` z listą `pozycje`: numer, `id`, `sciezka` (plik albo katalog gotowca
w `zasoby/`, dla gradientów `plik#nazwa`, dla ikon plik zestawu Iconify `#nazwa`) i `podglad`.

1. Drzewo: `danaco-assets kategorie <rodzaj> [kategoria]` pokazuje kategorie i liczby.
2. Arkusz: `danaco-assets arkusz <rodzaj> <kategoria> <podkategoria>`; wypisana ścieżka `.webp` idzie do Read.
   Bez podkategorii arkusz obejmuje całą kategorię (nazwa pliku z członem `wszystkie`).
3. Wybór: zapisz numery kandydatów, powód w jednym zdaniu i `id` z pliku `.json`; potem kod albo kopia do projektu.

Gotowe arkusze leżą w `zasoby/kategorie/arkusze/<rodzaj>/` i są pamiętane; odbudowa następuje po zmianie listy
gotowców albo podglądów. Bez prawa zapisu do `zasoby/` nowy arkusz powstaje w `$TMPDIR/arkusze-zasobow/<rodzaj>/`.

## Co jest na miniaturze

| Rodzaj | Miniatura | Uwaga |
|---|---|---|
| `ikony` | ikona składana wprost z zestawu Iconify, ok. 100 na planszę | brak miniatury każdej z 400 tys. ikon; wiele ikon korzysta z `currentColor`, na planszy ciemnogranatowe |
| `emoji-i-ikony-3d` | emoji lub ikona 3D; zestaw bez plików pojedynczych (3dicons, Noto) jako plansza 12 przykładów | czcionki Tossface: próbka glifów |
| `kroje` | próbka „Zażółć gęślą jaźń” z nazwą rodziny; czerwony napis = brak polskich liter | pełny podgląd (nagłówek, akapit, odmiany grubości) to druga ścieżka w indeksie: `podglad/podglad.webp` w katalogu rodziny |
| `ilustracje`, `tekstury` | miniatura 480 px; tekstura to mapa koloru | |
| `tla-i-wzory` | gradient, paleta albo kafelek wzoru na 480 × 270 | tła animowane i shadery mają osobne podglądy ruchu |
| `szablony-email` | zrzut w szerokości komputera (1440 px, przycięty do ok. 2600 px) | zrzut telefonu (390 px) to druga ścieżka w indeksie; obrazy zewnętrzne są zablokowane, więc zdjęcia szablonu mogą być puste |

Pierwsza ścieżka z pola `podglad` to miniatura arkusza. Indeksy podglądów: `zasoby/kategorie/podglady/<rodzaj>.json`
(`id` → ścieżka, lista ścieżek albo `blad: <przyczyna>`).

## Gotowiec bez podglądu

Kafelek z napisem „brak podglądu” i przyczyną w drugim wierszu (pole `podglad: "blad: ..."`, np. „generator kodu,
bez własnego obrazu”, „plik pomocniczy zestawu”). Taki gotowiec ocenisz z kodu albo z opisu; nie pomijaj go po cichu.

## Błędy typowe

- Wybór po samej nazwie z listy zamiast po arkuszu: `pottery` w indeksie zdjęć daje sukulenta.
- Brak sprawdzenia polskich liter w kroju mimo czerwonego napisu na kafelku: `scripts/pokrycie-glifow.py`.
- Mieszanie ikon z kilku zestawów na jednej planszy wyboru: po arkuszu wybierz jeden zestaw
  (`references/icons-single-style.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/numbered-contact-sheet.md`
