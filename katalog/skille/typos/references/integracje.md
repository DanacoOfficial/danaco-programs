---
skill: typos
danaco-id: danaco-id-0904
program: typos
plik: references/integracje.md
temat: "Hak lefthook i pre-commit, krok CI z SARIF, zmiany względem gałęzi, audyt per plik"
---

# typos — haki, CI, audyt

Kiedy czytać ten plik: gdy kontrola literówek ma działać automatycznie (hak przed commitem, krok
CI z adnotacjami), gdy chcesz sprawdzić tylko zmiany względem gałęzi bazowej albo przygotować
zestawienie literówek w dużym, starym repozytorium przed włączeniem kontroli.

## Hak przed commitem

lefthook:

```yaml
pre-commit:
  jobs:
    - name: typos
      run: typos --force-exclude --format brief {staged_files}
```

pre-commit (binarium z PATH serwera, bez pobierania):

```yaml
repos:
  - repo: local
    hooks:
      - id: typos
        name: typos
        entry: typos --force-exclude --format brief
        language: system
        types: [text]
```

`--force-exclude` jest konieczne: hak podaje pliki jawnie, a bez tej flagi wykluczenia
z `_typos.toml` nie działają.

## Zmiany względem gałęzi bazowej

```
git diff --name-only --diff-filter=ACMR main...HEAD | typos --file-list - --force-exclude --format brief
```

Sprawdza tylko pliki zmienione w gałęzi — nie zgłasza starych literówek w nietkniętych plikach,
więc nadaje się do wdrażania kontroli w repozytorium z długiem.

## CI

- Kontrola: `typos --format silent .` (kod 2 zatrzymuje potok, log zostaje czysty); pełną listę
  człowiek uruchamia osobno.
- GitHub code scanning: `typos --format sarif . > "$TMPDIR/typos.sarif"` — wynik zawiera
  propozycje poprawek (`fixes`), które interfejs może zaproponować do zastosowania.
- Sortowanie stabilne między przebiegami: `--sort`.

## Audyt per plik

```
typos --format brief . 2>/dev/null | cut -d: -f1 | sort | uniq -c | sort -rn | head -20
```

Zacznij porządki od plików z największą liczbą zgłoszeń; przy każdym fałszywym alarmie dopisz
wyjątek do `_typos.toml` zamiast poprawiać. Na drzewie 3000 plików Python skan trwa około 0,3 s
i zajmuje około 20 MB pamięci, więc pełny przebieg w CI nie wymaga ograniczania.

## Tryby diagnostyczne

- `--identifiers` i `--words` — jak typos rozbija nazwy na słowa (dlaczego zgłosił fragment
  identyfikatora).
- `--file-types` — typ przypisany każdemu plikowi; `--type-list` — wszystkie obsługiwane typy.
- `--no-check-filenames` — bez sprawdzania nazw plików (np. nazwy generowane przez narzędzia);
  `--no-check-files` — tylko nazwy plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typos` · danaco-id-0904 · plik `references/integracje.md`
