---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: references/komponenty-i-pulpit.md
temat: "Komponenty Evidence 40: dobór, parametry sprawdzone i pułapki zmierzone na zbudowanej stronie"
---

# Komponenty, filtry i parametry

## Kiedy czytać ten plik

Przy wyborze wykresu, filtra i kafelka oraz gdy wykres pokazuje coś innego niż zapytanie. Wszystko poniżej zbudowano
i obejrzano na zrzucie (Evidence 40.1.8, core-components 5.4.2).

## Dobór komponentu

| Pytanie odbiorcy | Komponent | Uwaga |
|---|---|---|
| ile razem, ile wobec okresu | własny kafelek z `{zl(...)}` (HTML + `<style>`) | `BigValue` formatuje po angielsku, patrz `polskie-formaty.md` |
| jak zmieniało się w czasie | `LineChart`, `x` jako data | oś czasu zachowuje kolejność; etykiety po polsku przez `echartsOptions` |
| kto jest pierwszy | `BarChart swapXY=true` | długie nazwy czytelne poziomo; sortowanie od największej |
| dokładna wartość | `DataTable` | kolumny tekstowe z SQL dla polskiego zapisu |
| który wycinek | `Dropdown` z opcją „Wszystkie” | wniosek na górze nie zależy od filtra |
| rytm dwóch wymiarów (dzień×godzina) | `Heatmap` albo przejdź na `observable` | gdy potrzebny własny układ, to `observable` |

Dla kafelków z wykresem w środku, wielu małych wykresów i własnej interakcji sięgnij po `observable` (Plot, D3), który daje pełną
kontrolę; `evidence-nowy` wygrywa tam, gdzie raport to SQL plus typowe komponenty.

## Pułapki zmierzone

| # | Objaw na stronie | Przyczyna | Naprawa |
|---|---|---|---|
| 1 | wykres liniowy z tekstowym `x` idzie od największej wartości w dół, choć dane rosną | `sort` domyślnie włączony dla osi kategorii porządkuje po `y` malejąco (sty, mar, lut) | `sort=false` albo `x` jako data |
| 2 | `BigValue` pokazuje `210 622 635,0%` | `comparison=` oczekuje gotowej zmiany względnej, nie wartości okresu porównawczego | w SQL `p/q - 1 as zmiana`, `comparison=zmiana comparisonFmt=pct1` |
| 3 | `NaN` przy każdej nazwie miasta na osi | formatter liczbowy wstawiony na `yAxis` przy `swapXY=true` | przy `swapXY` liczby są na `xAxis`, nazwy na `yAxis` |
| 4 | oś obcięta z lewej przy 375 px („00 000 zł”) | brak marginesu na etykiety | `echartsOptions={{grid: {containLabel: true}}}` i krótsze etykiety (tysiące) |
| 5 | na osi czasu etykiety nachodzą na siebie przy 375 px | zbyt wiele znaczników | `axisLabel: {hideOverlap: true}` |
| 6 | domyślna paleta nie rozróżnia serii dla daltonistów | 10 kolorów niebiesko-szarych | patrz `kolor` poniżej |
| 7 | strona wita angielskim „Home”, „On this page”, „Built with Evidence” | chrom aplikacji Evidence | front matter `sidebar: never`, `hide_breadcrumbs: true`, `hide_toc: true` |
| 8 | `<html lang="en">` | szablon Evidence | `sed` po budowie (`zbuduj-i-sprawdz.sh`) |
| 9 | przeglądarka klienta woła `https://extensions.duckdb.org/…/parquet.duckdb_extension.wasm` | DuckDB-WASM w przeglądarce doładowuje rozszerzenie parquet | zgłoś klientowi wymóg dostępu do tej domeny; kontrola `kontrola-raportu.mjs` wypisuje ten host jako obcy (znane, nie błąd raportu) |
| 10 | zapytanie z filtrem loguje `Parser Error: SELECT clause without selection list` | przy budowie filtr nie ma wartości | oczekiwane przy braku `defaultValue`; z `defaultValue="%"` zapytanie buduje się bez błędu (zmierzone) |

## Kolor

Domyślna paleta Evidence zmierzona `paleta-cvd.py` (cztery pierwsze kolory `#236aa4 #45a1bf #a5cdee #8dacbf`):
protanopia najgorsza para ΔE 6,0 (`odpada`), pozostałe 9,1-9,7 (`uwaga`). Okabe-Ito `#0072B2 #E69F00 #009E73 #CC79A7`:
12,3 / 15,7 / 10,9 (`dobre`). Wzorzec ustawia ją w `evidence.config.yaml` (`theme.colorPalettes.default`, jasna i ciemna
lista) oraz kolor główny `#0072B2`. Zasady doboru koloru, jeden akcent i szarość: `observable/references/kolor-i-dostepnosc.md`;
kolor nie jest jedynym nośnikiem (podpis serii, etykieta wartości).

Przełącznik jasny/ciemny w raporcie dla klienta wyłącz (`appearance: default: light, switcher: false`): zrzut i kontrast
kontrolujesz w jednym wariancie.

## Filtr

```
<Dropdown name=kategoria data={kategorie} value=kategoria title="Kategoria" defaultValue="%">
  <DropdownOption value="%" valueLabel="Wszystkie"/>
</Dropdown>
```

Zapytanie: `where kategoria like '${inputs.kategoria.value}'`. Wartość `%` oznacza „wszystkie”. Lista opcji pochodzi z danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `references/komponenty-i-pulpit.md`
