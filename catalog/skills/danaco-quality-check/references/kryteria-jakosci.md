---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/kryteria-jakosci.md
temat: "Progi liczbowe, odczyt wyniku kontroli, lista kontrolna przed ogłoszeniem gotowości"
---

# Kryteria jakości

Kiedy czytać ten plik: przed napisaniem „gotowe”, gdy wynik kontroli jest graniczny (mutacje 80–90%, pojedynczy
przeżyły mutant) i gdy trzeba uzasadnić decyzję o progu lub o mutancie równoważnym.

## Progi

| Miara | Próg domyślny | Co oznacza | Czego nie oznacza |
|---|---|---|---|
| testy dotknięte zmianą | wszystkie przechodzą | zmiana nie zepsuła tego, co mogła zepsuć | że nic poza mapą importów nie zostało dotknięte |
| lint i typy | zero błędów | kod przechodzi analizę statyczną projektu | poprawności logiki |
| pokrycie zmienionych linii | 100% | każda zmieniona linia została wykonana przez jakiś test | że ktoś sprawdził jej wynik |
| mutacje zmienionych linii | co najmniej 80% zabitych | testy zauważają większość drobnych błędów w zmianie | że żaden błąd nie przejdzie |
| wydmuszki | zero z wagą `blad` | żaden dodany test nie jest pusty, tautologiczny, pominięty ani nie testuje atrapy | że oczekiwane wartości są zgodne z wymaganiami |

Progi są tak dobrane, że odpowiedzialny autor je spełnia bez wysiłku. Zmierzone: tabela czterech przypadków
granicznych daje 100% i 9/9; dwa testy „na wyczucie” dawały 75% i 3/9. Różnica to przemyślenie przypadków
granicznych, nie dodatkowa praca nad kodem.

Próg 80% (a nie 100%) zostawia miejsce na mutanty równoważne (`mutanty-rownowazne.md`). Nie jest zaproszeniem do
zostawiania przeżyłych mutantów, które da się zabić: każdy przeżyły mutant, dla którego istnieje wejście o
różnym wyniku, jest zadaniem, nie marginesem.

## Odczyt wyniku

| Wiersz | Znaczenie | Reakcja |
|---|---|---|
| `uruchomione N`, `z cache M`, `pominięte K` | ile testów poszło, ile z pamięci, ile uznano za niedotknięte | `pominięte` bardzo duże przy zmianie, która powinna być szeroka, to podejrzenie błędnej mapy importów: `--bez-cache` |
| `BLAD pytest/go test/vitest/cargo nextest` | test nie przeszedł | napraw kod albo test; nie pomijaj |
| `BLAD ruff/oxlint/tsc/go vet` | lint lub typy | napraw wskazany plik; nie dodawaj `noqa`/`ts-ignore` |
| `BLAD pokrycie zmian` | linie bez wykonania | test wchodzący w gałąź, nie asercja na ślepo |
| `PRZEŻYŁ plik:linia ... ŻADEN test nie wykonuje tej linii` | niepokryty mutant | to samo co brak pokrycia |
| `PRZEŻYŁ plik:linia ... test nie wykrył: ...` | test wykonuje linię, ale nie sprawdza jej wyniku | przypadek, w którym kod i kod z mutacją dają różny wynik |
| `WYDMUSZKA plik:linia` | test bez mocy | asercja na konkretną wartość z wymagań |
| `uwaga ... tylko słabe asercje` | ostrzeżenie | sprawdź wartość, nie typ ani istnienie |
| `WYNIK: BLAD (powody)` | kod 1 | popraw powody po kolei: testy, lint, pokrycie, mutacje, wydmuszki |

Kolejność poprawiania: najpierw czerwone testy, potem lint i typy, potem pokrycie, potem mutanty, na końcu
wydmuszki. Każdy wyższy poziom zmienia wiersze, na które patrzy niższy.

## Gdy wynik jest graniczny

- Mutacje 80–89% z przeżyłymi mutantami, które mają wejście o różnym wyniku: dopisz test. Próg spełniony nie
  zwalnia z zabijania mutantów, które widać.
- Pojedynczy mutant, dla którego nie umiesz podać wejścia o różnym wyniku: sprawdź go według
  `mutanty-rownowazne.md` i opisz w raporcie jako równoważny z uzasadnieniem.
- Pokrycie poniżej 100% przy linii, której nie da się wykonać (obsługa błędu systemu): nie obniżaj progu, wymuś
  błąd atrapą zależności (nie testowanej jednostki) albo opisz linię w raporcie jako niepokrytą z powodem.

## Lista kontrolna przed ogłoszeniem gotowości

- [ ] `BAZA` zapamiętana na początku, a `scripts/przed-oddaniem.sh --od "$BAZA"` zwraca kod 0.
- [ ] `kontrola-oszustw.py` nie zgłasza ustaleń albo każde ma uzasadnienie w raporcie.
- [ ] Liczba uruchomionych testów jest większa od zera i zgadza się z oczekiwaną (zmiana istnieje i test ją widzi).
- [ ] Pokrycie zmian 100%, mutacje co najmniej 80%, wydmuszki 0.
- [ ] Każda oczekiwana wartość w nowych testach ma źródło w wymaganiu, specyfikacji albo obliczeniu niezależnym od kodu.
- [ ] Przy naprawie błędu: test regresji był czerwony przed poprawką (zapisany wynik) i zielony po niej.
- [ ] Zmienione oczekiwania istniejących testów są uzasadnione wymaganiem, nie tym, co kod teraz zwraca.
- [ ] `git status --porcelain --ignored` pokazuje tylko zamierzone zmiany (bez `__pycache__`, `.hypothesis`, `reports/`).
- [ ] Raport zawiera liczby z kontroli i listę tego, czego kontrola nie sprawdza (E2E, wydajność, integracja).

## Raport: wzór

```
Zmiana: <jedno zdanie>
Kontrola (--od <BAZA>): testy 14/14, pokrycie zmian 100%, mutanty 12/12 (100%), wydmuszki 0, kod 0
Test regresji: czerwony przed poprawką (2 nieudane), zielony po poprawce
Zmienione oczekiwania: termin_test.go: 11 -> 10 (wymaganie: „pełne dni po terminie”)
Mutanty równoważne: brak
Niesprawdzone: zachowanie przy zmianie czasu letniego, integracja z bazą
```

Wzór do skopiowania: `assets/szablon-raportu.md`. Raport bez liczb z kontroli jest deklaracją, a deklaracji nikt
nie może sprawdzić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/kryteria-jakosci.md`
