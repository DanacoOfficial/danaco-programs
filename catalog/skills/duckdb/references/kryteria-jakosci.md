---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/kryteria-jakosci.md
temat: "Po czym poznać wynik analizy dobry i słaby: progi, kontrole liczbowe, lista przed oddaniem"
---

# Kryteria jakości wyniku

## Kiedy czytać ten plik

Przed oddaniem tabeli, pliku wynikowego lub raportu z analizy. Wynik poprawny składniowo to nie wynik
poprawny: najgroźniejsze błędy w analizie plików nie wyrzucają wyjątku.

## Wynik dobry a słaby

| Cecha | Słaby | Dobry |
|---|---|---|
| Typy | wszystko `VARCHAR` albo zgadnięte | `DESCRIBE` sprawdzony, daty `DATE`, kwoty `DECIMAL(12,2)` |
| Liczność | „wyszło 6 wierszy” | wejście, odrzucone, wynik: `N = N_wynik + N_odrzucone` |
| Złączenie | `JOIN` bez kontroli | liczba wierszy i suma przed i po, klucz słownika unikalny |
| Daty | autodetekcja | `dateformat` jawny; zakres min/max w raporcie |
| Kwoty | `DOUBLE` w sumach pieniężnych | `DECIMAL(18,2)`; porównanie z sumą z systemu źródłowego |
| NULL | pominięte w milczeniu | liczba NULL w kolumnach użytych do filtra i grupowania |
| Szereg czasowy | tylko miesiące, w których coś było | kalendarz z zerami w miesiącach bez zdarzeń |
| Powtarzalność | zapytanie w pamięci powłoki | plik `.sql` i polecenie w raporcie |
| Wydajność | CSV czytany 10 razy | Parquet; `threads` i `memory_limit` ustawione |
| Wynik | przepisany z ekranu | `COPY` do pliku, ścieżka w raporcie |

## Progi liczbowe

- Różnica między sumą po grupach a sumą całości: **0** (dla `DECIMAL`), dla `DOUBLE` do 1e-6 względnie.
- Liczba wierszy po `JOIN` na kluczu głównym słownika: **dokładnie** równa liczbie wierszy faktów.
- Wiersze odrzucone przy wczytaniu: znane co do sztuki i wymienione w raporcie; powyżej 1% wejścia
  zatrzymaj się i zbadaj przyczynę, zanim policzysz cokolwiek.
- Wartości, które stały się NULL po czyszczeniu (`try_strptime`, `try_cast`): **0 niewyjaśnionych**.
- Zapytanie na pliku powyżej 1 GB trwające dłużej niż ok. 30 s: najpierw Parquet, potem diagnoza
  (`EXPLAIN ANALYZE`), dopiero potem dokładanie zasobów.

## Lista kontrolna przed oddaniem

1. `DESCRIBE` po wczytaniu pokazuje oczekiwane typy.
2. Wiersze: wejście, odrzucone, wynik — trzy liczby w raporcie.
3. Po każdym `JOIN` liczność i suma porównane z poprzednim etapem.
4. Suma kontrolna zgodna z niezależnym źródłem albo napisane, że takiego nie ma.
5. Zakres dat (min, max) i liczba okresów bez danych w raporcie.
6. Zapytanie jest w pliku `.sql`, wynik w pliku, kod wyjścia sprawdzony.
7. Dane wejściowe nie zostały nadpisane; pliki robocze usunięte.
8. Wykres lub tabela dla człowieka wygenerowane z tego samego pliku wynikowego, nie przepisane.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/kryteria-jakosci.md`
