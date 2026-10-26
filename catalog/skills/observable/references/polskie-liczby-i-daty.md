---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/polskie-liczby-i-daty.md
temat: "Polskie liczby, waluty, procenty, odmiana rzeczowników i daty w tekście i na osiach wykresów"
---

# Polskie liczby i daty

## Kiedy czytać ten plik

Przy każdej liczbie i dacie na stronie. Plik `assets/wzorzec-raportu/src/lib/pl.js` zawiera gotowe funkcje; tu
powody i pułapki zmierzone w Node na serwerze (10.10.2026).

## Zmierzone zachowanie `Intl` dla `pl-PL`

| Wejście | `Intl.NumberFormat("pl-PL")` domyślnie | Z `useGrouping: "always"` |
|---|---|---|
| 1234 | `1234` (brak grupowania przy 4 cyfrach) | `1 234` |
| 12345,6 | `12 345,6` | `12 345,6` |
| 1234567,891 | `1 234 567,891` | `1 234 567,891` |

Separator grupy to twarda spacja (U+00A0), więc liczba nie łamie się na końcu wiersza. Domyślnie polski `Intl` nie
grupuje liczb czterocyfrowych: oś z wartościami 800, 1 000, 1 200 miałaby `1000` obok `1 200`. Dlatego wszędzie
`useGrouping: "always"`.

## Funkcje wzorca

| Funkcja | Wynik |
|---|---|
| `liczba(1234)` | `1 234` |
| `liczbaDz(0.1234, 1)` | `0,1` |
| `zl(223.4)` | `223 zł` |
| `zlKrotko(2466000)` | `2,5 mln zł`; `zlKrotko(453000)` daje `453 tys. zł` |
| `procent(0.178)` | `17,8%` |
| `zmiana(0.178)` | `+17,8%`; zero bez znaku; ujemne ze znakiem `-` (`-5,0%`) |
| `odmiana(n, "zamówienie", "zamówienia", "zamówień")` | 1 zamówienie, 2–4 zamówienia, 5–21 zamówień, 22–24 zamówienia, 12–14 zamówień |
| `miesiacKrotko(date)` | `sty`, `lut`, …, `paź` (UTC, bez kropki) |
| `miesiacRok(date)` | `styczeń 2026` (mianownik, do podpisów) |
| `dzienMiesiac(date)` | `5 stycznia` (dopełniacz, do zdań) |

## Pułapki

1. **Daty w strefie czasowej.** `new Date("2026-01-01")` to północ UTC; w przeglądarce w Polsce `getMonth()` bywa
   poprawny, ale wyświetlenie w strefie lokalnej na komputerze w Ameryce da 31 grudnia. Formatuj zawsze z
   `timeZone: "UTC"` (robi to `lib/pl.js`).
2. **Mianownik a dopełniacz.** `{month: "long"}` bez dnia daje „styczeń”, z dniem „stycznia”. Nagłówek osi i podpis
   używają mianownika, zdanie z dniem dopełniacza: nie sklejaj ręcznie.
3. **Skróty dni tygodnia** `Intl` kończy kropką („pon.”); w osiach stała tablica `dniTygodnia` jest krótsza i
   przewidywalna.
4. **Osie Plot i tekst muszą mówić tym samym formatem.** `tickFormat` każdej osi liczbowej to `liczba`, a nie domyślne
   `d3.format`. Pozostawienie domyślnej osi daje `1,000` obok `1 000` w tekście.
5. **Jednostka raz.** „tys. zł” w tytule osi albo w opisie karty, nie w każdej liczbie osi. W tekście zawsze z
   jednostką.
6. **Procent a punkt procentowy.** Zmiana udziału z 20% na 25% to „5 punktów procentowych”, a nie „5%”.
7. **Liczba zamówień w tekście** zawsze z odmianą; zdanie „1 zamówień” to błąd widoczny dla klienta.
8. **Pełny miesiąc czy okres.** Gdy ostatni miesiąc danych jest niepełny, nie porównuj go z pełnym poprzednim
   (porównanie I–IX z I–IX roku poprzedniego, jak we wzorcu), albo oznacz go na wykresie.

Kontrola liczb poza przeglądarką: `python3 $SKILL_DIR/scripts/format-pl.py 800128.33 --jednostka zł` daje
`800 128,33 zł`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/polskie-liczby-i-daty.md`
