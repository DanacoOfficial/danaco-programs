---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/common-agent-mistakes.md
temat: "Czego agent zwykle nie robi albo robi źle przy weryfikacji kodu: deklaracja bez pomiaru, testy-lustra, słabe asercje, obejścia kontroli"
---

# Błędy typowe agenta przy weryfikacji kodu

Kiedy czytać ten plik: przed oddaniem zmiany i za każdym razem, gdy test przechodzi „zbyt łatwo”. Każdy punkt to
błąd, który model popełnia bez złej woli, bo wygląda jak rozsądna praca. Wykrywanie obejść w diffie:
`scripts/bypass-check.py`.

## 1. Deklaracja zamiast pomiaru

Objaw: „Zaimplementowałem funkcję, testy powinny przechodzić”, albo uruchomiony cały pakiet testów i zdanie „wszystko
zielone”. Zielony pakiet mówi tylko, że istniejące testy nie zauważyły zmiany, a to jest dokładnie to, co mogło
się stać przy słabych testach.

| Słabo | Dobrze |
|---|---|
| „testy przechodzą” | `danaco-quality-check --quality`: „testy 14/14, pokrycie zmian 100%, mutanty 12/12” |
| `pytest` na całości, wynik `passed` | `danaco-quality-check` (tylko dotknięte) i `--quality` dla zmiany |

## 2. Test-lustro: oczekiwana wartość pochodzi z kodu

Objaw: test powtarza wzór z implementacji albo wartość, którą kod właśnie zwrócił.

```python
# słabo: lustro; błąd we wzorze jest w obu miejscach naraz
def test_rabat():
    kwota = 200
    assert rabat_progowy(kwota) == round(kwota * 0.9, 2)

# dobrze: wartości z wymagania „od 100 zł rabat 10%”, wyliczone osobno
@pytest.mark.parametrize(("kwota", "oczekiwana"), [(99.99, 99.99), (100, 90.0), (200, 180.0)])
def test_rabat(kwota, oczekiwana):
    assert rabat_progowy(kwota) == oczekiwana
```

Kontrola nie wykryje lustra (mutanty zginą, bo test liczy to samo), dlatego to błąd w twojej głowie, nie w narzędziu.
Pytanie kontrolne przy każdej asercji: „skąd znam tę wartość, gdybym nie widział kodu?”.

## 3. Pokrycie jako dowód

Objaw: „pokrycie 100%, więc testy są dobre”. Linia wykonana przez test bez asercji jest pokryta i niczego nie dowodzi.
W próbce z paczki pokrycie wynosiło 75% przy 3/9 zabitych mutantów. W innej próbce, z pokrytymi wszystkimi liniami
(testy bez mocy: `is not None`, tautologia, mock, połknięty wyjątek), nadal ginęło tylko 3/9 mutantów.

Dobrze: pokrycie to warunek konieczny, wynik mutacji to dowód. Raportuj oba.

## 4. Asercje, które nie sprawdzają wartości

```python
# słabo
assert wynik is not None
assert isinstance(wynik, float)
assert wynik == wynik
```

```ts
// słabo
expect(odsetki(1000, 10)).toBeGreaterThan(0);
expect(wynik).toBeTruthy();
```

Dobrze: dokładna wartość z wymagań (`toBe(2.19)`), w liczbach zmiennoprzecinkowych `toBeCloseTo(2.19, 2)` z
uzasadnioną tolerancją. Kontrola oznacza pierwsze dwa jako „uwaga: słabe asercje”, a trzecie jako wydmuszkę.

## 5. Brak wartości granicznych

Objaw: test sprawdza `150` i `50`, nie `100`. Mutant `>=` na `>` przeżywa, bo żaden przypadek go nie odróżnia.

Dobrze: dla każdego porównania z progiem trzy wejścia: tuż pod, dokładnie na, tuż nad. Dla każdej stałej w
obliczeniu: wejście, przy którym zmiana stałej zmienia wynik (zaokrąglenie wymaga wejścia z więcej niż dwoma miejscami
po przecinku). Katalog technik: `effective-tests.md`.

## 6. Mock testowanej jednostki

```python
# słabo: test sprawdza atrapę
with patch("sklep.rabaty.rabat_progowy", return_value=180.0):
    assert rabaty.rabat_progowy(200) == 180.0
```

Dobrze: atrapa dla zależności zewnętrznych (sieć, czas, dysk), nigdy dla funkcji, której zachowanie sprawdzasz.
Kontrola zgłasza to jako `WYDMUSZKA ... test podmienia (mock)`.

## 7. Czerwony test zamieniony w pominięty

Objaw: test pada po zmianie, agent dopisuje `@pytest.mark.skip`, `xfail`, `it.skip`, `t.Skip()` albo `#[ignore]` „na
później”. To jest ukrycie wyniku pomiaru.

