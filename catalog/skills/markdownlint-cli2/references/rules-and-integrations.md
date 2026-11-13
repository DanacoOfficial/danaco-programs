---
skill: markdownlint-cli2
danaco-id: danaco-id-0781
program: markdownlint-cli2
plik: references/rules-and-integrations.md
temat: "Ściąga reguł MD, hak lefthook i pre-commit, hurtowe poprawki odstępów, reguły własne"
---

# markdownlint-cli2 — reguły, haki, poprawki hurtowe, reguły własne

Kiedy czytać ten plik: gdy trzeba zrozumieć albo naprawić zgłoszoną regułę MD, wpiąć kontrolę
w hak przed commitem, poprawić dużą istniejącą dokumentację bez ryzyka zmiany treści albo dodać
firmową regułę (zakazane zwroty, wymagane sekcje).

## Ściąga reguł

| Reguła | Znaczenie | Naprawa |
|---|---|---|
| MD001 | poziomy nagłówków przeskakują (h1 → h3) | kolejne poziomy |
| MD004 | różne znaczniki list | jeden styl (domyślnie wymagany pierwszy użyty) |
| MD009 | spacje na końcu | `--fix` |
| MD010 | tabulatory | spacje |
| MD012 | kilka pustych linii | jedna |
| MD013 | długość linii | łam tekst albo zmień `line_length` |
| MD018 | brak spacji po `#` | `--fix` |
| MD022, MD031, MD032 | brak pustej linii wokół nagłówka, bloku kodu, listy | `--fix` |
| MD024 | powtórzony nagłówek | unikalne nazwy albo `siblings_only` |
| MD025, MD041 | kilka h1, plik nie zaczyna się od h1 | jeden tytuł na początku (front matter YAML nie przeszkadza) |
| MD033 | wstawki HTML | Markdown albo `allowed_elements` |
| MD034 | goły adres | `<https://…>` lub `[opis](https://…)` |
| MD036 | pogrubienie zamiast nagłówka | prawdziwy nagłówek |
| MD040 | blok kodu bez języka | ```` ```bash ```` itd. |
| MD042, MD051 | pusty link, kotwica do nieistniejącego nagłówka | poprawny cel (kotwice z polskimi literami, np. `#zależności`, są uznawane) |
| MD059 | nieopisowy tekst linku | opis celu zamiast „tutaj” |
| MD060 | niewyrównana tabela | `prettier --write` |

## Hak przed commitem

lefthook — wariant naprawiający, poprawione pliki trafiają do commitu:

```yaml
pre-commit:
  jobs:
    - name: markdownlint
      glob: "*.md"
      run: markdownlint-cli2 --fix {staged_files}
      stage_fixed: true
```

pre-commit (binarium z PATH serwera):

```yaml
repos:
  - repo: local
    hooks:
      - id: markdownlint-cli2
        name: markdownlint-cli2
        entry: markdownlint-cli2
        language: system
        types: [markdown]
```

W CI uruchamiaj pełny przebieg bez `--fix`; kod 2 traktuj jako błąd konfiguracji, nie porażkę jakości.

## Hurtowe poprawki istniejącej dokumentacji

Przy setkach plików nie włączaj wszystkich reguł naraz. Konfiguracja ograniczona do odstępów zmienia
tylko puste linie, nigdy treść:

```
printf '{ "config": { "default": false, "MD022": true, "MD031": true, "MD032": true } }\n' > "$TMPDIR/odstepy.jsonc"
markdownlint-cli2 --config "$TMPDIR/odstepy.jsonc" --fix "docs/**/*.md"
git diff --ignore-blank-lines --stat     # puste wyjście = treść bez zmian
```

Potem włącz pełną konfigurację projektu i popraw ręcznie to, co zostało (MD040, MD059, MD025).

## Reguły własne

Reguła to moduł JS z polami `names`, `description`, `tags`, `parser` i funkcją `function(params,
onError)`; `params.lines` to tablica wierszy pliku. Gotowy przykład: `scripts/zakazane-slowa.mjs`
(lista wyrażeń regularnych w stałej `ZAKAZANE`). Podłączenie w `.markdownlint-cli2.jsonc`:

```jsonc
{ "customRules": ["./narzedzia/zakazane-slowa.mjs"] }
```

Zgłoszenie ma postać `plik:wiersz:kolumna error DANACO001/zakazane-slowa Zakazane słowa w dokumentacji
[Słowo „…”]`. W ten sam sposób można wymagać sekcji dokumentu albo formatu dat.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdownlint-cli2` · danaco-id-0781 · plik `references/rules-and-integrations.md`
