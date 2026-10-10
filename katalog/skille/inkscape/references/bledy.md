---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/bledy.md
temat: "Inkscape – typowe błędy: objaw → przyczyna → naprawa"
---

# Inkscape – typowe błędy: objaw → przyczyna → naprawa

## Kiedy czytać ten plik

Czytaj ten plik, gdy wynik eksportu jest dziwny, brakuje pliku mimo kodu wyjścia 0, program wisi albo kończy się awarią; tabela mapuje objaw na przyczynę i naprawę.


Wszystkie objawy poniżej odtworzone lub zmierzone na serwerze 01.10.2026 (Inkscape 1.4.3), chyba że
zaznaczono inaczej.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Object with id="X" is not a visible item. Skipping.` i brak pliku, kod wyjścia 0 | id wskazuje gradient/wzorzec w `<defs>` albo pusty kontener | `--query-all` → wybierz id z niezerową szerokością; w pętli sprawdzaj istnienie pliku (`scripts/eksport-po-id.sh` robi to sam) |
| tekst w PNG/PDF innym krojem, brak komunikatu | kroju nie ma w fontconfig – Inkscape po cichu podstawia (np. „Gotham” → „Noto Sans”) | `fc-match "Krój"` przed eksportem; `zestaw-logo.sh` i `kontrola-svg.sh` zgłaszają „BRAK”; porównanie tekst→krzywe dało wtedy RMSE 12% zamiast 0,15% |
| `--export-margin=N` nic nie zmienia | w 1.4.3 opcja ignorowana (PDF, PNG, z `--export-area-drawing` i `--export-id`) | PNG: `magick … -bordercolor none -border N`; wektor: poszerz viewBox (jak w `druk-cmyk.sh`) |
| Inkscape uruchamia GUI / błąd wyświetlacza | brak jakiejkolwiek opcji `--export-*`/`-o`/`--actions` | zawsze `-o PLIK` albo `--export-type` |
| nadpisany plik wejściowy z sufiksem `_out` lub nowy plik obok źródła | brak `--export-filename` | zawsze `-o` z pełną ścieżką |
| `-w 32 -h 32` dał zniekształcony favicon z poziomego logo | wymuszenie obu wymiarów rozciąga | podaj tylko jeden wymiar albo najpierw dopełnij do kwadratu (`zestaw-logo.sh`, krok 5) |
| `object-trace` w `--actions` – proces kończy się SIGABRT (kod 134, „Emergency save”) | niestabilna wektoryzacja bez okna | `scripts/wektoryzuj.sh` / `wektoryzuj-kolory.sh` (potrace) |
| `object-set-property:fill,#000` po `select-all:all` nie zmienia barw | właściwość trafia do grup, dzieci mają własne `fill` | podmiana barw w pliku (`scripts/warianty-logo.py`) |
| `delete` w akcjach nie usuwa gradientu z `<defs>` | elementy `<defs>` nie są zaznaczalnymi obiektami | `--vacuum-defs` (usuwa nieużywane) |
| SVG po svgo wygląda inaczej | zbyt agresywne zaokrąglenie / usunięty viewBox | porównaj resvg(przed) vs resvg(po), RMSE < 1% (`zestaw-logo.sh`); svgo 4.x domyślnie zachowuje viewBox |
| różnica renderów Inkscape vs resvg ~3% RMSE | inny antyaliasing i interpolacja gradientów – to nie błąd | porównania wierności zawsze tym samym silnikiem |
| logo na stronie rozmyte | PNG 1x na ekranie 2x | SVG na WWW albo `srcset` 1x/2x/3x |
| PDF ma obraz zamiast gradientu po konwersji CMYK | Ghostscript rastruje shading przy zmianie przestrzeni barw (~360 ppi) | dopuszczalne w druku; jeśli wymagany czysty wektor – barwy płaskie albo konwersja w programie DTP |
| PNG z importu → SVG ma `<image>` | import rastra to nie wektoryzacja | potrace (`wektoryzuj*.sh`) |
| pogrubiony drobny tekst po wektoryzacji | antyaliasing + próg binaryzacji poszerza cienkie kreski | tekst odtwórz krojem i zamień na krzywe; wektoryzuj tylko znak |
| `Warning … PangoFT2FontMap` / `GtkRecentManager` na stderr | inicjalizacja GTK bez ekranu | ignoruj; oceniaj kod wyjścia i plik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/bledy.md`