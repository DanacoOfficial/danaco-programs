---
name: gimp
description: "GIMP 3.2.2 na serwerze Danaco wyłącznie wsadowo: Script-Fu (Scheme) przez `--batch-interpreter=plug-in-script-fu-eval` i zawsze `--quit` (inaczej proces wisi w tle); Python-Fu nie działa (brak modułu gi). Warstwy, maski, zaznaczenia, tekst z czcionką, filtry GEGL (rozmycie, wyostrzanie, cień), poziomy i krzywe, indeksowanie palety; odczyt i zapis XCF, eksport PNG, JPEG z jakością, GIF, WebP, PDF; wiele plików w jednym uruchomieniu. Sięgaj po ten skill przy „retusz zdjęcia skryptem Script-Fu (maski, warstwy, filtry)”, „plik XCF z warstwami do PNG”, „rozbij XCF na warstwy”, „plansza z tekstem i cieniem”, „okrągły awatar z przezroczystością”, „obróbka obrazu, której nie zrobi magick ani vips”, „automatyzacja GIMP-a”. Proste skalowanie, kadrowanie i konwersja — magick albo vips."
---

# GIMP 3.2.2 — edytor rastrowy sterowany skryptem Script-Fu

GIMP na serwerze Danaco pracuje bez okna: każde uruchomienie wykonuje polecenia Script-Fu podane
w `-b` i kończy się dzięki `--quit`. Start trwa ok. 2,2 s, więc GIMP opłaca się przy operacjach,
których nie wyrażą `magick`/`vips`, i przy przetwarzaniu wielu plików w jednym uruchomieniu.

## 1. Do czego służy i kiedy go używać

- **Kompozycje z warstwami**: tło, warstwa tekstowa z czcionką systemową, filtr GEGL na jednej
  warstwie (cień, rozmycie), zapis XCF z warstwami i spłaszczony PNG (przepis 5).
- **Pliki XCF**: spłaszczenie do PNG z renderem GIMP-a, rozbicie na osobne PNG na warstwę (przepisy 6–7).
- **Retusz skryptem**: poziomy, krzywe, desaturacja, filtry GEGL (`gegl:unsharp-mask`,
  `gegl:gaussian-blur`, `gegl:dropshadow`…), eksport JPEG z jakością (przepis 8).
- **Zaznaczenia i przezroczystość**: elipsa, odwrócenie, czyszczenie, maski warstw — np. okrągły
  awatar; indeksowanie palety i GIF (przepis 9).
- **Partia plików w jednym procesie** (`file-glob` + pętla) — 6 plików w 5,2 s zamiast 17,3 s przy
  osobnym GIMP-ie na plik (przepis 10).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Skalowanie, kadrowanie, konwersja formatu, jakość JPEG, cień, tekst na tle | `magick` (ImageMagick 7.1.2) — milisekundy zamiast ~2,2 s startu |
| Bardzo duże obrazy, miniatury, strumieniowo | `vips` (libvips 8.18) |
| Ponad 1000 gotowych filtrów artystycznych i naprawczych | `gmic` |
| Wywoływanie RAW | `darktable-cli`, `rawtherapee-cli` |
| Powiększanie AI | `realesrgan`; twarze — `danaco-twarze` (GFPGAN, CodeFormer) |
| Usuwanie tła | `rembg` |
| Pliki PSD programowo (warstwy, maski) | `python-druk` (psd-tools 1.19.0) |
| Pliki Krity (.kra) i konwersje przez Kritę | `krita` (tylko eksport i konwersja, przez `xvfb-run -a`) |
| Grafika wektorowa, SVG | `inkscape` |
| Kompresja PNG | `oxipng`, `pngquant` |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie z rejestru | `gimp` → `/danaco-nexus/danaco-programs/bin/gimp` → `/usr/bin/gimp` → `/usr/bin/gimp-3.2` (pakiet Ubuntu `gimp 3.2.2-1ubuntu0.26.04.1`) |
| Wariant bez GTK | `gimp-console` (`/usr/bin/gimp-console-3.2`, w PATH przez `/usr/bin`) — batch działa identycznie, start porównywalny (sekcja 7) |
| Wersja | `gimp --version` → `Edytor obrazów GIMP w wersji 3.2.2` (komunikaty w locale pl_PL) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, wpis `gimp` (dział `grafika`, `status: dziala`); `kiedy_NIE_uzywac`: proste skalowanie — magick/vips |
| Interpretery batch | tylko `plug-in-script-fu-eval` (Script-Fu). Wtyczki Pythona nie ładują się: `ModuleNotFoundError: No module named 'gi'` |
| Profil użytkownika | `~/.config/GIMP/3.2` (gimprc, pluginrc, scripts/, plug-ins/, tmp/) — nadpisywany przy każdym starcie; zmienna `GIMP3_DIRECTORY` wskazuje inny katalog |
| Czcionki | systemowe fontconfig (np. `DejaVu Sans Bold` z `/usr/share/fonts/truetype/dejavu`) i `/danaco-nexus/danaco-programs/zasoby/kroje` — dostępne tylko bez `-f` |
| Ekran | tryb okienkowy wymaga ekranu `:99` i odczytu `/etc/danaco/ekran/ekran.xauth`; sesje agentów nie mają grupy `ekran` (`id -Gn` → `admin`), więc okna nie używaj — wszystko wsadowo |

