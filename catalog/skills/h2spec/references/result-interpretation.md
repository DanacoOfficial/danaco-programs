---
skill: h2spec
danaco-id: danaco-id-1282
program: h2spec
plik: references/result-interpretation.md
temat: "Interpretacja wyniku h2spec"
---

# Interpretacja wyniku h2spec

Kiedy czytać ten plik: po przebiegu, gdy trzeba rozstrzygnąć, czy niezaliczony przypadek to błąd serwera, czy tolerancja, oraz wybrać zakres kolejnego przebiegu.

## Jak czytać przypadek

Każdy przypadek ma postać `rozdział: opis`, wiersz `->` z wymaganiem RFC i dwa bloki: `Expected` (dopuszczalne odpowiedzi) oraz `Actual` (co zrobił serwer). Niezaliczony przypadek znaczy, że `Actual` nie należy do `Expected`. Podsumowanie na końcu: `147 tests, 142 passed, 0 skipped, 5 failed`.

## Zakresy

| Identyfikator | Co sprawdza |
|---|---|
| `generic/1` – `generic/5` | przypadki ogólne: początek, strumienie, ramki, HEADERS, przepływ |
| `http2/3.5` | preambuła połączenia klienta |
| `http2/4.x` | format ramek, rozmiar ramki, kompresja nagłówków |
| `http2/5.x` | stany strumieni, identyfikatory, przepływ, priorytety |
| `http2/6.x` | typy ramek: DATA, HEADERS, SETTINGS, PING, GOAWAY, WINDOW_UPDATE |
| `http2/8.x` | semantyka żądań i odpowiedzi, pola nagłówków |
| `hpack/2`–`hpack/6` | tablica dynamiczna, kodowanie liczb i napisów, Huffman |

Zawężenie: `h2spec -p PORT http2/6.5 hpack`.

## Pięć niezaliczonych przypadków Caddy 2.11.4 (serwer Go net/http)

Pomiar z 11.10.2026, h2c, tryb `-S`. Serwer odpowiada poprawnie na 142 z 147 przypadków.

| Przypadek | Zachowanie serwera | Ocena |
|---|---|---|
| 3.5/2 niepoprawna preambuła połączenia | zamyka połączenie bez GOAWAY | tolerancja, bez skutku dla klientów |
| 4.2/3 ramka HEADERS większa niż SETTINGS_MAX_FRAME_SIZE | odpowiedź zamiast FRAME_SIZE_ERROR | tolerancja |
| 6.5.3/1 wiele wartości SETTINGS_INITIAL_WINDOW_SIZE | przyjmuje | tolerancja |
| 8.2.1/1 pole nagłówka connection-specific | odpowiedź 200 zamiast błędu | odstępstwo od RFC, nieszkodliwe za proxy, które usuwa te pola |
| 8.2.1/2 nagłówek TE inny niż trailers | odpowiedź 200 zamiast błędu | j.w. |

Wniosek: kod wyjścia 1 w trybie `-S` nie znaczy awarii. Porównuj liczbę i listę niezaliczonych przypadków między wersjami serwera, a nie sam kod wyjścia.

## Raport dla CI

`-j junit.xml` zapisuje raport w formacie JUnit (jeden `testcase` na przypadek). Wersja bez `-S` pomija przypadki ostre i daje stabilniejszy wynik w kontroli; przebieg z `-S` zostaw jako raport informacyjny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `h2spec` · danaco-id-1282 · plik `references/result-interpretation.md`
