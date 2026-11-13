---
skill: gimp
danaco-id: danaco-id-0564
program: gimp
plik: references/error-diagnosis.md
temat: "Diagnoza błędów GIMP w trybie wsadowym"
---

# Diagnoza błędów GIMP w trybie wsadowym

## Kiedy czytać ten plik

Czytaj go, gdy wsad GIMP-a wisi, zwraca kod różny od 0 albo kończy się komunikatem o nieznanej zmiennej, zakresie lub
zasobie. Tabela mapuje objaw na przyczynę i naprawę; kody wyjścia: 0 sukces, 70 błąd polecenia Script-Fu, 69 zła nazwa
interpretera, 124 limit czasu zewnętrznego `timeout`.

## Objawy, przyczyny, naprawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Proces nie kończy się, `GIMP is now running as a background process` | brak `--quit` albo błąd przed `(gimp-quit 0)` | zawsze `--quit` i `timeout` |
| `The procedure 'script-fu-eval' is not a valid batch interpreter`, kod 69 | zła nazwa interpretera | `--batch-interpreter=plug-in-script-fu-eval` |
| `unbound variable: file-png-save` / `gimp-image-get-active-drawable` / `plug-in-gauss` / `gimp-text-fontname` | nazwy z GIMP 2.x | zamienniki z tabeli w pliku pdb-and-diagnostics.md; sprawdzaj `defined?` |
| `Calling Internal PDB procedures with named arguments is not authorized`, kod 70 | `#:` przy procedurze wewnętrznej | nazwane argumenty tylko dla `file-*-export` i innych wtyczek |
| ostrzeżenie `arguments as an ordered list is deprecated` | pozycyjne argumenty wtyczki | `#:run-mode … #:image … #:file …` |
| `runtime: invalid resource ID (-1)` przy tekście | `-f` (brak czcionek) albo zła nazwa czcionki | uruchom bez `-f`, nazwę sprawdź `fc-list` |
| `argument N … out of range` | wartość parametru poza zakresem (np. krycie cienia > 1) | popraw wartość wg komunikatu |
| `unbound variable: plansza` po `(load "…")` | load w osobnym `-b` lub ścieżka względna | `(begin (load "/pełna/ścieżka.scm") (funkcja …))` |
| `unbound variable: last` | brak funkcji w TinyScheme | `(car (reverse l))` |
| `INFO: a stray image seems to have been left around` | obraz nieusunięty | `(gimp-image-delete img)` na końcu |
| `ModuleNotFoundError: No module named 'gi'` w logu | wtyczki Pythona bez PyGObject | szum — ignoruj; Python-Fu niedostępny |
| `Procedure execution of gimp-image-convert-indexed failed … u16-non-linear` | obraz 16-bitowy (PNG z `magick` bez `-depth 8`) | `gimp-image-convert-precision` na `PRECISION-U8-NON-LINEAR` przed indeksowaniem; `scripts/awatar.scm` robi to sam |
| Narożniki awatara mają kolor zamiast przezroczystości | warstwa bez kanału alfa | `gimp-layer-add-alpha` przed czyszczeniem |
| Wynik spłaszczenia XCF w magick różni się od GIMP-a | inny renderer XCF | spłaszczaj w GIMP-ie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gimp` · danaco-id-0564 · plik `references/error-diagnosis.md`