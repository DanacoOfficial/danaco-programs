---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/typefaces-pairs-and-glyphs.md
temat: "Para krojów z polskimi znakami: dobór, pokrycie glifów, podzbiór WOFF2, skala"
---

# Para krojów: dobór, pokrycie glifów, podzbiór

## Kiedy czytać ten plik

Gdy wybierasz pismo do strony, aplikacji lub druku. Wyszukiwanie krojów robi `kroje-szukaj`, plansze
porównań `hb-view`, napis w krzywych `fonttools`; ten plik uczy, jak z nich złożyć parę, która działa.

## Para, nie pojedynczy krój

Strona ma dwa głosy: nagłówek (charakter, idea) i tekst ciągły (czytelność). Dobra para różni się
wyraźnie w jednej osi i zgadza w pozostałych.

| Kombinacja | Kiedy działa | Czego uniknąć |
|---|---|---|
| serif z charakterem + neutralny grotesk | marki ciepłe, rzemiosło, wydawnictwo, kultura | dwa kroje o podobnej wadze, ale różnym rytmie: wygląda jak błąd |
| grotesk geometryczny + mono | technologia, dokumentacja, dane | mono w całym tekście ciągłym |
| jeden krój zmienny w dwóch skrajnych osiach | interfejs aplikacji, spójność przed wszystkim | użycie 6 grubości; wystarczą 3 |
| display + serif tekstowy | plakat, identyfikacja z odwagą | display poniżej 28 px |

Reguła praktyczna: nagłówek ma charakter, tekst jest cichy. Gdy oba krzyczą, decyzji projektowej nie ma.
Trzeci krój (mono do liczb, kodu, etykiet) dopuszczalny, czwarty nie.

## Pokrycie glifów: sprawdzasz na pliku, nie na indeksie

`kroje-szukaj --pl` filtruje po rodzinie, a pojedyncza waga lub kursywa może mieć braki. Pokrycie liczysz
na pliku, który pójdzie do projektu:

```bash
/danaco-nexus/danaco-programs/catalog/skills/danaco-zasoby/scripts/pokrycie-glifow.py PLIK.ttf --tekst "Nazwa marki ze Żółcią"
```

Skrypt zwraca kod 1, gdy brakuje któregokolwiek z 18 polskich liter lub znaku z napisu. Pokazuje też
znaki typograficzne („ ” – — … twarda spacja €), osie i cechy OpenType (`kern`, `liga`, `tnum`, `case`, `ss01`).

| Wynik skryptu | Decyzja |
|---|---|
| polskie litery 18/18, typografia komplet | krój przechodzi |
| brak „ ” | polskie cudzysłowy będą z kroju zastępczego; odrzuć dla tekstu ciągłego, dla logo do przyjęcia |
| brak `tnum` | tabele z liczbami będą tańczyć; do interfejsów z kwotami wybierz inny krój albo mono |
| brak `kern` | krój nie nadaje się do dużych rozmiarów |
| polskie litery 0/18 | krój tylko łaciński; nie ratują go znaki złożone, bo ogonki będą rozjechane |

Pomiar z 10.10.2026: Fraunces i Instrument Sans 18/18; Instrument Sans nie ma znaku № (nieistotne dla
polskiej strony); 42dot Sans 0/18 mimo że jest w indeksie jako sans.

## Pokaż parę na arkuszu

```bash
/danaco-nexus/danaco-programs/catalog/skills/danaco-zasoby/scripts/arkusz-pary.sh para.png \
  "…/fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf" "…/instrumentsans/InstrumentSans[wdth,wght].ttf" \
  "Nazwa marki" '#efe6d8' '#2b1d16' "wght=600,opsz=96,SOFT=100,WONK=0"
```

Ostatni argument tworzy statyczną instancję nagłówka. Powód: ImageMagick i wiele programów składu biorą
domyślną instancję pliku, a ta bywa nietypowa (Fraunces z tej biblioteki ma w `fvar` domyślną grubość
900, Space Grotesk 300). Arkusz bez osi pokazałby inny krój niż ten, który zobaczy użytkownik w CSS.

Obejrzyj PNG (Read). Pytania: czy ogonki ą ę ł mają ten sam rytm co litery obok; czy cudzysłów „1 240 zł” nie
zlepia się; czy akapit w 34 px ma 60–75 znaków w wierszu; czy nagłówek i tekst mają wspólną wysokość x
(różnica większa niż ok. 15 % psuje parę).

## Skala typograficzna

Skalę ustaw z kroku 1,2–1,333 (jedna liczba, nie przypadkowe rozmiary): np. 16 / 19 / 23 / 28 / 33 / 40 /
48 px. Tekst ciągły 16–18 px (min. 16), interlinia 1,5–1,6; nagłówki 1,05–1,2 i ciaśniejsze interlitery
(−0,01…−0,02 em) w dużych rozmiarach. Do liczb w tabelach `font-variant-numeric: tabular-nums` (wymaga
cechy `tnum` zachowanej w podzbiorze).

## Podzbiór WOFF2: mierzalny zysk

Strona nie potrzebuje 5 tysięcy glifów. Skrypt `kroje-szukaj/scripts/podzbior-polski-woff2.sh` tworzy
podzbiór z polskimi znakami i typografią oraz gotowy `@font-face` z `unicode-range`. Zysk rośnie, jeśli
najpierw zawęzisz osie, których nie używasz (`fonttools varLib.instancer`):

| Wariant (Fraunces, 4 osie, plik 360 KB) | WOFF2 po podzbiorze |
|---|---|
| wszystkie osie zostawione | 126 KB |
| SOFT=100, WONK=0, opsz=72, wght=400:700 | 35 KB (−72 %) |
| Instrument Sans, osie wdth+wght | 76 KB |

Reguły: ładuj najwyżej 2 rodziny i 3–4 pliki WOFF2; `font-display: swap`; preload tylko pliku nagłówka
widocznego w pierwszym ekranie; wagi i kursywy, których nie ma w projekcie, nie wchodzą do plików.
Ścieżki krojów z nawiasami (`Kroj[wght].ttf`) podawaj w cudzysłowie; kroje Fontshare mają też gotowe pliki
WOFF2 w `zasoby/web/kroje/fontshare`.

## Logo i napis w krzywych

Napis marki idzie przez `fonttools` (`napis-na-krzywe.py`), nigdy jako `<text>`. Tam samo sprawdź polskie
litery nazwy: skrypt zatrzymuje się przy braku znaku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/typefaces-pairs-and-glyphs.md`
