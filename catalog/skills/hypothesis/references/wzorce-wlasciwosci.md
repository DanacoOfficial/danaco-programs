---
skill: hypothesis
danaco-id: danaco-id-1026
program: hypothesis
plik: references/wzorce-wlasciwosci.md
temat: "Wzorce właściwości: round-trip, niezmiennik, idempotentność, wyrocznia, metamorfizm i testy stanowe"
---

# Wzorce właściwości

## Kiedy czytać ten plik

Gdy wiesz, że chcesz test właściwościowy, ale nie wiesz, jaką właściwość napisać.

## Wzorce

| Wzorzec | Postać | Przykłady |
|---|---|---|
| round-trip | `parsuj(formatuj(x)) == x` | kwoty, daty, JSON, CSV, kodowanie |
| niezmiennik | wynik zawsze spełnia warunek | `0 <= rabat <= 7% kwoty`, długość po sortowaniu bez zmian |
| idempotentność | `f(f(x)) == f(x)` | normalizacja NIP, przycinanie spacji, sortowanie |
| wyrocznia | zgodność z prostą, wolną, pewną implementacją | nowa funkcja podatku wobec tabeli referencyjnej |
| metamorfizm | zmiana wejścia daje przewidywalną zmianę wyniku | większy koszyk nie kosztuje mniej |
| nie wybucha | dowolne wejście nie rzuca nieoczekiwanego wyjątku | parser danych od klienta |
| stan | sekwencja operacji nie łamie niezmiennika | magazyn, koszyk, kolejka, maszyna stanów |

## Błędy, które te wzorce znajdują (sprawdzone na serwerze)

- round-trip formatowania kwot: obcinanie ułamka w stronę zera gubi znak dla `-1` gr (kontrprzykład `gr=-1`);
- niezmiennik średniej: `min <= sum/len <= max` łamie się dla trzech równych floatów przez zaokrąglenie (np. `[174762.74503789603] * 3`);
- metamorfizm progowego rabatu: koszyk 995,23 zł kosztuje 995,23 zł, a 1000,00 zł kosztuje 950,00 zł — klient płaci mniej, kupując więcej; wymaga generatora skupionego w oknie przy progu;
- stan: `usun(n=1)` na pustym magazynie daje ujemną ilość.

## Jak wyprowadzić właściwość z wymagań

1. Wypisz zdania „zawsze”, „nigdy”, „nie więcej niż”, „odwracalne” z wymagań albo specyfikacji.
2. Dla każdego zdania wskaż funkcję i dane wejściowe, których dotyczy.
3. Zapisz asercję w terminach wyniku, nie sposobu obliczenia. Jeśli asercja kopiuje implementację, testujesz kod samym sobą.
4. Dla każdej właściwości dodaj dwa `@example` z granicą (0, -1, pusta lista, wartość na progu).

## Testy stanowe

`RuleBasedStateMachine` generuje sekwencje reguł (`@rule`) i po każdym kroku sprawdza `@invariant`. Używaj, gdy błąd ujawnia się dopiero po kilku operacjach. Parametry `stateful_step_count` (długość sekwencji, domyślnie 50) i `max_examples` ustaw w `TestKlasa.settings = settings(...)`. Warunki wstępne reguły: `@precondition`. Po porażce Hypothesis wypisuje najkrótszą sekwencję (`state.usun(n=1)`).

## Czego nie robić

- Nie testuj właściwości, która jest prawdziwa z definicji generatora.
- Nie używaj `assert srednia == sum(l) / len(l)` jako wyroczni dla funkcji `srednia`, która robi to samo.
- Nie łącz wielu niezależnych reguł w jednej funkcji testowej: pierwsza porażka zasłoni resztę.
- Floaty porównuj przez `math.isclose` albo licz w groszach i `Decimal`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hypothesis` · danaco-id-1026 · plik `references/wzorce-wlasciwosci.md`
