---
skill: hypothesis
danaco-id: danaco-id-1026
program: hypothesis
plik: references/strategie.md
temat: "Strategie Hypothesis: wbudowane, composite, builds, text z polskim alfabetem, recursive i data"
---

# Strategie

## Kiedy czytać ten plik

Gdy dobierasz generator danych do właściwości, zbudowałeś filtr, który odrzuca prawie wszystko, albo dane są zbyt ogólne i nie trafiają w realne przypadki.

## Strategie wbudowane (Hypothesis 6.168.3)

`integers`, `floats`, `decimals`, `fractions`, `booleans`, `text`, `characters`, `binary`, `lists`, `sets`, `frozensets`, `tuples`, `dictionaries`, `fixed_dictionaries`, `sampled_from`, `just`, `none`, `one_of`, `dates`, `datetimes`, `times`, `timedeltas`, `timezones`, `uuids`, `emails`, `ip_addresses`, `from_regex`, `from_type`, `builds`, `recursive`, `deferred`, `composite`, `data`, `shared`, `permutations`, `randoms`, `functions`.

## Zakresy zamiast nieskończoności

- `st.integers(min_value=0, max_value=10**9)` dla kwot i ilości: nieograniczone liczby dają przypadki, które w domenie nie występują.
- `st.floats(allow_nan=False, allow_infinity=False)`, gdy NaN i nieskończoność nie są wejściem. Jeśli są, to osobna właściwość.
- `st.lists(..., min_size=1, max_size=20)`: małe listy szybciej się zmniejszają i testują.
- Okno wokół progu z kodu: `st.integers(min_value=progi - 1000, max_value=progi + 1000)` połączone `st.one_of` z szerokim zakresem. Losowanie z szerokiego zakresu prawie nigdy nie trafia w wąskie okno przy progu rabatu czy limitu.

## Tekst i polskie znaki

```python
ALFABET_PL = "aąbcćdeęfghijklłmnńoóprsśtuwyzźżAĄBCĆDEĘFGHIJKLŁMNŃOÓPRSŚTUWYZŹŻ -"
nazwy = st.text(alphabet=ALFABET_PL, min_size=1, max_size=40)
kody = st.from_regex(r"\d{2}-\d{3}", fullmatch=True)       # kod pocztowy
nipy = st.from_regex(r"[1-9]\d{9}", fullmatch=True)
```

`st.text()` bez alfabetu generuje cały Unicode (znaki łączące, kontrolne, surogaty): to dobre do właściwości „nie wybucha”, a złe do testu, który zakłada zwykły tekst. Kodowanie plików sprawdzaj z `st.text()`; logikę biznesową z alfabetem domenowym.

## Strategia złożona

```python
@st.composite
def zamowienia(draw):
    klient = draw(st.sampled_from(["A", "B", "C"]))
    pozycje = draw(st.lists(st.integers(min_value=1, max_value=100), min_size=1, max_size=10))
    rabat = draw(st.integers(min_value=0, max_value=min(30, len(pozycje) * 5)))
    return {"klient": klient, "pozycje": pozycje, "rabat": rabat}
```

Zależności między polami (rabat zależny od liczby pozycji) buduj wewnątrz `composite`, nie filtrem. Funkcja `draw` pobiera wartość z innej strategii, więc kolejne pobrania mogą zależeć od poprzednich.

## `builds` i `from_type`

`st.builds(Pozycja, nazwa=st.text(min_size=1), ilosc=st.integers(1, 100), cena_gr=st.integers(1, 10**7))` buduje obiekty klas i dataclass. `st.from_type(Klasa)` używa adnotacji typów (działa dla dataclass i klas z typowanym `__init__`); dla własnych ograniczeń użyj `builds` z jawnymi strategiami argumentów.

## Dane rekurencyjne i zależne od przebiegu

```python
json_wartosc = st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(max_size=10),
    lambda dzieci: st.lists(dzieci, max_size=3) | st.dictionaries(st.text(max_size=5), dzieci, max_size=3),
    max_leaves=20,
)
```

`st.data()` pozwala losować w trakcie testu: `@given(st.data())` i `dane.draw(st.integers())`; używaj, gdy wejście zależy od wyniku wcześniejszej części testu.

## Filtr, assume, map

- `assume(warunek)` i `strategia.filter(f)` odrzucają przykłady; odrzucone przykłady kosztują czas, a przy zbyt wielu test kończy się `FailedHealthCheck: filter_too_much`.
- Kiedy warunek odrzuca więcej niż połowę przykładów, zbuduj dane: `st.integers(0, 10**6).map(lambda k: k * 2 + 1)` zamiast `filter(lambda n: n % 2 == 1)`.
- Kolekcje unikalne: `st.lists(..., unique=True)` albo `st.sets`.

## Powtarzalność danych

`st.randoms()` i `st.random_module()` dają losowość sterowaną przez Hypothesis: nie używaj `random` ani `time` w teście bez zasiania, bo kontrprzykład przestaje być powtarzalny i test zgłosi `Flaky`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hypothesis` · danaco-id-1026 · plik `references/strategie.md`
