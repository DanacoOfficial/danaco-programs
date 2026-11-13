---
name: hypothesis
description: "Hypothesis 6.168 to biblioteka Pythona do testów właściwościowych: zamiast kilku przykładów opisujesz regułę prawdziwą dla wszystkich danych, a Hypothesis generuje setki wejść, szuka kontrprzykładu i zmniejsza go do najprostszej postaci (shrinking). Sięgaj po ten skill, gdy testujesz parser, serializację, formatowanie kwot i dat, reguły biznesowe z progami, konwersje, struktury danych albo logikę z wieloma kombinacjami wejść, gdy chcesz znaleźć przypadki brzegowe, których nie wymyślisz, gdy pada @given, strategies, property-based testing, kontrprzykład, testy stanowe, a także gdy test przechodzi raz, a raz nie, lub zgłasza deadline i health check. Testy mutacyjne to mutmut, testy z OpenAPI to schemathesis."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1026
  program: hypothesis
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "6.168.3"
---

# hypothesis

Test przykładowy sprawdza to, co autor przewidział. Test właściwościowy opisuje regułę z wymagań („parsowanie odwraca formatowanie”, „więcej towaru nigdy nie kosztuje mniej”) i pozwala maszynie szukać wejścia, które ją łamie. Po porażce Hypothesis zmniejsza wejście do minimalnego kontrprzykładu i zapamiętuje go w bazie, więc kolejne uruchomienie sprawdza go najpierw.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| biblioteka | Hypothesis 6.168.3 w środowisku `narzedzia` (`/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python`, Python 3.13) |
| uruchomienie | `$P -m pytest -q`; w środowisku są pytest 9.1.1 i pytest-xdist |
| baza kontrprzykładów | `HYPOTHESIS_STORAGE_DIRECTORY` = `/danaco-nexus/danaco-cache/accounts/<konto>/xdg/hypothesis`, nie katalog projektu |
| polecenie `hypothesis` | nakładka `bin/hypothesis` uruchamia CLI ze środowiska `narzedzia` (6.168.3, ta sama wersja co biblioteka); `hypothesis write` (ghostwriter) działa — `black` jest w środowisku |
| dodatki | `hypothesis.extra.numpy` i `pytz` nie działają (brak numpy i pytz w środowisku) |

Zależności projektu muszą być w środowisku `narzedzia` albo w PYTHONPATH; projekt z własnym venv uruchamiaj jego `python -m pytest` (Hypothesis musi być w nim zainstalowany).

## Przepływ pracy

1. Wybierz właściwość z wymagań (`references/wzorce-wlasciwosci.md`): round-trip, niezmiennik, idempotentność, wyrocznia, metamorfizm, stan. Nie odtwarzaj implementacji w teście.
2. Dobierz strategię (`references/strategie.md`): zakres i alfabet zbliżone do realnych danych, okno wokół progów z kodu, polskie znaki w tekstach.
3. Napisz test `@given(...)`, dodaj `@example(...)` dla przypadków brzegowych znanych z góry (stają się zwykłymi testami przykładowymi).
4. Uruchom `scripts/uruchom-wlasciwosci.sh` z profilem `dev` (100 przykładów) i przeczytaj kontrprzykład. Kontrprzykład jest zwykle błędem kodu albo błędem założenia; rzadziej niedoprecyzowanym generatorem.
5. Po naprawie zapisz kontrprzykład jako `@example` i zostaw w teście. W CI użyj profilu `ci` (`derandomize=True`), na noc profilu `noc`.

## Przepisy

### Round-trip znajduje błąd i zmniejsza kontrprzykład

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
printf '[pytest]\n' > pytest.ini
cat > test_kwoty.py <<'EOF'
from hypothesis import given, settings, strategies as st


def formatuj(gr):
    zl, reszta = int(gr / 100), abs(gr) % 100
    return f"{zl},{reszta:02d} zł"


def parsuj(tekst):
    liczba, _ = tekst.split(" ")
    zl, reszta = liczba.split(",")
    return int(zl) * 100 + int(reszta)


@settings(derandomize=True)
@given(st.integers(min_value=-10**6, max_value=10**6))
def test_round_trip(gr):
    assert parsuj(formatuj(gr)) == gr
