---
skill: python-jakosc
danaco-id: danaco-id-0838
program: python-jakosc
plik: references/kontrola-jakosci.md
temat: "Kolejność narzędzi jakości Pythona w CI i dobór progów dla istniejącego projektu"
---

# Kontrola jakości Pythona

## Kiedy czytać ten plik

Czytaj, gdy układasz w CI albo w haku kolejność narzędzi jakości kodu Pythona albo przyjmujesz
istniejący projekt i trzeba ustalić progi, które da się spełnić.

## Kolejność od najtańszego

1. `ruff check` i `ruff format --check` — ułamek sekundy, lint i styl.
2. `vulture --min-confidence 80` — martwy kod, sekundy.
3. `sqlfluff lint` — gdy projekt ma pliki `.sql`; ustaw `large_file_skip_byte_limit = 0`.
4. `lizard -C 15 -w` na zmienionych plikach — złożoność.
5. `lint-imports` — kontrakty warstw; wymaga poprawnego `.importlinter`.
6. typy: `mypy` albo `basedpyright`.
7. testy z pokryciem (`pytest --cov`, `coverage xml`), potem `diff-cover coverage.xml
   --compare-branch=main` — pokrycie tylko zmienionych wierszy.
8. `mutmut` — uruchamia testy raz na każdego mutanta; w dużym projekcie nocą, nie przy każdym PR.
9. `schemathesis` — wymaga działającego API, po wdrożeniu na środowisko testowe.

Pierwszy błąd przerywa kontrolę; tańsze kroki dają szybszą informację zwrotną.

## Progi dla istniejącego projektu

- Zmierz stan: `lizard . | tail -3` (średnie CCN, `Fun Rt`, `nloc Rt`), `vulture .` (liczba
  ustaleń), `python-jakosc raport-jakosci.py --ccn 15 src`.
- Kontrola obowiązuje nowe i zmienione pliki; dla całości dopuść obecny stan (`lizard -i N`, biała
  lista vulture) i obniżaj go z każdym wydaniem.
- Progi złożoności: CCN do 10 dobrze, 11–15 obserwuj, powyżej 15 dziel, powyżej 30 priorytet.
- Pokrycie zmian (`diff-cover --fail-under 80`) jest realistyczne od pierwszego dnia, pokrycie całości
  — nie.

## Granice środowiska

`python-jakosc` jest środowiskiem analizy, nie uruchamiania aplikacji. Testy API klienta kieruj na
działającą instancję uruchomioną w jej własnym środowisku; kod projektu dołączaj przez `PYTHONPATH`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-jakosc` · danaco-id-0838 · plik `references/kontrola-jakosci.md`
