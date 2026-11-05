---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/example-new-feature.md
temat: "Rozpracowany przykład: nowa funkcja z pierwszą próbą testów, listą zadań z kontroli i tabelą przypadków; wariant TypeScript"
---

# Przykład: nowa funkcja od słabych testów do 9/9

Kiedy czytać ten plik: przed pierwszą nową funkcją w zleceniu, żeby zobaczyć, jak wygląda pełna pętla, i gdy
chcesz porównać własną pracę z wzorcem. Projekt z przykładu: `scripts/sample-project.sh KATALOG weak` (wariant
`good` zawiera końcowy stan).

## Zlecenie

„Dodaj `rabat_progowy(kwota)`: od 100 zł włącznie rabat 10%, wynik zaokrąglony do groszy; poniżej 100 zł bez rabatu.”

## Pierwsza próba (to, co model zwykle pisze)

```python
def rabat_progowy(kwota):
    if kwota >= 100:
        return round(kwota * 0.9, 2)
    return kwota
```

```python
def test_rabat_progowy_dziala():
    rabaty.rabat_progowy(150)

def test_rabat_duzy():
    assert rabaty.rabat_progowy(200) == 180.0
```

`pytest` jest zielony, wydaje się, że jest „gotowe”. Pierwsze uruchomienie kontroli:

```
$ danaco-quality-check --quality
  OK    pytest: 3 testów, 0 nieudanych
  BLAD  pokrycie zmian: 75.0% (3/4 linii, próg 100.0%) - niepokryte: sklep/rabaty.py:8
  BLAD  mutacje zmian: 33.3% zabitych (3/9, próg 80.0%, 0.56 s, quality-check-ast)
    PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana >= na > (2 testów przeszło)
    PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana stałej 100 na 101 (2 testów przeszło)
    PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana stałej 100 na 0 (2 testów przeszło)
    PRZEŻYŁ sklep/rabaty.py:7  test nie wykrył: zamiana stałej 2 na 3 (2 testów przeszło)
    PRZEŻYŁ sklep/rabaty.py:7  test nie wykrył: zamiana stałej 2 na 0 (2 testów przeszło)
    PRZEŻYŁ sklep/rabaty.py:8  zwrot None zamiast `kwota` - ŻADEN test nie wykonuje tej linii
  WYDMUSZKA tests/test_rabat_progowy.py:4 test_rabat_progowy_dziala - test bez asercji
WYNIK: BLAD (python:coverage, python:mutation, python:vacuous_tests)  [kod 1]
```

`scripts/task-report.py` zamienia to na zadania:

```
[python] DOPISZ test wchodzący w linie: sklep/rabaty.py:8
[python] DOPISZ sklep/rabaty.py:6 przeżyły (zamiana >= na >; zamiana stałej 100 na 101; ...): przypadek dokładnie na progu oraz tuż pod i tuż nad nim | ...
[python] DOPISZ sklep/rabaty.py:7 przeżyły (zamiana stałej 2 na 3; zamiana stałej 2 na 0): wejście po obu stronach stałej i ...
[python] NAPRAW tests/test_rabat_progowy.py:4 test_rabat_progowy_dziala: test bez asercji
```

## Rozumowanie: z każdego wiersza przypadek

| Wiersz kontroli | Pytanie „jakie wejście rozróżnia kod od mutanta” | Przypadek | Wartość oczekiwana i jej źródło |
|---|---|---|---|
| `>=` na `>` | kwota dokładnie równa progowi | `100` | `90.0`: wymaganie „od 100 włącznie, 10%” |
| stała `100` na `101` | ta sama kwota: przy progu 101 nie dostałaby rabatu | `100` | `90.0` |
| stała `100` na `0` | kwota poniżej progu: przy progu 0 dostałaby rabat | `99.99` | `99.99`: poniżej progu bez rabatu |
| stała `2` na `3` albo `0` | wynik z więcej niż dwoma miejscami po przecinku | `123.45` | `111.11`: 123,45 × 0,9 = 111,105, do groszy |
| `return kwota` bez testu | wejście z gałęzi „poniżej progu” | `99.99`, `0` | te same wartości, bez rabatu |
| `WYDMUSZKA` | test bez asercji | usuń `test_rabat_progowy_dziala` | zastąpiony tabelą |

Wartości oczekiwane liczę na kalkulatorze z wymagania, nie uruchamiając funkcji. Gdybym je odczytał z działania kodu,
błąd we wzorze ukryłby się po obu stronach asercji.

## Druga wersja testów

```python
@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [(0, 0), (99.99, 99.99), (100, 90.0), (123.45, 111.11)],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana
```

```
$ danaco-quality-check --quality
  OK    pytest: 5 testów, 0 nieudanych
  OK    pokrycie zmian: 100.0% (4/4 linii, próg 100.0%)
  OK    mutacje zmian: 100.0% zabitych (9/9, próg 80.0%, 0.73 s, quality-check-ast)
WYNIK: OK  [kod 0]
```

Cztery przypadki zamiast jednego zabiły wszystkie 9 mutantów. Koszt: kilka minut przemyślenia wejść, nie więcej testów.

## Uwaga o pieniądzach

Wynik `111.11` w tabeli pasuje do wymagania „do groszy”, ale `round()` na liczbach zmiennoprzecinkowych potrafi zaokrąglić
inaczej niż oczekuje księgowość (`111.105` nie ma dokładnej reprezentacji). W kodzie operującym na kwotach użyj
liczb całkowitych w groszach albo `Decimal`, a przypadek `x.xx5` dodaj do tabeli jako osobny wiersz z wartością z zasad
zaokrąglania przyjętych w projekcie. Kontrola nie wykryje błędu wymagania; wykryje, że żaden test go nie dotyka.

## Wariant TypeScript (tryb szybki)

Ten sam przebieg dla `odsetki(kwota, dni)` w TypeScript, projekt: `scripts/sample-project.sh KATALOG good ts`.
Tryb szybki sprawdza testy, `oxlint` i `tsc` w kilka sekund:

```
$ kontrola
[js] testy: 8 w projekcie | uruchomione 8 (2 plików) | z cache 0 | pominięte (niedotknięte) 0 | 1.73 s
  OK    vitest: 8 testów, 0 nieudanych (related)
  OK    oxlint:
  OK    tsc:
WYNIK: OK  [kod 0]
```

Pomiar mocy testów (`--quality`) działa w JS/TS tak samo jak w Pythonie (pokrycie, mutacje, wydmuszki). Zasady wyboru przypadków są takie same jak w Pythonie: `test.each`
z tabelą trzech punktów na próg (`assets/test-patterns/table.test.ts`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/example-new-feature.md`