## 3. Pliki tymczasowe i pamięć podręczna

- Profil: domyślnie `~/.config/GIMP/3.2` — katalog istnieje i pozostaje zapisywalny mimo zamkniętego
  `~`; przy każdym uruchomieniu GIMP przepisuje tam `gimprc`, `pluginrc`, `colorrc`, `unitrc` i inne.
  Do prób i izolacji: `GIMP3_DIRECTORY="$TMPDIR/gimp-profil" gimp-console …` — świeży profil (436 KB)
  powstał przy pierwszym starcie (5,6 s zamiast 2,4 s — rejestracja wtyczek), kolejne starty już
  normalnie; domyślny profil nie został dotknięty.
- `gimp-console --dump-gimprc` pokazuje: `temp-path "${gimp_temp_dir}"`, `swap-path "${gimp_cache_dir}"`,
  `tile-cache-size 65746014k` (połowa RAM), `num-processors 32`. Przy obrazach z testów (do 6000×4000)
  GIMP nie założył katalogu w `$XDG_CACHE_HOME` (`/danaco-nexus/danaco-cache/konta/$USER/xdg`) — swap nie był
  potrzebny.
- Własne skrypty `.scm` trzymaj w projekcie albo w `$TMPDIR` i ładuj pełną ścieżką przez `(load "…")`
  (przepis 4); nie kopiuj ich do `~/.config/GIMP/3.2/scripts`.
- Wyniki prób w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nigdy w `~` ani w `/usr`.

## 4. Przegląd opcji i podkomend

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

Nazwy PDB w GIMP 3.2 (sprawdzone `(defined? 'nazwa)`, przepis 3):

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

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 (GIMP 3.2.2, load average 20–30) w `$TMPDIR/gimp`. W przepisach
`G='gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval'`; dla tekstu bez `-f`. Log GIMP-a
zawiera stały szum (ostrzeżenia `ModuleNotFoundError: No module named 'gi'`, `gimp_wire_read(): unexpected
EOF`, `resource name is invalid`, `g_object_unref: assertion`) — oceniaj wynik po kodzie wyjścia, linii
`batch command executed successfully` i pliku wynikowym.

### Przepis 1. Skalowanie i eksport (wywołanie z rejestru)

```bash
gimp -i -d -f --batch-interpreter=plug-in-script-fu-eval -b '(let* ((i (car (gimp-file-load RUN-NONINTERACTIVE "we.png" "we.png")))) (gimp-image-scale i 800 600) (gimp-image-flatten i) (file-png-export RUN-NONINTERACTIVE i "wy.png"))' --quit
magick identify wy.png
```

Wynik: `batch command executed successfully`, kod 0, 3,7 s, `wy.png PNG 800x600`. Dodatkowo ostrzeżenie
`Calling Plug-In PDB procedures with arguments as an ordered list is deprecated. Please use named
arguments: (file-png-export #:run-mode 1 #:image 1 #:file wy.png)` oraz `a stray image seems to have been
left around` — obraz nie został usunięty. Wersja bez ostrzeżeń:

