---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do wyniku: kolejność kroków i decyzje na każdym etapie analizy plików"
---

# Przepływ pracy: od zlecenia do raportu

## Kiedy czytać ten plik

Na początku każdej analizy plików, zanim napiszesz pierwsze zapytanie. Model zwykle zaczyna od
`SELECT ... FROM 'plik.csv'` i od razu liczy; ten plik wymusza kolejność, która chroni przed cichymi
błędami (zgadnięty typ, zgubione wiersze, rozmnożony JOIN).

## Kolejność kroków

1. **Ustal pytanie i jednostkę wiersza.** Jedno zdanie: co ma być policzone i co oznacza wiersz
   wejścia (faktura, pozycja faktury, zdarzenie). Bez tego nie wiesz, czy `JOIN` rozmnaża wiersze.
2. **Obejrzyj plik, zanim go wczytasz.** `head -c 600 plik.csv`, `file plik.csv` (kodowanie), `wc -l`.
   Szukasz separatora, przecinka dziesiętnego, nagłówka, BOM, kodowania, wierszy podsumowań na dole.
3. **Profil.** `scripts/profil-pliku.sh plik.csv "<opcje>"` wypisuje liczbę wierszy, typy i statystyki.
   Podejrzane: kolumna liczbowa wykryta jako `VARCHAR`, `DATE` z zakresem poza oczekiwanym, `null_percentage`
   wyższy niż w opisie danych, `approx_unique` równe liczbie wierszy w kolumnie, która ma być słownikiem.
4. **Wczytaj jawnie.** Opcje `read_csv` zapisane w pliku `.sql`, nie w pamięci. Dane brudne: wczytaj
   `all_varchar=true`, wyczyść funkcjami `try_*` i rozlicz (`references/polskie-dane.md`).
5. **Jeśli plik będzie czytany więcej niż raz albo ma ponad ok. 200 MB: Parquet.** Jedna konwersja,
   potem wszystkie zapytania na Parquet (`references/duze-dane.md`).
6. **Zapytanie w pliku `.sql`.** Każdy etap jako `WITH` z nazwą, która mówi, co zawiera; kontrola liczności
   między etapami (`references/analiza-i-poprawnosc.md`).
7. **Kontrola wyniku.** Suma po grupach równa sumie całości; wiersze wejścia = wyniku + odrzuconych;
   po każdym `JOIN` ta sama liczba wierszy co przed (albo świadomie inna). Kontrole to osobne zapytania,
   nie wrażenie.
8. **Zapis.** `COPY ... TO` (Parquet, CSV, XLSX), nie przepisywanie z ekranu. Wynik dla programu: `-json`
   z rzutowaniem sum; dla człowieka: tabela `-markdown` w raporcie, wykres przez `observable` albo
   `evidence-nowy` (`references/raport-i-wykres.md`).
9. **Raport.** Wejście (pliki, wiersze, kodowanie), odrzucone, zapytania, wynik, kontrole, założenia.

## Decyzje na rozwidleniach

| Pytanie | Jeśli tak | Jeśli nie |
|---|---|---|
| Plik wejściowy ma ponad 200 MB lub będzie czytany wiele razy? | Parquet i zapytania na nim | zapytanie wprost na pliku |
| Dane są polskie (średnik, przecinek, `dd.mm.rrrr`, CP1250)? | `references/polskie-dane.md` | autodetekcja plus `DESCRIBE` |
| Część wierszy może być zła? | `store_rejects` albo `all_varchar` i `try_*` z rozliczeniem | zwykły `read_csv` |
| Łączysz z plikiem, w którym klucz może się powtarzać? | policz `count(*) - count(DISTINCT klucz)` przed `JOIN` | `JOIN` bez kontroli jest dopuszczalny tylko dla klucza głównego |
| Wynik trafia do człowieka w Excelu? | `FORMAT xlsx` | CSV ze średnikiem tylko dla programów |
| Dane mieszczą się w 50 000 wierszy i zadanie to filtr? | `qsv` lub `mlr` mogą być prostsze (`references/dobor-narzedzia.md`) | `duckdb` |

## Czego nie robić

- Nie wczytuj pliku do Pythona (`csv`, `pandas`) do zliczenia czy złączenia: 5 mln wierszy to 8,75 s w pętli
  `csv.DictReader` wobec 0,45 s w `duckdb` (`references/duze-dane.md`).
- Nie ufaj autodetekcji dat i typów bez `DESCRIBE`.
- Nie zapisuj wyniku, którego nie rozliczyłeś z wejściem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/przeplyw-pracy.md`
