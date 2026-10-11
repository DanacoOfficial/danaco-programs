---
name: cookiecutter
description: "Tworzy projekt z katalogu szablonu Jinja: pytania z cookiecutter.json, nazwy plików i katalogów ze znacznikami, listy wyboru, hooki przed i po generowaniu (cookiecutter 2.7). Używaj zawsze, gdy trzeba jednorazowo założyć szkielet projektu, paczki lub usługi z gotowego szablonu, także z repozytorium git, przy „cookiecutter”, „szablon projektu”, „scaffold z szablonu”, w trybie nieinteraktywnym (--no-input, nadpisanie wartości w wierszu poleceń). Aktualizację projektów do nowej wersji szablonu daje copier."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1295
  program: cookiecutter
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.7.1"
---

# cookiecutter: szkielet projektu z szablonu

cookiecutter renderuje katalog szablonu: nazwa katalogu `{{ cookiecutter.nazwa }}`, pliki z tymi samymi znacznikami i wartości z `cookiecutter.json`. Lista w pliku to wybór (pierwszy element jest domyślny). Tryb nieinteraktywny: `--no-input`, wartości nadpisujesz argumentami `klucz=wartość`. Nakładka `cookiecutter` przenosi katalog powtórek (replay) z zamkniętego `~` na pamięć konta.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| jednorazowy szkielet projektu z szablonu | **cookiecutter** |
| szkielet z późniejszą aktualizacją szablonu | `copier` |
| aplikacja Tauri | `create-tauri-app` |
| projekt Pythona z uv | `uv init` |
| projekt Rust | `cargo new` |

## Przepisy

### Generowanie z domyślnymi wartościami

`--no-input` bierze wartości z `cookiecutter.json`; `-o` wskazuje katalog wyjściowy.

```bash przepis
mkdir -p szablon/'{{ cookiecutter.nazwa }}'
printf '{"nazwa": "moj-projekt", "autor": "Zespół", "baza": ["sqlite", "postgres"]}\n' > szablon/cookiecutter.json
printf '# {{ cookiecutter.nazwa | upper }}\n\nAutor: {{ cookiecutter.autor }}\nBaza: {{ cookiecutter.baza }}\n' > szablon/'{{ cookiecutter.nazwa }}'/README.md
cookiecutter --no-input szablon -o wynik > /dev/null 2>&1
cat wynik/moj-projekt/README.md
# oczekiwane: # MOJ-PROJEKT
# oczekiwane: Baza: sqlite
```

### Nadpisanie wartości w wierszu poleceń

Argumenty `klucz=wartość` po ścieżce szablonu zmieniają odpowiedzi, także wybór z listy.

```bash przepis
mkdir -p szablon/'{{ cookiecutter.nazwa }}'
printf '{"nazwa": "moj-projekt", "autor": "Zespół", "baza": ["sqlite", "postgres"]}\n' > szablon/cookiecutter.json
printf '# {{ cookiecutter.nazwa | upper }}\n\nAutor: {{ cookiecutter.autor }}\nBaza: {{ cookiecutter.baza }}\n' > szablon/'{{ cookiecutter.nazwa }}'/README.md
cookiecutter --no-input szablon -o wynik nazwa=raporty baza=postgres > /dev/null 2>&1
cat wynik/raporty/README.md
# oczekiwane: # RAPORTY
# oczekiwane: Baza: postgres
```

### Hook po generowaniu

Skrypt `hooks/post_gen_project.py` działa w wygenerowanym katalogu i może usuwać pliki zależne od odpowiedzi.

```bash przepis
mkdir -p szablon/'{{ cookiecutter.nazwa }}'
printf '{"nazwa": "moj-projekt", "autor": "Zespół", "baza": ["sqlite", "postgres"]}\n' > szablon/cookiecutter.json
printf '# {{ cookiecutter.nazwa | upper }}\n\nAutor: {{ cookiecutter.autor }}\nBaza: {{ cookiecutter.baza }}\n' > szablon/'{{ cookiecutter.nazwa }}'/README.md
mkdir -p szablon/hooks
printf 'import os\nopen("ZAKONCZONO", "w").write("{{ cookiecutter.nazwa }}")\n' > szablon/hooks/post_gen_project.py
cookiecutter --no-input szablon -o wynik nazwa=raporty > /dev/null 2>&1
cat wynik/raporty/ZAKONCZONO
# oczekiwane: raporty
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unable to create directory ... .cookiecutter_replay` | katalog powtórek w `~`, który jest zamknięty do zapisu | nakładka `cookiecutter` ustawia konfigurację z pamięci konta; przy wywołaniu bezpośrednim ustaw `COOKIECUTTER_CONFIG` |
| katalog wyjściowy już istnieje | cookiecutter nie nadpisuje istniejącego projektu | `--overwrite-if-exists` albo inny `-o` |
| brak szablonu w repozytorium git | szablon z git wymaga adresu i dostępu | `cookiecutter https://host/szablon.git`; z folderu przez `--directory` |
| domyślna wartość z listy zmienia się | domyślny jest pierwszy element listy | ustaw kolejność listy w `cookiecutter.json` |
| hook kończy się błędem i projekt jest usuwany | kod wyjścia hooka różny od 0 przerywa generowanie | `--keep-project-on-failure` do diagnozy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cookiecutter` · danaco-id-1295 · plik `SKILL.md`