```bash
$G -b '(let* ((i (car (gimp-file-load RUN-NONINTERACTIVE "we.png")))) (gimp-image-scale i 320 200) (file-png-export #:run-mode RUN-NONINTERACTIVE #:image i #:file "wy-named.png") (gimp-image-delete i))' --quit
```

Wynik: kod 0, `wy-named.png PNG 320x200`, bez ostrzeżeń o liście i o porzuconym obrazie.

### Przepis 2. Zawsze `--quit` — co się dzieje bez niego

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

### Przepis 3. Czy procedura istnieje w tej wersji

```bash
$G -b "(let ((f (open-output-file \"$TMPDIR/gimp/istnieje.txt\"))) (for-each (lambda (s) (write s f) (display (if (defined? s) \" TAK\" \" NIE\") f) (newline f)) '(file-png-export file-png-save gimp-text-font gimp-text-fontname plug-in-gauss)) (close-output-port f))" --quit
cat "$TMPDIR/gimp/istnieje.txt"
```

Wynik: `file-png-export TAK`, `file-png-save NIE`, `gimp-text-font TAK`, `gimp-text-fontname NIE`,
`plug-in-gauss NIE`. `gimp-pdb-query` i `gimp-pdb-dump` w tej wersji Script-Fu nie istnieją
(`unbound variable`), więc `defined?` to najprostszy sposób sprawdzenia nazw ze starszych poradników.
`(gimp-message "tekst")` wypisuje na stderr `script-fu-Ostrzeżenie: tekst` — prosty podgląd wartości.

### Przepis 4. Własny plik skryptu `.scm`

```bash
$G -b "(begin (load \"$TMPDIR/gimp/kompozycja.scm\") (plansza \"Tekst\" \"$TMPDIR/gimp/p.xcf\" \"$TMPDIR/gimp/p.png\"))" --quit
```

`load` i wywołanie funkcji muszą być w **jednym** `-b` (w `(begin …)`) i z **pełną ścieżką**: przy
`-b '(load "kompozycja.scm")' -b '(plansza …)'` pierwsze polecenie zgłosiło sukces, a drugie
`unbound variable: plansza`. TinyScheme nie ma części funkcji znanych z innych Scheme — np. `last`
(`unbound variable: last`); zamiast niej `(car (reverse lista))`.

### Przepis 5. Plansza: tło, tekst z polskimi znakami, cień GEGL, XCF i PNG

```scheme
; kompozycja.scm - plansza 800x400: tlo, tekst, cien GEGL; zapis XCF i PNG
(define (plansza napis wyj-xcf wyj-png)
  (let* ((img (car (gimp-image-new 800 400 RGB)))
         (tlo (car (gimp-layer-new img "tlo" 800 400 RGB-IMAGE 100 LAYER-MODE-NORMAL))))
    (gimp-image-insert-layer img tlo 0 0)
    (gimp-context-set-foreground '(30 58 138))
    (gimp-drawable-fill tlo FILL-FOREGROUND)
    (gimp-context-set-foreground '(255 255 255))
    (let* ((font (car (gimp-font-get-by-name "DejaVu Sans Bold")))
           (tekst (car (gimp-text-font img -1 0 0 napis 0 TRUE 72 font))))
      (gimp-item-set-name tekst "napis")
      (gimp-layer-set-offsets tekst 60 150)
      (gimp-drawable-merge-new-filter tekst "gegl:dropshadow" 0 LAYER-MODE-REPLACE 1.0
        "x" 6.0 "y" 6.0 "radius" 8.0 "opacity" 0.9))
    (gimp-xcf-save RUN-NONINTERACTIVE img wyj-xcf)
    (let ((kopia (car (gimp-image-duplicate img))))
      (gimp-image-flatten kopia)
      (file-png-export #:run-mode RUN-NONINTERACTIVE #:image kopia #:file wyj-png)
      (gimp-image-delete kopia))
    (gimp-image-delete img)))
```

```bash
gimp-console -i -d --batch-interpreter=plug-in-script-fu-eval \
  -b "(begin (load \"$PWD/kompozycja.scm\") (plansza \"Zażółć Danaco\" \"$PWD/plansza.xcf\" \"$PWD/plansza.png\"))" --quit
```

