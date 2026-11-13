---
skill: pyrefly
danaco-id: danaco-id-0831
program: pyrefly
plik: references/comparison-and-deployment.md
temat: "Pyrefly wobec mypy i basedpyright: wykrywalność, szybkość, podkomendy i opcje check"
---

# Porównanie i wdrażanie pyrefly

## Kiedy czytać ten plik

Sięgnij tu, gdy wybierasz kontroler typów dla projektu, uzasadniasz zmianę z mypy lub basedpyright,
potrzebujesz podkomendy innej niż `check` albo opcji spoza przepisów `SKILL.md`.

## Wykrywalność (02.10.2026)

Plik z sześcioma typowymi błędami: `Optional` bez sprawdzenia `None`, `str` zamiast `float`,
literówka w atrybucie, brak `return` w jednej ścieżce, niezgodne nadpisanie metody, zły typ elementu
listy.

| Narzędzie | Wykryte | Uwagi |
|---|---|---|
| `pyrefly check` (bez konfiguracji, preset `basic`) | 0 z 6 | zielony wynik przy sześciu błędach |
| `pyrefly check --preset default` | 6 z 6 | `bad-argument-type`, `missing-attribute`, `bad-return`, `bad-override`, `bad-assignment` |
| `mypy` | 6 z 6 | podpowiada poprawkę literówki |
| `basedpyright` | 6 z 6 + 7 ostrzeżeń | styl (`X \| None`, `@override`), komunikaty po polsku |

## Szybkość (02.10.2026)

Repozytorium `pip` z `site-packages` (404 pliki, 134 tys. wierszy):

| Narzędzie | Czas | CPU | RAM | Błędów |
|---|---|---|---|---|
| `pyrefly --preset default --search-path .` | 0,25–0,32 s | 1,3–1,5 s | 265 MB | 413 |
| `mypy --ignore-missing-imports --no-incremental` | 2,4 s | 2,3 s | 236 MB | 155 |
| `mypy` z pamięcią podręczną | 0,07 s | — | — | 155 |
| `basedpyright --threads 8` | 3,3 s | 40,8 s | 465 MB | 1119 + 15 069 ostrzeżeń |

Ten sam kod w katalogu o innej nazwie niż pakiet (`duzy_pip/` zamiast `pip/`) dał 1550 błędów, w tym
1178 `missing-import`. Po ułożeniu `pip/` i `--search-path .` — 413. Policz błędy według kodu przed
czytaniem szczegółów:

```bash
pyrefly check --preset default --output-format min-text . | sed -E 's/.*\[([a-z-]+)\]$/\1/' | sort | uniq -c | sort -rn
```

## Podkomendy

| Podkomenda | Działanie |
|---|---|
| `check [PLIKI]` | kontrola typów projektu albo plików |
| `init [--non-interactive] [--dry-run --print-config]` | zapis konfiguracji, migracja z mypy i pyright |
| `dump-config PLIK` | użyty interpreter, objęte pliki, ścieżki `site-packages` |
| `snippet 'KOD'` | kontrola fragmentu podanego jako argument |
| `suppress` | dopisuje `# pyrefly: ignore [kod]` przy błędach |
| `infer` | próbuje dopisać adnotacje do kodu bez typów (sprawdzaj `git diff`) |
| `stubgen` | generuje `.pyi` |
| `lsp` | serwer języka dla edytora |

## Opcje `check`

| Opcja | Działanie |
|---|---|
| `-p, --preset {off,basic,legacy,default,strict,all}` | zestaw reguł; `legacy` łagodniejszy dla migracji z mypy |
| `--output-format` | `min-text`, `full-text`, `json`, `sarif`, `junit-xml`, `code-climate`, `github`, `omit-errors` |
| `-j, --threads N` | wątki (0 = automatycznie); na wspólnym serwerze ogranicz do 4 |
| `--python-interpreter-path PY` | interpreter projektu i jego pakiety |
| `--search-path DIR` | dodatkowy katalog importów |
| `--baseline PLIK`, `--update-baseline` | linia bazowa znanych błędów |
| `--min-severity`, `--summarize-errors` | filtrowanie i podsumowanie |
| `--remove-unused-ignores` | usuwa zbędne wyciszenia |
| `-c, --config PLIK` | wskazana konfiguracja zamiast szukania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyrefly` · danaco-id-0831 · plik `references/comparison-and-deployment.md`
