---
skill: copy-analiza
danaco-id: danaco-id-0379
program: copy-analiza
plik: references/odczyt-wyniku.md
temat: "Odczyt raportu copy-analiza: długość zdań, FOG-PL, indeks Pisarka, strona bierna, wypełniacze, anglicyzmy, CTA, perspektywa Ty i my"
---

# Odczyt raportu copy-analiza

## Kiedy czytać ten plik

Czytaj go po uruchomieniu `copy-analiza`, gdy trzeba zrozumieć poszczególne wskaźniki raportu, ustalić, które z nich są błędem, a które
tylko sygnałem do namysłu, albo porównać dwie wersje tekstu. Ocenę fraz SEO, title i meta opisuje `references/seo-i-title-meta.md`, a
sposoby poprawiania tekstu `references/poprawianie-tekstu.md`.

## Co mierzy program

`copy-analiza` ocenia polski tekst marketingowy pod kątem czytelności i stylu. Wejście to plik UTF-8 albo `-` (standardowe
wejście). Wyjście to raport tekstowy albo (z opcją `--json`) obiekt JSON z uwagami. Raport tekstowy jest wypisywany bez polskich
znaków (na przykład "Wypelniacze", "zamow"), więc do dalszego przetwarzania używaj `--json`. Program nie sprawdza pisowni ani
gramatyki; literówki przepuszcza bez uwag, a do tego służy `copy-sprawdz`.

## Długość zdań

Średnia długość zdania w tekście sprzedażowym powinna wynosić 10–15 słów, a w opisie technicznym do 20. Zdania powyżej 25 słów program
wypisuje osobno; dziel je. Długie zdania są najczęstszą przyczyną wysokiego FOG-PL.

## FOG-PL

Wskaźnik czytelności FOG-PL to 0,4 razy (średnia długość zdania plus odsetek słów o czterech i więcej sylabach). Przybliża skalę
Jasnopisu (Jasnopis sam nie ma otwartego algorytmu):

| FOG-PL | Odczyt | Odpowiednik |
|---|---|---|
| do 9 | tekst łatwy | klasa 1–4 |
| 9–12 | przeciętny | klasa 5 |
| 12–15 | dość trudny | klasa 6 |
| powyżej 15 | trudny | |

Cele: tekst reklamowy dla szerokiego odbiorcy FOG-PL do 9, B2B i usługi specjalistyczne do 12. Pomiar z 01.10.2026: dla tekstu "Nasz
innowacyjny produkt jest absolutnie najlepszy. Zamów teraz." program zwrócił FOG-PL 10,0.

## Indeks Pisarka

Indeks Pisarka (nowy) to pierwiastek z sumy kwadratów średniej długości zdania i odsetka trudnych słów, podzielony przez 2. Jest drugą miarą,
przydatną do porównywania wersji tego samego tekstu. Nie porównuj jego wartości bezwzględnych z FOG-PL.

## Strona bierna

Program wykrywa stronę bierną heurystyką: forma "został", "była" lub "jest" z imiesłowem. Wynik potwierdź ręcznie, bo część przymiotników
wygląda jak imiesłów. Strona bierna ukrywa wykonawcę ("zostało zrealizowane"), osłabia tekst i wydłuża zdanie. Zamień ją na czynną tam,
gdzie da się napisać, kto działa ("zrealizowaliśmy").

## Wypełniacze i puste slogany

Program zawiera listę pustych słów i sloganów, między innymi "kompleksowy", "innowacyjny", "lider rynku", "najwyższej jakości",
"szeroki wachlarz". Pomiar: w tekście testowym program wskazał wypełniacze "innowacyjny" i "absolutnie". Każde trafienie zastąp faktem,
liczbą albo dowodem. Przykład: "wysoka jakość" zamień na "szwy podwójne, 2 lata gwarancji".

## Anglicyzmy

Lista anglicyzmów zawiera polskie odpowiedniki: event na wydarzenie, feedback na opinię, benefit na korzyść, deadline na termin, content
na treść, insight na spostrzeżenie, target na grupę docelową. Część zapożyczeń oznaczono jako dopuszczalne (newsletter, premium).
Decyzja zależy od tonu marki i odbiorcy: w tekstach dla IT i marketingu B2B żargon bywa naturalny, w tekstach dla szerokiego odbiorcy
stosuj polskie odpowiedniki.

## CTA

Program wykrywa czasowniki wezwań do działania. Pomiar: w tekście testowym wykrył "zamów". Komunikat "BRAK" w tekście sprzedażowym to błąd:
tekst bez wezwania do działania nie prowadzi czytelnika do celu. CTA ma jeden jasny krok i, jeśli to możliwe, usuwa ryzyko (zwrot, próba,
brak zobowiązań).

## Perspektywa Ty i my

Program przybliżone liczy formy drugiej i pierwszej osoby. Pomiar: w tekście testowym wskazał przewagę perspektywy "my". Gdy "my"
przeważa, tekst mówi o firmie, a nie o kliencie. Przepisz zdania tak, by czytelnik był podmiotem ("Ty dostajesz...", "Twój zespół
oszczędza...").

## Jak odróżnić błąd od sygnału

| Wskaźnik | Błąd | Sygnał do namysłu |
|---|---|---|
| CTA | brak w tekście sprzedażowym | CTA obecne, ale słabe ("Kliknij tutaj") |
| wypełniacze | puste slogany bez dowodu | pojedyncze słowo użyte z konkretem |
| strona bierna | więcej niż kilka w krótkim tekście | pojedyncze zdanie w opisie technicznym |
| anglicyzmy | w tekście dla szerokiego odbiorcy | żargon branżowy w tekście dla specjalistów |
| FOG-PL | powyżej celu dla grupy docelowej | niewielkie przekroczenie przy terminologii |
| perspektywa | przewaga "my" w tekście o korzyściach | przewaga "my" w stronie "O firmie" |

## Porównywanie wersji

Aby porównać wersje tego samego tekstu, zapisz wynik `copy-analiza tekst.txt --json > wersja1.json` i powtórz dla kolejnej wersji. Porównuj te
same wskaźniki: FOG-PL, średnią długość zdania, liczbę wypełniaczy i obecność CTA. Poprawa jednego wskaźnika kosztem innych (na przykład
skrócenie zdań przez usunięcie dowodów) nie jest poprawą tekstu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-analiza` · danaco-id-0379 · plik `references/odczyt-wyniku.md`