Wynik: 3,0 s, `plansza.png` 800×400 z białym napisem „Zażółć Danaco” z cieniem na granatowym tle
(obejrzane), `plansza.xcf` 64 KB z warstwami `napis` i `tlo`. Dwie pułapki po drodze: z `-f` —
`runtime: invalid resource ID (-1)` (czcionka nie istnieje, bo `-f` wyłącza czcionki); `"opacity" 1.2` —
`argument 12 … has value 1,200000 out of range: 0,000000 to 1,000000` (GIMP ogranicza krycie cienia do 0–1).
Parametry filtra podaje się parami `"nazwa" wartość` po stałych `0 LAYER-MODE-REPLACE 1.0`.

### Przepis 6. XCF do PNG — render GIMP-a

```bash
$G -b "(let* ((i (car (gimp-file-load RUN-NONINTERACTIVE \"$PWD/plansza.xcf\")))) (gimp-image-flatten i) (file-png-export #:run-mode RUN-NONINTERACTIVE #:image i #:file \"$PWD/z-xcf.png\") (gimp-image-delete i))" --quit
magick compare -metric AE z-xcf.png plansza.png null:        # 0
magick plansza.xcf -background none -layers flatten z-magick.png
magick compare -metric AE z-magick.png plansza.png null:      # 49602 (15,5%)
```

Wynik: spłaszczenie w GIMP-ie jest identyczne z PNG z przepisu 5 (0 różnych pikseli). ImageMagick też
czyta XCF i wizualnie dał podobną planszę, ale różną w 49 602 pikselach (15,5%). Gdy XCF ma być
odtworzony wiernie (tryby mieszania, filtry, maski) — GIMP.

### Przepis 7. Każda warstwa XCF jako osobny PNG

```scheme
; warstwy.scm
(define (warstwy-do-png plik katalog)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE plik)))
         (wynik (gimp-image-get-layers img)))
    (for-each
      (lambda (w)
        (let* ((nazwa (car (gimp-item-get-name w)))
               (nowy (car (gimp-image-new (car (gimp-drawable-get-width w)) (car (gimp-drawable-get-height w)) RGB)))
               (kopia (car (gimp-layer-new-from-drawable w nowy))))
          (gimp-image-insert-layer nowy kopia 0 0)
          (gimp-layer-set-offsets kopia 0 0)
          (file-png-export #:run-mode RUN-NONINTERACTIVE #:image nowy #:file (string-append katalog "/" nazwa ".png"))
          (gimp-image-delete nowy)))
      (vector->list (car wynik)))
    (gimp-image-delete img)))
```

```bash
mkdir -p warstwy && $G -b "(begin (load \"$PWD/warstwy.scm\") (warstwy-do-png \"$PWD/plansza.xcf\" \"$PWD/warstwy\"))" --quit
```

Wynik: `warstwy/napis.png` 640×136 (warstwa tekstu z miejscem na cień) i `warstwy/tlo.png` 800×400.
`gimp-image-get-layers` zwraca w GIMP 3 **jeden** element — wektor warstw (bez licznika jak w GIMP 2),
stąd `(vector->list (car wynik))`. Nazwy plików biorą się z nazw warstw — przed eksportem usuń z nich
`/` i spacje, jeśli trzeba.

### Przepis 8. Retusz zdjęcia: poziomy, wyostrzanie, rozmycie, JPEG z jakością

```scheme
; retusz.scm
(define (retusz wej wyj)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE wej)))
         (w (vector-ref (car (gimp-image-get-selected-drawables img)) 0)))
    (gimp-drawable-levels w HISTOGRAM-VALUE 0.05 0.95 TRUE 1.1 0.0 1.0 TRUE)
    (gimp-drawable-merge-new-filter w "gegl:unsharp-mask" 0 LAYER-MODE-REPLACE 1.0 "std-dev" 2.0 "scale" 0.8)
    (gimp-image-scale img 800 799)
    (file-jpeg-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj #:quality 0.85)
    (gimp-image-delete img)))
(define (rozmyj wej wyj sigma)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE wej)))
         (w (vector-ref (car (gimp-image-get-selected-drawables img)) 0)))
    (gimp-drawable-merge-new-filter w "gegl:gaussian-blur" 0 LAYER-MODE-REPLACE 1.0 "std-dev-x" sigma "std-dev-y" sigma)
    (file-png-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj)
    (gimp-image-delete img)))
```