EOF
$P -m pytest -q test_kwoty.py > wynik.txt 2>&1 || true
grep -c "gr=-1," wynik.txt
grep -c "1 failed" wynik.txt
# oczekiwane: 1
# oczekiwane: 1
```

Formatter obcina ułamek w stronę zera, więc `-1` gr daje `0,01 zł` i znak ginie. Hypothesis zmniejszyła wejście z dowolnej liczby do `-1`.

### Błąd zmiennoprzecinkowy i powtarzalność w CI

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
printf '[pytest]\n' > pytest.ini
cp "$SKILL_DIR/assets/conftest.py" .
cat > test_srednia.py <<'EOF'
from hypothesis import given, strategies as st


@given(st.lists(st.floats(min_value=0, max_value=1e6), min_size=1))
def test_srednia_miedzy_min_a_max(liczby):
    assert min(liczby) <= sum(liczby) / len(liczby) <= max(liczby)
EOF
$P -m pytest -q test_srednia.py --hypothesis-profile=ci > ci1.txt 2>&1 || true
$P -m pytest -q test_srednia.py --hypothesis-profile=ci > ci2.txt 2>&1 || true
grep -c "reproduce_failure" ci1.txt
grep "liczby=\[" ci1.txt | head -1 > a.txt; grep "liczby=\[" ci2.txt | head -1 > b.txt; cmp a.txt b.txt && echo "ten sam kontrprzykład"
# oczekiwane: 1
# oczekiwane: ten sam kontrprzykład
```

Średnia trzech równych liczb może wyjść poza zakres `[min, max]` przez zaokrąglenie. Przy 100 przykładach domyślnego profilu ten błąd bywa nieznaleziony; profil `ci` ma 500 przykładów i `derandomize=True`, więc wynik nie zależy od losu. Kwoty licz w groszach (int) albo `Decimal`, a floaty porównuj przez `math.isclose`.

### Baza przykładów odtwarza porażkę bez szukania

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
printf '[pytest]\n' > pytest.ini
cat > test_baza.py <<'EOF'
from hypothesis import given, settings, strategies as st
from hypothesis.database import DirectoryBasedExampleDatabase


@settings(database=DirectoryBasedExampleDatabase(".hyp"), max_examples=300)
@given(st.integers(min_value=0, max_value=10**6))
def test_prog(n):
    assert n != 424242 and n < 900000
EOF
$P -m pytest -q test_baza.py > przebieg1.txt 2>&1 || true
$P -m pytest -q test_baza.py --hypothesis-show-statistics > przebieg2.txt 2>&1 || true
grep -c "n=900000" przebieg1.txt
grep -c "reuse phase" przebieg2.txt
# oczekiwane: 1
# oczekiwane: 1
```

Drugi przebieg zaczyna od faz „reuse”: sprawdza zapisany kontrprzykład i od razu go odtwarza. Bazę (`.hyp` lub katalog z `HYPOTHESIS_STORAGE_DIRECTORY`) dodaj do `.gitignore`; porażkę, którą chcesz zachować na stałe, zapisz jako `@example`.

### Test stanowy: sekwencja operacji łamie niezmiennik

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
printf '[pytest]\n' > pytest.ini
cat > test_magazyn.py <<'EOF'
from hypothesis import settings, strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule


class Magazyn:
    def __init__(self):
        self.ilosc = 0

    def dodaj(self, n):
        self.ilosc += n

    def usun(self, n):
        self.ilosc -= n


class MagazynMaszyna(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.magazyn = Magazyn()

    @rule(n=st.integers(min_value=1, max_value=10))
    def dodaj(self, n):
        self.magazyn.dodaj(n)

    @rule(n=st.integers(min_value=1, max_value=10))
    def usun(self, n):
        self.magazyn.usun(n)

    @invariant()
    def nieujemna(self):
        assert self.magazyn.ilosc >= 0


TestMagazyn = MagazynMaszyna.TestCase
TestMagazyn.settings = settings(derandomize=True, max_examples=200, stateful_step_count=20)
EOF
$P -m pytest -q test_magazyn.py > wynik.txt 2>&1 || true
grep -c "state.usun(n=1)" wynik.txt
grep -c "assert -1 >= 0" wynik.txt
# oczekiwane: 1
# oczekiwane: 1
```

Maszyna stanowa generuje sekwencje operacji i po każdej sprawdza niezmienniki; najkrótsza sekwencja łamiąca regułę to jedno `usun(n=1)` na pustym magazynie.

### Zbyt ostry filtr i limit czasu

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
printf '[pytest]\n' > pytest.ini
cat > test_filtr.py <<'EOF'
import time

from hypothesis import given, strategies as st


@given(st.integers().filter(lambda n: n % 1000003 == 7))
def test_zbyt_ostry_filtr(n):
    assert n % 1000003 == 7


@given(st.integers(min_value=0, max_value=10**6).map(lambda k: k * 1000003 + 7))
def test_konstrukcja_zamiast_filtra(n):
    assert n % 1000003 == 7


@given(st.integers())
def test_wolna_funkcja(n):
    time.sleep(0.3)
