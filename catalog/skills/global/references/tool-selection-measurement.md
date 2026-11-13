---
skill: global
danaco-id: danaco-id-0717
program: global
plik: references/tool-selection-measurement.md
temat: "Dobór między rg, ast-grep, gtags, OpenGrok i indeksem semantycznym — pomiar na kodzie Pythona"
---

# Dobór narzędzia do szukania w kodzie — pomiar

Kiedy czytać ten plik: gdy trzeba wybrać między `rg`, `ast-grep`, `gtags`/`global`, OpenGrok i indeksem semantycznym (`scip`, LSP) albo policzyć, ile razy naprawdę użyto funkcji.

## Pomiar (sprawdzone 02.10.2026)

Materiał: biblioteka standardowa Pythona 3.13 z `site-packages` (1037 plików `.py`, 34 MB).
Pytanie: gdzie jest zdefiniowane `urlopen` i kto je wywołuje.

| Narzędzie | Przygotowanie | Zapytanie | Wynik |
|---|---|---|---|
| `rg -n '^\s*def urlopen\b'` | brak | 6 ms | 5 definicji (z `pip/_vendor`) — dokładne, bo wzorzec składni jest prosty |
| `rg -nw urlopen` | brak | ok. 10 ms | 43 wiersze: definicje, wywołania, importy, komentarze i docstringi razem (12 to komentarze i opisy) |
| `rg -n 'urlopen\('` | brak | ok. 10 ms | 25: wywołania, definicje i przykłady w tekstach |
| `ast-grep -p 'urlopen($$$A)'` oraz `-p '$O.urlopen($$$A)'` | brak | 88 ms | 2 + 13 = 15 prawdziwych wywołań (bez komentarzy i napisów); sam pierwszy wzorzec gubi wywołania przez atrybut (`self.urlopen(…)`, `urllib.request.urlopen(…)`) |
| `gtags` (`GTAGSLABEL=native-ctags`) i `global -x urlopen` | 0,3 s, indeks 3,7 MB | 1 ms | 5 definicji z numerami wierszy; odwołań (`-r`) dla Pythona prawie brak, bo Universal Ctags daje głównie definicje |
| OpenGrok | minuty, serwer Tomcat | ms przez REST | definicje, odwołania i pełny tekst, wiele projektów, przeglądarka WWW |
| `scip` i LSP | sekundy do minut | ms | odwołania semantyczne (odróżniają `urlopen` z różnych modułów) |

## Reguła wyboru

- Jedno pytanie o tekst — `rg` (bez indeksu, milisekundy).
- Pytanie o strukturę kodu (wywołania, definicje klas, wzorce do refaktoryzacji) — `ast-grep`; podawaj
  oba warianty wzorca: wywołanie bezpośrednie i przez atrybut.
- Wiele pytań o definicje w jednym repozytorium w ramach zadania, C, C++, Java i PHP z odwołaniami —
  `gtags` i `global` (indeks w ułamku sekundy, zapytania natychmiast).
- „Kto naprawdę wywołuje tę funkcję" w dużym projekcie z wieloma symbolami o tej samej nazwie —
  indeks semantyczny; `global` i `rg` nie odróżnią `urllib.request.urlopen` od `PoolManager.urlopen`.
- Wspólne wyszukiwanie dla zespołu, wiele repozytoriów, historia — OpenGrok (zadanie administracyjne).

## Jakość wyniku

Podawaj liczbę trafień i odróżniaj definicje od wywołań i od wzmianek w tekście. W raporcie „funkcja X
jest używana w N miejscach" licz `ast-grep` albo indeksem semantycznym, nie `rg -w`: w pomiarze
zawyżenie wyniosło 43 wobec 15.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `global` · danaco-id-0717 · plik `references/tool-selection-measurement.md`