Wynik na zdjęciu 1200×1198: `foto-retusz.jpg` 800×799 z jakością 85 (`magick identify -format '%Q'`),
rozmycie σ = 8 obniżyło odchylenie standardowe laplasjanu (miara ostrości) z 0,0125 do 0,0005; oba
w jednym uruchomieniu, 6,7 s. Filtry GEGL działają przez `gimp-drawable-merge-new-filter` (od razu
wtapiane w piksele) — dawne `plug-in-gauss` i `plug-in-unsharp-mask` nie istnieją.

### Przepis 9. Okrągły awatar z przezroczystością i GIF 16 kolorów

```scheme
; awatar.scm
(define (awatar wej wyj-png wyj-gif rozmiar)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE wej)))
         (s (car (gimp-image-get-width img)))
         (h (car (gimp-image-get-height img)))
         (bok (min s h)))
    (gimp-image-crop img bok bok (/ (- s bok) 2) (/ (- h bok) 2))
    (gimp-image-scale img rozmiar rozmiar)
    (let ((w (vector-ref (car (gimp-image-get-selected-drawables img)) 0)))
      (gimp-layer-add-alpha w)
      (gimp-image-select-ellipse img CHANNEL-OP-REPLACE 0 0 rozmiar rozmiar)
      (gimp-selection-invert img)
      (gimp-drawable-edit-clear w)
      (gimp-selection-none img))
    (file-png-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj-png)
    (gimp-image-convert-indexed img CONVERT-DITHER-FS CONVERT-PALETTE-GENERATE 16 FALSE FALSE "")
    (file-gif-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj-gif)
    (gimp-image-delete img)))
```

Wynik (rozmiar 256): `awatar.png` 256×256 RGBA, piksel narożnika `alfa=0`; `awatar.gif` 17 kolorów
(16 + przezroczysty), narożnik przezroczysty; 3,6 s. Bez `gimp-layer-add-alpha` czyszczenie
wypełniłoby narożniki kolorem tła zamiast przezroczystości.

### Przepis 10. Wiele plików w jednym uruchomieniu

```scheme
; partia.scm - skala do szerokości 600 i JPEG dla plików pasujących do wzorca
(define (partia wzorzec katalog-wyj)
  (let ((pliki (car (file-glob wzorzec 1))))
    (for-each
      (lambda (plik)
        (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE plik)))
               (s (car (gimp-image-get-width img)))
               (h (car (gimp-image-get-height img)))
               (nazwa (car (reverse (strbreakup plik "/")))))
          (gimp-image-scale img 600 (/ (* h 600) s))
          (gimp-image-flatten img)
          (file-jpeg-export #:run-mode RUN-NONINTERACTIVE #:image img
                            #:file (string-append katalog-wyj "/" nazwa ".jpg") #:quality 0.8)
          (gimp-image-delete img)))
      (if (vector? pliki) (vector->list pliki) pliki))))
```

```bash
$G -b "(begin (load \"$PWD/partia.scm\") (partia \"$PWD/partia/*.png\" \"$PWD/wyniki-partii\"))" --quit
```

Wynik: 6 plików 1200×800 → 6 JPEG w 5,2 s; ta sama praca z osobnym `gimp-console` na każdy plik
(pętla powłoki) — 17,3 s. Katalog wyjściowy musi istnieć (`mkdir -p`). `gimp-image-delete` w pętli
zwalnia pamięć — bez niego każdy obraz zostaje do końca procesu.

### Przepis 11. Izolowany profil do prób

```bash
GIMP3_DIRECTORY="$TMPDIR/gimp-profil" gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval -b '(gimp-message "ok")' --quit
du -sh "$TMPDIR/gimp-profil"
```

Wynik: profil 436 KB (`gimprc`, `pluginrc`, `scripts`, `plug-ins`, `tmp`…), pierwszy start 5,6 s,
drugi 2,4 s. Przydatne, gdy skrypt zmienia ustawienia (`gimprc`), gdy testujesz własne wtyczki albo
gdy konto nie ma jeszcze `~/.config/GIMP`.

### Przepis 12. Ograniczenie wątków przez gimprc