EOF
$P -m pytest -q test_filtr.py > wynik.txt 2>&1 || true
grep -c "FailedHealthCheck" wynik.txt | awk '{ print ($1 > 0) ? "filtr: kontrola zdrowia" : "brak" }'
grep -o "exceeds the deadline of 200.00ms" wynik.txt | head -1
grep -o "[0-9] failed" wynik.txt
# oczekiwane: filtr: kontrola zdrowia
# oczekiwane: exceeds the deadline of 200.00ms
# oczekiwane: 2 failed
```

Zamiast `filter` zbuduj wartość z założeniem (`map`, `flatmap`, `composite`): filtr odrzucający prawie wszystko kończy się `FailedHealthCheck`. Limit 200 ms na przykład to `deadline`; dla wolnego kodu ustaw `@settings(deadline=None)` świadomie, a nie dla wszystkich testów.

### Wzorzec testów i szkielet z sygnatury

```bash przepis
P=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
cp "$SKILL_DIR/assets/test_wzorzec.py" "$SKILL_DIR/assets/conftest.py" .
bash "$SKILL_DIR/scripts/uruchom-wlasciwosci.sh" . szybki 2>&1 | grep -E "[0-9]+ passed"
printf 'def zlicz(teksty: list[str], limit: int) -> int:\n    return len(teksty) + limit\n' > modul.py
python3 "$SKILL_DIR/scripts/propozycja-testu.py" modul.py zlicz | grep -c "@given(st.lists(st.text()), st.integers())"
# oczekiwane: 5 passed
# oczekiwane: 1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DeadlineExceeded` na wolnym kodzie | domyślny limit 200 ms na przykład | `@settings(deadline=None)` dla tego testu |
| `FailedHealthCheck: filter_too_much` | `filter` albo `assume` odrzuca prawie wszystko | zbuduj dane (`map`, `composite`) zamiast filtrować |
| `FailedHealthCheck: too_slow`, `data_too_large` | wolny albo nadmierny generator | mniejsze `max_size`, prostsze strategie |
| test przechodzi raz, raz nie | rzadki przypadek, losowość | więcej `max_examples`, `@example`, w CI `derandomize=True` |
| `Flaky: Hypothesis ... produces unreliable results` | test zależy od stanu zewnętrznego lub czasu | zerowy stan między przykładami, bez zegara i sieci |
| właściwość zawsze zielona, a błąd jest | generator nie trafia w wąskie okno przy progu | okno wokół stałych z kodu, `st.one_of` z przykładami granicznymi |
| kontrprzykład nieczytelny | wejście zbyt ogólne | węższa strategia, `@example` z rozpoznanym przypadkiem |
| katalog `.hypothesis` w projekcie | domyślna baza | `settings(database=...)` albo `HYPOTHESIS_STORAGE_DIRECTORY`, wpis w `.gitignore` |
| test z `hypothesis write` przechodzi, a błąd jest | ghostwriter daje fuzz bez asercji (sprawdza tylko brak wyjątku) | dopisz właściwość z wymagań i zawęź strategie (np. `st.floats()` daje `nan` i `inf`) |
| `PytestConfigWarning` o nieznanych opcjach | pytest.ini z katalogu nadrzędnego | własny `pytest.ini` w katalogu testów |

## Pliki paczki

- `references/strategie.md` — strategie wbudowane, composite, builds, text z polskim alfabetem, recursive, data; sięgnij, gdy dobierasz albo budujesz generator.
- `references/wzorce-wlasciwosci.md` — round-trip, niezmiennik, idempotentność, wyrocznia, metamorfizm, testy stanowe z przykładami błędów, które znajdują; sięgnij, gdy nie wiesz, jaką właściwość napisać.
- `references/ustawienia-i-diagnoza.md` — settings, profile, health checks, deadline, baza, seed, `reproduce_failure`, statystyki, ścieżka CI; sięgnij, gdy test jest niestabilny, wolny albo wpinasz go w potok.
- `scripts/uruchom-wlasciwosci.sh` — uruchomienie z profilem, statystykami i limitami serwera.
- `scripts/propozycja-testu.py` — szkielet testu z sygnatury funkcji z polskimi nazwami właściwości; `hypothesis write modul.funkcja` daje szkielet ghostwritera (fuzz, round-trip, idempotentność).
- `assets/test_wzorzec.py` — wzorcowy plik testów: round-trip, niezmiennik, wyrocznia, strategia złożona, `assume`.
- `assets/conftest.py` — profile `dev`, `szybki`, `ci`, `noc`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hypothesis` · danaco-id-1026 · plik `SKILL.md`
