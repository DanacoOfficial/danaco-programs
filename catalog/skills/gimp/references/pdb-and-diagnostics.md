---
skill: gimp
danaco-id: danaco-id-0564
program: gimp
plik: references/pdb-and-diagnostics.md
temat: "Opcje GIMP 3.2, nazwy procedur PDB i diagnostyka przebiegu"
---

# Opcje GIMP 3.2, nazwy procedur PDB i diagnostyka przebiegu

## Kiedy czytać ten plik

Czytaj go, gdy skrypt Script-Fu zgłasza `unbound variable`, kod wyjścia 69 albo 70, ostrzeżenie o liście
argumentów, gdy przenosisz skrypt z GIMP 2.x albo gdy trzeba sprawdzić, czy procedura istnieje w tej wersji.
Zasada ogólna: uruchamiaj przez `scripts/gimp-wsad.sh` albo z `-i`, `--batch-interpreter=plug-in-script-fu-eval`
i `--quit`.

## Spis treści

- Opcje i kody wyjścia
- Nazwy PDB w GIMP 3.2 i zamienniki nazw z GIMP 2
- Zawsze `--quit`
- Czy procedura istnieje
- Własny plik skryptu `.scm`

## Opcje i kody wyjścia

| Opcja | Działanie |
|---|---|
| `-i`, `--no-interface` | bez okna — obowiązkowe na serwerze |
| `-d`, `--no-data` | bez pędzli, gradientów, deseni (szybszy start; gradienty i pędzle niedostępne w skrypcie) |
| `-f`, `--no-fonts` | bez czcionek — **tekst nie działa** (`invalid resource ID (-1)`) |
| `--batch-interpreter=plug-in-script-fu-eval` | jedyny interpreter; inna nazwa → komunikat i kod 69 |
| `-b 'KOD'` | polecenie Script-Fu; można powtarzać, wykonywane po kolei; pierwszy błąd zatrzymuje resztę |
| `--quit` | zakończ po poleceniach — bez niego proces zostaje w tle (kod 124 z `timeout`) |
| `-g PLIK`, `--gimprc=PLIK` | alternatywny gimprc użytkownika (np. `(num-processors 4)`) |
| `--pdb-compat-mode=off\|on\|warn` | tryb zgodności PDB; `on` nie przywraca nazw z GIMP 2 (`file-png-save` nadal brak) |
| `-c`, `--console-messages` | komunikaty na konsolę |
| `--dump-gimprc` | domyślne ustawienia gimprc na stdout |
| `--verbose`, `--help-all`, `--help-gegl` | diagnostyka i pełna pomoc |

Kody wyjścia (sprawdzone): `0` — polecenia wykonane; `70` — błąd w poleceniu Script-Fu (`batch command
experienced an execution error`, `Stopping at failing batch command [N]`); `69` — zła nazwa interpretera.

Nazwy PDB w GIMP 3.2 (sprawdzone `(defined? 'nazwa)`):

| Istnieją | Nie istnieją (GIMP 2.x) → zamiennik |
|---|---|
| `gimp-file-load`, `gimp-xcf-save`, `gimp-xcf-load`, `gimp-file-save` | `file-png-save` → `file-png-export` |
| `file-png-export`, `file-jpeg-export`, `file-gif-export`, `file-webp-export`, `file-pdf-export` | `gimp-image-get-active-drawable` → `gimp-image-get-selected-drawables` (wektor) |
| `gimp-drawable-merge-new-filter`, `gimp-drawable-append-new-filter` (GEGL) | `plug-in-gauss`, `plug-in-unsharp-mask` → `gegl:gaussian-blur`, `gegl:unsharp-mask` |
| `gimp-text-font` + `gimp-font-get-by-name` | `gimp-text-fontname` → `gimp-text-font` |
| `gimp-drawable-levels`, `-curves-spline`, `-desaturate`, `-brightness-contrast`, `-colorize-hsl`, `-invert`, `-threshold` | `gimp-context-set-font-size` → rozmiar w `gimp-text-font` |
| `gimp-image-select-ellipse`, `gimp-selection-invert`, `gimp-drawable-edit-clear`, `-edit-fill` | `gimp-pdb-query`, `gimp-pdb-dump` — brak; użyj `defined?` |
| `gimp-layer-create-mask`, `gimp-layer-add-mask`, `gimp-image-convert-indexed`, `file-glob`, `script-fu-drop-shadow` | |

