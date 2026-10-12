---
skill: wzorce-przegladaj
danaco-id: danaco-id-1263
program: wzorce-przegladaj
plik: references/kategorie-i-wyszukiwanie.md
temat: "Kategorie galerii, grupy obowiązku, filtry wyszukiwania, kolor i tryb podobieństwa"
---

# Kategorie i wyszukiwanie

**Kiedy czytać ten plik.** Gdy wybierasz kategorię albo filtr, gdy wyszukiwanie zwraca za mało wzorców albo
gdy chcesz znaleźć wzorce o konkretnym kolorze lub podobne do jednego.

## Kategorie

| Kategoria | Co zawiera |
|---|---|
| `strony-cale` | całe strony (górna część w 4:3 albo pełny zrzut) |
| `strony-sekcje` | hero, cennik, stopka, formularz, nawigacja jako osobne wzorce |
| `interfejsy-aplikacji` | panele, ekrany mobilne, tabele, formularze aplikacji |
| `komponenty` | przyciski, karty, pola, wskaźniki |
| `emaile` | szablony wiadomości |
| `logotypy` | znaki i logotypy w pełnym kolorze, z nazwą i bez |
| `ikony-aplikacji` | ikony aplikacji i sklepów |
| `ksiegi-znaku` | strony ksiąg znaku i identyfikacji |
| `wizytowki`, `papier-firmowy`, `druki` | druk firmowy |
| `plakaty`, `banery-social` | plakaty i grafiki do mediów |
| `opakowania`, `wzory_podglad` | opakowania i slajdy |
| `ilustracje`, `obrazy` | ilustracje i obrazy |

`wzorce-przegladaj kategorie` pokazuje liczby; część kategorii bywa pusta — wtedy hook nie wymaga ich przeglądu.

## Filtry

| Opcja | Działanie |
|---|---|
| `-k` | kategoria albo grupa (`web`, `znak`, `druk`, `obraz`), można powtarzać |
| `-t` | tag, styl albo nastrój; wszystkie podane muszą pasować |
| `-b` | branża (szuka też w tagach) |
| `-q` | słowa w tytule, tagach i opisie |
| `--kolor #hex` | najbliższa paleta (odległość w CIE Lab); wynik sortowany od najbliższego |
| `--losowo`, `--seed N` | przekrój zamiast najlepszych; seed daje powtarzalność |
| `--arkuszy`, `--kolumny`, `--wiersze` | rozmiar przeglądu; `--komorka` i `--podpis` zagęszczają arkusz |
| `--powtorz` | także wzorce już przejrzane w sesji |

## Strategia szerokości

Pierwszy arkusz bez filtra branży, żeby zobaczyć poziom. Drugi z branżą zadania. Trzeci losowy, żeby
rozbić nawyk. Gdy filtr zwraca mało, usuń najwęższy warunek, a nie obniżaj liczby arkuszy.

## Podobne

`wzorce-przegladaj podobne ID` zestawia wzorce o zbliżonym kolorze dominującym i wspólnych tagach, pierwszy w
arkuszu jest wzorzec wyjściowy. Używaj, gdy jeden wzorzec trafił w Twój kierunek i chcesz zobaczyć jego rodzinę,
a potem świadomie od niej odejść.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wzorce-przegladaj` · danaco-id-1263 · plik `references/kategorie-i-wyszukiwanie.md`
