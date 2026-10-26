---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/dobor-narzedzia.md
temat: "Kiedy duckdb, a kiedy jq, mlr, qsv, sqlite3, psql lub python-dane: wybór narzędzia do danych tabelarycznych i JSON"
---

# Dobór narzędzia: duckdb, qsv, mlr, jq i pozostałe

## Kiedy czytać ten plik

Na początku zadania z danymi w plikach, gdy nie jest oczywiste, które narzędzie jest właściwe. Wybór zmienia
czas pracy i ryzyko błędu: zła decyzja to albo ciężka analiza na prostym podglądzie, albo ręczne łączenie
plików tam, gdzie wystarcza jedno zapytanie SQL.

## Tabela decyzyjna

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| Zliczenie wierszy, podgląd pierwszych, wybór kolumn, szybki filtr jednego CSV | `qsv` (`count`, `select`, `search`, `slice`) | start w ułamku sekundy, bez SQL |
| Statystyki kolumn CSV, wykrycie typów, walidacja układu pliku | `qsv` (`stats`, `schema`, `validate`) albo `SUMMARIZE` w `duckdb` | ten sam wynik; `qsv` w potoku, `duckdb` gdy zaraz liczysz dalej |
| Przekształcenie rekord po rekordzie w potoku (zmiana nazw, formatów, ciągów) | `mlr` | model strumieniowy bez SQL |
| JSON o zmiennej, głębokiej budowie; wybór pól z odpowiedzi API | `jq` | język do drzew; `duckdb` dopiero po spłaszczeniu |
| Agregacja, `GROUP BY`, okna, rankingi | **`duckdb`** | kolumnowy silnik; 19 razy szybciej niż pętla w Pythonie |
| Złączenie dwóch lub więcej plików (CSV, JSON, Parquet, XLSX) | **`duckdb`** | jedno zapytanie, kontrola liczności |
| Wiele plików z katalogu jako jedna tabela | **`duckdb`** | wzorzec `*.csv`, `union_by_name` |
| Polskie dane: CP1250, przecinek, `zł`, daty | **`duckdb`** | `encoding`, `decimal_separator`, `try_*` z rozliczeniem |
| Plik większy niż pamięć, wielokrotne zapytania | **`duckdb`** + Parquet | zrzut na dysk, czytanie tylko potrzebnych kolumn |
| Zapis do Parquet, XLSX | **`duckdb`** | `COPY` |
| Baza aplikacji z wieloma zapisami naraz | `psql` (PostgreSQL) | `duckdb` ma jednego pisarza |
| Plik bazy jednej aplikacji | `sqlite3` | natywna; `duckdb` czyta SQLite przez `ATTACH` |
| Wykresy, modele, testy statystyczne | `python-dane` / `Rscript` na wyniku z `duckdb` | specjalistyczne biblioteki |
| Raport jako strona z wykresami | `observable`, `evidence-nowy` | warstwa prezentacji |

## Zasady rozstrzygające

1. **Jedno przejście bez agregacji** (podgląd, filtr, wybór kolumn): `qsv` lub `mlr`. **Cokolwiek z agregacją,
   złączeniem albo oknem:** `duckdb`.
2. **Zagnieżdżone dane**: `jq` do wyciągnięcia tego, co potrzebne; gdy z JSON trzeba zrobić tabelę i ją
   policzyć, `read_json_auto` w `duckdb` zwykle wystarcza bez `jq`.
3. **Potok z kilku narzędzi tylko wtedy, gdy każde robi to, co robi najlepiej.** Typowy: `qsv` odrzuca
   wadliwy układ (`validate`), `duckdb` liczy, `mlr` formatuje wynik dla starszego odbiorcy.
4. **Gdy kończy się rozmiar, wygrywa Parquet i `duckdb`**: 3 mln wierszy to 0,45 s w `duckdb`, 8,5 s w
   `mlr`; 60 mln wierszy to 5,4 s na CSV i 0,37 s na Parquet.

## Przejścia między narzędziami

```bash
# qsv sprawdza układ, duckdb liczy
qsv validate eksport.csv && duckdb -markdown -c "SELECT miasto, sum(kwota) FROM 'eksport.csv' GROUP BY ALL"
# jq spłaszcza odpowiedź API, duckdb liczy
jq -c '.items[]' odpowiedz.json > pozycje.ndjson
duckdb -markdown -c "SELECT status, count(*) FROM read_json('pozycje.ndjson') GROUP BY ALL"
# z duckdb do mlr: wynik CSV na standardowym wyjściu
duckdb -csv -c "SELECT * FROM 'wynik.parquet'" | mlr --icsv --ojson cat
```

Szczegóły narzędzi: skille `qsv`, `mlr`, `jq`, `sqlite3`, `python-dane`; nie powtarzaj ich opisów, odsyłaj do nich.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/dobor-narzedzia.md`
