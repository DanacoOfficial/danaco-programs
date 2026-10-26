---
skill: ocrmypdf
danaco-id: danaco-id-0423
program: ocrmypdf
plik: references/kryteria-jakosci.md
temat: "Progi liczbowe i lista kontrolna wyniku OCR"
---

# Kryteria jakości wyniku OCR

Kiedy czytać ten plik: przed oddaniem partii skanów.

## Progi

| Miara | Jak mierzyć | Próg dobry | Próg do poprawy |
|---|---|---|---|
| CER na stronach ze wzorcem (3–5 stron z partii wpisanych ręcznie) | `scripts/cer.py wzorzec.txt wynik.txt` | do 2 % | powyżej 5 %: strona do silnika mocniejszego |
| puste lub prawie puste strony | `ocena-stron.py`: kolumna `znaki` | 0 stron poniżej 200 znaków (poza stronami celowo pustymi) | każda taka strona do przebiegu 2 |
| udział słów nieznanych `hunspell` | `ocena-stron.py`: `nieznane_proc` | poniżej 10 % | 30 % i więcej: strona podejrzana |
| znaki-śmieci | `ocena-stron.py`: `smieci_proc` | poniżej 1 % | 5 % i więcej: strona podejrzana |
| pola krytyczne: kwoty, NIP, konta, daty, sygnatury | wyrażenia regularne na `wynik.txt` plus drugi silnik | 100 % zgodne z drugim odczytem | każda rozbieżność sprawdzona z obrazem |
| PDF/A | log „Output file is a PDF/A-2b", `verapdf --flavour 2b` | zgodny | po edycji w innym programie powtórz |
| liczba stron | `pdfinfo` wejścia i wyniku | równa | różnica to błąd potoku |

Granica oceny maszynowej: `ocena-stron.py` nie widzi błędu w cyfrach (próbka: strona z CER 9 % miała 0 % słów nieznanych), więc
nie zastępuje CER na stronach ze wzorcem ani drugiego odczytu pól krytycznych.

Próg 30 % słów nieznanych jest ustawiony tak, że dobra strona z nazwami własnymi go nie przekracza (pomiar: strony 1–2
próbki mają 0–2 %). Przy tekście technicznym albo z nazwiskami podnieś go, patrz `przeplyw-pracy.md`.

## Lista kontrolna przed oddaniem partii

1. Liczba stron wyniku równa liczbie stron wejścia.
2. `ocena.tsv` przejrzany: żadna strona poniżej 200 znaków bez powodu.
3. Na każdym przebiegu 2 porównany tekst przed i po (`diff` albo CER na stronie ze wzorcem): drugi silnik ma być lepszy,
   a nie tylko inny.
4. Pola krytyczne: `grep -nE '[0-9]{1,3}( [0-9]{3})*,[0-9]{2} ?zł'` na kwoty, suma kontrolna NIP, numer konta 26 cyfr.
5. Wynik jest PDF/A-2b, jeśli plik trafia do archiwum.
6. Wyszukanie 2–3 znanych fraz w `pdftotext wynik.pdf -` (frazy z ą, ę, ł, ż).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `references/kryteria-jakosci.md`
