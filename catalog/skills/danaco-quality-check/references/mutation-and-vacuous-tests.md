---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/mutation-and-vacuous-tests.md
temat: "Tryb jakości kontroli: pokrycie zmian, operatory mutacji, czytanie przeżyłych mutantów, wydmuszki i układ JSON"
---

# Pokrycie, mutacje i wydmuszki

Kiedy czytać ten plik: gdy `danaco-quality-check --quality` zgłasza niepokryte linie, przeżyłe mutanty albo
wydmuszki i trzeba dopisać właściwy test; gdy mutant wydaje się równoważny; gdy agent czyta
wynik `--json`.

## Pokrycie zmienionych linii

Liczone są tylko zmienione linie wykonywalne (początki instrukcji z kodem). Puste linie,
komentarze, docstringi, same nawiasy, `else:`, bloki `if TYPE_CHECKING:`,
`if __name__ == "__main__":` i instrukcje z `# pragma: no cover` nie wchodzą do mianownika.
Próg domyślny 100%: każdą zmienioną linię musi wykonać co najmniej jeden test. Pomiar:
Python — wtyczka kontroli z `sys.monitoring` (pokrycie per test); JS/TS — `vitest --coverage`
z dostawcą v8 kontroli; Go — `go test -coverprofile`; Rust — bez pomiaru pokrycia. Pokrycie to
warunek konieczny: linia wykonana przez test bez asercji jest „pokryta”, dlatego zaraz po nim
idą mutacje.

## Operatory mutacji

| Rodzaj | Python (AST) | JS/TS, Go (tokeny) | Co wykrywa zabicie |
|---|---|---|---|
| granica | `>`↔`>=`, `<`↔`<=` | to samo | test dokładnie na progu |
| negacja | `==`↔`!=`, `is`↔`is not`, `in`↔`not in` | `===`↔`!==`, `==`↔`!=` | test obu gałęzi |
| arytmetyka | `+`↔`-`, `*`↔`/`, `//`→`/`, `%`→`//`, `**`→`*`, przesunięcia, `+=`↔`-=` | `+`↔`-`, `*`↔`/`, `%`→`*` | dokładna wartość wyniku |
| logika | `and`↔`or`, usunięcie `not`, `-x`→`x` | `&&`↔`\|\|`, `??`→`\|\|`, usunięcie `!` | każdy człon warunku złożonego |
| stała | `n`→`n+1`, `n`→`0`, `x`→`x+1.0`, `True`↔`False` | liczby, `true`↔`false` | konkretne wartości |
| warunek | `if c:`→`if not (c):` | — | gałęzie `if` i `else` |
| zwrot | `return x`→`return None` | — | wartość zwracana |
| instrukcja | wywołanie-instrukcja → `pass` | — | efekt uboczny |
| pętla | `break`↔`continue` | — | przerwanie pętli |

Bez mutacji: wywołania logowania, f-napisy, docstringi, literały napisowe (włącza
`[quality] strings = true`), asercje w kodzie produkcyjnym, oczywiste równoważniki, linie
z `# pragma: no mutate` albo `# quality-check: no-mutation`. W JS/TS i Go operator jest mutowany tylko
między spacjami (styl prettier/gofmt), więc generyki, JSX i `=>` nie dają mutantów
nieskładniowych.

Uruchamianie: Python — każdy mutant uruchamia tylko testy, które wykonały jego linię, w osobnym
procesie z hakiem importu (nic nie trafia na dysk); JS/TS — `vitest related --bail=1` z wtyczką
vite podmieniającą źródło; Go — `go test -overlay`; Rust — `cargo-mutants --in-diff`. Limit
czasu mutanta: 4 × czas jego testów + 3 s, nie mniej niż 5 s; przekroczenie liczy się jako
zabity. Przed mutantami idzie próba zerowa — niezmieniony kod tą samą drogą musi przejść;
inaczej wynik byłby fałszywy i kontrola zgłasza błąd.

Statusy: `killed` i `timeout` — zabite; `survived` i `uncovered` — przeżyłe; `error` — poza
wynikiem (w Pythonie oblewa krok). Wynik = zabite / (zabite + przeżyłe + niepokryte), próg 80%,
limit 400 mutantów na przebieg (nadmiar próbkowany deterministycznie).

## Przeżyły mutant → test

```
PRZEŻYŁ <plik>:<linia>  test nie wykrył: <zmiana> (<n> testów przeszło)   | <treść linii>
PRZEŻYŁ <plik>:<linia>  <zmiana> - ŻADEN test nie wykonuje tej linii      | <treść linii>
```

Zapytaj: „dla jakiego wejścia obecny kod i kod z mutacją dają różny wynik?”. To wejście jest
przypadkiem testowym, a oczekiwana wartość pochodzi z wymagań, nie z wyniku funkcji.

