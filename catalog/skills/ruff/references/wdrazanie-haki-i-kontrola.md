---
skill: ruff
danaco-id: danaco-id-0856
program: ruff
plik: references/wdrazanie-haki-i-kontrola.md
temat: "Wprowadzenie ruff do starego projektu, hak lefthook i pre-commit, współpraca z danaco-quality-check, serwer LSP"
---

# Wdrażanie, haki i kontrola

## Kiedy czytać ten plik

Czytaj, gdy wprowadzasz ruff do projektu z tysiącami naruszeń, konfigurujesz hak przed commitem,
wyjaśniasz, dlaczego `danaco-quality-check` zgłasza albo przepuszcza zmianę, lub podłączasz ruff do edytora.

## Stary projekt bez „ściany błędów”

```bash
ruff check --statistics . | head -20                 # skala i najczęstsze reguły
ruff check --fix . && ruff format .                  # commit 1: poprawki bezpieczne i formatowanie
git commit -am "styl: ruff --fix i ruff format"
ruff check --add-noqa="dług techniczny" .            # commit 2: wyciszenie zastanych naruszeń
git commit -am "styl: wyciszenie zastanych naruszeń ruff"
```

Od tej chwili nowe naruszenia blokują, a `RUF100` pokazuje wyciszenia do usunięcia po naprawach.
Na ok. 2100 plikach site-packages domyślny zestaw zgłosił ok. 9000 naruszeń (najczęściej `RUF012`,
`I001`, `UP031`) — bez etapów takiej liczby nie da się przejrzeć.

## Hak przed commitem

Wzorzec serwera: `/danaco-nexus/danaco-programs/assets/wzorce/lefthook.yml` (kroki `format-python`,
`lint-python`).

```yaml
pre-commit:
  parallel: true
  jobs:
    - name: format-python
      glob: "*.py"
      run: "ruff format {staged_files}"
      stage_fixed: true
    - name: lint-python
      glob: "*.py"
      run: "ruff check --force-exclude {staged_files}"
```

Haki dostają uboższy `PATH` — wzorzec dopisuje pełną ścieżkę do programów. W `pre-commit` użyj haka
lokalnego `language: system` z poleceniem `ruff`, żeby nie pobierał innej wersji z sieci.

## Współpraca z `danaco-quality-check`

`danaco-quality-check` uruchamia `ruff check --no-cache --quiet` na zmienionych plikach (z `--full` na całym
projekcie) równolegle z pytest; log jest w polu `.languages[].steps[].log` wyniku `danaco-quality-check --json`.
Nie uruchamia `ruff format --check`, więc formatowanie pilnuje hak albo CI. Wyłączenie kroku:
`[python] lint = false` w `.quality-check.toml`.

## Tylko zmienione pliki

`$SKILL_DIR/scripts/ruff-zmienione.sh main` poprawia i formatuje pliki `.py` zmienione względem gałęzi
`main` (oraz niezatwierdzone) i pokazuje `git diff --stat`. Ręcznie:
`git diff --name-only --diff-filter=ACMR -- '*.py' | xargs -r ruff check --force-exclude`.

## Serwer LSP

`ruff server` mówi JSON-RPC na stdin/stdout i uruchamia go edytor. Uzgodnienie `initialize` zwraca
`serverInfo.name = "ruff"` oraz m.in. `codeActionProvider`, `documentFormattingProvider`,
`hoverProvider`, `notebookDocumentSync`. W edytorze wskaż `/danaco-nexus/danaco-programs/bin/ruff`
z argumentem `server`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ruff` · danaco-id-0856 · plik `references/wdrazanie-haki-i-kontrola.md`