Argumenty: procedury wtyczek (`file-*-export`) przyjmują argumenty nazwane `#:run-mode … #:image …
#:file …` (lista pozycyjna działa, ale daje ostrzeżenie `deprecated`); procedur wewnętrznych
(`gimp-file-load`, `gimp-image-*`) nie wolno wołać z nazwanymi — `Calling Internal PDB procedures with
named arguments is not authorized`, kod 70. Procedury zwracają listy — wynik bierz przez `(car …)`;
listy obiektów (warstwy, zaznaczone drawable) są wektorami (`vector-ref`, `vector->list`).

## Zawsze `--quit`

```bash
timeout 20 gimp -i -d -f --batch-interpreter=plug-in-script-fu-eval -b '(gimp-message "x")'; echo $?    # 124
gimp -i -d -f --batch-interpreter=script-fu-eval -b '(gimp-quit 0)' --quit; echo $?                      # 69
```

Bez `--quit` GIMP po wykonaniu poleceń pisze `GIMP is now running as a background process` i czeka —
tu do zabicia przez `timeout` (kod 124). Zła nazwa interpretera (`script-fu-eval` bez `plug-in-`) daje
`The procedure 'script-fu-eval' is not a valid batch interpreter. … Available interpreters are:
- plug-in-script-fu-eval (Script-fu (scheme))`; z `--quit` proces kończy się kodem 69. Kończenie przez
`-b '(gimp-quit 0)'` działa tylko, gdy wcześniejsze polecenia przejdą: błąd w pierwszym `-b` zatrzymuje
kolejne (`Stopping at failing batch command [0]`), `gimp-quit` się nie wykona i proces wisi (sprawdzone:
60 s do `timeout`). Zawsze: `--quit` i `timeout` na zewnątrz.

## Czy procedura istnieje

```bash
gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval -b "(let ((f (open-output-file \"istnieje.txt\"))) (for-each (lambda (s) (write s f) (display (if (defined? s) \" TAK\" \" NIE\") f) (newline f)) '(file-png-export file-png-save gimp-text-font gimp-text-fontname plug-in-gauss)) (close-output-port f))" --quit
cat "istnieje.txt"
```

Wynik: `file-png-export TAK`, `file-png-save NIE`, `gimp-text-font TAK`, `gimp-text-fontname NIE`,
`plug-in-gauss NIE`. `gimp-pdb-query` i `gimp-pdb-dump` w tej wersji Script-Fu nie istnieją
(`unbound variable`), więc `defined?` to najprostszy sposób sprawdzenia nazw ze starszych poradników.
`(gimp-message "tekst")` wypisuje na stderr `script-fu-Ostrzeżenie: tekst` — prosty podgląd wartości.

## Własny plik skryptu `.scm`

```bash
gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval -b "(begin (load \"/pełna/ścieżka/kompozycja.scm\") (plansza \"Tekst\" \"/pełna/ścieżka/p.xcf\" \"/pełna/ścieżka/p.png\"))" --quit
```

`load` i wywołanie funkcji muszą być w **jednym** `-b` (w `(begin …)`) i z **pełną ścieżką**: przy
`-b '(load "kompozycja.scm")' -b '(plansza …)'` pierwsze polecenie zgłosiło sukces, a drugie
`unbound variable: plansza`. TinyScheme nie ma części funkcji znanych z innych Scheme — np. `last`
(`unbound variable: last`); zamiast niej `(car (reverse lista))`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gimp` · danaco-id-0564 · plik `references/pdb-and-diagnostics.md`