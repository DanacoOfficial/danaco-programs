---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/raport-i-wykres.md
temat: "Od wyniku SQL do raportu dla człowieka: tabela w Markdown, przekazanie danych do observable i evidence-nowy"
---

# Wynik dla człowieka: tabela, raport, wykres

## Kiedy czytać ten plik

Gdy wynik analizy ma obejrzeć właściciel albo klient: tabela w wiadomości, plik do Excela, strona z wykresami.
`duckdb` liczy; wygląd strony i wykresu prowadzą `observable` (Markdown i JavaScript, Observable Plot) oraz
`evidence-nowy` (SQL i komponenty). Ich paczki mają własne zasady wyglądu; ta paczka mówi, **jak przygotować dane**.

## Wybór formy

| Odbiorca i potrzeba | Forma | Skąd |
|---|---|---|
| Szybka odpowiedź w rozmowie, do 20 wierszy | tabela `-markdown` | `duckdb -markdown -c "..."` |
| Tabela do dalszej pracy w Excelu | XLSX | `COPY ... (FORMAT xlsx)` po `LOAD excel` |
| Dane do innego programu | Parquet albo `-json` | `COPY`; sumy rzutowane |
| Strona z wykresami, raport okresowy, pulpit | statyczna strona | `observable` albo `evidence-nowy` |
| Statystyka, model, wykres naukowy | notatnik | `python-dane` (ten sam silnik: `import duckdb`) |

## Przygotowanie danych dla raportu

1. **Agreguj wcześniej.** Do przeglądarki idzie wynik grupowania (dziesiątki do tysięcy wierszy), nie milion
   wierszy źródła. Liczy to `duckdb`, nie JavaScript.
2. **Jeden plik na wykres lub tabelę**, z kolumnami gotowymi do osi: `miesiac` (DATE), `produkt` (tekst),
   `suma` (liczba, nie napis), ewentualnie `udzial_proc`. Kolumny nazwane po polsku, bez spacji.
3. **Szereg czasowy z zerami** (`scripts/szereg-czasowy.sql`): wykres słupkowy bez miesięcy bez sprzedaży
   kłamie o ciągłości.
4. **Sumy rzutowane** (`::BIGINT`, `::DECIMAL(18,2)`): w JSON i CSV czytanych przez bibliotekę wykresów
   napis `"12000"` zepsuje oś.
5. **Kontrola przed wykresem**: suma słupków równa sumie całości; liczba kategorii mieści się w czytelnym
   wykresie (do ok. 12; resztę zbierz w „Inne”).

```sql
COPY (
    SELECT date_trunc('month', data)::DATE AS miesiac, produkt, sum(kwota)::DECIMAL(18,2) AS suma
    FROM 'sprzedaz.parquet' GROUP BY ALL ORDER BY 1, 2
) TO 'sprzedaz-miesieczna.csv' (HEADER);
```

## Przekazanie do programów raportowych

- **`observable`**: plik trafia do `src/data/` projektu (`FileAttachment("data/sprzedaz-miesieczna.csv").csv({typed: true})`),
  albo ładowarka danych (`src/data/*.csv.py`) wywołuje `duckdb` i wypisuje CSV na standardowe wyjście. Szablon
  projektu: `observable/scripts/nowy-projekt.sh`.
- **`evidence-nowy`**: plik CSV do `sources/<nazwa>/` z `connection.yaml` typu `csv`, albo baza `.duckdb`
  (źródło typu `duckdb`); strony piszą zapytania SQL do tych tabel. Po zmianie danych `npm run sources`.
  Format liczb po polsku (przecinek, spacja tysięcy) rozwiązuje `evidence-nowy/scripts/format-pl.py`, nie
  `duckdb`: w danych zostają liczby, formatowanie robi warstwa prezentacji.

Dane w pliku zostają liczbami; zamiana na napis z przecinkiem (`replace(x::VARCHAR, '.', ',')`) jest dopuszczalna
tylko w ostatnim kroku pliku CSV dla starszego programu, nigdy w danych do wykresu.

## Raport tekstowy

Sekcje raportu z analizy wg `SKILL.md` (wejście, odrzucone, zapytania, wynik, kontrole, założenia). Tabela
wyniku w Markdown z `duckdb -markdown`; przy kwotach `format('{:,.2f}', x)` i zamiana separatorów na polskie
wyłącznie w kolumnie do wyświetlenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/raport-i-wykres.md`
