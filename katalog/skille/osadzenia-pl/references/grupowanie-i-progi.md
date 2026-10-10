---
skill: osadzenia-pl
danaco-id: danaco-id-0043
program: osadzenia-pl
plik: references/grupowanie-i-progi.md
temat: "Jak działa grupowanie fraz, jak dobrać próg i jak czytać podobieństwa MMLW"
---

# Grupowanie fraz i dobór progu

## Kiedy czytać ten plik

Czytaj, gdy grupujesz słowa kluczowe, wszystkie frazy lądują w jednej grupie albo każda osobno,
wynik zmienia się po przestawieniu kolejności fraz albo trzeba wytłumaczyć klientowi, skąd wzięły
się grupy.

## Algorytm

`grupuj` koduje frazy (wektory znormalizowane, 1024 wymiary) i przechodzi je po kolei: fraza
trafia do grupy, której środek ma z nią podobieństwo co najmniej `--prog`; inaczej zakłada nową
grupę. Środek grupy to znormalizowana średnia jej fraz, liczona na nowo po każdym dodaniu. Grupy są
wypisane od największej.

Skutki:

- **Kolejność ma znaczenie** — pierwsza fraza wyznacza pierwszy środek. Ustaw na początku frazy
  najbardziej ogólne albo najważniejsze (np. posortowane malejąco wolumenem).
- Fraza dołączona do grupy przesuwa jej środek, więc długie łańcuchy podobnych fraz mogą „dryfować”.
- Frazy bez przedrostka mają wysokie tło podobieństwa (około 0,75), dlatego progi poniżej 0,85 łączą
  prawie wszystko z jednej branży.

## Dobór progu

`python-wiedza $SKILL_DIR/scripts/przeglad-progow.py frazy.txt 0.85,0.88,0.9,0.92` liczy wektory raz
i wypisuje liczbę grup dla każdego progu. Pomiar 10.10.2026 na sześciu frazach niszy ekspresów:

| Próg | Grupy | Obserwacja |
|---|---|---|
| 0,85 | 1 | cała nisza razem |
| 0,88 | 1 | jak wyżej |
| 0,90 | 3 | sprzedaż i pielęgnacja razem, „serwis … Łódź” i „naprawa … Łódź” osobno |
| 0,92 | 5 | prawie każda fraza osobno |

W obrębie jednej branży zwykle 0,9–0,92. Granice grup sprawdzaj po intencji wyszukiwania
(informacyjna, zakupowa, transakcyjna, lokalna): „serwis ekspresów Łódź” i „naprawa ekspresu Łódź”
mają tę samą intencję lokalną mimo osobnych grup przy 0,90 — połącz je ręcznie.

## Czytanie podobieństw w `szukaj`

- Zapytanie dostaje przedrostek „zapytanie: ”, teksty nie — tak model był uczony.
- Wynik to kosinus (0–1). Pomiar: „gdzie naprawić ekspres w Łodzi” wobec strony kontaktu serwisu
  0,826, wobec wpisu o odkamienianiu 0,723.
- Strona bez dopasowania powyżej około 0,75 sugeruje lukę treściową; dwie strony z bliskim wynikiem
  — ryzyko kanibalizacji (potwierdź danymi z `gsc`).
- Adres URL w tekście strony lekko obniża podobieństwo (ta sama strona: 0,728 bez adresu, 0,709 z
  adresem na początku wiersza) — przy bliskich wynikach porównuj teksty bez adresów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osadzenia-pl` · danaco-id-0043 · plik `references/grupowanie-i-progi.md`
