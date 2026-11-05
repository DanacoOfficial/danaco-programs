---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/example-bulk-change.md
temat: "Rozpracowany przykład: codemod ast-grep sprawdzony kontrolą; jak wykryć zmienione miejsca, których żaden test nie wykonuje"
---

# Przykład: masowa zmiana narzędziem i dowód kontrolą

Kiedy czytać ten plik: przed każdą zmianą tej samej konstrukcji w trzech lub więcej miejscach (migracja API, zmiana
sygnatury, poprawka wzorca). Pokazuje zazębienie dwóch paczek: `ast-grep` wykonuje zmianę, `danaco-quality-check` mówi, które zmienione
miejsca są chronione testami.

## Zlecenie

„W module walidacji zastąp porównania `== None` porównaniami `is None` w całym kodzie.”

## Stan wyjściowy

Moduł `sklep/walidacja.py` z trzema funkcjami (`pusty_numer`, `stawka_domyslna`, `termin_lub_brak`), każda z jednym
`x == None`. Testy pokrywają dwie z trzech (nikt nie wywołuje `termin_lub_brak`). Wszystko zatwierdzone, `BAZA` zapamiętana.

## Krok 1: zmiana narzędziem, nie ręką

```
$ ast-grep run -l python -p '$X == None' -r '$X is None' -U sklep
Applied 3 changes
$ git diff --stat
 sklep/walidacja.py | 6 +++---
```

Trzy zmiany w 0,1 s, bez pominięć, bez zmian w komentarzach i napisach (tego nie obiecuje `sed`). W większym repozytorium ten
krok prowadzisz skryptami paczki `ast-grep` (`raport-wzorca.sh`, `refaktor-bezpieczny.sh` z kompilatorem w `-s`).

## Krok 2: pytanie, na które ast-grep nie odpowiada

Składnia jest poprawna, lint i testy zielone, a pytanie „czy zmienione miejsca są wykonywane przez testy” zostaje otwarte.
Kontrola mierzy dokładnie to, bo ocenia zmienione linie względem `BAZA`:

```
$ danaco-quality-check --quality
  OK    pytest: 2 testów, 0 nieudanych
  OK    ruff: zmienione pliki
  BLAD  pokrycie zmian: 66.7% (2/3 linii, próg 100.0%) - niepokryte: sklep/walidacja.py:14
  BLAD  mutacje zmian: 66.7% zabitych (2/3, próg 80.0%, 0.73 s, quality-check-ast)
    PRZEŻYŁ sklep/walidacja.py:14  zamiana is na is not - ŻADEN test nie wykonuje tej linii   | if termin is None:
WYNIK: BLAD (python:coverage, python:mutation)  [kod 1]
```

Z trzech zmienionych linii jedna (`termin_lub_brak`) nie jest chroniona żadnym testem. Gdyby reguła była za szeroka
(trafiała np. w obiekt, którego `==` jest przeciążone i `is None` znaczy co innego), tu błąd zostałby w kodzie bez śladu.

## Krok 3: test dla niechronionego miejsca

```python
def test_termin_lub_brak():
    assert walidacja.termin_lub_brak(None) == "brak terminu"
    assert walidacja.termin_lub_brak("2026-10-01") == "2026-10-01"
```

```
$ danaco-quality-check --quality
  OK    pokrycie zmian: 100.0% (3/3 linii, próg 100.0%)
  OK    mutacje zmian: 100.0% zabitych (3/3, próg 80.0%, 0.95 s, quality-check-ast)
WYNIK: OK  [kod 0]
```

Test ma dwa wejścia, bo mutant `is` na `is not` wymaga obu gałęzi: `None` i wartości, która `None` nie jest.

## Raport

```
Zmiana: 3 porównania == None -> is None (ast-grep, 3 trafienia przed, 0 po).
Kontrola (--base <BAZA>): testy dotknięte zmianą 3 z 5, pokrycie zmian 100%, mutanty 3/3.
Niechronione przed zmianą: termin_lub_brak (brak testu); dopisano test_termin_lub_brak.
```

## Dlaczego to wzorzec, nie ciekawostka

- Kompilator i lint odpowiadają, czy kod jest poprawny składniowo i typowo. Kontrola odpowiada, czy zachowanie, które
  zmieniłeś, ktokolwiek sprawdza.
- Im większa zmiana narzędziem, tym więcej miejsc bez testu. Zmiana w 478 miejscach, którą `ast-grep` potrafi zrobić w
  ułamku sekundy, jest dobra dokładnie tak, jak dobre jest pokrycie tych miejsc.
- Wynik `uncovered` nie oznacza, że zmiana jest błędna. Oznacza, że nie masz dowodu, że jest dobra. Dla niepokrytych
  miejsc napisz test albo wskaż w raporcie, że ich nie dowiodłeś.
- Jeśli niepokrytych miejsc jest zbyt wiele na test przed oddaniem (stary moduł bez testów), dziel: przetestuj te, które
  zmienia reguła, zostaw resztę kodu. Nie obniżaj progu.

## Wariant: reguła z poprawką w repozytorium z ruff

W repozytorium z `ruff` ten sam wzorzec zgłasza lint (`E711 Comparison to None should be cond is None`). Jeśli lint już
istnieje, użyj jego `--fix` zamiast własnej reguły: mniej narzędzi, to samo uzasadnienie. Kontrola uruchamia `ruff` na
zmienionych plikach, więc krok kontrolny jest identyczny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/example-bulk-change.md`