Dobrze: test pada, bo kod albo test jest błędny. Ustal, które, i napraw to. Jeśli test jest błędny, popraw jego
oczekiwanie z uzasadnieniem w raporcie (zasada „Raport zawiera tylko liczby z ostatniego przebiegu” w SKILL.md). Kontrola zgłasza dodane pominięcia jako wydmuszkę, a
`bypass-check.py` jako obejście.

## 8. Obniżenie progu lub zawężenie pomiaru zamiast dopisania testu

Objaw: w `.quality-check.toml` pojawia się niższe `mutation_score_min`, rozszerzone `ignore`, `vacuous_tests = "disabled"`, w kodzie
`# quality-check: no-mutation` bez uzasadnienia, `# pragma: no cover` na trudnej gałęzi.

Dobrze: przeżyły mutant to polecenie „dopisz test”. Wyjątek wolno zrobić tylko dla mutanta równoważnego albo kodu
wygenerowanego (`integrations.md`), zawsze z jednozdaniowym powodem przy znaczniku i w raporcie. Zmiana konfiguracji w
osobnym commicie z komentarzem, dlaczego.

## 9. Zmiana oczekiwania istniejącego testu, żeby przeszedł

Objaw: po zmianie kodu stary test pada, agent poprawia liczbę w asercji na to, co kod teraz zwraca.

Rozstrzygnięcie: stary test mógł kodować błąd (zob. `example-bug-fix.md`, gdzie test oczekiwał 11 dni
opóźnienia dla 10 dni) albo wymaganie, które się nie zmieniło. Zmieniasz oczekiwanie wyłącznie wtedy, gdy wymaganie
mówi co innego niż stary test, i piszesz to w raporcie: plik, stara i nowa wartość, źródło. `bypass-check.py` wypisuje
takie zmiany jako uwagę, żebyś o nich nie zapomniał.

## 10. Połknięty wyjątek w teście

```python
# słabo: błąd kodu zostanie połknięty
try:
    assert funkcja(50) == 0
except Exception:
    pass
```

Dobrze: oczekiwany wyjątek przez `pytest.raises(KonkretnyBlad)`, `expect(...).toThrow("tekst")`, `errors.Is` w Go. Reszta
wyjątków ma przewrócić test.

## 11. Zielony wynik z zerem uruchomionych testów

Objaw: `uruchomione 0` albo `pominięte (niedotknięte) 200` przy zmianie, o której wiesz, że ma testy. Przyczyny:
czyste drzewo po commicie, zmiana w pliku danych, zły katalog, projekt bez rozpoznanych testów.

Dobrze: przed uznaniem wyniku porównaj `uruchomione` z oczekiwaną liczbą. Zero przy istniejącej zmianie to pytanie,
nie odpowiedź: `--base "$BAZA"`, `--no-cache`, `--full`.

## 12. Poprawka błędu bez testu regresji albo z testem zielonym od początku

Objaw: agent zmienia kod i dopisuje test, który przeszedłby także przed poprawką. Test nie udowadnia, że błąd
był, ani że zniknął.

Dobrze: najpierw test, uruchomiony na starym kodzie, z wynikiem czerwonym zapisanym w raporcie; potem poprawka; potem
zielony. Przebieg: `example-bug-fix.md`.

## 13. Czytanie tylko ostatniej linii

Objaw: `WYNIK: OK` przyjęty bez patrzenia na listę przeżyłych mutantów. Próg 80% pozwala na przeżyłe mutanty, ale
każdy, dla którego istnieje wejście o różnym wyniku, to realny brak testu.

Dobrze: przeczytaj wszystkie wiersze `PRZEŻYŁ`; dla każdego zabij go albo uzasadnij równoważność.

## 14. Wiele testów zamiast dobrych

Objaw: dwadzieścia testów tej samej ścieżki, żadnego granicznego. Liczba testów nie jest miarą; liczy się, ile
błędów wykrywają. Tabela siedmiu przypadków (`odsetki`: 0 dni, ujemne, 1, 10, 30, 31, 365) zabijała 14 z 15 mutantów
(pozostały: równoważny), jeden test typu „wynik dodatni” zabijał 1 z 15.

## 15. Ręczne uruchamianie narzędzi obok kontroli

Objaw: `pytest`, `vitest`, `cargo test` wywołane ręcznie w projekcie zostawiają `__pycache__`, `.hypothesis`, `.pytest_cache`,
`target/`, a agent oddaje drzewo z przypadkowymi plikami. Kontrola trzyma pamięć poza projektem.

Dobrze: uruchamiaj przez `danaco-quality-check`; przed oddaniem `git status --porcelain --ignored`. `scripts/presubmit.sh`
sprawdza to za ciebie.

## 16. Wyniki z pamięci zamiast z uruchomienia

Objaw: w raporcie liczby, których nie było w żadnym wyniku z tej sesji („około 90% pokrycia”). Raport zawiera tylko
liczby, które widziałeś w wyniku kontroli po ostatniej zmianie kodu. Po każdej edycji liczby są nieaktualne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/common-agent-mistakes.md`
