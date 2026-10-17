---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/testy-ktore-lapia-bledy.md
temat: "Metoda pisania testów, które zabijają mutanty: źródło oczekiwanych wartości, wartości graniczne, tabele przypadków, własności, wzory w czterech językach"
---

# Testy, które łapią błędy

Kiedy czytać ten plik: gdy kontrola zgłasza przeżyłe mutanty, gdy piszesz testy do nowej funkcji i gdy zastanawiasz
się, jakie przypadki wybrać. Cel: każdy przeżyły mutant zamienić w konkretne wejście z konkretną wartością.

## Zasada: oczekiwana wartość pochodzi spoza kodu

Test jest użyteczny wtedy, gdy jego oczekiwana wartość powstała niezależnie od implementacji. Źródła, od
najlepszego: wymaganie z liczbą („od 100 zł rabat 10%”), dokument lub norma, obliczenie na kalkulatorze lub innym
narzędziu, wynik poprzedniej, sprawdzonej wersji (test charakteryzujący, nazwany tak). Źródło, którego nie wolno
używać: uruchomienie testowanej funkcji i wklejenie wyniku jako oczekiwanego.

Praktyka: przy każdej oczekiwanej wartości dopisz w głowie (albo w nazwie przypadku) skąd ją znasz. Jeśli nie potrafisz
wskazać źródła, ta asercja jest lustrem.

## Z przeżyłego mutanta do przypadku

Dla każdego `PRZEŻYŁ` zadaj pytanie: dla jakiego wejścia obecny kod i kod z tą zmianą dają różny wynik? Odpowiedź
jest przypadkiem testowym. Tabela odpowiedzi dla najczęstszych zmian:

| Przeżyły mutant | Wejście, które go zabija | Przykład (rabat od 100: 10%) |
|---|---|---|
| `>=` na `>` albo `>` na `>=` | dokładnie wartość progu | `rabat(100) == 90.0` |
| `<=` na `<` | dokładnie wartość progu z drugiej strony | `odsetki(x, 0) == 0` |
| stała `100` na `101` albo `0` | tuż pod progiem i na progu | `rabat(99.99) == 99.99`, `rabat(100) == 90.0` |
| stała `2` na `3` w `round(x, 2)` | wartość z więcej niż dwoma miejscami po przecinku | `rabat(123.45) == 111.11` |
| `+` na `-`, `*` na `/` | wartość, w której działanie ma wpływ (nie 0 i nie 1) | `brutto(100, 0.23) == 123.0` |
| `and` na `or` | jedna część prawdziwa, druga fałszywa | `dostep(admin=True, aktywny=False) is False` |
| `return x` na `None` | asercja na zwróconą wartość | `assert f(x) == 42` |
| usunięte wywołanie | asercja na skutek wywołania | `assert koszyk.pozycje == [x]` |
| `ŻADEN test nie wykonuje tej linii` | wejście spełniające warunek gałęzi | `rabat(500)` dla gałęzi „duży” |
| negacja warunku w `if` | oba wyniki: gałąź prawdziwa i fałszywa | po jednym przypadku na gałąź |

## Wartości graniczne: trzy punkty na każdy próg

Dla porównania `x >= P` przypadki `P - ε`, `P`, `P + ε`, gdzie `ε` jest najmniejszą sensowną jednostką dziedziny:
grosz dla pieniędzy (`99.99`), 1 dla liczb całkowitych, jeden dzień dla dat. Oprócz tego zawsze: zero, wartość
ujemna (jeśli typ na to pozwala), pusta lista lub pusty napis, wartość maksymalna sensowna w dziedzinie, `None`/`null`
(jeśli dopuszczalne). To pięć wierszy tabeli, które wykrywają większość błędów off-by-one.

Daty i czas: granice dnia (północ, 23:59:59), początek i koniec miesiąca, rok przestępny (29 lutego), zmiana czasu
(jeśli kod używa stref). Czas wstrzykuj parametrem, nie czytaj zegara w testowanej funkcji.

## Tabela przypadków zamiast wielu testów

Jedna funkcja, jedna tabela: nazwa przypadku, wejście, oczekiwany wynik. Błąd pokazuje nazwę przypadku, więc
diagnoza jest natychmiastowa, a dodanie przypadku to jeden wiersz. Gotowe szkielety w czterech językach:
`assets/wzorce-testow/`.

```python
@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [(0, 0), (99.99, 99.99), (100, 90.0), (123.45, 111.11)],
    ids=["zero", "tuz-pod-progiem", "na-progu", "zaokraglenie"],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana
```

