---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle przy Observable Framework: objaw, przykład złe i dobre"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Przed pracą nad raportem i przy każdej poprawce po zrzucie: lista błędów, które model popełnia przy Observable Framework.

Każdy punkt to błąd, który wystąpił albo został zmierzony przy budowie wzorca (10.10.2026).

| # | Błąd | Złe | Dobre |
|---|---|---|---|
| 1 | Wykres bez `resize` w karcie lub siatce | `Plot.plot({width, …})` w komórce `grid-cols-2`: SVG na szerokość kolumny i zmniejszony, pismo 7 px | `resize((width) => Plot.plot({width: Math.max(width, 320), …}))` |
| 2 | Własny `style.css` bez importu motywu | `style: "style.css"` w konfiguracji: strona bez stylów | `@import url("observablehq:default.css"); @import url("observablehq:theme-air.css");` na początku pliku |
| 3 | Domyślne czcionki Google | każde otwarcie raportu woła `fonts.googleapis.com` | `globalStylesheets: []` i stos systemowy; kontrola zgłasza obce hosty |
| 4 | Pismo 10 px w wykresach | domyślna wielkość Plot | `style: {fontSize: "13px"}` i `main svg text {font-size: 13px}` (legendy) |
| 5 | Angielskie liczby na osiach | `1,000`, `0.5` | `tickFormat: liczba` z `lib/pl.js` |
| 6 | Brak grupowania czterocyfrowych | `Intl` `pl-PL` daje `1234` | `useGrouping: "always"` |
| 7 | Wnioski wpisane z głowy | „rośnie szybciej niż liczba zamówień” bez sprawdzenia | liczby w zdaniu z danych: `${zmiana(a / b - 1)}`; wniosek weryfikowalny |
| 8 | Nieaktualne dane po zmianie źródła | `[using stale]` w logu, stare sumy | `rm -r src/.observablehq/cache/data` przed budową |
| 9 | Surowe rekordy w przeglądarce | `FileAttachment("zamowienia.csv")` 888 kB | agregat z ładowarki: 1–2 kB |
| 10 | Pominięcie zrzutu | „wykres działa, bo build przeszedł” | kontrola 1280 i 375 px i obejrzenie PNG; nachodzące etykiety widać tylko na zrzucie |
| 11 | Tytuł jako etykieta | „Przychód miesięczny” | „Przychód rośnie wobec roku poprzedniego” |
| 12 | Koło, dwie osie Y, tęcza | trudne do odczytu, nieczytelne dla daltonistów | słupki, dwa wykresy, `viridis` |
| 13 | Paleta z pamięci | `#1f77b4 #ff7f0e #2ca02c #d62728`: dla protanopii ΔE 1,2 | Okabe-Ito, pomiar `paleta-cvd.py` |
| 14 | Pusta komórka w siatce | brakujące pary dzień×godzina tworzą dziury | `LEFT JOIN` z `range` w ładowarce |
| 15 | `BigInt` z DuckDB-WASM | `Plot.barY(top, {y: "przychod"})` pusty lub błąd | `y: (d) => Number(d.przychod)` |
| 16 | Dane wyrównane wyłącznie `procent()` | „+” brak, „-” myślnik | `zmiana()` z `signDisplay: "exceptZero"` |
| 17 | Domyślny motyw i układ „trzy karty z emoji” | brak decyzji projektowej | jeden akcent, hierarchia, karty z liczbą (`uklad-i-wyglad.md`) |
| 18 | `observable create` | `TTY initialization failed` | `scripts/nowy-raport.sh` |
| 19 | Podgląd na porcie 3000 zostawiony | zajęty port, proces zombie | port > 20000, 127.0.0.1, zatrzymanie po PID |
| 20 | `html lang` pominięty | czytnik czyta po angielsku | skrypt w `head` konfiguracji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/bledy-typowe-agenta.md`
