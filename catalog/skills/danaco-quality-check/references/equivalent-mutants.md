---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/equivalent-mutants.md
temat: "Jak odróżnić mutanta równoważnego od brakującego testu, kiedy wolno wyciszyć mutanta i jak to uzasadnić"
---

# Mutanty równoważne

Kiedy czytać ten plik: gdy po dopisaniu testów został jeden lub dwa przeżyłe mutanty i nie umiesz podać wejścia,
które je zabija. Najpierw ustal, czy mutant jest naprawdę równoważny, bo model ma skłonność uznawać za
równoważny każdy mutant, którego zabicie wymaga wysiłku.

## Definicja

Mutant jest równoważny, gdy dla każdego możliwego wejścia (w dziedzinie, którą kod faktycznie obsługuje) kod ze
zmianą zwraca ten sam wynik i ma te same skutki uboczne co oryginał. Żaden test nie może go zabić, więc przeżycie
nie jest brakiem testu.

Mutant „trudny do zabicia” nie jest równoważny. Trudność oznacza zwykle, że trzeba zbudować nietypowe wejście,
atrapę zależności albo wymusić błąd systemu. To jest praca, nie wyjątek.

## Przykład zmierzony: granica, w której oba wyniki się zgadzają

Funkcja z tej paczki (Go, odsetki karne):

```go
func Odsetki(kwota float64, dni int) float64 {
	if dni <= 0 {
		return 0
	}
	stawka := 0.08
	if dni > 30 {
		stawka = 0.12
	}
	return math.Round(kwota*stawka*float64(dni)/365*100) / 100
}
```

Przy tabeli bez wiersza „1 dzień” (0, -3, 10, 30, 31, 365 dni) przeżywały obie zmiany w linii `if dni <= 0`; po dopisaniu
jednego dnia przeżyła jedna:

- `<=` na `<`: dla `dni == 0` oryginał zwraca 0 z gałęzi, mutant liczy wzór: `kwota * stawka * 0 / 365 = 0`. Dla
  `dni < 0` obie wersje zwracają 0. Zawsze ten sam wynik: równoważny.
- stała `0` na `1`: dla `dni == 1` oryginał zwraca 0, mutant liczy wzór, który daje dodatnią kwotę. Przypadek
  `{36500, 1, 8}` to zabija. Nie jest równoważny i zginął dzięki wierszowi „jeden dzień” w tabeli.

Obie zmiany stoją w tej samej linii. Drugi mutant zginął od przypadku, który dopisałem, bo szukałem wejścia o
różnym wyniku dla każdego z dwóch osobno; gdybym uznał całą linię za „granicę, więc równoważna”, zostawiłbym
prawdziwy brak testu.

## Cztery pytania

1. **Czy znajdę wejście o różnym wyniku?** Wypisz dla mutanta wejścia na granicy, pod nią i nad nią i policz oba wyniki
   na papierze. Jeśli któryś się różni, dopisz ten przypadek.
2. **Czy sprawdziłem doświadczalnie?** Zastosuj mutację w kopii pliku w `$TMPDIR` i porównaj wyniki obu wersji dla 20–30
   wejść granicznych. Brak różnicy na dobrze dobranych wejściach to mocniejszy dowód niż rozumowanie z głowy.
3. **Czy kod jest nadmiarowy?** Równoważny mutant często wskazuje zbędny warunek (`if not lista: return []` przed
   pętlą, która dla pustej listy zwraca to samo), nieosiągalną gałąź albo szczególny przypadek, który wzór już
   obsługuje. Usunięcie nadmiaru kończy problem bez znacznika.
4. **Czy to nie moja luka w wymaganiu?** Gdy dla `dni == 0` wynik „nie ma znaczenia”, może wymaganie milczy o tym
   przypadku. Wtedy test na `dni == 0` z jawną decyzją (0) dokumentuje ją, choć mutanta nie zabije.

## Typowe rodziny równoważności

| Rodzina | Przykład | Co zrobić |
|---|---|---|
| granica, w której wzór daje ten sam wynik | `if x <= 0: return 0` gdy wzór dla 0 też daje 0 | uprość albo opisz |
| wczesny powrót będący optymalizacją | `if not items: return []` przed pętlą | usuń wczesny powrót albo opisz |
| mnożnik lub dzielnik równy 1 albo składnik równy 0 | `x * 1`, `x + 0` | usuń zbędne działanie |
| kod defensywny po wyczerpującym warunku | `else: raise` po sprawdzeniu wszystkich wartości typu wyliczeniowego | nieosiągalne: usuń albo wymuś typem |
| kolejność niezależnych kroków | zamiana kolejności nie zmienia stanu końcowego | uprość albo opisz |
| stała tylko dla wydajności | rozmiar bufora, limit pamięci podręcznej, liczba prób | test wydajności, nie jednostkowy: opisz |
| komunikaty, logi | tekst błędu, wiersz logu | danaco-quality-check pomija je domyślnie; sprawdź komunikat asercją, jeśli jest częścią kontraktu |

## Jak wyciszyć, jeśli naprawdę trzeba

Komentarz na końcu linii z mutantem, z powodem w tej samej linii:

```python
if dni <= 0:  # quality-check: no-mutation - dla dni równego 0 wzór też daje 0
```

```go
if dni <= 0 { // quality-check: no-mutation - dla dni równego 0 wzór też daje 0
```

Reguły:

- Znacznik wycisza **wszystkie** mutanty w tej linii. W próbce z tej paczki ten sam znacznik na linii `if dni <= 0`
  zmienił wynik z 14/15 na 13/13, ukrywając razem z równoważnym także mutanta prawdziwego (stałą `0` na `1`). Dlatego
  najpierw zabij wszystkie prawdziwe mutanty linii testami, potem dopiero wyciszaj, a gdy linia jest złożona, rozdziel
  ją tak, żeby równoważna część miała własną linię.
- Powód w znaczniku jest obowiązkowy i konkretny („dla 0 wzór też daje 0”), nie „równoważny” ani „nieistotne”.
- Każdy znacznik trafia do raportu: plik, linia, powód.
- `bypass-check.py` zgłasza każdy dodany znacznik jako ustalenie do uzasadnienia; to zamierzone. Znacznik
  dodany bez uzasadnienia w raporcie jest obejściem miernika.
- Próg `mutation_score_min` zostaje 80%. Wyciszanie jest narzędziem dla jednostkowych przypadków, nie sposobem na
  podniesienie wyniku.

## Ile równoważnych jest „normalnie”

W próbkach z tej paczki: jeden na kilkanaście mutantów w kodzie z progami i stałymi (jeden na 15 w Go po
siedmiu przypadkach), zero w prostych funkcjach z jedną gałęzią (0 na 9 w `rabat_progowy` po czterech
przypadkach). Gdy równoważnych jest więcej niż co dziesiąty, kod ma nadmiar do uproszczenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/equivalent-mutants.md`
