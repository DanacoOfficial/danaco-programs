---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/audyt-istniejacych-testow.md
temat: "Ocena testów istniejącego modułu albo cudzej gałęzi: migawka z modułem jako zmianą, przegląd gałęzi przed scaleniem, priorytety poprawek"
---

# Audyt istniejących testów

Kiedy czytać ten plik: gdy dostajesz moduł z testami i masz je ocenić lub rozbudować, gdy ktoś prosi o przegląd gałęzi
przed scaleniem oraz gdy zmieniasz kod, który wygląda na pokryty, a nie masz pewności, że testy cokolwiek wykrywają.

## Dlaczego zwykła kontrola tu nie wystarcza

Kontrola mutuje i mierzy tylko linie zmienione względem rewizji odniesienia. Moduł zatwierdzony dawno temu nie ma
zmian, więc `danaco-quality-check --jakosc` na czystym drzewie nie uruchomi niczego (`zmienione pliki 0`). Dwa sposoby:

| Sytuacja | Sposób |
|---|---|
| gałąź z nową pracą (twoja lub cudza) | `danaco-quality-check --przed-scaleniem` albo `--jakosc --od <punkt rozejścia>` |
| stary, zatwierdzony moduł | `scripts/audyt-modulu.sh KATALOG ŚCIEŻKA...` |

## Przegląd gałęzi

```
git switch gałąź-do-przeglądu
danaco-quality-check --przed-scaleniem
```

Wynik dotyczy wszystkich linii, które gałąź zmienia względem głównej (punkt rozejścia, nie jej wierzchołek). Gotowy
raport do komentarza w przeglądzie: `scripts/raport-zadania.py` z wynikiem `--json`. Dla przeglądu podaj:
które testy dodane w gałęzi są wydmuszkami, które zmienione linie nie są wykonane, które mutanty przeżyły i jakiego
przypadku brakuje. Zalecenie brzmi „dopisz test na wejście X, bo mutant Y przeżył”, a nie „dodaj więcej testów”.

## Stary moduł: migawka z modułem jako zmianą

`scripts/audyt-modulu.sh` robi kopię plików projektu (śledzonych i nowych, bez ignorowanych) w katalogu tymczasowym,
zakłada w niej repozytorium, w którym wskazane ścieżki są dla gita **nowe**, i uruchamia `danaco-quality-check --jakosc`. Oryginał
się nie zmienia, pamięć kontroli dla migawki jest usuwana na końcu.

```
scripts/audyt-modulu.sh . sklep tests
```

Podaj kod modułu **i** jego testy: wydmuszki są oceniane tylko w testach uznanych za dodane.

Zmierzone na projekcie próbnym (`rabaty.py` z jedną funkcją `cena_brutto` i jej jednym testem plus nowsza funkcja z pełną tabelą):

```
  OK    pokrycie zmian: 100.0% (6/6 linii, próg 100.0%)
  OK    mutacje zmian: 87.5% zabitych (14/16, próg 80.0%)
    PRZEŻYŁ sklep/rabaty.py:2  test nie wykrył: zamiana stałej 2 na 3 (1 testów przeszło)   | return round(netto * (1 + stawka), 2)
    PRZEŻYŁ sklep/rabaty.py:2  test nie wykrył: zamiana stałej 2 na 0 (1 testów przeszło)   | return round(netto * (1 + stawka), 2)
WYNIK: OK  [kod 0]
```

Wynik formalnie „OK” (87,5% ponad próg), a audyt znalazł realną lukę: stary test `cena_brutto(100, 0.23) == 123.0` nie sprawdza
zaokrąglenia, bo 123,0 ma zero miejsc po przecinku. To dokładnie ten rodzaj braku, którego pokrycie linii nie pokazuje.

## Jak czytać audyt

1. Najpierw wydmuszki (`WYDMUSZKA`): te testy nic nie sprawdzają, więc pokrycie przez nie jest iluzją.
2. Potem linie `niepokryte`: logika bez żadnego testu.
3. Potem przeżyłe mutanty pogrupowane według funkcji: funkcja z kilkoma przeżyłymi mutantami wymaga jednej tabeli
   przypadków, nie kilku osobnych testów.
4. Mutanty równoważne odseparuj (`mutanty-rownowazne.md`), zanim policzysz „dług testowy”.

## Priorytety poprawek

| Priorytet | Co | Dlaczego |
|---|---|---|
| 1 | funkcje z logiką pieniędzy, uprawnień, dat, zaokrągleń | błąd kosztuje najwięcej |
| 2 | gałęzie błędów i walidacja wejścia | testowane najrzadziej |
| 3 | przypadki graniczne w warunkach | najczęstsze źródło błędów off-by-one |
| 4 | gettery, proste mapowania | niski zysk, zostaw na koniec |

W raporcie z audytu podaj liczby przed i po: ile mutantów przeżywało, ile przeżywa po dopisaniu testów, ile testów dodano
i ile z nich to tabele.

## Granice

- Audyt mierzy testy względem kodu, nie kodu względem wymagań: jeśli wymaganie jest inne niż to, co kod robi, a test to
  powtarza, mutant zginie, a błąd zostanie.
- Przy dużych modułach (ponad 400 mutantów) kontrola próbkuje deterministycznie; dziel audyt na podkatalogi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/audyt-istniejacych-testow.md`
