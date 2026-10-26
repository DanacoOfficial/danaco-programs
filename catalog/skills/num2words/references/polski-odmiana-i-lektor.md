---
skill: num2words
danaco-id: danaco-id-0421
program: num2words
plik: references/polski-odmiana-i-lektor.md
temat: "Liczebniki w zdaniu: przypadek i rodzaj, daty, godziny, numery, przygotowanie liczb dla lektora"
---

# num2words po polsku: odmiana i tekst dla lektora

Kiedy czytać ten plik: gdy liczba słownie ma stanąć w zdaniu (inny przypadek niż mianownik, rodzaj
żeński albo nijaki), gdy zamieniasz daty, godziny i numery, albo przygotowujesz tekst do syntezy
mowy, w której cyfry trzeba rozwinąć ręcznie.

## Co num2words daje, a czego nie

| Zadanie | Wynik num2words 0.5.14 | Co dopisać |
|---|---|---|
| liczebnik główny | mianownik, rodzaj męskorzeczowy: „dwa”, „dwadzieścia dwa” | rodzaj żeński („dwie”) i przypadki („dwóch”, „dwoma”) ręcznie |
| porządkowy | mianownik męski: „trzeci”, „dwudziesty drugi” | „trzecia”, „trzeciego”, „trzecim” ręcznie |
| rok | „dwa tysiące dwadzieścia sześć” | w dacie rok czyta się porządkowo w dopełniaczu: „dwa tysiące dwudziestego szóstego roku” |
| kwota | „… złote, … groszy” z poprawną liczbą mnogą | nic — odmiana walut jest wbudowana |
| ułamek | „dwanaście przecinek trzy tysiące czterysta pięćdziesiąt sześć” | dla lektora często lepiej zaokrąglić albo przeczytać cyframi |

Polski konwerter nie ma parametru rodzaju ani przypadku. Przy kilku liczbach w zdaniu zrób wersję
słowną i popraw końcówki w redakcji (skill `odmiana` dla rzeczownika po liczebniku).

## Daty, godziny, numery

- Data „10.10.2026” czytana: „dziesiątego października dwa tysiące dwudziestego szóstego roku”.
  num2words da tylko „dziesiąty” i „dwa tysiące dwadzieścia sześć” — końcówki dopasuj sam.
- Godzina „14:30” czytana: „czternasta trzydzieści” — porządkowy w rodzaju żeńskim plus główny.
- Numer zamówienia, telefon, NIP — czytaj cyframi pojedynczo albo grupami („sto dwadzieścia trzy”
  jako numer zamówienia jest poprawne, ale NIP i telefon dziel na grupy).
- Kwoty z walutą: zawsze `scripts/kwota_slownie.py` (odmiana „złote/złotych”, grosze).

## Przygotowanie tekstu dla lektora

Modele mowy (chatterbox, voxcpm, piper) czytają cyfry niepewnie: zgadują przypadek, „zł” czytają jako
literki, daty jako ciąg cyfr. Przed syntezą:

1. Kwoty → `kwota_slownie.py`, z pominięciem „zero groszy” w tekście mówionym, gdy grosze są zerowe.
2. Daty i godziny → słownie w odpowiednim przypadku (wyżej).
3. Liczby w zdaniu → num2words, potem korekta końcówek do rzeczownika („z dwoma tysiącami osób”).
4. Skróty obok liczb (`nr`, `ul.`, `zł`, `tys.`) → pełne słowa.
5. Odsłuch albo transkrypcja wyniku (`whisperx`) i porównanie liczb z tekstem źródłowym.

## Inne języki

`num2words --list-languages` wypisuje 56 kodów (`en`, `de`, `fr`, `es`, `cs`, `uk` i inne). Waluty
w innych językach zależą od konwertera: hiszpański zna euro („dos euros con catorce céntimos”),
angielski wiele walut. Sprawdzaj wynik na jednej kwocie przed seryjnym użyciem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `num2words` · danaco-id-0421 · plik `references/polski-odmiana-i-lektor.md`
