---
skill: python-dane
danaco-id: danaco-id-0198
program: python-dane
plik: references/pandas3-and-polish-files.md
temat: "Pułapki pandas 3 (copy-on-write, typ str, groupby, merge), polskie pliki z Excela i kwoty"
---

# Pułapki pandas 3, polskie pliki i kwoty

## Kiedy czytać ten plik

Gdy kod pisany pod pandas 1 lub 2 „po cichu nic nie robi”, gdy wczytujesz CSV albo Excel od
polskiego klienta, gdy sumy w raporcie nie zgadzają się z całością albo z księgowością o grosze.
Wszystkie wyniki poniżej sprawdzono 10.10.2026 w `python-dane` (pandas 3.0.6).

## Copy-on-write: przypisanie łańcuchowe nic nie zmienia

```python
df[df['status'] == 'anul']['kwota'] = 0       # ChainedAssignmentError (ostrzeżenie), dane bez zmian
df.loc[df['status'] == 'anul', 'kwota'] = 0   # poprawnie
```

Od pandas 3 każdy wynik indeksowania jest nową ramką. Kod z internetu, który „działał”, tu nie
zmienia danych i kończy się tylko ostrzeżeniem w logu. Szukaj `ChainedAssignmentError` i stosuj `.loc`.

## Kolumny tekstowe mają dtype `str`

Kolumna tekstowa ma dtype `str` (`StringDtype(na_value=nan)`), nie `object`. Warunki
`df[k].dtype == object` przestają działać; używaj `pd.api.types.is_string_dtype(df[k])`.

## `groupby` pomija pusty klucz

Dla `miasto = ['Łódź', 'Kraków', None, 'Kraków']` i kwot `[10, 15, 30, 5]`:
`groupby('miasto')['kwota'].sum()` daje `{'Kraków': 20, 'Łódź': 10}` (razem 30), a całość to 60.
`groupby('miasto', dropna=False)` dodaje grupę `NaN` z kwotą 30. W raportach używaj `dropna=False`
i nazwij grupę jawnie („brak miasta”), bo inaczej zestawienie nie sumuje się do całości.

## `merge` mnoży wiersze

Słownik opiekunów z powtórzonym kluczem (`Łódź` dwa razy) zamienia 4 wiersze w 5. Przy każdym
złączeniu ze słownikiem podawaj `validate='many_to_one'` — wtedy pandas rzuca `MergeError`
zamiast mnożyć wiersze — i `indicator=True`, żeby policzyć wiersze bez dopasowania (`left_only`).

## Polskie CSV z Excela

| Cecha pliku | Parametr `read_csv` |
|---|---|
| kodowanie Windows | `encoding='cp1250'`; UTF-8 z BOM: `encoding='utf-8-sig'` |
| separator pól `;` | `sep=';'` |
| przecinek dziesiętny | `decimal=','` |
| spacja tysięcy | `thousands=' '`; twarda spacja: `thousands='\xa0'` |
| braki „b.d.”, „-” | `na_values=['b.d.', '-']` |
| daty `dd.mm.rrrr` | `parse_dates=[...]`, `date_format='%d.%m.%Y'` |

Bez `date_format` pandas przyjmuje układ miesiąc/dzień: `05.03.2026` staje się 3 maja,
`01.04.2026` — 4 stycznia. Błąd jest cichy, dlatego format daty podawaj zawsze.

CSV dla klienta z polskim Excelem: `to_csv('wynik.csv', sep=';', decimal=',', encoding='utf-8-sig',
index=False)` — BOM pozwala Excelowi rozpoznać UTF-8.

## Kwoty i zaokrąglenia

`round(2.675, 2)` daje `2.67`: liczba 2.675 w zapisie binarnym to 2.67499…, a do tego Python
zaokrągla połówki do parzystej. Przy rozliczeniach licz w groszach (`int`) albo w `Decimal`
z `ROUND_HALF_UP` i zaokrąglaj raz, na końcu. Do prezentacji formatuj tekst dopiero w ostatnim
kroku, a do Excela zapisuj liczbę z formatem (`#,##0.00 "zł"`).

## Typy mieszane

Kolumna z wartościami `10`, `20.5`, pustym polem i `brak_danych` wczytuje się jako tekst.
Konwertuj `pd.to_numeric(s, errors='coerce')` i zaraz potem policz `s.isna().sum()` — tyle
wartości nie przeszło konwersji i to trzeba opisać w raporcie. polars zgaduje typ ze 100
pierwszych wierszy: przy błędzie podaj `infer_schema_length=None` albo `schema_overrides`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-dane` · danaco-id-0198 · plik `references/pandas3-and-polish-files.md`
