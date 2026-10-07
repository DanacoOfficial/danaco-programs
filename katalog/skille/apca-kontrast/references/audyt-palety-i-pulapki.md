---
skill: apca-kontrast
danaco-id: danaco-id-0537
program: apca-kontrast
plik: references/audyt-palety-i-pulapki.md
temat: "apca-kontrast: audyt całej palety z pliku par kolorów, niepoprawny kolor bez błędu, kanał alfa, tryb ciemny, łączenie z pastel okolors colormind pa11y"
---

# Audyt palety i pułapki apca-kontrast

**Kiedy czytać ten plik.** Sięgnij po niego, gdy sprawdzasz całą paletę marki, wynik wygląda podejrzanie dobrze dla błędnie wpisanego koloru, kolor tekstu jest półprzezroczysty albo dobierasz kolory trybu ciemnego. Fakty z rejestru (zweryfikowano 2026-10-01) i z prób.

## Wiele par w jednym wywołaniu

Program przyjmuje pary kolorów jako kolejne argumenty (tekst, tło, tekst, tło, …) i wypisuje po jednym wierszu wyniku na parę:

```
apca-kontrast '#E8E6F0' '#0B0D14' '#7C5CFF' '#0B0D14' '#E0662A' '#FFFFFF'
```

Trzy pary dają trzy wiersze wyniku.

## Audyt palety z pliku

Zapisz pary tekst/tło systemu projektowego w pliku (po jednej parze w wierszu) i przetwórz pętlą:

```
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < tokeny.txt
```

- Pętla daje kompletny audyt palety jednym skryptem.
- Wiersze z klasyfikacją „za slaby” wskazują kombinacje do poprawy przed zatwierdzeniem palety.
- Pary możesz wyeksportować z tokenów projektu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik Lc około 106 dla literówki w kolorze | niepoprawny kolor jest liczony jak czerń; na stderr pojawia się komunikat `colorParsley`, kod wyjścia 0 | sprawdź stderr i pisownię koloru |
| zły wynik dla półprzezroczystego tekstu | kanał alfa `#RRGGBBAA` jest pomijany | zmieszaj kolor z tłem, potem licz kontrast |
| zaskakujący wynik po zamianie kolorów | asymetria APCA | podawaj tekst, potem tło |
| ujemne Lc przy jasnym tekście | konwencja znaku | porównuj wartość bezwzględną |

Kod wyjścia 0 przy błędnym kolorze oznacza, że samego kodu wyjścia nie wolno traktować jako dowodu poprawnego wejścia.

## Tryb ciemny

1. Wpisz kolor tekstu i kolor tła trybu ciemnego, np. `apca-kontrast '#E8E6F0' '#0B0D14'`.
2. Odczytaj Lc (wartość ujemna) i klasyfikację.
3. Dla tekstu głównego oczekuj klasyfikacji „tekst ciągły, najlepiej”.
4. Dla elementów drugorzędnych wystarcza „tekst pomocniczy, placeholder”.

## Kolejność prac przy doborze palety

1. Wybierz kolory bazowe marki (`pastel`, `okolors`, `colormind`).
2. Zapisz planowane pary tekst/tło w pliku.
3. Przetwórz plik pętlą z `apca-kontrast` i przeczytaj stderr.
4. Popraw pary z klasyfikacją „za slaby”.
5. Jeśli obowiązuje WCAG 2, policz formalny współczynnik osobnym narzędziem.
6. Dopiero potem przejdź do budowy komponentów.

## Łączenie z innymi programami

| Program | Zastosowanie |
|---|---|
| `pastel` | tworzenie i modyfikacja kolorów, zanim sprawdzisz kontrast |
| `okolors` | skala tonalna palety |
| `colormind` | propozycje palet |
| `pa11y` | formalny wynik WCAG 2 i audyt strony |
| `lighthouse` | audyt całej strony |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apca-kontrast` · danaco-id-0537 · plik `references/audyt-palety-i-pulapki.md`
