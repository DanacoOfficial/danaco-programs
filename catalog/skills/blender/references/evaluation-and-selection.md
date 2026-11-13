---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/evaluation-and-selection.md
temat: "Ocena wariantów: oglądanie każdego renderu, pomiar techniczny, python-ocena, wybór i finał"
---

# Ocena i wybór wariantu

**Kiedy czytać ten plik.** Po serii szkiców, przed finałem. Ocena ma dwa kroki o różnej wadze: oko decyduje
o idei i wyglądzie, miara wyłapuje to, czego oko nie policzy (przepalenia, szum, płaskość, ucięcie kadru).

## Krok 1: obejrzyj każdy render

Plansza z `scripts/warianty-ujec.sh` (`plansza.jpg`) pokazuje serię obok siebie, ale każdy render otwórz
osobno narzędziem Read (PNG w pełnym rozmiarze). Odpowiedz na siedem pytań dla każdego wariantu, na piśmie:

1. Czy widać ideę z karty ujęcia bez czytania karty?
2. Gdzie wędruje wzrok najpierw (produkt czy tło)? Ma wędrować na produkt.
3. Czy etykieta jest czytelna, a nadruk nie jest ucięty (jedna trzecia obwodu, `references/pbr-materials.md`)?
4. Czy cień i odbicie mają kierunek, który ma sens (jedno źródło, jedna strona)?
5. Czy kolor produktu i tła tworzą świadomą parę?
6. Czy są artefakty: szczelina pod bryłą, szum, plamy odbić, ucięta krawędź, pasma?
7. Czy ktoś wybrałby ten wariant na okładkę katalogu? Jeśli wahasz się, odpada.

## Krok 2: pomiar techniczny

`python-ocena scripts/pomiar-ujecia.py *.png` (robi to `warianty-ujec.sh`) zwraca na wariant:

| Miara | Dobry | Uwaga | Odpada |
|---|---|---|---|
| przepalenia (luminancja > 0,97) | < 0,5% | 0,5–2% | > 2% |
| zaczernienia (luminancja < 0,02) | < 3% | 3–8% | > 8% (poster z celowym czarnym cieniem: do 12%) |
| rozstęp jasności p99 − p1 | ≥ 0,45 | 0,38–0,45 | < 0,38 |
| szum w polu tła | < 1,5% | 1,5–3% | > 3% |
| dotyk brzegu kadru (udział produktu przy krawędzi) | < 1% | 1–5% | > 5% (chyba że kadr celowo ścięty) |

Progi zmierzone na renderach z tej paczki (puszka, trzy kierunki); to progi do ogłoszenia „techniczne
minimum”, nie miara piękna. Obraz o rozstępie 0,43 jest „płasko” (jasne tło i słabe światło bez głębi
cienia), obraz o 0,59 ma pełną skalę.

## Krok 3: miary estetyki i zgodności (opcjonalnie, do wyboru z grupy)

- `ocena-estetyki` (ranking 1–10): porównuj warianty tego samego produktu względem siebie, nie z progiem
  bezwzględnym; model nie zna idei marki.
- `python-ocena` (skill `python-ocena`): `scripts/zgodnosc.py` (opis po angielsku, np. „red juice can on orange
  background with hard shadow”) mierzy, czy obraz pokazuje to, co zamówiono; `scripts/kolor-marki.py`
  mierzy ΔE koloru marki na nadruku (do 2 zgodny, powyżej 5 inny kolor); `scripts/miejsce-na-tekst.py` znajduje
  spokojne okno na nagłówek.
- AgX przesuwa jasne nasycone barwy: zmierz barwę marki na renderze przed oddaniem.

## Krok 4: wybór i finał

1. Wybierz wariant, który spełnia idei (obejrzenie każdego renderu) i progi (pomiar techniczny). Remis rozstrzyga estetyka, potem czas.
2. Popraw **jedną** wadę naraz i wyrenderuj ponownie w tej samej małej rozdzielczości; trzecia iteracja bez
   poprawy oznacza powrót do koncepcji, nie dalsze strojenie.
3. Policz czas finału (`scripts/budzet-renderu.sh` albo tabela w `references/sample-budget.md`).
4. Finał w docelowej rozdzielczości, ponownie oglądasz w 100% i w detalu (kadruj `magick x.png -crop`).
5. Zachowaj `.blend` sceny (`--blend`) w katalogu projektu, szkice usuń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/evaluation-and-selection.md`
