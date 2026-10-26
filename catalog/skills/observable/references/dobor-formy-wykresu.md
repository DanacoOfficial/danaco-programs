---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/dobor-formy-wykresu.md
temat: "Wybór formy wykresu do pytania: słupki, linie, mapa cieplna, punkty i kiedy tabela"
---

# Dobór formy wykresu do pytania

## Kiedy czytać ten plik

Przed napisaniem pierwszego `Plot.plot`. Forma wynika z pytania i z typu danych; ładne przykłady z galerii nie są
powodem wyboru.

## Tabela decyzyjna

| Pytanie odbiorcy | Dane | Forma | Znaczniki Plot |
|---|---|---|---|
| Który jest największy? Jak się układają kategorie? | jedna kategoria, jedna liczba | słupki poziome posortowane malejąco | `barX` + `sort: {y: "-x"}` |
| Jak zmienia się w czasie? | czas, jedna lub kilka serii | linia; kropki przy mało punktów | `line`, `dot`, `ruleY([0])` |
| Czy rok do roku rośnie? | te same okresy, dwie serie | dwie linie na wspólnej osi miesięcy, bez osi czasu | `line` z osią `type: "point"` |
| Kiedy jest szczyt? Jaki jest rytm? | dwie kategorie (dzień, godzina) i natężenie | mapa cieplna | `cell` + `color: {scheme}` |
| Czy dwie wielkości idą w parze? | dwie liczby na obiekt | wykres punktowy z podpisem skrajnych | `dot`, `text`, `linearRegressionY` |
| Jaki jest rozkład? | jedna liczba, wiele obserwacji | histogram | `rectY` + `binX` |
| Jaki jest udział w całości? | kilka części | jedna liczba w tekście albo słupek 100% ułożony poziomo; koło tylko dla 2–3 części | `barX` z `offset: "normalize"` |
| Dokładne wartości do porównania z innym dokumentem | wiele kolumn | tabela (`Inputs.table`) z formatem liczb | `Inputs.table` |

## Zasady, które rozstrzygają wątpliwości

1. **Słupki zaczynają od zera**, zawsze. Linia nie musi, ale wtedy nie suma ani udział, tylko trend; zaznacz to w opisie.
2. **Kolejność niesie informację.** Kategorie bez naturalnego porządku sortuj po wartości. Miesiące, dni tygodnia i
   godziny zostają w porządku kalendarza.
3. **Powyżej 7 kategorii** słupki poziome z krótkimi etykietami, a nie pionowe: nazwy się nie nakładają. Powyżej 15 pokaż
   pierwszą dziesiątkę i grupę „pozostałe”.
4. **Linie: najwyżej 4 serie.** Więcej to spaghetti; wyróżnij jedną serię kolorem, resztę szarością (`kolor-i-dostepnosc.md`).
5. **Koło i słupki skumulowane** utrudniają porównanie odcinków bez wspólnej podstawy; pierwszy wybór to słupki obok siebie.
6. **Mapa cieplna** wymaga jednej skali sekwencyjnej (jasne = mało) i legendy z jednostką. Skala tęczowa (`rainbow`,
   `turbo`) wprowadza fałszywe granice; używaj `viridis`, `cividis`, `blues`.
7. **Jedna oś Y na wykres.** Dwie osie z różnymi jednostkami to pułapka: zrób dwa wykresy jeden nad drugim.
8. **Mała wielokrotność zamiast gęstego wykresu:** 6 miast na jednym wykresie linii to chaos, 6 małych wykresów na
   wspólnej skali to czytelny przegląd (`fx`/`fy` w Plot).
9. **Wykres musi odpowiadać na pytanie z tytułu.** Jeśli tytuł mówi „rośnie”, na wykresie widać punkt odniesienia
   (poprzedni rok, średnia), inaczej wzrost jest deklaracją.

## Mierzalny test formy

Pokaż wykres (zrzut) osobie bez kontekstu: czy po 5 sekundach odpowie na pytanie z tytułu? Jeśli nie, zmień formę albo
usuń element, który odwraca uwagę (siatka gęstsza niż co 5 linii, ramki, cienie, trzecia seria).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/dobor-formy-wykresu.md`
