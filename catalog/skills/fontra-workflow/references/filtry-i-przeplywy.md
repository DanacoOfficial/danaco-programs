---
skill: fontra-workflow
danaco-id: danaco-id-0560
program: fontra-workflow
plik: references/filtry-i-przeplywy.md
temat: "Filtry fontra-workflow, składnia przepływu i podstawianie wartości"
---

# Filtry fontra-workflow, składnia przepływu i podstawianie wartości

## Kiedy czytać ten plik

Czytaj go, gdy składasz własny przepływ YAML: dobór filtra (podzbiór, skalowanie, scalanie, instancja, osie, zaokrąglanie, cechy), łączenie kroków, parametryzacja przez `--substitute` albo gdy przepływ
nie działa z powodu ścieżek. Wzorce w `assets/`; pełny zestaw przykładów producenta leży w `/danaco-nexus/danaco-programs/graphics/fontra/program/test-py/data/workflow-sources/*.yaml`.

## Spis treści

- Struktura przepływu
- Filtry
- Podstawianie wartości
- Ścieżki
- Opcje wiersza poleceń

## Struktura przepływu

Plik YAML (albo JSON) ma listę `steps`. Krok `input: fontra-read` czyta źródło (`source`), krok `filter: nazwa` przetwarza, krok `output: fontra-write` zapisuje (`destination`). Kroki filtrujące można
zagnieździć w kroku wejściowym (`steps:` pod `source`), wtedy dotyczą tylko tego źródła. Kilka kroków `input` łączy źródła (scalanie). Kilka plików konfiguracji podanych w wierszu poleceń jest łańczonych.

## Filtry

| Zadanie | Filtr i główne parametry |
|---|---|
| podzbiór glifów | `subset-glyphs` z `glyphNames: [A, B]` albo `glyphNamesFile: plik.txt` (po jednej nazwie w wierszu); zamiany złożone ciągną glify składowe (Ą ciągnie `uni0328`) |
| usunięcie glifów | `subset-glyphs` z `dropGlyphNames`, `drop-unreachable-glyphs`, `drop-shapes` |
| skalowanie | `scale` z `scaleFactor` (0,5 zmniejsza `xAdvance` o połowę: 749 do 374,5) |
| instancja kroju zmiennego | `instantiate` z `location: {wght: 500}` (nazwa osi, nie etykieta), zwykle po `subset-axes` |
| osie | `subset-axes` (`axisNames`), `trim-axes`, `adjust-axes`, `rename-axes`, `move-default-location`, `drop-axis-mappings` |
| scalanie | dwa kroki `input` pod rząd; powtórzony glif daje ostrzeżenie `Glyph 'B' exists in both fonts` |
| kontury | `remove-overlaps`, `convert-to-quadratics` (`maximumError`), `round-coordinates`, `decompose-composites` |
| metadane | `set-font-info` (`fontInfo: {familyName: …}`), `amend-cmap`, `set-vertical-glyph-metrics` |
| cechy i kerning | `add-features`, `generate-kern-feature`, `drop-kerning`, `subset-features`, `upconvert-legacy-kerning` |
| kontrola | `check-interpolation`, `propagate-anchors` |

Nazwy sprawdzone na dysku (katalog przykładów). Parametry konkretnego filtra czytaj w odpowiadającym mu pliku z katalogu przykładów.

## Podstawianie wartości

Ciągi `"{KLUCZ}"` w YAML zastępuje `--substitute KLUCZ:WARTOŚĆ` (wartość parsowana jako YAML, więc `GLIFY:[A,B]` daje listę, a `WSPOLCZYNNIK:0.5` liczbę). Pojedynczy `"{KLUCZ}"` w wartości zwraca wartość
w jej typie, a wewnątrz dłuższego tekstu podstawia napis. Szablony `assets/*.yaml` używają kluczy `ZRODLO`, `CEL`, `GLIFY`, `WAGA`, `WSPOLCZYNNIK`, `ZRODLO_1`, `ZRODLO_2`.

## Ścieżki

Ścieżki względne w pliku YAML liczą się od katalogu tego pliku, nie od bieżącego (`FileNotFoundError: …/assets/w3/a.fontra`), więc źródła podawaj bezwzględnie (`$PWD/…`). `destination` jest
względny do `--output-dir`, który musi istnieć (`Folder not found`).

## Opcje wiersza poleceń

`fontra-workflow konfiguracja.yaml [dalsze.yaml …] --output-dir KAT [--substitute K:W] [--continue-on-error] [--logging-level INFO] [--log-file plik] [--log-file-logging-level …]`. Z `--continue-on-error` błąd
w jednym glifie jest logowany, a glif pomijany w wyniku. Program zwraca kod 0 także przy ostrzeżeniach filtrów; błędy kończą się śladem Pythona.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontra-workflow` · danaco-id-0560 · plik `references/filtry-i-przeplywy.md`