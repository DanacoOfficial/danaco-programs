---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: assets/wzorzec-raportu/src/index.md
temat: "Strona przeglądu wzorca: karty KPI, wykres liniowy i słupkowy w kartach"
title: Przegląd
---

```js
import {liczba, zl, zlKrotko, procent, zmiana, odmiana, stylWykresu, miesiacKrotko, miesiacRok, serie, akcent, tlo} from "./lib/pl.js";
const miesiace = (await FileAttachment("data/miesiace.csv").csv({typed: true})).map((d) => ({...d, miesiac: new Date(d.miesiac)}));
const miasta = await FileAttachment("data/miasta.csv").csv({typed: true});
const pelnych = miesiace.filter((d) => d.rok === 2026 && d.nr_miesiaca <= 9);
const wPoprzednim = miesiace.filter((d) => d.rok === 2025 && d.nr_miesiaca <= 9);
const suma = (t, p) => d3.sum(t, (d) => d[p]);
const przychod = suma(pelnych, "przychod"), poprzedni = suma(wPoprzednim, "przychod");
const zamowien = suma(pelnych, "zamowien");
```

# Przychód rośnie wobec roku poprzedniego

<p class="lead">Od stycznia do września 2026 przychód wyniósł ${zlKrotko(przychod)}, o ${procent(przychod / poprzedni - 1)} więcej niż rok wcześniej. Największy udział ma ${miasta[0].miasto}: ${procent(miasta[0].przychod / suma(miasta, "przychod"), 0)} przychodu z całego okresu.</p>

<div class="kpi">
  <div><div class="etykieta">Przychód I–IX 2026</div><div class="wartosc">${zlKrotko(przychod)}</div><div class="zmiana">${zmiana(przychod / poprzedni - 1)} wobec 2025</div></div>
  <div><div class="etykieta">Zamówienia</div><div class="wartosc">${liczba(zamowien)}</div><div class="zmiana">${zmiana(zamowien / suma(wPoprzednim, "zamowien") - 1)} wobec 2025</div></div>
  <div><div class="etykieta">Średni koszyk</div><div class="wartosc">${zl(przychod / zamowien)}</div><div class="zmiana">${odmiana(miasta.length, "miasto", "miasta", "miast")}: ${miasta.length}</div></div>
</div>

<div class="grid grid-cols-2">
<div class="karta-wykresu">

## Przychód miesięczny

<p class="opis">Rok 2026 nad rokiem 2025, w tysiącach złotych</p>

```js
const rok = (d) => String(d.rok);
display(resize((width) => Plot.plot({
  width: Math.max(width, 320), height: 320, marginRight: 56, style: stylWykresu,
  x: {type: "point", domain: d3.range(1, 10), tickFormat: (n) => width < 500 && n % 2 === 0 ? "" : miesiacKrotko(new Date(Date.UTC(2026, n - 1, 1))), label: null},
  y: {grid: true, label: "tys. zł", tickFormat: (v) => liczba(v / 1e3), nice: true},
  color: {domain: ["2025", "2026"], range: [tlo, akcent]},
  marks: [
    Plot.ruleY([0]),
    Plot.line(miesiace.filter((d) => d.nr_miesiaca <= 9), {x: "nr_miesiaca", y: "przychod", stroke: rok, strokeWidth: (d) => d.rok === 2026 ? 2.5 : 1.5}),
    Plot.dot(miesiace.filter((d) => d.nr_miesiaca <= 9), {x: "nr_miesiaca", y: "przychod", fill: rok, r: 3}),
    Plot.text(miesiace.filter((d) => d.nr_miesiaca === 9 && d.rok === 2026), {x: "nr_miesiaca", y: "przychod", text: rok, fill: akcent, dx: 8, dy: -9, textAnchor: "start", fontWeight: 600}),
    Plot.text(miesiace.filter((d) => d.nr_miesiaca === 9 && d.rok === 2025), {x: "nr_miesiaca", y: "przychod", text: rok, fill: "#5b6573", dx: 8, dy: 9, textAnchor: "start", fontWeight: 600}),
    Plot.tip(miesiace, Plot.pointer({x: "nr_miesiaca", y: "przychod", title: (d) => `${miesiacRok(d.miesiac)}\n${zl(d.przychod)}\n${liczba(d.zamowien)} ${odmiana(d.zamowien, "zamówienie", "zamówienia", "zamówień")}`}))
  ]
})));
```

</div>
<div class="karta-wykresu">

## Przychód według miast

<p class="opis">Od stycznia 2025 do września 2026, w tysiącach złotych</p>

```js
display(resize((width) => Plot.plot({
  width: Math.max(width, 320), marginLeft: 84, marginRight: 52, height: 320, style: stylWykresu,
  x: {label: null, tickFormat: (v) => liczba(v / 1e3), grid: true},
  y: {label: null},
  marks: [
    Plot.barX(miasta, {y: "miasto", x: "przychod", sort: {y: "-x"}, fill: (d, i) => i === 0 ? akcent : tlo}),
    Plot.text(miasta, {y: "miasto", x: "przychod", text: (d) => liczba(d.przychod / 1e3), dx: 4, textAnchor: "start"}),
    Plot.ruleX([0])
  ]
})));
```

</div>
</div>

<!--
© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/index.md`
-->
