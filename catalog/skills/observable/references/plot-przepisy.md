---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/plot-przepisy.md
temat: "Observable Plot w raporcie: gotowe fragmenty linii, słupków, mapy cieplnej, podpisów bezpośrednich i interakcji"
---

# Observable Plot: sprawdzone fragmenty

## Kiedy czytać ten plik

Gdy piszesz wykres. Fragmenty pochodzą z `assets/wzorzec-raportu/src` i zostały zbudowane oraz obejrzane na zrzutach
(1280 i 375 px).

## Zasada 1: wykres w karcie zawsze przez `resize`

`width` w stronie Frameworka to szerokość całej kolumny treści, nie karty ani komórki siatki. Wykres z `width`
bezpośrednio, umieszczony w `grid-cols-2`, rysuje się na szerokość kolumny i przeskalowuje w dół: pismo kurczy się do
7 px, choć kod mówi 13. Zmierzone na wzorcu: przed poprawką zrzut 1280 px miał nieczytelne osie.

```js
display(resize((width) => Plot.plot({
  width: Math.max(width, 320),   // przy pierwszym układzie width bywa 0, a ujemne szerokości dają błąd rect
  height: 320, style: stylWykresu,
  marks: [ /* … */ ]
})));
```

## Zasada 2: pismo i krój

`stylWykresu` z `lib/pl.js` ustawia 13 px i krój strony; reguła `main svg text {font-size: 13px}` w `style.css` obejmuje
też legendy, które mają własny SVG z pismem 10 px. Plot domyślnie daje 10 px: to poniżej progu 12 px, który wyłapuje
`kontrola-raportu.mjs`.

## Linia z podpisami bezpośrednimi zamiast legendy

```js
Plot.plot({ /* … */
  color: {domain: ["2025", "2026"], range: [tlo, akcent]},
  marks: [
    Plot.ruleY([0]),
    Plot.line(dane, {x: "nr_miesiaca", y: "przychod", stroke: (d) => String(d.rok), strokeWidth: (d) => d.rok === 2026 ? 2.5 : 1.5}),
    Plot.text(ostatni2026, {x: "nr_miesiaca", y: "przychod", text: (d) => String(d.rok), fill: akcent, dx: 8, dy: -9, textAnchor: "start"}),
    Plot.text(ostatni2025, {x: "nr_miesiaca", y: "przychod", text: (d) => String(d.rok), fill: "#5b6573", dx: 8, dy: 9, textAnchor: "start"})
  ]})
```

Dlaczego dwa znaczniki `text`: serie kończą się blisko siebie i podpisy nachodzą; przesunięcia `dy` mają znak
przeciwny. Legenda oddzielona od linii zmusza oko do skakania; podpis przy końcu linii nie.

## Słupki poziome z wartością przy końcu

```js
Plot.plot({marginLeft: 84, marginRight: 52, x: {label: null, tickFormat: (v) => liczba(v / 1e3), grid: true}, y: {label: null},
  marks: [
    Plot.barX(miasta, {y: "miasto", x: "przychod", sort: {y: "-x"}, fill: (d, i) => i === 0 ? akcent : tlo}),
    Plot.text(miasta, {y: "miasto", x: "przychod", text: (d) => liczba(d.przychod / 1e3), dx: 4, textAnchor: "start"}),
    Plot.ruleX([0])
  ]})
```

Jeden kolor akcentu dla bohatera wniosku i szary dla reszty: oko trafia w pierwszy słupek bez legendy. `marginRight`
zostawia miejsce na wartość przy najdłuższym słupku; bez niego liczba jest obcięta.

## Mapa cieplna z kontrastowymi liczbami

```js
Plot.plot({padding: 0.06, y: {domain: d3.range(7), tickFormat: (d) => dniTygodnia[d], label: null},
  color: {scheme: "viridis", reverse: true, legend: true, label: "zamówień", tickFormat: liczba, width: 280},
  marks: [
    Plot.cell(rytm, {x: "godzina", y: "dzien", fill: "zamowien", inset: 0.5}),
    Plot.text(rytm.filter((d) => width >= 700 && d.zamowien > maks * 0.75), {x: "godzina", y: "dzien", text: (d) => liczba(d.zamowien), fill: "white"})
  ]})
```

Siatka 7×24 musi być kompletna (puste pola jako 0): ładowarka robi `LEFT JOIN` z `range`, inaczej brakujące pary
tworzą dziury i oś ma złą kolejność. `reverse: true` w `viridis` daje jasny dla mało, ciemny dla dużo, czyli zgodnie
z intuicją „gęściej = ciemniej”. Liczby w komórkach tylko dla górnego kwartyla i tylko na szerokim ekranie: przy 375 px
nachodziły na siebie (zrzut potwierdził).

## Podpowiedź przy najechaniu

`Plot.tip(dane, Plot.pointer({x, y, title: (d) => "…"}))` z tekstem w polskich formatach (`zl`, `odmiana`). Podpowiedź
nie zastępuje czytelnego wykresu: urządzenia dotykowe i wydruk jej nie mają.

## Krótkie reguły

- `Plot.ruleY([0])` przy każdym wykresie wielkości; `grid: true` tylko na osi, wzdłuż której czyta się wartość.
- Etykiety osi: jednostka w tytule osi lub opisie karty, nie w każdej liczbie. `label: null` dla oczywistych osi.
- Skala czasu w miesiącach: `x: {type: "point"}` i `tickFormat` z `miesiacKrotko`, gdy porównujesz lata; `Plot.axisX`
  z `type: "utc"`, gdy oś jest ciągła (wtedy `tickFormat` także z polską funkcją).
- Na wąskim ekranie rzedź napisy osi: `width < 500 && n % 2 === 0 ? "" : …` (zrzut 375 px pokazał zlewające się „mar”,
  „kwi”, „maj”).
- Dane do Plot jako tablica obiektów z typami (`csv({typed: true})`); daty zamieniaj na `Date` raz, w jednym miejscu.
- Wynik DuckDB-WASM zwraca `BigInt` dla liczb całkowitych: `Number(d.przychod)` przed Plot (`ladowacze-danych.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/plot-przepisy.md`