```bash
echo '(num-processors 4)' > "$TMPDIR/gimp/gimprc-4"
gimp-console -i -d -f -g "$TMPDIR/gimp/gimprc-4" --batch-interpreter=plug-in-script-fu-eval -b '…' --quit
```

Wynik na obrazie 6000×4000 z `gegl:gaussian-blur` σ = 20 i eksportem PNG: domyślnie (32 wątki) 5,45 s,
208% CPU, 784 MB; z `num-processors 4` — 10,7 s, 128% CPU, 779 MB. Pamięć zależy od obrazu, nie od
wątków. `-g` podmienia cały gimprc użytkownika — dopisz do pliku inne potrzebne ustawienia.

## 6. Integracja z innymi programami serwera

- **`magick`**: przygotowanie wejścia (np. obraz testowy `magick -size 640x400 gradient:…`), kontrola
  wyniku (`identify`, `compare -metric AE`, jakość `%Q`, alfa piksela `%[fx:p{x,y}.a]`), proste operacje
  przed i po GIMP-ie.
- **`vips`**: miniatury i skalowanie dużych serii po retuszu w GIMP-ie.
- **`oxipng`/`pngquant`**: kompresja PNG z GIMP-a (GIMP zapisuje PNG bez agresywnej optymalizacji).
- **`python-druk`** (psd-tools): gdy wejściem jest PSD — rozbicie warstw w Pythonie, kompozycja w GIMP-ie.
- **`krita`**: pliki `.kra` konwertuj Kritą (`xvfb-run -a`), dalszą obróbkę rób w GIMP-ie lub magick.
- **`inkscape`**: grafika wektorowa → PNG, potem warstwy i efekty rastrowe w GIMP-ie.
- **`gmic`**: filtry, których GEGL nie ma; wynik wczytuje GIMP jako warstwę.
- `bramka` nie dotyczy (GIMP nie jest narzędziem do kodu). Skrypty `.scm` trzymaj w repozytorium
  projektu i testuj przepisem 3 (`defined?`) po aktualizacji GIMP-a.

## 7. Wydajność

| Pomiar (29.09.2026, load average 26–30) | Wynik |
|---|---|
| start `gimp -i -d -f` / `gimp-console -i -d -f` | 2,2 s / 2,2 s, ok. 420 MB RAM |
| start `gimp-console -i -d` (z czcionkami) / `-i` (z danymi) | 2,2–2,3 s, 461 MB / 2,6–2,7 s, 484 MB |
| pierwszy start ze świeżym profilem | 5,6 s |
| 6 plików 1200×800 → JPEG: jeden proces / proces na plik | 5,2 s / 17,3 s |
| 6000×4000, gauss σ 20 + PNG: 32 wątki / 4 wątki | 5,45 s / 10,7 s, ok. 780 MB |

- Koszt startu dominuje przy małych obrazach — grupuj pliki w jednym uruchomieniu (przepis 10).
- `-d -f` skracają start i pamięć, ale `-f` wyłącza tekst, a `-d` pędzle i gradienty.
- GIMP domyślnie bierze 32 wątki i do połowy RAM na pamięć kafelków; na współdzielonym serwerze
  ogranicz `num-processors` (przepis 12) i uruchamiaj przez `nice -n 19 timeout …`.
