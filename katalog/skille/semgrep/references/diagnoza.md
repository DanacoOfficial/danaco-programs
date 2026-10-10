---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa"
---

# Diagnoza: objaw, przyczyna, naprawa

Kiedy czytać ten plik: gdy skan nic nie zwraca, zwraca za dużo, kończy się błędem albo reguła nie działa.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Nothing to scan” | pliki nieśledzone przez git | `--no-git-ignore` |
| zero trafień w TypeScript | tylko `typescript/lang` | dodaj `javascript/lang`, `javascript/express` |
| zero trafień na kodzie z oczywistym błędem | zła wersja języka w `languages:` reguły, plik wykluczony, plik > 1 MB | `--verbose`, sprawdź `paths.skipped` w JSON |
| `Cannot create auto config when metrics are off` | `--config auto` | lokalna ścieżka reguł |
| kod wyjścia 0 mimo trafień | brak `--error` | dodaj `--error` albo analizuj JSON |
| kod wyjścia 2 | błąd reguły, konfiguracji lub składni | uruchom `semgrep scan --validate --config reguły --metrics off` |
| `Must occur directly under a patterns:` | `metavariable-regex` w `pattern-either` | opakuj w `patterns` |
| `did not find expected ','` w YAML | regex w nawiasach klamrowych | styl blokowy |
| `nosemgrep` nie działa | zła linia | linia `start.line` z JSON |
| autopoprawka wstawia `$...ARGS` | metazmienna niezwiązana | zwiąż we wzorcu `pattern` |
| `--test` nie widzi pliku testowego | nazwa pliku różna od nazwy reguły (`go.yaml` ↔ `go.go`) | zgodna nazwa bazowa i rozszerzenie języka |
| `--test`: reguła „nie znaleziona” w komentarzu | zły id w `# ruleid:` | id bez prefiksu ścieżki, tak jak w YAML |
| skan trwa minuty | wszystkie rdzenie i duży zestaw | `--jobs 4`, mniej zestawów, `--timeout 30`, `--exclude` |
| `--baseline-commit` nic nie zgłasza | baza równa HEAD albo brak repozytorium | `git rev-parse REF`, repozytorium z commitem bazowym |
| `--baseline-commit` zgłasza wszystko | zmiana ścieżek w commicie (przeniesienie plików) | pełny skan i ręczna analiza przeniesień |
| `extra.lines` = „requires login” | wersja OSS | czytaj linię z pliku po `path` i `start.line` |
| SARIF pusty mimo trafień | filtr `--severity` lub wykluczenie reguł | sprawdź `results` w JSON |
| semgrep zgłasza błąd parsowania pliku | składnia spoza gramatyki (nowy TS, szablony) | zgłoś plik w raporcie jako niesprawdzony |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/diagnoza.md`