| Przeżyły mutant | Brakujący test | Przykład |
|---|---|---|
| `zamiana >= na >` | wartość dokładnie na progu | `rabat(100) == 90.0` |
| `zamiana > na >=` | wartość na progu, która nie łapie się na warunek | `czy_duzy(1000) is False` |
| `zamiana stałej 100 na 101` / `na 0` | wartości tuż pod i nad progiem | `rabat(99.99) == 99.99` |
| `zamiana stałej 2 na 3` w `round(x, 2)` | wynik z więcej niż dwoma miejscami po przecinku | `rabat(123.45) == 111.11` |
| `zamiana + na -` | sprawdzenie wartości, nie typu | `assert wynik == 42` |
| `zamiana and na or` | jeden człon prawdziwy, drugi fałszywy | `dostep(admin=True, aktywny=False) is False` |
| `zwrot None zamiast …` | asercja na wartość zwracaną | `assert f(x) == …` |
| `usunięcie wywołania lista.append(x)` | sprawdzenie efektu ubocznego | `assert koszyk.pozycje == [x]` |
| `… ŻADEN test nie wykonuje tej linii` | test wchodzący w tę gałąź | wejście spełniające jej warunek |

Mutant równoważny (nie zmienia zachowania dla żadnego możliwego wejścia) oznacz komentarzem
`# quality-check: no-mutation — <uzasadnienie>` na końcu linii (`//` w JS/TS i Go). Najpierw sprawdź,
czy wejście na granicy naprawdę jest niemożliwe.

## Wydmuszki

Analizowane są tylko testy zmienione lub dodane w diffie. Waga `error` oblewa kontrolę.

| Kategoria | Waga | Wzorce | Naprawa |
|---|---|---|---|
| test bez asercji | error | brak `assert`, `pytest.raises`, `expect(`, `t.Error` itd. | asercja na konkretną wartość |
| asercja tautologiczna | error | `assert True`, `assert x == x`, `expect(true).toBe(true)` | porównanie z wartością z wymagań |
| assert na krotce | error | `assert (warunek, "komunikat")` | `assert warunek, "komunikat"` |
| mock testowanej jednostki | error | `patch` na funkcji, którą test sam wywołuje; `vi.mock("./x")` w `x.test.ts` | mockuj zależności, nie testowany kod |
| dodane pominięcie | error | `skip`, `skipif`, `xfail`, `it.only`, `t.Skip` w zmienionych liniach | napraw test albo kod |
| połykanie wyjątków | error | `try: … except Exception: pass` w teście | `pytest.raises(KonkretnyBlad)` |
| `expect(x)` bez dopasowania | error | `expect(wynik);` | dopisz `.toBe…` |
| hurtowe snapshoty | error | 5 i więcej zmienionych plików snapshotów naraz | przejrzyj każdy |
| tylko słabe asercje | warning | `assert x`, `is not None`, `isinstance` | sprawdź wartość |

Świadomy wyjątek (test dymny): `# quality-check: vacuous-test-ok — <powód>` w linii `def test_…`.

## Granice miernika

Wynik mutacyjny mówi, czy testy zauważają drobne zmiany w kodzie, i nic ponadto. Nie wykryje:

- testu-lustra, którego oczekiwana wartość wynika z tego samego wzoru co kod (`effective-tests.md`);
- błędu wymagania, który kod i test powtarzają zgodnie;
- błędów poza zmienionymi liniami (dlatego `--base "$BAZA"` obejmuje całe zadanie, a audyt starego modułu wymaga
  `scripts/module-audit.sh`);
- zachowań, których nie widać w testach jednostkowych: wyścigi, wydajność, integracja z zewnętrznym systemem, układ
  w przeglądarce;
- w Ruście wydmuszek (test bez asercji i `#[ignore]` przechodzą) oraz pokrycia linii;
- w JS/TS na tym serwerze: pomiaru mutacji i pokrycia (`languages.md`).

Mutant zakończony limitem czasu liczy się jako zabity, więc test z długim oczekiwaniem lub z pętlą aktywnego czekania
zawyża wynik. Testy ze `sleep` zastąp wstrzykniętym zegarem.

## Propozycje testów własności

`danaco-quality-check --quality --suggestions` uruchamia `hypothesis write` dla zmienionych funkcji czystych
i wypisuje ścieżkę szkicu w pamięci kontroli. To szkic: popraw strategie, dodaj własności
(idempotencja, odwracalność, monotoniczność) i przenieś do `tests/`.

## Układ `--json`

```json
{"version": "2.0", "directory": "/…", "base": "HEAD", "mode": "fast+quality", "changed_files": 2,
 "time_s": 1.9, "ok": false, "reasons": ["python:mutation"], "exit_code": 1,
 "languages": [{"language": "python",
   "steps": [{"name": "pytest", "ok": true, "description": "5 testów, 0 nieudanych", "log": ""}],
   "tests": {"total": 5, "run": 5, "cached": 0, "skipped": 0, "failed": []},
   "coverage": {"lines": 4, "covered": 4, "percent": 100.0, "threshold": 100.0, "uncovered": []},
   "mutation": {"tool": "quality-check-ast", "generated": 9, "killed": 9, "score": 100.0,
               "mutants": [{"file": "…", "line": 6, "change": "zamiana >= na >", "status": "survived"}]},
   "vacuous_tests": [], "suggestions": []}]}
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/mutation-and-vacuous-tests.md`