```go
przypadki := []struct {
	nazwa      string
	kwota      float64
	dni        int
	oczekiwane float64
}{
	{"zero dni", 1000, 0, 0},
	{"granica 30 dni", 1000, 30, 6.58},
	{"stawka podwyzszona", 1000, 31, 10.19},
}
for _, p := range przypadki {
	t.Run(p.nazwa, func(t *testing.T) {
		if got := Odsetki(p.kwota, p.dni); got != p.oczekiwane {
			t.Fatalf("Odsetki(%v, %d) = %v, oczekiwano %v", p.kwota, p.dni, got, p.oczekiwane)
		}
	})
}
```

```ts
test.each([
  [1000, 0, 0],
  [1000, 30, 6.58],
  [1000, 31, 10.19],
])("odsetki(%d, %d) = %d", (kwota, dni, oczekiwane) => {
  expect(odsetki(kwota, dni)).toBe(oczekiwane);
});
```

```rust
for (kwota, dni, oczekiwane) in [(1000.0, 0, 0.0), (1000.0, 30, 6.58), (1000.0, 31, 10.19)] {
    assert_eq!(odsetki(kwota, dni), oczekiwane, "kwota {kwota}, dni {dni}");
}
```

## Warunki złożone

Dla `A and B` potrzebujesz trzech wejść: obie prawdziwe, tylko A, tylko B. Zamiana `and` na `or` przejdzie
niezauważona, jeśli testujesz tylko „obie prawdziwe” i „obie fałszywe”. Dla trzech członów tabela prawdy ma osiem
wierszy; test wszystkich ośmiu to osiem wierszy tabeli, nie ośmiu funkcji.

## Błędy i wyjątki

Ścieżka błędu jest częścią zachowania. Dla każdego `raise`, `return err`, `throw` jeden przypadek, który ją
uruchamia, z asercją na konkretny typ i komunikat lub kod: `pytest.raises(ValueError, match="kwota ujemna")`,
`expect(() => f(-1)).toThrow("kwota ujemna")`, `errors.Is(err, ErrKwotaUjemna)`. Nie łap `Exception`.

## Skutki uboczne

Gdy funkcja zmienia stan (dopisuje do listy, zapisuje plik, wywołuje zależność), mutant „usunięte wywołanie” przeżyje,
dopóki test nie sprawdzi stanu po wywołaniu. Asercja na stan, nie na to, że funkcja „się wykonała”. Zależności
zewnętrzne (sieć, czas, losowość) zastępuj atrapą na granicy modułu, nigdy testowaną jednostkę.

## Własności jako uzupełnienie, nie zamiennik

Testy własności (`hypothesis` w Pythonie; `danaco-quality-check --jakosc --propozycje` zapisuje szkic) sprawdzają zależności
prawdziwe dla wszystkich wejść: wynik nie przekracza wejścia, operacja odwrotna przywraca dane, kolejność
nie zmienia wyniku. Zmierzone na `rabat_progowy` z paczki: trzy własności (rabat nie zwiększa kwoty, nie przekracza
10%, poniżej progu brak rabatu) zabiły 6 z 9 mutantów. Nie zabiły `>=` na `>` ani zmiany stałej progu na 101, bo
losowa liczba rzadko trafia dokładnie w 100.

```python
@given(st.floats(min_value=0, max_value=1_000_000, allow_nan=False))
def test_rabat_nie_zwieksza_kwoty(kwota):
    assert rabaty.rabat_progowy(kwota) <= kwota
```

Wniosek: własności łapią błędy ogólne, przypadki graniczne łapią błędy w progach. Potrzebujesz obu. Szkic z
`--propozycje` zawiera `st.nothing()` zamiast strategii i nie ma asercji: to punkt wyjścia, który trzeba uzupełnić.

## Czego unikać w testach

- Zależności od kolejności i od zegara systemowego (test przechodzi tylko wieczorem).
- Asercji na wynik zaokrąglony w sposób zależny od implementacji, gdy wymaganie podaje inne zaokrąglenie.
  Pieniądze liczone zmiennoprzecinkowo to ryzyko błędu o grosz; dla kwot użyj typu dziesiętnego (`Decimal`,
  liczby całkowite w groszach) i testuj na nim.
- Testowania szczegółów prywatnych, które zmieniają się przy każdym refaktorze. Test sprawdza zachowanie widoczne
  z zewnątrz modułu.
- `sleep` w teście: mutant, który zapętla kod, jest liczony jako zabity przez limit czasu, więc test z długim
  oczekiwaniem zawyża wynik mutacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/testy-ktore-lapia-bledy.md`
