---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: references/polskie-formaty.md
temat: "Polskie liczby, kwoty, procenty i miesiące w Evidence: co działa, a co daje angielski zapis (pomiar 10.10.2026)"
---

# Polskie formaty w Evidence

## Kiedy czytać ten plik

Przy każdej liczbie i dacie na stronie. Evidence 40.1.8 formatuje atrybutem `fmt` przez bibliotekę SSF (kody w stylu
Excela, język angielski); nie ma ustawienia języka. Wszystko poniżej zmierzono na zbudowanym raporcie.

## Pomiar

| Miejsce | Zapis | Wynik w raporcie | Werdykt |
|---|---|---|---|
| `<Value fmt='#,##0 "zł"'/>` | `#,##0` | `2,480,158 zł` | angielski |
| `<Value fmt='0.00'/>` | `0.00` | `222.78` | kropka dziesiętna |
| `<Column fmt='#,##0'/>` w tabeli | `#,##0` | `651,357` | angielski |
| `fmt='# ### ##0'` | spacje w kodzie | `1 234`, ale `  5` (spacje wiodące) i brak grupowania liczb ponad siedem cyfr | nie stosuj |
| `<BigValue comparisonFmt=pct1>` | procent | `▲ 17.8% rok temu` | kropka dziesiętna |
| oś czasu `x=miesiac` (data) | domyślnie | `Apr`, `Jul`, `Oct` | angielskie miesiące |
| kolumna tekstowa z SQL | `format('{:,.0f}', x)` + zamiana | `651 357 zł` | polski |
| `{zl(x)}` w tekście (blok `<script>`) | `Intl.NumberFormat('pl-PL')` | `2 480 158 zł` | polski |
| `echartsOptions` z `formatter` na osi | funkcja JS | `400 000`, `sty 2025` | polski |

`Intl.NumberFormat('pl-PL')` domyślnie **nie grupuje liczb czterocyfrowych**: `1234`, a `12 345`. Zmierzone w Node: z
`useGrouping: 'always'` wychodzi `1 234`. Bez tej opcji oś ma `800`, `1000`, `1 200`. Ta sama pułapka jest w `observable`.

## Sprawdzone wzory

**Blok `<script>` na początku strony** (przeglądarka i prerender; działa w tekście i w `echartsOptions`):

```js
const liczba = (x) => new Intl.NumberFormat('pl-PL', {maximumFractionDigits: 0, useGrouping: 'always'}).format(x);
const zl = (x) => `${liczba(x)} zł`;
const zmiana = (u) => new Intl.NumberFormat('pl-PL', {style: 'percent', signDisplay: 'exceptZero',
  minimumFractionDigits: 1, maximumFractionDigits: 1}).format(u);   // +17,8%
const miesiace = ['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru'];
const osMiesiaca = (v) => { const d = new Date(v); return miesiace[d.getUTCMonth()] + (d.getUTCMonth() === 0 ? ' ' + d.getUTCFullYear() : ''); };
```

**Tabela (`DataTable`):** kolumna tekstowa z SQL, wyrównana do prawej:

```sql
replace(replace(format('{:,.0f}', sum(kwota)), ',', ' '), '.', ',') || ' zł' as przychod_pl
-- <Column id=przychod_pl title="Przychód" align=right/>
```

Kolejność wierszy ustal w SQL (`order by`): kolumna tekstowa sortowana kliknięciem dałaby kolejność alfabetyczną, nie liczbową.

**Oś czasu:** zostaw `x=miesiac` jako datę (poprawna kolejność i odstępy) i nadaj etykiety w `echartsOptions={{xAxis: {axisLabel: {formatter: osMiesiaca, hideOverlap: true}}}}`.
Etykiety tekstowe (`xType=category`, „sty 2025”) przy 21 punktach obcinają się do „20…” (zmierzone), a kolejność trzeba wymusić `sort=false` (patrz `komponenty-i-pulpit.md`).

**Oś liczbowa w tysiącach:** `formatter: (v) => liczba(v / 1000)` i `yAxisTitle="tys. zł"`; krótsze etykiety i mieści się w 375 px.
Przy `swapXY=true` kategorie są na osi `yAxis`, wartości na `xAxis`: formatter liczbowy wstawiony na `yAxis` daje `NaN`
przy każdej nazwie (zmierzone).

**Odmiana:** „1 zamówienie, 2 zamówienia, 5 zamówień, 22 zamówienia, 12 zamówień”: funkcja `odmiana(n, 'zamówienie', 'zamówienia', 'zamówień')`
z `observable/assets/wzorzec-raportu/src/lib/pl.js` (reguła: 2-4 poza 12-14). Kontrola poza przeglądarką: `scripts/format-pl.py`.

**Procent a punkt procentowy:** zmiana udziału z 20% na 25% to „5 punktów procentowych”.

## Kontrola automatyczna

`scripts/kontrola-raportu.mjs` zgłasza w treści strony wzorzec `1,234` / `1,234.5` (angielski separator), `NaN`, `undefined`,
`null`, a także `lang` różny od `pl`. Evidence wpisuje `<html lang="en">`; `scripts/zbuduj-i-sprawdz.sh` poprawia to po budowie
poleceniem `sed` na każdym pliku HTML.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `references/polskie-formaty.md`
