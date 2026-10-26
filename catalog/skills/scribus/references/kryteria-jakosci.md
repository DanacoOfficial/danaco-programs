---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry druk: wnioski z galerii wzorców, progi mierzalne i lista kontrolna przed oddaniem"
---

# Kryteria jakości druku

## Kiedy czytać ten plik

Po przeglądzie galerii (`wzorce-przegladaj arkusz -k druk`) i przed oddaniem pliku. Tu jest miara, nie przymiotniki.

## Co łączy najlepsze wzorce (72 prace grupy druk, plakaty, wizytówki, opakowania)

1. **Jedna dominująca decyzja.** Słowo większe niż okno plakatu („BROOKLYN ORG”, „ORANGES”), znak ucięty krawędzią,
   jednolite pole koloru. Reszta jest cicha. Przekład: tytuł zajmuje 70–100% szerokości, a nie 40%.
2. **Paleta ściśnięta do 2–3 kolorów** z jednym akcentem na tle o dużej powierzchni (granat i żółć, czerwień i krem).
   Kolor jest pomysłem marki, nie dekoracją. Przekład: kolory w `skladlib.kolory`, nie więcej niż 3 poza czernią i papierem.
3. **Typ jako obraz i ścisły rytm.** Jeden krój w dwóch lub trzech wagach, tekst drobny na jednej linii siatki, duże
   pustki. Zdjęcia tylko wtedy, gdy mają mocny kadr; w plakacie typograficznym zdjęcia nie ma.
4. **Detal pracy rąk:** wyrównanie do wspólnej krawędzi, powtarzalny odstęp, zakończenie linii na marginesie.

Banały, które z galerii widać jako słabe: wyśrodkowany tytuł bez uzasadnienia, zdjęcie stockowe z napisem, trzy równe
karty, gradient bez znaczenia, pięć krojów, mały tekst w prawie niewidocznym kolorze, wszystko wypełnione do brzegu.

## Progi mierzalne

| Cecha | Dobry | Słaby |
|---|---|---|
| skala tytułu do tekstu | ≥ 4× na plakacie, ≥ 2,5× na ulotce | poniżej 1,6× |
| liczba krojów | 2 (display i tekst), 3 z powodem | 4 i więcej |
| liczba kolorów | 2–3 plus czerń | 5 i więcej |
| tytuł: szerokość pola | wypełnia 70–100% | 40–50% przy dużej pustce obok |
| lewa krawędź | jedna dla całego tekstu | każdy blok inaczej |
| tekst główny | 9–10,5 pt ulotka, 10 pt list | poniżej 8 pt (poniżej 6,5 pt nie w ogóle) |
| długość wiersza | 45–75 znaków | powyżej 90 |
| kontrast tekstu do tła | jasny na ciemnym lub odwrotnie, różnica jasności ≥ 60% | żółty na bieli, szary na kolorze |
| strefa bezpieczna | ≥ 3 mm od cięcia (5 przy plakacie A2) | tekst przy krawędzi |
| spad | 3 mm (5 mm od A2), wszystkie tła | brak, 2 mm, białe obrzeże |
| rozdzielczość obrazu | ≥ 300 ppi przy rozmiarze w druku | poniżej 250 |
| TAC | ≤ 300% powlekany | powyżej 330% |
| wdowy i sieroty | brak | jedno słowo w ostatnim wierszu |

## Lista kontrolna przed oddaniem

1. `kontrola-wyniku.sh` bez błędów; ostrzeżenia rozumiem (TAC 400% od znaczników to nie błąd).
2. Obejrzałem podgląd całości i wycinka 150 dpi.
3. Polskie znaki: ą ę ć ł ń ó ś ź ż w tytule i tekście, cudzysłowy „”, półpauzy, twarde spacje.
4. Wszystkie dane zgodne ze zleceniem: nazwy, daty, numery, adresy, ceny, www (porównaj z danymi wejściowymi).
5. Jedna idea, widoczna z odległości: da się ją opowiedzieć jednym zdaniem.
6. Brak tekstu zastępczego, brak napisów roboczych, brak danych przykładowych w produkcie.
7. Format po przycięciu równa się zleceniu (`pdfinfo -box`: TrimBox).
8. Krój osadzony, profil ISO Coated v2, wersja PDF/X jak w wymaganiu drukarni.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/kryteria-jakosci.md`
