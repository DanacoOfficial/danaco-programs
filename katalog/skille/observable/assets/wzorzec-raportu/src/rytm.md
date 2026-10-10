---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: assets/wzorzec-raportu/src/rytm.md
temat: "Strona rytmu zamówień wzorca: mapa cieplna dzień tygodnia i godzina"
title: Rytm zamówień
---

```js
import {liczba, dniTygodnia, dniPelne, odmiana, stylWykresu} from "./lib/pl.js";
const rytm = await FileAttachment("data/rytm.csv").csv({typed: true});
const maks = d3.max(rytm, (d) => d.zamowien);
const szczyt = d3.greatest(rytm, (d) => d.zamowien);
```

# Najwięcej zamówień wpada wieczorem, w piątek i sobotę

<p class="lead">Szczyt to ${dniPelne[szczyt.dzien]}, godzina ${szczyt.godzina}:00, czyli ${liczba(szczyt.zamowien)} ${odmiana(szczyt.zamowien, "zamówienie", "zamówienia", "zamówień")} w całym okresie. Okno obsługi, w którym ruch jest niemal zerowy, to godziny 2–5 rano.</p>

<div class="karta-wykresu">

## Liczba zamówień według dnia tygodnia i godziny

<p class="opis">Styczeń 2025 – wrzesień 2026, jaśniejszy kolor oznacza mniej zamówień</p>

```js
display(resize((width) => Plot.plot({
  width: Math.max(width, 320), height: 320, marginLeft: 50, marginBottom: 44, padding: 0.06, style: stylWykresu,
  x: {label: "godzina", tickFormat: (h) => String(h), ticks: d3.range(0, 24, 2)},
  y: {label: null, domain: d3.range(7), tickFormat: (d) => dniTygodnia[d]},
  color: {scheme: "viridis", reverse: true, legend: true, label: "zamówień", tickFormat: liczba, width: 280},
  marks: [
    Plot.cell(rytm, {x: "godzina", y: "dzien", fill: "zamowien", inset: 0.5}),
    Plot.text(rytm.filter((d) => width >= 700 && d.zamowien > maks * 0.75), {x: "godzina", y: "dzien", text: (d) => liczba(d.zamowien), fill: "white", fontSize: 12}),
    Plot.tip(rytm, Plot.pointer({x: "godzina", y: "dzien", title: (d) => `${dniTygodnia[d.dzien]}, ${d.godzina}:00\n${liczba(d.zamowien)} ${odmiana(d.zamowien, "zamówienie", "zamówienia", "zamówień")}`}))
  ]
})));
```

</div>

<!--
© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/rytm.md`
-->
