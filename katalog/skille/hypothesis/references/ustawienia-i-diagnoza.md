---
skill: hypothesis
danaco-id: danaco-id-1026
program: hypothesis
plik: references/ustawienia-i-diagnoza.md
temat: "Ustawienia Hypothesis, profile, health checks, deadline, baza przykładów, powtarzalność, statystyki i CI"
---

# Ustawienia i diagnoza

## Kiedy czytać ten plik

Gdy test jest niestabilny, wolny, zgłasza health check albo deadline, albo wpinasz testy właściwościowe w potok.

## Profile

`assets/conftest.py` rejestruje cztery profile: `dev` (100 przykładów), `szybki` (20, bez deadline), `ci` (500, `derandomize=True`, `print_blob=True`), `noc` (5000). Wybór: `--hypothesis-profile=ci` albo `HYPOTHESIS_PROFILE=ci`.

## Najczęściej używane ustawienia

| Ustawienie | Znaczenie |
|---|---|
| `max_examples` | liczba przykładów (domyślnie 100); rzadkie błędy wymagają setek i tysięcy |
| `deadline` | limit na przykład, domyślnie 200 ms; `None` wyłącza |
| `derandomize` | ten sam zestaw przykładów przy każdym uruchomieniu (CI); wyłącza zapis do bazy |
| `database` | miejsce zapisu kontrprzykładów; `DirectoryBasedExampleDatabase(".hyp")` albo `None` |
| `suppress_health_check` | świadome wyłączenie kontroli (`HealthCheck.too_slow`, `filter_too_much`, `data_too_large`) |
| `print_blob` | wypisuje blob do `@reproduce_failure` |
| `phases` | które fazy działają: `explicit`, `reuse`, `generate`, `target`, `shrink` |
| `stateful_step_count` | długość sekwencji w teście stanowym |
| `verbosity` | `Verbosity.verbose` pokazuje wszystkie przykłady |

Zasada: wyłączaj kontrolę lokalnie, w teście, który tego wymaga, z komentarzem „dlaczego”, a nie globalnie dla całego projektu.

## Health checks

- `filter_too_much`: strategia odrzuca prawie wszystko; zbuduj dane (`map`, `composite`).
- `too_slow`: generowanie jest wolne; uprość strategie, zmniejsz rozmiary.
- `data_too_large`: za duże wejścia; ustaw `max_size`.
- `function_scoped_fixture`: fixture pytest ma zasięg funkcji, a przykładów jest wiele; zmień zasięg albo przenieś przygotowanie do testu.

## Powtarzalność porażki

- Dopóki kontrprzykład jest w bazie, kolejne uruchomienie sprawdza go w fazie `reuse` (sprawdzone: 0 passing, 1 failing w `reuse phase`).
- `@reproduce_failure('6.168.3', b'...')` odtwarza dokładny przypadek; blob wypisuje komunikat porażki (wersja musi się zgadzać).
- `--hypothesis-seed=N` ustala ziarno przebiegu.
- Po naprawie zamień kontrprzykład na `@example(...)`, żeby stał się testem regresji niezależnym od bazy.

## Statystyki i diagnoza

`--hypothesis-show-statistics` pokazuje fazy (generate, shrink, reuse), liczbę przykładów poprawnych, nieudanych i odrzuconych oraz czas. Duża liczba `invalid` oznacza zbyt dużo `assume` lub filtrów. `event("nazwa")` i `target(wartość)` w teście pokazują rozkład wejść i kierują wyszukiwanie ku wartościom granicznym.

## Flaky

`Flaky` oznacza, że test zachowuje się różnie dla tego samego wejścia: stan współdzielony między przykładami, zegar, sieć, `random` bez ziarna, kolejność zbiorów. Napraw źródło niedeterminizmu; zwiększanie `max_examples` nie pomoże.

## CI i serwer

- Profil `ci`: `derandomize=True`, `deadline=None` (maszyny CI bywają wolne), `print_blob=True`; błąd w CI jest powtarzalny lokalnie.
- Długie przebiegi (`noc`) uruchamiaj z `nice -n 10`, `timeout` i `-n` najwyżej 4; zapisuj bazę kontrprzykładów w trwałym katalogu.
- Własny `pytest.ini` w katalogu testów (albo `pyproject.toml`): pytest bierze konfigurację z najbliższego katalogu nadrzędnego i ostrzega o opcjach, których środowisko nie zna.
- Wersje: biblioteka w środowisku `narzedzia` to 6.168.3, a polecenie `hypothesis` pochodzi z systemowego Pythona (6.151.5): blob `reproduce_failure` z jednej wersji nie zadziała w drugiej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hypothesis` · danaco-id-1026 · plik `references/ustawienia-i-diagnoza.md`
