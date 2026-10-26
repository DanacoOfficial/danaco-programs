---
skill: vpype-vsketch
danaco-id: danaco-id-0623
program: vpype-vsketch
plik: references/komendy-vpype.md
temat: "Komendy vpype: potok, operacje na liniach, warstwy i bloki"
---

# Komendy vpype: potok, operacje na liniach, warstwy i bloki

## Kiedy czytać ten plik

Czytaj go, gdy składasz własny potok `vpype-vsketch`: wybór komend czyszczących, kadrowania, metadanych warstw, bloków `forlayer` i `grid` oraz generatorów testowych. Pełna lista:
`vpype-vsketch --help`, pomoc komendy: `vpype-vsketch KOMENDA --help`.

## Spis treści

- Model potoku
- Czyszczenie i optymalizacja
- Strona, kadr i skład
- Warstwy i metadane
- Bloki
- Generatory
- Zapis

## Model potoku

`vpype-vsketch read WE.svg KOMENDA1 KOMENDA2 … write WY.svg`: komendy wykonują się w kolejności zapisu, `write` musi być ostatnie. Program czyta tylko linie: wypełnienia, gradienty i tekst
SVG są pomijane, więc do plotera przygotuj obrysy (np. wektoryzacja `potrace`, kreskowanie). Jednostki podawaj fizyczne (`0.02mm`, `1cm`), bo domyślnie obowiązują px (1 px = 0,2646 mm).

## Czyszczenie i optymalizacja

| Komenda | Działanie |
|---|---|
| `linemerge [-t TOL]` | scala linie, których końce leżą blisko siebie, w jedną ciągłą (mniej podniesień pisaka) |
| `linesimplify [-t TOL]` | redukuje liczbę punktów (Douglas-Peucker) bez zmiany widocznego kształtu |
| `reloop` | zmienia punkt startowy zamkniętych ścieżek, by zmniejszyć przeskoki |
| `linesort [--two-opt]` | sortuje kolejność rysowania, by zminimalizować przejazdy pen-up; `--two-opt` dopracowuje trasę |
| `splitall`, `splitdist`, `multipass`, `lineshuffle`, `reverse`, `snap`, `filter`, `trim`, `crop`, `circlecrop` | podział, wielokrotne przejścia, filtrowanie i przycinanie |
| `stat` | statystyki: długość linii, długość pen-up, liczba ścieżek i segmentów, granice |

Typowy łańcuch porządkujący: `linemerge -t 0.02mm linesimplify -t 0.02mm reloop linesort --two-opt`. Laser i ploter tnący wymagają zamkniętych linii (`reloop`, `linemerge`) i usuniętych
nakładających się odcinków (`filter`, `linemerge -t`), inaczej tną dwa razy w tym samym miejscu.

## Strona, kadr i skład

| Komenda | Działanie |
|---|---|
| `layout [--fit-to-margins MARG] FORMAT` | kadruje i centruje rysunek na stronie (`layout --fit-to-margins 5mm a4`); bez opcji przeskalowuje do formatu |
| `pagesize FORMAT` | ustawia formalny rozmiar strony, potrzebny np. przed zapisem HPGL |
| `pagerotate` | obraca stronę o 90 stopni |
| `frame` | dodaje ramkę wokół geometrii |

Formaty: `tight`, `a6`–`a0`, `letter`, `legal`, `executive`, `tabloid` albo własny `SZERxWYS` (np. `13.5inx4cm`).

## Warstwy i metadane

`color`, `alpha`, `name`, `penwidth`, `pens` ustawiają metadane warstwy (kolor pisaka, krycie, nazwę, szerokość), `lcopy`, `ldelete`, `lmove` przenoszą zawartość warstw, `propget`, `propset`
czytają i ustawiają właściwości. Polecenia `layer --list` nie ma: inspekcję i operacje per warstwa robi blok `forlayer … end`.

## Bloki

- `forlayer KOMENDY end` stosuje komendy do każdej warstwy osobno: `forlayer stat end` pokazuje statystyki każdej warstwy, `forlayer linesort end` sortuje per pisak, żeby zmiana pisaka
  nie psuła trasy w środku rysowania. Bez `--layer` i `--global` komendy typu `propget` ostrzegają `assuming --layer all`.
- `grid -o DX DY KOLUMNY WIERSZE … end` powtarza komendy z bloku w siatce: `grid -o 7cm 7cm 2 2 read wzor.svg scaleto 6cm 6cm end layout a5 linesort write arkusz.svg`
  daje 4 kopie wzoru 6×6 cm na A5. Wcześniejsza teza, że vpype nie ma składu n-up, była błędna (`scripts/arkusz-siatka.sh`).
- `repeat N`, `forfile` iterują po powtórzeniach i plikach.

## Generatory

`random -n 600 -a 18cm 26cm` (losowe kreski, dobre do testów i pomiarów), `rect`, `circle`, `ellipse`, `arc`, `line`. Opcja `-s N` przed komendami ustawia ziarno
(`vpype-vsketch -s 0 random …`), gdy wynik ma być powtarzalny.

## Zapis

`write WY.svg` zapisuje SVG z bieżącym rozmiarem strony. `write -d NAZWA_PLOTERA WY.hpgl -p FORMAT` zapisuje HPGL dla modelu plotera (np. `hp7475a`) i wymaga znanego rozmiaru strony: albo
`pagesize` w potoku, albo `-p FORMAT`; inaczej `the plotter page size could not be inferred`. Komunikat w pliku HPGL „The plotter must be configured in Metric mode” jest uwagą dla operatora plotera,
nie błędem (plik zaczyna się `IN;DF;PS4;SP1;PU…;PD…`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vpype-vsketch` · danaco-id-0623 · plik `references/komendy-vpype.md`
