---
skill: tezaurus
danaco-id: danaco-id-0458
program: tezaurus
plik: references/dobor-synonimow.md
temat: "Dobór synonimów w tekstach reklamowych i redakcyjnych: powtórzenia, rejestr, lematyzacja, odmiana zamiennika, potok automatyczny"
---

# Dobór synonimów w tekście

## Kiedy czytać ten plik

Czytaj go, gdy w tekście powtarza się to samo słowo, gdy szukasz zamiennika przymiotnika w haśle lub opisie, gdy automatyzujesz przegląd
powtórzeń w dłuższym tekście albo gdy ustalasz, jak wstawić zamiennik w odpowiedniej formie. Odczyt samego wyniku opisuje
`references/odczyt-wyniku.md`.

## Po co synonim

Synonim rozwiązuje trzy zadania: usuwa powtórzenie w sąsiednich zdaniach, zastępuje nadużywane słowo ("innowacyjny", "najlepszy") słowem o innym
odcieniu albo daje wariant do testu nagłówków. Nie służy do ukrywania pustego sloganu; puste słowo zamień na fakt lub liczbę
(patrz `copy-analiza`), a nie na jego synonim.

## Procedura dla jednego słowa

1. Ustal formę podstawową słowa (mianownik, bezokolicznik).
2. Wywołaj `tezaurus SŁOWO` albo `scripts/lista-synonimow.sh SŁOWO` (lista bez kwalifikatorów, posortowana).
3. Przejrzyj wszystkie grupy znaczeniowe i wybierz tę, która pasuje do sensu w zdaniu.
4. Odrzuć wpisy z kwalifikatorami rejestru, jeśli tekst jest firmowy.
5. Sprawdź, czy kandydat nie jest pojęciem węższym lub szerszym, które zmienia sens zdania.
6. Odmień zamiennik do formy ze zdania.
7. Przeczytaj zdanie na głos i sprawdź łączliwość z sąsiednimi wyrazami.

## Procedura dla tekstu z powtórzeniami

1. Znajdź powtarzające się słowa (lematyzacja każdego wystąpienia lemmatyzatorem Morfeusz lub spaCy ze skilla `python-tekst-pl`).
2. Dla każdego unikatowego lematu wywołaj `tezaurus --json LEMAT` albo `scripts/lista-synonimow.sh LEMAT`.
3. Wybierz zamiennik ręcznie lub heurystycznie z odpowiedniej grupy, uważając na rejestr stylistyczny.
4. Podmień słowo w tekście z zachowaniem oryginalnej odmiany (liczba, przypadek, rodzaj). Ten krok wymaga dodatkowej pracy, bo `tezaurus` zwraca formę
   podstawową synonimu, a nie odmienioną do kontekstu. Odmianę zapewnia `python-tekst-pl`, a łączliwość narzędzie `kolokacje` ze skilla `copy-slowo`.
5. Powtórz analizę (`copy-analiza`) i korektę (`copy-sprawdz`).

## Rejestr stylistyczny

Etykiety `(przestarz.)`, `(książk.)`, `(pot.)`, `(żart.)` i `(nadużyw.)` niosą istotną informację o pasowaniu do tonu tekstu. Automatyczna
podmiana na pierwszy z brzegu synonim bez sprawdzenia etykiety może wprowadzić do formalnego tekstu klienta ton potoczny, archaiczny albo
żartobliwy. Zasady:

- do tekstu firmowego bierz tylko słowa bez kwalifikatorów,
- pojęcia podrzędne traktuj jako inspirację do konkretu (zamiast "szybki" napisz, jak szybki: "w 25 sekund"),
- słowa potoczne zostaw dla tekstów w swobodnym tonie marki.

## Przykłady z tekstów reklamowych

| Powtarzane słowo | Zamienniki bez kwalifikatorów | Uwagi |
|---|---|---|
| innowacyjny | nowatorski, odkrywczy, oryginalny, pionierski | lepiej opisać, co nowego i co zyskuje czytelnik |
| nowoczesny | współczesny, dzisiejszy | `nowomodny` ma zabarwienie potoczne |
| szybki | prędki, śmigły, żwawy | pojęcia podrzędne (błyskawiczny) są węższe |
| dobry | solidny, rzetelny, porządny, trafny | wybierz grupę zgodną z sensem zdania |

Wynik zawsze sprawdź w kontekście zdania; tabela jest punktem wyjścia, a nie gotową podmianą.

## Granice tezaurusa

- Przyjmuje tylko formę podstawową i pojedyncze słowa; frazy wielowyrazowe nie są obsługiwane.
- Zwraca synonimy w formie podstawowej; odmiana należy do użytkownika.
- Nie zna kolokacji ani częstości; nie powie, który synonim jest naturalny w danym połączeniu.
- Nie rozstrzyga sensu; grupy znaczeniowe nie mają opisów (pole `znaczenie` to `-`).
- Dla synonimów z hierarchią znaczeń i definicjami użyj `python-tekst-pl` (Słowosieć 4.2), a dla rankowanych synonimów z częstością `synonimy` ze skilla
  `copy-slowo`.

## Kontrola jakości po podmianie

- [ ] Zamiennik pasuje do sensu zdania, a nie tylko do słowa.
- [ ] Rejestr zgodny z tonem marki.
- [ ] Zamiennik w poprawnej formie gramatycznej.
- [ ] Łączliwość z sąsiednimi wyrazami naturalna.
- [ ] Tekst po podmianach przeczytany na głos.
- [ ] `copy-sprawdz` nie zgłasza nowych błędów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tezaurus` · danaco-id-0458 · plik `references/dobor-synonimow.md`
