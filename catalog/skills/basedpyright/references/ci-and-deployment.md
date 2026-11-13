---
skill: basedpyright
danaco-id: danaco-id-0634
program: basedpyright
plik: references/ci-and-deployment.md
temat: "Wdrożenie basedpyright w istniejącym projekcie etapami, hak lefthook, GitHub Actions i GitLab CI, zmienione pliki"
---

# Wdrożenie, haki i CI

## Kiedy czytać ten plik

Czytaj, gdy wprowadzasz kontrolę typów do projektu, który jej nie miał, wpinasz basedpyright w hak
przed commitem albo w CI, albo chcesz sprawdzać tylko pliki zmienione w gałęzi.

## Wdrożenie w starym kodzie — kolejność

1. Ustal interpreter i ścieżki: `basedpyright --verbose | head -30` pokazuje plik konfiguracji,
   wersję Pythona i ścieżki wyszukiwania. Najpierw usuń `reportMissingImports` (zły `venv`), bo
   zaciemnia resztę wyniku.
2. Zacznij od `typeCheckingMode = "standard"`. Policz zgłoszenia według reguł:
   `basedpyright --outputjson | jq -c '[.generalDiagnostics[].rule] | group_by(.) | map({(.[0]): length}) | add'`.
3. Napraw błędy wskazujące realne defekty (`reportArgumentType`, `reportOptionalMemberAccess`,
   `reportAttributeAccessIssue`, `reportReturnType`), resztę zapisz: `basedpyright --writebaseline`.
   Plik `.basedpyright/baseline.json` dodaj do repozytorium.
4. Od tej chwili nowe zgłoszenia blokują hak i CI. Po każdej naprawie starych błędów odśwież baseline
   ponownym `--writebaseline` (komunikat podaje, o ile zmieniła się liczba zgłoszeń).
5. Zaostrzaj stopniowo: nowe moduły z komentarzem `# pyright: strict`, potem cały projekt
   `strict` albo `recommended` z nowym baseline.

## Hak lefthook (pre-push)

```yaml
# lefthook.yml
pre-push:
  commands:
    typy:
      glob: "*.py"
      run: basedpyright --level error
```

Pełny projekt w basedpyright trwa sekundy, więc w `pre-push` sprawdzaj całość (zależności między
plikami); w `pre-commit` wystarczą zmienione pliki:

```bash
git diff --cached --name-only --diff-filter=ACMR -- '*.py' | basedpyright -
```

## GitHub Actions

```yaml
- name: Typy
  run: |
    pip install basedpyright==1.40.1
    basedpyright --pythonpath "$(which python)"
```

Przypnij wersję: nowe wydania dokładają reguły i zmieniają liczbę zgłoszeń. basedpyright 1.40.1 nie
ma formatu adnotacji GitHub — do własnego podsumowania w PR użyj `--outputjson`.

## GitLab CI

```yaml
typy:
  script:
    - basedpyright --gitlabcodequality gl-code-quality.json
  artifacts:
    when: always
    reports:
      codequality: gl-code-quality.json
```

`when: always` zachowuje raport także wtedy, gdy zadanie kończy się kodem 1.

## Tylko zmiany w gałęzi

```bash
git diff --name-only --diff-filter=ACMR main...HEAD -- '*.py' | basedpyright -
```

Lista ze stdin sprawdza wskazane pliki, ale typy z innych modułów nadal są brane pod uwagę. Przy
baseline w repozytorium pełny przebieg i tak pokazuje tylko nowe zgłoszenia — dla CI to prostsze.

## Współpraca z innymi programami serwera

- `ruff check --fix` przed basedpyright: usuwa nieużywane importy i unowocześnia składnię
  (`--select UP` usuwa zgłoszenia `reportDeprecated`).
- `danaco-quality-check` nie uruchamia basedpyright (uruchamia testy, `ruff` i opcjonalnie `mypy`); projekt, który
  wybrał basedpyright, ma go w haku i CI, a `mypy` w kontroli zostaje wyłączone.
- Edytor albo agent LSP: `basedpyright-langserver --stdio` czyta tę samą konfigurację.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basedpyright` · danaco-id-0634 · plik `references/ci-and-deployment.md`
