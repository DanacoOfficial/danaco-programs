---
skill: typer
danaco-id: danaco-id-0902
program: typer
plik: references/uruchamianie-skryptow-i-opcje.md
temat: "Polecenie typer: uruchamianie funkcji i aplikacji Typer z pliku Pythona, argumenty i opcje wynikające z sygnatury, podpolecenie run, środowisko python-wiedza, błędy"
---

# Uruchamianie skryptów poleceniem typer

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz uruchomić funkcję ze skryptu Pythona jak polecenie z opcjami i pomocą, bez pakowania, gdy nie wiesz, czemu parametr stał się opcją albo argumentem, albo gdy import w skrypcie się nie udaje. Fakty z rejestru (typer 0.27.2, zweryfikowano 2026-10-01) i prób z 28.09.2026.

## Co robi polecenie

- `typer PLIK.py run ARGUMENTY` uruchamia funkcję albo aplikację Typer ze skryptu Pythona jako polecenie z opcjami i pomocą.
- Nie trzeba pakować skryptu ani dopisywać bloku `if __name__ == "__main__":`; polecenie samo odnajduje obiekt `app` albo funkcję.
- `typer PLIK.py utils docs` generuje dokumentację Markdown (opis w `references/dokumentacja-markdown.md`).
- To narzędzie do uruchamiania i dokumentowania już napisanego skryptu, a nie generator szkieletu nowego projektu.

## Podpolecenie `run` jest obowiązkowe

- Składnia: `typer plik.py run ARGUMENTY`.
- Bez `run` polecenie nie uruchomi funkcji.
- Dla aplikacji z kilkoma komendami nazwę komendy podajesz po `run`: `typer aplikacja.py run powitaj Danaco`.

## Argumenty i opcje wynikają z sygnatury

| Parametr funkcji | Efekt w wierszu poleceń |
|---|---|
| `okres: str` (bez wartości domyślnej) | argument pozycyjny |
| `n: int = 1` (z wartością domyślną) | opcja `--n` |
| `razy: int = 1` | opcja `--razy` |

Przykłady:

```
typer raport.py run 2026-09 --n 3
```

wypisuje `2026-09 3`, a

```
typer raport.py run 2026-09
```

wypisuje `2026-09 1`.

Typy (`int`, `float`, `str`) są sprawdzane przez Typer; błędna wartość kończy się komunikatem o błędzie i kodem 2.

## Pomoc

- `typer plik.py run --help` pokazuje argumenty i opcje wynikające z sygnatury.
- Dla aplikacji z komendami: `typer aplikacja.py run --help` lista komend, `typer aplikacja.py run powitaj --help` opcje komendy.
- Opisy w pomocy pochodzą z parametru `help` komendy albo z jej docstringu.

## Środowisko

- Polecenie `typer` pochodzi ze środowiska `python-wiedza`. Skrypt działa w tym środowisku, więc importy spoza niego się nie powiodą.
- Dla skryptu z własnymi zależnościami dodaj `typer` do projektu przez `uv` i użyj własnego punktu wejścia (`uv run`).
- Polecenie `typer` przyszło jako zależność innych bibliotek i może zniknąć przy przebudowie środowiska.
- `typer --install-completion` instaluje uzupełnianie w powłoce i nie ma znaczenia w jednorazowym wywołaniu agenta.

## Kiedy nie używać

- Narzędzie CLI w projekcie: `typer` jako zależność w `uv` i własny punkt wejścia.
- Budowa nowego CLI od zera: pisz od razu `import typer` w kodzie projektu.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| funkcja się nie uruchamia | brak podpolecenia `run` | `typer plik.py run ARGUMENTY` |
| parametr jest opcją, a miał być argumentem | ma wartość domyślną | usuń wartość domyślną |
| `ModuleNotFoundError` | import spoza środowiska `python-wiedza` | dodaj zależność przez `uv` i uruchom w projekcie |
| błąd typu argumentu | wartość nie pasuje do adnotacji | podaj poprawny typ |
| kod wyjścia 2 | błędne użycie wywołania | sprawdź `run --help` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typer` · danaco-id-0902 · plik `references/uruchamianie-skryptow-i-opcje.md`
