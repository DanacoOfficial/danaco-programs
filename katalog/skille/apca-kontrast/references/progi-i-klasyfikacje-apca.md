---
skill: apca-kontrast
danaco-id: danaco-id-0537
program: apca-kontrast
plik: references/progi-i-klasyfikacje-apca.md
temat: "apca-kontrast: wartość Lc, znak i asymetria kolejności argumentów, klasyfikacje słowne i orientacyjne progi, przykładowe pomiary par kolorów, różnica względem współczynnika WCAG 2"
---

# Progi i klasyfikacje APCA

**Kiedy czytać ten plik.** Sięgnij po niego, gdy interpretujesz wartość Lc zwróconą przez `apca-kontrast`, nie wiesz, dlaczego po zamianie kolorów wynik się zmienił, albo porównujesz APCA z klasycznym współczynnikiem kontrastu WCAG 2. Pomiary z wersji apca-w3 0.1.9; próby z rejestru z 01.10.2026.

## Co zwraca program

- Dla pary kolorów (najpierw tekst, potem tło) program wypisuje wartość Lc i klasyfikację słowną.
- Lc (Lightness Contrast) mieści się w przybliżeniu w zakresie od −108 do 106.
- Znak Lc zależy od polaryzacji: jasny tekst na ciemnym tle daje wartość ujemną, ciemny tekst na jasnym tle dodatnią.
- Do porównania z progami używaj wartości bezwzględnej.
- Program podaje też minimalny rozmiar i grubość pisma dla danego poziomu kontrastu.

## Przykładowe pomiary

| Tekst | Tło | Wynik |
|---|---|---|
| `#E8E6F0` | `#0B0D14` | Lc −92,1: tekst ciągły, najlepiej |
| `#0B0D14` | `#E8E6F0` | Lc 91,6: tekst ciągły, najlepiej |
| `#7C5CFF` | `#0B0D14` | Lc −31,8: tekst pomocniczy, placeholder |
| `#E0662A` | `#FFFFFF` | Lc 61,2: tekst treści (min. 16px/700, 24px/400) |
| `#888888` | `#999999` | Lc 0,0: za słaby kontrast (poniżej Lc 15) |
| `#000000` | `#FFFFFF` | Lc 106,0: tekst ciągły, najlepiej |
| `#777` | `#888` | Lc 0,0: za słaby |

## Asymetria kolejności

- Te same dwa kolory w odwrotnej kolejności nie dają tej samej liczby, a nie tylko przeciwnego znaku: −92,1 kontra 91,6.
- To zamierzona cecha modelu APCA, a nie błąd zaokrąglenia: ciemny tekst na jasnym tle i jasny tekst na ciemnym nie mają identycznego kontrastu percepcyjnego.
- Zawsze podawaj najpierw kolor tekstu, potem kolor tła.

## Orientacyjne progi klasyfikacji

| Zakres |Lc| | Klasyfikacja programu | Zastosowanie |
|---|---|---|
| poniżej 15 | za słaby kontrast | nie używaj w żadnym tekście |
| około 15–30 | tekst pomocniczy, placeholder | elementy drugorzędne |
| około 45–60 | tekst treści (z minimalnym rozmiarem i wagą) | tekst główny w większym rozmiarze lub pogrubiony |
| powyżej około 75–90 | tekst ciągły, najlepiej | dowolny rozmiar tekstu |

Progi są orientacyjne i pochodzą z komunikatów programu. Przy wątpliwościach ufaj klasyfikacji słownej wypisanej obok wartości.

## APCA a WCAG 2

- APCA i współczynnik WCAG 2 (4,5:1, 3:1) to różne skale; nie przenoś progów między nimi.
- Lc 60 nie odpowiada wprost żadnemu konkretnemu współczynnikowi WCAG 2.
- Gdy umowa lub przepisy wymagają WCAG 2, wynik formalny policz innym narzędziem (`pa11y`, `lighthouse`); APCA traktuj jako uzupełnienie przy doborze kolorów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apca-kontrast` · danaco-id-0537 · plik `references/progi-i-klasyfikacje-apca.md`