- Eksport PNG dużych obrazów jest jednowątkowy — przy ogromnych plikach to on bywa wąskim gardłem.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Proces nie kończy się, `GIMP is now running as a background process` | brak `--quit` albo błąd przed `(gimp-quit 0)` | zawsze `--quit` i `timeout` (przepis 2) |
| `The procedure 'script-fu-eval' is not a valid batch interpreter`, kod 69 | zła nazwa interpretera | `--batch-interpreter=plug-in-script-fu-eval` |
| `unbound variable: file-png-save` / `gimp-image-get-active-drawable` / `plug-in-gauss` / `gimp-text-fontname` | nazwy z GIMP 2.x | zamienniki z tabeli w sekcji 4; sprawdzaj `defined?` |
| `Calling Internal PDB procedures with named arguments is not authorized`, kod 70 | `#:` przy procedurze wewnętrznej | nazwane argumenty tylko dla `file-*-export` i innych wtyczek |
| ostrzeżenie `arguments as an ordered list is deprecated` | pozycyjne argumenty wtyczki | `#:run-mode … #:image … #:file …` |
| `runtime: invalid resource ID (-1)` przy tekście | `-f` (brak czcionek) albo zła nazwa czcionki | uruchom bez `-f`, nazwę sprawdź `fc-list` |
| `argument N … out of range` | wartość parametru poza zakresem (np. krycie cienia > 1) | popraw wartość wg komunikatu |
| `unbound variable: plansza` po `(load "…")` | load w osobnym `-b` lub ścieżka względna | `(begin (load "/pełna/ścieżka.scm") (funkcja …))` |
| `unbound variable: last` | brak funkcji w TinyScheme | `(car (reverse l))` |
| `INFO: a stray image seems to have been left around` | obraz nieusunięty | `(gimp-image-delete img)` na końcu |
| `ModuleNotFoundError: No module named 'gi'` w logu | wtyczki Pythona bez PyGObject | szum — ignoruj; Python-Fu niedostępny |
| Narożniki awatara mają kolor zamiast przezroczystości | warstwa bez kanału alfa | `gimp-layer-add-alpha` przed czyszczeniem |
| Wynik spłaszczenia XCF w magick różni się od GIMP-a | inny renderer XCF | spłaszczaj w GIMP-ie (przepis 6) |

## 9. Checklista

- [ ] Czy zadania nie zrobi szybciej `magick`/`vips`/`gmic`? GIMP — gdy potrzebne warstwy, XCF, GEGL, zaznaczenia.
- [ ] Wywołanie: `-i`, `--batch-interpreter=plug-in-script-fu-eval`, `--quit`, zewnętrzny `timeout`.
- [ ] `-f` tylko gdy nie ma tekstu; `-d` tylko gdy nie są potrzebne pędzle i gradienty.
- [ ] Nazwy procedur z GIMP 3 (sprawdzone `defined?`), nazwane argumenty tylko dla wtyczek.
- [ ] Skrypt `.scm` ładowany pełną ścieżką w tym samym `-b` co wywołanie.
- [ ] Każdy obraz usuwany `gimp-image-delete`; partie plików w jednym procesie.
- [ ] Kod wyjścia 0 i `batch command executed successfully`; wynik sprawdzony `magick identify`/`compare`.
- [ ] Na współdzielonym serwerze ograniczone `num-processors` i `nice`; próby z `GIMP3_DIRECTORY` w `$TMPDIR`.
- [ ] Wyniki w `$TMPDIR` albo w projekcie, nic w `~` poza profilem GIMP-a.

## 10. Ścieżka nauki

1. **Uruchomienie.** Przepisy 1–2: skalowanie z rejestru i wersja z nazwanymi argumentami; celowo
   pomiń `--quit` (z `timeout 20`) i podaj złą nazwę interpretera — zapamiętaj kody 124 i 69.
2. **PDB GIMP-a 3.** Przepis 3: sprawdź `defined?` dla nazw ze starego poradnika i znajdź zamienniki;
   poćwicz `car`, `vector-ref`, `vector->list` na wynikach `gimp-image-get-layers`
   i `gimp-image-get-selected-drawables`.
3. **Pliki skryptów.** Przepis 4 i 5: własny `.scm` z funkcją, `load` pełną ścieżką, tekst z czcionką,
   cień GEGL; zapis XCF i PNG.
4. **XCF i warstwy.** Przepisy 6–7: spłaszczenie, rozbicie warstw, porównanie z magick przez `compare`.
5. **Retusz i zaznaczenia.** Przepisy 8–9: poziomy, filtry GEGL z parametrami, zaznaczenie elipsy,
   kanał alfa, indeksowanie palety.
6. **Produkcja.** Przepisy 10–12: partia plików w jednym procesie, izolowany profil, limit wątków;
   pomiar czasu `/usr/bin/time` i porównanie z tym samym zadaniem w `magick`.

## 11. Licencja

GIMP — GNU GPL w wersji 3 lub późniejszej (`gimp --license`); GEGL i babl — licencje LGPL (niesprawdzone na serwerze). Pakiet z repozytorium
Ubuntu, bez modeli AI i bez ograniczeń użycia komercyjnego.
