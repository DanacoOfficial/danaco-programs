---
skill: weasel
danaco-id: danaco-id-0915
program: weasel
plik: references/project-yml-i-kroki.md
temat: "Projekt weasel: plik project.yml, kroki i przepływy, deps i outputs, pomijanie kroków bez zmian, wymuszenie --force, interpreter python w poleceniach"
---

# Plik project.yml, kroki i przepływy

**Kiedy czytać ten plik.** Sięgnij po niego, gdy piszesz lub czytasz `project.yml`, zastanawiasz się, czemu krok został pominięty, chcesz go wymusić albo gdy `python` w poleceniu kroku uruchamia nie ten interpreter. Fakty z rejestru (Weasel 1.0, zweryfikowano 2026-10-01) i opisu w skillu `python-nlp-pl`.

## Czym jest projekt weasel

- Projekt ML lub NLP jest opisany w pliku `project.yml` w katalogu projektu.
- Plik nazywa kroki (polecenia) i przepływy, czyli uporządkowane listy kroków.
- `weasel` uruchamia je tylko wtedy, gdy zmieniły się ich wejścia, więc powtarzalny potok przygotowania danych i treningu modelu nie powtarza zbędnej pracy.
- Wszystkie polecenia `weasel` wywołuje się w katalogu z `project.yml`.

## Minimalny projekt

Wzorzec w `assets/project-probny.yml`:

```
title: "Projekt próbny"
commands:
  - name: krok
    help: "Zapisuje plik wynik.txt"
    script:
      - "python -c \"open('wynik.txt', 'w').write('ok')\""
    outputs:
      - "wynik.txt"
workflows:
  all:
    - krok
```

Elementy:

| Element | Znaczenie |
|---|---|
| `title` | tytuł projektu |
| `commands` | lista nazwanych kroków |
| `name` | nazwa kroku, używana w `weasel run NAZWA` |
| `help` | krótki opis kroku |
| `script` | polecenia powłoki wykonywane w kroku |
| `deps` | pliki wejściowe kroku |
| `outputs` | pliki wyjściowe kroku |
| `workflows` | nazwane przepływy; przepływ `all` uruchamia `weasel run all` |

## Pomijanie kroków

- Krok bez zmian w `deps` i `outputs` jest pomijany.
- Próba z rejestru: `weasel run all` wykonał krok zapisujący `wynik.txt`, a drugie wywołanie pominęło go z komunikatem `Skipping 'krok': nothing changed`.
- Aby wykonać krok mimo braku zmian, użyj `weasel run krok --force`.
- Przykład z `assets/project-licznik.yml`: pierwsze `run all` daje jeden wiersz w `licznik.txt`, drugie pomija krok (nadal jeden wiersz), a `run krok --force` wykonuje go ponownie (dwa wiersze).

## Interpreter w poleceniach kroków

- Słowo `python` w poleceniach `project.yml` oznacza interpreter środowiska `dzwiek/glos`, w którym działa `weasel`, a nie interpreter projektu.
- Importy spoza tego środowiska w skryptach kroków się nie powiodą.
- Podawaj pełną ścieżkę interpretera projektu, jeśli krok ma używać bibliotek projektu.

## Dobre praktyki

1. Dla każdego kroku wymień `deps` i `outputs`, żeby pomijanie działało poprawnie.
2. Nazwy kroków pisz opisowo i krótko; nazwa jest argumentem `weasel run`.
3. Przepływ `all` zawsze zawiera kroki w kolejności wykonywania.
4. Pliki wyjściowe trzymaj w katalogu projektu, nie w katalogu domowym.
5. Po zmianie skryptu kroku, który nie jest na liście `deps`, wymuś krok opcją `--force`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| krok pominięty, a oczekiwano wykonania | brak zmian w `deps` i `outputs` | `weasel run krok --force` albo dodaj skrypt do `deps` |
| import w skrypcie kroku nie działa | `python` to interpreter środowiska `dzwiek/glos` | pełna ścieżka interpretera projektu |
| brak pliku `project.yml` | polecenie uruchomiono w złym katalogu | przejdź do katalogu projektu |
| przepływ `all` nie istnieje | brak sekcji `workflows` | zdefiniuj przepływ |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasel` · danaco-id-0915 · plik `references/project-yml-i-kroki.md`
