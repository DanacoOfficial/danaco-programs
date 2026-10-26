---
skill: tezaurus
danaco-id: danaco-id-0458
program: tezaurus
plik: references/odczyt-wyniku.md
temat: "Odczyt wyniku tezaurusa mythes-pl: grupy znaczeniowe, pojęcia nadrzędne i podrzędne, kwalifikatory rejestru, format JSON, forma podstawowa"
---

# Odczyt wyniku tezaurus

## Kiedy czytać ten plik

Czytaj go, gdy `tezaurus` zwrócił grupy synonimów i trzeba wybrać zamiennik, gdy polecenie odpowiada "brak w tezaurusie", gdy przetwarzasz wynik
w formacie JSON albo gdy tłumaczysz zamawiającemu, dlaczego nie każdy synonim pasuje do tekstu. Dobór synonimów w tekście reklamowym opisuje
`references/dobor-synonimow.md`.

## Źródło danych

`tezaurus` korzysta z tezaurusa OpenOffice.org (`mythes-pl`, wersja 1.5), zapisanego w pliku systemowym `/usr/share/mythes/th_pl_PL_v2.dat` (i
indeksie `.idx`, pakiet Debian `mythes-pl`). Działa w pełni offline, bez sieci i bez modeli AI. Wynik jest deterministyczny: to samo słowo zawsze
daje ten sam wynik.

## Struktura wyniku

Wynik nie jest płaską listą. Jest to struktura zbliżona do WordNetu, z grupami według znaczenia oraz relacjami nadrzędności i podrzędności.

| Element | Znaczenie |
|---|---|
| grupa znaczeniowa | zbiór synonimów w jednym sensie słowa (na przykład "dobry" jako odpowiedni i "dobry" jako smaczny to dwie grupy) |
| `(pojęcie podrzędne)` | hiponim: pojęcie węższe niż słowo wyjściowe (na przykład "błyskawiczny" dla "szybki") |
| `(pojęcie nadrzędne)` | hiperonim: pojęcie szersze (na przykład "człowiek" dla "dziecko") |
| `(pot.)` | rejestr potoczny |
| `(przestarz.)` | słowo przestarzałe |
| `(książk.)` | rejestr książkowy |
| `(żart.)` | rejestr żartobliwy |
| `(nadużyw.)` | słowo nadużywane |

Pojęcie podrzędne nie jest zawsze bezpośrednim zamiennikiem: jest węższe znaczeniowo (na przykład "berbeć" to małe dziecko, a nie każde dziecko).
Podmiana "w ciemno" bez zrozumienia relacji może zmienić sens zdania, nie tylko jego brzmienie.

## Przykłady z pomiarów (01.10.2026)

| Słowo | Wynik |
|---|---|
| `szybki` | jedna grupa z 28 synonimami i pojęciami: `prędki`, `rychły (przestarz.)`, `śmigły`, `bezzwłoczny (pojęcie podrzędne)`, `błyskawiczny (pojęcie podrzędne)`, `żwawy` i inne |
| `dobry` | trzy osobne grupy: pasujący (`adekwatny`, `odpowiedni`, `słuszny`, `trafny`, `właściwy`), smaczny (`apetyczny`, `smaczny`, `wyborny`) i solidny (`porządny`, `rzetelny`, `solidny`) |
| `dziecko` | grupy z pojęciami podrzędnymi (`berbeć`, `bobas`, `niemowlę`) i nadrzędnymi (`człowiek`, `istota ludzka`) |
| `innowacyjny` | dziewięć zamienników: `niekonwencjonalny`, `nietradycyjny`, `nowatorski`, `nowy`, `odkrywczy`, `oryginalny`, `pionierski`, `prekursorski`, `śmiały` |
| `nowoczesny` | dwie grupy: `dzisiejszy`, `współczesny` (sens neutralny) oraz `nowomodny` (zabarwienie potoczne, "modny na chwilę") |
| `piękny` | m.in. `cacy (pot.)`, `gładki (przestarz.)`, `niczego sobie (żart.)`, a dalej `baśniowy`, `tajemniczy`, `mistrzowski`: nie wszystkie to zamienniki w każdym kontekście |

## Forma podstawowa

`tezaurus` nie odmienia ani nie lematyzuje słowa wejściowego. Przyjmuje formę podstawową (mianownik liczby pojedynczej dla rzeczowników, bezokolicznik dla
czasowników, mianownik rodzaju męskiego dla przymiotników).

| Wywołanie | Wynik |
|---|---|
| `tezaurus dom` | pełny wynik, wiele sensów (budynek, miejsce zamieszkania, mieszkanie) |
| `tezaurus domu` | `brak w tezaurusie: domu (podaj forme podstawowa, np. mianownik l.poj.)` |
| `tezaurus szybkiego` | `brak w tezaurusie` |
| `tezaurus Oferta` | działa (wielkość liter nie ma znaczenia) |
| `tezaurus ofertę` | `brak w tezaurusie` |
| fraza wielowyrazowa (`zwrot pieniędzy`) | nieobsługiwana |

Kody wyjścia w skryptach mogą się różnić (w pomiarach raz 1, raz 0), więc w skryptach sprawdzaj treść odpowiedzi ("brak w tezaurusie"), a nie sam kod.
Formę podstawową uzyskasz lematyzatorem (Morfeusz, spaCy) w programach `python-tekst-pl` lub `python-nlp-pl`.

## Format JSON

Opcja `--json` zwraca tablicę obiektów, po jednym na grupę znaczeniową:

```json
[{"znaczenie": "-", "synonimy": ["adekwatny", "odpowiedni", "słuszny"]}]
```

Pole `znaczenie` w tym tezaurusie ma zawsze wartość `-` (jest znacznikiem pozycji, a nie opisową etykietą sensu), więc to, który sens pasuje do
kontekstu, rozstrzyga czytający. Tezaurus grupuje sensy, ale ich nie nazywa. Przed napisaniem filtru `jq` obejrzyj kształt wyniku na własnym słowie.

## Wniosek praktyczny

1. Podawaj formę podstawową.
2. Przejrzyj wszystkie grupy, nie tylko pierwszą.
3. Do tekstu firmowego bierz tylko słowa bez kwalifikatorów rejestru.
4. Pojęcia podrzędne traktuj jako inspirację do konkretu, a nie jako zamienniki.
5. Zamiennik odmień do formy ze zdania i sprawdź łączliwość z sąsiednimi wyrazami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tezaurus` · danaco-id-0458 · plik `references/odczyt-wyniku.md`
