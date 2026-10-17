---
name: dmypy
description: "Uruchamia mypy 2.3.1 jako demona, który trzyma stan analizy w pamięci: pierwsze sprawdzenie trwa jak zwykłe mypy, każde kolejne tego samego projektu ok. 10 razy krócej (0,12 s zamiast 1,3 s). Daje też podpowiedź sygnatury funkcji bez adnotacji (suggest), miejsca wywołań (suggest --callsites) i typ wyrażenia w miejscu pliku (inspect). Używaj zawsze, gdy typy Pythona są sprawdzane wielokrotnie w pętli „popraw–sprawdź”, gdy pada „mypy jest za wolne”, „szybkie ponowne sprawdzenie typów”, „zaproponuj adnotacje dla tej funkcji”, „jaki typ ma to wyrażenie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0693
  program: dmypy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.1"
---

# dmypy

Klient demona mypy. Ten sam silnik i te same flagi co `mypy`, ale stan analizy zostaje w procesie
w tle, więc po zmianie jednego pliku przeliczane są tylko zależne moduły.

## 1. Kiedy dmypy, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wiele sprawdzeń tego samego projektu w jednej sesji pracy | `dmypy run -- …` |
| jednorazowe sprawdzenie, kontrola w CI | `mypy` (demon się nie zwróci) |
| propozycja sygnatury dla nieotypowanej funkcji | `dmypy suggest` |
| typ wyrażenia w konkretnym miejscu pliku | `dmypy inspect` (z `--export-types`) |
| podpowiedzi typów w edytorze (LSP) | `basedpyright-langserver` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/dmypy` → `kod/python/srodowiska/narzedzia/bin/dmypy` |
| wersja | `dmypy 2.3.1` (ten sam pakiet co `mypy`) |
| plik stanu | `.dmypy.json` w katalogu bieżącym (inny: `--status-file`) |
| pamięć podręczna | `MYPY_CACHE_DIR` jak dla `mypy` |

Pomiar na dwóch plikach: pierwsze `dmypy run` 1,33 s (start demona), drugie 0,12 s.

## 3. Zasady pracy

1. Pracuj w katalogu głównym projektu — tam powstaje `.dmypy.json`, a demon czyta konfigurację mypy.
2. `run` startuje demona, gdy nie działa; `check` i `recheck` wymagają działającego demona
   (`No status file found`, kod 2). W skryptach `run`, w pętli ręcznej `recheck`.
3. Flagi mypy podawaj po `--`: `dmypy run -- --strict src/`. Zmiana flag albo konfiguracji wymaga
   `dmypy restart`, inaczej demon może oddać wynik dla starych ustawień.
4. Zawsze kończ `dmypy stop` (w skrypcie `trap 'dmypy stop' EXIT`). Demon zostaje w tle i zajmuje
   pamięć do końca sesji; każde konto i katalog ma osobny proces.
5. `inspect` wymaga uruchomienia demona z `--export-types` (`dmypy run --export-types -- …`).
6. Kody wyjścia jak w mypy: 0 brak błędów, 1 błędy typów, 2 błąd wywołania albo brak demona.

## 4. Przepisy

### Przepis 1: start, ponowne sprawdzenie, zatrzymanie

```bash przepis
trap 'dmypy stop > /dev/null 2>&1' EXIT
printf '[mypy]\n' > mypy.ini
printf 'def zle(a: int) -> str:\n    return a\n' > typy.py
dmypy run -- typy.py || true
dmypy run -- typy.py || echo "drugie sprawdzenie kod=$?"
dmypy status
# oczekiwane: Daemon started
# oczekiwane: Incompatible return value type (got "int", expected "str")  [return-value]
# oczekiwane: drugie sprawdzenie kod=1
# oczekiwane: Daemon is up and running
```

### Przepis 2: `check` bez demona i po starcie

```bash przepis
trap 'dmypy stop > /dev/null 2>&1' EXIT
printf '[mypy]\n' > mypy.ini
printf 'x: int = 1\n' > a.py
dmypy check a.py || echo "bez demona kod=$?"
dmypy start > /dev/null
dmypy check a.py
# oczekiwane: No status file found
# oczekiwane: bez demona kod=2
# oczekiwane: Success: no issues found in 1 source file
```

### Przepis 3: poprawka i `recheck` w pętli edycji

```bash przepis
trap 'dmypy stop > /dev/null 2>&1' EXIT
printf '[mypy]\n' > mypy.ini
printf 'def zle(a: int) -> str:\n    return a\n' > typy.py
dmypy run -- typy.py > /dev/null || true
printf 'def zle(a: int) -> str:\n    return str(a)\n' > typy.py
dmypy recheck
# oczekiwane: Success: no issues found
```

`recheck` przelicza ostatnią listę plików z uwzględnieniem zmian na dysku; liczba „source files” w jego
wyniku obejmuje też moduły biblioteki standardowej, więc bywa rzędu 50 przy jednym pliku projektu.

### Przepis 4: propozycja sygnatury i miejsca wywołań

```bash przepis
trap 'dmypy stop > /dev/null 2>&1' EXIT
printf '[mypy]\n' > mypy.ini
printf 'def dodaj(a, b):\n    return a + b\n\n\nwynik = dodaj(1, 2)\n' > pom.py
dmypy run -- pom.py > /dev/null
dmypy suggest pom.dodaj
dmypy suggest --callsites pom.dodaj
# oczekiwane: (int, int) -> int
# oczekiwane: pom.py:5: (int, int)
```

`suggest` wnioskuje typy z wywołań w plikach podanych wcześniej do `run`; funkcja spoza tego zestawu
daje `Cannot find module`. Propozycję przepisz do kodu i sprawdź `mypy`.

### Przepis 5: typ wyrażenia w miejscu pliku

```bash przepis
trap 'dmypy stop > /dev/null 2>&1' EXIT
printf '[mypy]\n' > mypy.ini
printf 'ceny = [1.5, 2.0]\nsuma = sum(ceny)\n' > k.py
dmypy run --export-types -- k.py > /dev/null
dmypy inspect k.py:1:1
dmypy inspect k.py:2:1
# oczekiwane: "list[float]"
# oczekiwane: "float | Literal[0]"
```

`sum()` pustej listy zwraca `0`, stąd `float | Literal[0]` — `inspect` pokazuje typ dokładnie tak, jak
widzi go mypy, więc nadaje się do wyjaśniania nieoczekiwanych błędów. Pozycja to `plik:wiersz:kolumna` (od 1). Bez `--export-types` odpowiedź brzmi
`No known type available`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No status file found`, kod 2 | `check`/`recheck` bez demona | `dmypy run -- …` albo `dmypy start` |
| stare wyniki po zmianie `mypy.ini` | demon trzyma poprzednie opcje | `dmypy restart` |
| `recheck` nie widzi poprawki pliku | demon porównuje rozmiar i czas zmiany w pełnych sekundach (`mypy/fswatcher.py`), więc zapis tej samej długości w tej samej sekundzie umyka | odczekaj sekundę przed `recheck` albo `dmypy run -- pliki` |
| proces `dmypy` wisi po pracy | brak `stop` | `dmypy stop`, w ostateczności `dmypy kill` |
| `Daemon crashed!` z `AssertionError` przy `recheck --update` | `--update`/`--remove` nie działa po `run` | ponów `dmypy run -- pliki` |
| `No known type available` w `inspect` | demon bez eksportu typów | `dmypy run --export-types -- …` |
| `Cannot find module` w `suggest` | funkcja spoza plików z `run` | podaj cały projekt do `run` |
| `.dmypy.json` w repozytorium | plik stanu w katalogu bieżącym | wpis w `.gitignore` albo `--status-file "$TMPDIR/dmypy.json"` |
| zysk czasu niewidoczny | każde sprawdzenie w osobnym procesie z nowym demonem | demon trzymaj przez całą pętlę edycji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dmypy` · danaco-id-0693 · plik `SKILL.md`
