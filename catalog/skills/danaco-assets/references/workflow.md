---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/workflow.md
temat: "Od zlecenia do zestawu zasobów: kolejność kroków i decyzje na każdym etapie"
---

# Przepływ pracy: od zlecenia do zestawu zasobów

## Kiedy czytać ten plik

Na początku każdego zadania, które ma wynik wizualny (strona, aplikacja, identyfikacja, druk, prezentacja)
i wymaga ikon, kroju, zdjęć, ilustracji lub tekstur. Zasoby wybiera się po koncepcji, nie przed nią.

## Dlaczego kolejność jest sztywna

Agent bez treningu zaczyna od szukania („jakaś ikona, jakiś krój, jakieś zdjęcie”) i składa wynik z
pierwszych trafień. Każde trafienie jest poprawne osobno, a razem nie mają wspólnego głosu: ikony z trzech
zestawów, krój z listy „popularnych”, zdjęcie stockowe o przypadkowym nastroju. Zestaw spójny powstaje
odwrotnie: najpierw decyzje (charakter, paleta, nastrój), potem filtry wyszukiwania, które te decyzje
wyrażają, potem porównanie 3–4 kandydatów, potem jeden wybór z uzasadnieniem.

## Siedem kroków

| Krok | Co robisz | Wynik |
|---|---|---|
| 1. Przegląd wzorców | `wzorce-przegladaj` (hook wymaga 3 arkuszy z grupy pracy) i zapis: 3 cechy najlepszych, 3 banały | kalibracja poziomu |
| 2. Koncepcja | rdzeń marki, złoża znaczeń, 3 idee w jednym zdaniu, test (skill `myslenie-koncepcyjne`) | jedno zdanie idei |
| 3. Karta zestawu | z idei wyprowadź: charakter pisma, styl ikon, nastrój zdjęć, paletę, fakturę (`selection-for-concept.md`) | 5 wierszy decyzji |
| 4. Co już mamy | `danaco-assets statystyki`, potem po jednym wyszukiwaniu na potrzebę, w obu językach | lista kandydatów z serwera |
| 5. Wąskie wyszukiwanie | `kroje-szukaj`, `danaco-icon`, `zdjecia-szukaj` z filtrami z karty zestawu | 3–4 kandydaci na potrzebę |
| Arkusz z numerami (po kroku 5, przed krokiem 6) | najpierw arkusz, potem kod: `danaco-assets arkusz <rodzaj> <kategoria>`, Read na `.webp`, numer -> id z `.json` (`numbered-contact-sheet.md`) | wybór wzrokiem przed pobraniem gotowca |
| 6. Arkusz i ocena wzrokiem | arkusz porównawczy PNG, Read, `contact-sheet-evaluation.md` | jeden wybór na potrzebę |
| 7. Przygotowanie i kontrola | podzbiór WOFF2, SVG, zdjęcia w rozmiarach; `scripts/sprawdz-zestaw.py` | zestaw w katalogu projektu |

## Decyzje na krawędziach

- **Pytanie „czy mamy”** zadajesz `danaco-assets` tylko dla rodzajów, które wyszukuje (biblioteki, szablony,
  ilustracje, 3D, Lottie, dźwięk, zestawy ikon, kroje spoza Google Fonts). Konkretną ikonę, krój z polskimi
  literami i zdjęcie wyszukują wyspecjalizowane programy; nie dubluj ich logiki tutaj.
- **Zasób znaleziony, ale nie pasuje do karty zestawu**: odrzuć go mimo że istnieje. Obecność na serwerze
  nie jest argumentem za użyciem.
- **Nic nie pasuje**: poluzuj jeden filtr naraz (kategoria, potem źródło, potem kolor), dopiero potem
  zmień kartę zestawu. Jeśli zmieniasz kartę, wróć do idei: może była zbyt oczywista.
- **Szablon całej strony**: bierz jako materiał na układ, nie jako gotowy wynik; przewodnik
  `danaco-web-catalog` i `bloki-ui`.
- **Czas**: kroki 4–6 dla jednego projektu to kilkanaście wywołań i 2–3 arkusze; zamykaj w jednej turze.

## Zapis decyzji

Karta zestawu i wybory trafiają do pliku w katalogu projektu (`docs/zasoby.md` albo `zasoby.tsv`):
potrzeba, kandydaci, wybór, powód, ścieżka źródłowa. Bez zapisu następna sesja wybierze od nowa
i zestaw się rozjedzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/workflow.md`
