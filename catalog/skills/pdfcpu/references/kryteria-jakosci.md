---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/kryteria-jakosci.md
temat: "Po czym poznać wynik dobry i słaby: progi i lista kontrolna przed oddaniem"
---

# Kryteria jakości wyniku

Kiedy czytać ten plik: przed oddaniem każdego pliku PDF i po każdej poprawce wyglądu; tu są progi, nie przymiotniki.

## 1. Progi (kod 1 z `kontrola-pdf.py` oznacza naruszenie)

| Miara | Próg | Skąd |
|---|---|---|
| `pdfcpu validate` (relaxed) | kod 0 | kontrola strukturalna |
| liczba stron wyniku | równa oczekiwanej (`--stron`) | operacje na stronach zmieniają ją wprost |
| fraza z polskimi znakami (ą ę ł ś ż ź ć ń ó) | obecna w tekście strony | wykrywa po cichu zgubione litery |
| wartość pola formularza | równa wartości z danych (`--pole`) | wykrywa nieudane `fill` |
| pola po wypaleniu | brak (`--bez-pol`) | wypalony dokument nie ma pól |
| zrzuty stron | tyle PNG, ile stron | dowód, że czytnik pokazuje każdą stronę |
| TrimBox | równy zamówionemu formatowi netto (mm) | `boxes list -u mm` |

## 2. Wygląd (oglądasz zrzut, Read na `strona-N.png`)

| Obszar | Dobrze | Słabo |
|---|---|---|
| polskie litery | pełne glify w każdej nakładce i polu | brak liter, kwadraty, „za ó” |
| stempel, numer | stały odstęp od krawędzi (20 pt i więcej), nie zasłania treści | napis na akapicie, ucięty przy krawędzi |
| znak wodny | czytelna treść pod spodem, op 0.12 do 0.25 | zasłania tekst albo niewidoczny |
| formularz wypalony | wartość nad podkreśleniem, wybór oznaczony | wartość na etykiecie, nakładające się wiersze |
| formularz interaktywny | każde pole ma widoczny obszar wpisu w docelowym czytniku | puste strony zamiast pól |
| połączony dokument | spójne rozmiary stron, zakładki z nazw | skok formatu, zduplikowane strony |
| n-up i broszura | równe marginesy, kolejność składania | strony w rozmiarze pierwszego pliku |

## 3. Lista kontrolna przed oddaniem

- [ ] `kontrola-pdf.py` zwraca 0 z `--stron`, `--fraza`, `--pole` odpowiednimi do zlecenia.
- [ ] Obejrzałem `arkusz.png` i co najmniej jedną stronę w całości (`strona-N.png`).
- [ ] Polskie znaki sprawdziłem w tekście i na zrzucie, w nakładkach i w polach.
- [ ] Plik wynikowy ma inną nazwę niż źródło; źródło nie zostało nadpisane.
- [ ] Zostawiłem plik z polami (wypełniony.pdf), jeśli oddałem wersję wypaloną.
- [ ] Hasła nie ma w poleceniach zapisanych w raporcie.
- [ ] Raport podaje liczby (strony, rozmiar) i miejsca zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/kryteria-jakosci.md`
