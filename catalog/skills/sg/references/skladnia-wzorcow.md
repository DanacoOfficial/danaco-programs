---
skill: sg
danaco-id: danaco-id-0880
program: sg
plik: references/skladnia-wzorcow.md
temat: "Składnia wzorców i poleceń ast-grep dostępna przez sg"
---

# Składnia wzorców i poleceń ast-grep dostępna przez sg

## Kiedy czytać ten plik

Czytaj go, gdy instrukcja lub skrypt używa `sg` i trzeba zrozumieć wzorce, przepisywanie, reguły YAML i kody wyjścia bez sięgania do osobnej paczki programu `ast-grep`. `sg` jest tą samą
binarką co `ast-grep` 0.45.3, więc wszystkie polecenia i opcje działają identycznie; różni się tylko ostrzeżeniem o wycofaniu na stderr.

## Spis treści

- Wzorce
- Polecenia
- Opcje
- Kody wyjścia
- Reguły YAML
- Pułapki wzorców

## Wzorce

Wzorzec wygląda jak kod: `$X` to jeden węzeł, `$$$X` dowolnie wiele węzłów (argumenty, instrukcje), `$_` węzeł bez przechwytywania. Dopasowanie idzie po drzewie składni (tree-sitter), więc komentarze i napisy
nie są dopasowywane: `console.log($$$A)` nie trafi w `// console.log("x")` ani w `"console.log(x)"`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `sg run -p WZORZEC -l JĘZYK [ŚCIEŻKI]` | jednorazowe wyszukanie; `-r ZAMIENNIK` pokazuje diff, `-U` zapisuje |
| `sg scan -r REGUŁA.yml` lub `-c sgconfig.yml` | reguły YAML z komunikatem, wagą i `fix` |
| `sg test` | testy reguł (`valid` i `invalid`, snapshoty) |
| `sg outline PLIK` | symbole pliku: klasy, funkcje, importy, sygnatury |

## Opcje

| Opcja | Działanie |
|---|---|
| `-l JĘZYK` | język wzorca; konieczny przy `--stdin` i nietypowych rozszerzeniach (inaczej brak dopasowań albo kod 3) |
| `--json=stream` | jeden obiekt JSON na wiersz: `file`, `range` (od 0), `text`, `metaVariables` |
| `--stdin` | kod z potoku, z `--lang` |
| `--selector KIND`, `-k KIND` | wybór węzła z wzorca w kontekście; szukanie po typie węzła |
| `--debug-query=ast` | drzewo wzorca (wymaga `--lang`) |
| `--globs '!**/gen/**'`, `--no-ignore vcs` | zakres plików; `.gitignore` działa tylko w repozytorium git |
| `-j N` | liczba wątków; na wspólnym serwerze `-j 2` do `-j 4` |
| `--color never` | brak kolorów w logach |
| `-i` | tryb interaktywny; w automatyzacji zawiesza skrypt |

## Kody wyjścia

`run`: 0 są trafienia, 1 brak trafień; `scan`: 1 gdy jest diagnostyka `error`; `test`: 4 nieudany test; 3 błąd użycia (np. `--stdin` bez `--lang`).

## Reguły YAML

Minimalna reguła: `id`, `language`, `rule: {pattern: …}`, `message`, `severity` i opcjonalnie `fix`. Relacje `inside` i `has` domyślnie sprawdzają jeden poziom, więc dopisuj `stopBy: end`.
`constraints` filtrują po dopasowaniu i nie próbują kolejnych argumentów wchodzących w `$$$`. Przykład: `rule: {pattern: "$A == null"}` z `fix: "$A === null"`.

## Pułapki wzorców

- Zamiennik bez średnika gubi średnik dopasowanego węzła: wzorzec `var $N = $V;` ze średnikiem w zamienniku `let $N = $V;`.
- ast-grep nie zna typów ani importów: po codemodzie uruchom kompilator, testy i formater (w Go `goimports`).
- W Go `fmt.Println($$$A)` parsuje się jako konwersja typu; użyj kontekstu `-p 'func f() { fmt.Println($$$A) }' --selector call_expression`.
- `-r` bez `-U` tylko pokazuje diff; zapis dopiero po przejrzeniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sg` · danaco-id-0880 · plik `references/skladnia-wzorcow.md`
