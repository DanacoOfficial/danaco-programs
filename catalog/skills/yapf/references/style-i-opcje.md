---
skill: yapf
danaco-id: danaco-id-0921
program: yapf
plik: references/style-i-opcje.md
temat: "yapf: style wbudowane, własna konfiguracja (.style.yapf, setup.cfg, pyproject.toml), opcje wiersza poleceń, dobór formatera"
---

# Style i opcje yapf

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz styl formatowania, piszesz własną konfigurację albo potrzebujesz opcji spoza podstawowych.

## Spis treści

1. Style wbudowane
2. Własna konfiguracja
3. Opcje wiersza poleceń
4. Pomijanie fragmentów w kodzie
5. Dobór formatera

## 1. Style wbudowane

| Styl | Charakter |
|---|---|
| `pep8` | domyślny; wiersze do 79 znaków, wcięcie 4 spacje, listy argumentów układane pod nawiasem |
| `google` | styl Google; wiersze do 80 znaków, wcięcie 4 spacje; na krótkim kodzie jak `pep8` |
| `facebook` | wiersze do 80 znaków; łamie listy argumentów po nawiasie otwierającym i zamyka nawias w osobnym wierszu |
| `yapf` | własny styl projektu: wiersze do 80 znaków, wcięcie 2 spacje |

Różnice widać na długich wywołaniach i zagnieżdżonych strukturach, nie na krótkich wyrażeniach. Porównaj style na reprezentatywnym
fragmencie kodu przed wyborem dla repozytorium.

## 2. Własna konfiguracja

`yapf --style-help` wypisuje wszystkie parametry bieżącego stylu z opisami; wynik można zapisać jako plik stylu.

```
[style]
based_on_style = pep8
column_limit = 60
indent_width = 2
```

Ten sam zapis w innych miejscach:

- `.style.yapf` w katalogu projektu — sekcja `[style]`;
- `setup.cfg` — sekcja `[yapf]`;
- `pyproject.toml` — tabela `[tool.yapf]` (`based_on_style = "pep8"`, `column_limit = 60`).

Plik jest szukany w katalogu formatowanego pliku i w katalogach nadrzędnych (dla stdin w bieżącym). Najczęściej zmieniane parametry:
`column_limit`, `indent_width`, `split_before_logical_operator`, `dedent_closing_brackets`, `split_all_comma_separated_values`,
`blank_lines_around_top_level_definition`.

## 3. Opcje wiersza poleceń

| Opcja | Działanie |
|---|---|
| `-d`, `--diff` | różnica w formacie `diff -u`; kod wyjścia 1, gdy są zmiany |
| `-i`, `--in-place` | zapis zmian w plikach |
| `-q`, `--quiet` | bez wyjścia; kod wyjścia 1, gdy plik wymagałby zmian (nie łączy się z `-d` ani `-i`) |
| `-r`, `--recursive` | rekurencja po katalogach |
| `-l START-END` | tylko wskazany zakres wierszy (numeracja od 1) |
| `-e WZORZEC` | wykluczenie plików (opcję można powtarzać) |
| `--style STYL` | nazwa stylu albo plik ze stylem |
| `--style-help` | lista parametrów stylu |
| `--no-local-style` | nie szukaj `.style.yapf`, `setup.cfg`, `pyproject.toml` |
| `-p`, `--parallel` | równoległe formatowanie wielu plików |
| `-m`, `--print-modified` | lista zmienionych plików |
| `-vv`, `--verbose` | nazwy plików w trakcie pracy |

Bez argumentów plikowych yapf czyta ze standardowego wejścia i pisze na standardowe wyjście.

## 4. Pomijanie fragmentów w kodzie

Komentarze `# yapf: disable` i `# yapf: enable` wyłączają i włączają formatowanie dla bloku (np. macierze wpisane ręcznie).
Komentarz `# yapf: disable` na końcu wiersza pomija ten jeden wiersz. Używaj oszczędnie — im więcej wyłączeń, tym mniej spójny kod.

## 5. Dobór formatera

| Sytuacja | Wybór |
|---|---|
| repozytorium z konfiguracją yapf | `yapf` |
| nowy projekt lub brak konfiguracji | `ruff format` |
| potrzebny dokładnie jeden ze stylów yapf | `yapf --style` |
| kod nowszy niż Python 3.13 | `ruff format` |
| kontrola w kontroli jakości | `yapf -q` (kod wyjścia) albo `sprawdz-format.sh` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yapf` · danaco-id-0921 · plik `references/style-i-opcje.md`
