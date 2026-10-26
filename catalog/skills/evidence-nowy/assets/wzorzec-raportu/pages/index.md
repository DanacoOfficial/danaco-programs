---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: assets/wzorzec-raportu/pages/index.md
temat: "Strona wzorcowa raportu: wniosek z liczbą, kafelki, wykres z filtrem, ranking i tabela po polsku"
title: Sprzedaż online, styczeń-wrzesień 2026
sidebar: never
hide_breadcrumbs: true
hide_toc: true
---

<script>
  const liczba = (x) => new Intl.NumberFormat('pl-PL', {maximumFractionDigits: 0, useGrouping: 'always'}).format(x);
  const zl = (x) => `${liczba(x)} zł`;
  const zmiana = (u) => new Intl.NumberFormat('pl-PL', {style: 'percent', signDisplay: 'exceptZero', minimumFractionDigits: 1, maximumFractionDigits: 1}).format(u);
  const tys = (v) => liczba(v / 1000);
  const miesiace = ['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru'];
  const osMiesiaca = (v) => { const d = new Date(v); return miesiace[d.getUTCMonth()] + (d.getUTCMonth() === 0 ? ' ' + d.getUTCFullYear() : ''); };
</script>

```sql wskazniki
select
  sum(kwota) filter (where data >= '2026-01-01') as przychod,
  sum(kwota) filter (where data between '2025-01-01' and '2025-09-30') as przychod_poprzedni,
  count(*) filter (where data >= '2026-01-01') as zamowien,
  avg(kwota) filter (where data >= '2026-01-01') as sredni_koszyk
from faktury.zamowienia
```

```sql kategorie
select kategoria from faktury.zamowienia group by 1 order by 1
```

```sql miesiecznie
select date_trunc('month', cast(data as date)) as miesiac, sum(kwota) as przychod
from faktury.zamowienia where kategoria like '${inputs.kategoria.value}' group by 1 order by 1
```

```sql miasta
select miasto, sum(kwota) as przychod, round(100 * sum(kwota) / sum(sum(kwota)) over (), 1) as udzial,
  replace(replace(format('{:,.0f}', sum(kwota)), ',', ' '), '.', ',') || ' zł' as przychod_pl,
  replace(format('{:.1f}', 100 * sum(kwota) / sum(sum(kwota)) over ()), '.', ',') || '%' as udzial_pl
from faktury.zamowienia where data >= '2026-01-01' group by 1 order by 2 desc
```

```sql lista_miast
select miasto from faktury.zamowienia group by 1 order by 1
```

<p class="wniosek">Przychód rośnie: {zl(wskazniki[0].przychod)} w trzech kwartałach, {zmiana(wskazniki[0].przychod / wskazniki[0].przychod_poprzedni - 1)} wobec tego samego okresu 2025</p>

<p class="lead">Warszawa daje {Math.round(miasta[0].udzial)}% przychodu, a pięć największych miast ponad {Math.floor(miasta.slice(0,5).reduce((a, m) => a + m.udzial, 0) / 5) * 5}%. Średni koszyk to {zl(wskazniki[0].sredni_koszyk)}.</p>

<div class="kpi">
  <div><span>Przychód I-IX 2026</span><strong>{zl(wskazniki[0].przychod)}</strong></div>
  <div><span>Zamówień</span><strong>{liczba(wskazniki[0].zamowien)}</strong></div>
  <div><span>Średni koszyk</span><strong>{zl(wskazniki[0].sredni_koszyk)}</strong></div>
</div>

## Przychód miesięczny rośnie od początku 2025

<Dropdown name=kategoria data={kategorie} value=kategoria title="Kategoria" defaultValue="%">
  <DropdownOption value="%" valueLabel="Wszystkie"/>
</Dropdown>

<LineChart data={miesiecznie} x=miesiac y=przychod yAxisTitle="tys. zł" echartsOptions={{
  grid: {containLabel: true},
  xAxis: {axisLabel: {formatter: osMiesiaca, hideOverlap: true}},
  yAxis: {axisLabel: {formatter: tys}}
}}/>

## Warszawa przewodzi, Opole zamyka stawkę

<BarChart data={miasta} x=miasto y=przychod swapXY=true sort=true yAxisTitle="tys. zł" echartsOptions={{grid: {containLabel: true}, xAxis: {splitNumber: 3, axisLabel: {formatter: tys}}}}/>

<DataTable data={miasta} rows=8>
  <Column id=miasto title="Miasto"/>
  <Column id=przychod_pl title="Przychód" align=right/>
  <Column id=udzial_pl title="Udział" align=right/>
</DataTable>

<p class="zrodlo">Źródło: zamówienia sklepu internetowego (dane przykładowe), okres styczeń 2025 - wrzesień 2026, kwoty brutto w złotych. Porównanie obejmuje styczeń-wrzesień obu lat.</p>

<style>
  .wniosek { font-size: 1.9rem; font-weight: 650; line-height: 1.25; max-width: 46rem; margin: 1.2rem 0 0.6rem; letter-spacing: -0.01em; }
  .lead { font-size: 1.1rem; color: #4b5563; max-width: 46rem; }
  .kpi { display: grid; grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr)); gap: 1rem; margin: 1.5rem 0 2rem; }
  .zrodlo { font-size: 0.85rem; color: #4b5563; margin-top: 2rem; }
  .kpi div { border-left: 3px solid #0072B2; padding: 0.4rem 0.9rem; background: #f6f7f9; }
  .kpi span { display: block; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; color: #4b5563; }
  .kpi strong { font-size: 1.7rem; font-weight: 650; }
</style>

<!--
Uwagi dla autora raportu: liczby w zdaniach i na osiach formatują funkcje z bloku script na górze strony, bo atrybut fmt w Evidence daje zapis angielski. Kolumny tabeli są tekstem z zapytania, a kolejność wierszy wyznacza SQL. Wniosek nad kafelkami nie zależy od filtra kategorii, więc odbiorca zawsze widzi tę samą odpowiedź. Przed oddaniem uruchom skrypt zbuduj-i-sprawdz.sh i obejrzyj zrzuty w szerokościach 375 i 1280 pikseli. Wartości są zaokrąglone do pełnych złotych, a udział miasta liczony jest wobec sumy wszystkich miast w bieżącym roku. Każdy wiersz źródła oznacza jedno zamówienie, więc łatwo zweryfikować wynik w bazie źródłowej.

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `assets/wzorzec-raportu/pages/index.md`
-->
