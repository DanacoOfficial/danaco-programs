---
name: copier
description: "Tworzy projekty i pliki z szablonów Jinja z pytaniami w copier.yml i potrafi później zaktualizować projekt do nowej wersji szablonu z zachowaniem zmian użytkownika (copier 9.18): copy, update, recopy, pliki odpowiedzi .copier-answers.yml, nazwy plików z Jinja, zadania po kopiowaniu. Używaj zawsze, gdy trzeba założyć szkielet projektu z powtarzalnego szablonu, utrzymać wiele projektów zgodnych z szablonem albo zaktualizować je do nowej wersji, przy „szablon projektu”, „scaffold”, „copier”. Prostszy, jednorazowy odpowiednik to cookiecutter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1294
  program: copier
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "9.18.2"
---

# copier: projekty z szablonów z aktualizacją

copier kopiuje katalog szablonu do celu, wypełniając pytania z `copier.yml` (typ, domyślna wartość, `when`, `choices`) i renderując pliki `*.jinja` oraz nazwy ze znacznikami `{{ ... }}`. Zapisuje odpowiedzi w `.copier-answers.yml`, dzięki czemu `copier update` ponawia generowanie dla nowej wersji szablonu (z git) i scala zmiany. Tryb nieinteraktywny: `--defaults` i `--data klucz=wartość`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| szkielet projektu z szablonu, później aktualizacje szablonu | **copier** |
| jednorazowy szkielet z szablonu, bez aktualizacji | `cookiecutter` |
| szkielet aplikacji Tauri | `create-tauri-app` |
| szkielet Pythona z uv | `uv init` |
| szkielet Rust | `cargo new` |

## Przepisy

### Kopiowanie szablonu z odpowiedziami

`--defaults` przyjmuje wartości domyślne, `--data` nadpisuje wybrane odpowiedzi; plik `*.jinja` traci rozszerzenie.

```bash przepis
mkdir -p szablon/'{{ nazwa }}'
printf 'nazwa:\n  type: str\n  default: moj-projekt\nautor:\n  type: str\n  default: Zespół\n' > szablon/copier.yml
printf '# {{ nazwa }}\n\nAutor: {{ autor }}\n' > szablon/'{{ nazwa }}'/README.md.jinja
copier copy --defaults --data nazwa=raporty --data autor=Danaco szablon wynik > /dev/null 2>&1
find wynik -type f
cat wynik/raporty/README.md
# oczekiwane: wynik/raporty/README.md
# oczekiwane: Autor: Danaco
```

### Plik odpowiedzi do późniejszej aktualizacji

Szablon z plikiem `{{ _copier_conf.answers_file }}.jinja` zapisuje odpowiedzi, z których korzysta `copier update`.

```bash przepis
mkdir -p szablon/'{{ nazwa }}'
printf 'nazwa:\n  type: str\n  default: moj-projekt\nautor:\n  type: str\n  default: Zespół\n' > szablon/copier.yml
printf '# {{ nazwa }}\n\nAutor: {{ autor }}\n' > szablon/'{{ nazwa }}'/README.md.jinja
printf '{{ _copier_answers|to_nice_yaml }}' > 'szablon/{{ _copier_conf.answers_file }}.jinja'
copier copy --defaults --data nazwa=raporty szablon wynik > /dev/null 2>&1
grep -E '^nazwa: raporty' wynik/.copier-answers.yml
# oczekiwane: nazwa: raporty
```

### Pomijanie plików i warunkowe pytania

`_exclude` pomija pliki, `when` wyłącza pytanie zależne od odpowiedzi.

```bash przepis
mkdir -p szablon
printf '_exclude:\n  - brudnopis.txt\nz_bazy:\n  type: bool\n  default: false\nstring_polaczenia:\n  type: str\n  default: sqlite\n  when: "{{ z_bazy }}"\n' > szablon/copier.yml
echo notatka > szablon/brudnopis.txt
echo dane > szablon/dane.txt
copier copy --defaults szablon wynik > /dev/null 2>&1
ls wynik
# oczekiwane: dane.txt
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `copier update` nie działa na katalogu bez historii | aktualizacja korzysta z tagów git szablonu i z repozytorium projektu | szablon trzymaj w git z tagami wersji, projekt zatwierdzaj przed aktualizacją |
| pytania blokują skrypt | tryb interaktywny | `--defaults` i `--data` albo `--data-file odpowiedzi.yml` |
| plik `.jinja` zostaje w wyniku | rozszerzenie `.jinja` jest zdejmowane tylko dla plików renderowanych | nazwij `README.md.jinja`; sufiks można zmienić w `_templates_suffix` |
| ostrzeżenie o szablonie bez wersji | szablon spoza git | `--vcs-ref HEAD` dla szablonu w git, dla zwykłego katalogu ostrzeżenie jest bezpieczne |
| nadpisanie istniejących plików | domyślnie pyta albo nadpisuje | `--skip-if-exists` w `copier.yml` (`_skip_if_exists`) i `--overwrite` świadomie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copier` · danaco-id-1294 · plik `SKILL.md`
