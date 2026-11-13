---
name: gimp
description: "GIMP 3.2.2 edytuje obrazy rastrowe wsadowo na serwerze, wyłącznie skryptami Script-Fu (Scheme) przez --batch-interpreter=plug-in-script-fu-eval i zawsze z --quit (inaczej proces wisi w tle); Python-Fu nie działa. Warstwy, maski, zaznaczenia, tekst z czcionką, filtry GEGL (rozmycie, wyostrzanie, cień), poziomy i krzywe, indeksowanie palety, odczyt i zapis XCF, eksport PNG, JPEG, GIF, WebP i PDF, seria plików w jednym uruchomieniu. Używaj, gdy trzeba zrobić retusz skryptem, złożyć planszę z tekstem i cieniem, spłaszczyć lub rozbić XCF na warstwy, zrobić okrągły awatar z przezroczystością albo zautomatyzować GIMP-a. Proste skalowanie, kadrowanie i konwersję robi magick lub vips."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0564
  program: gimp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "3.2.2"
---

# gimp

GIMP na serwerze pracuje bez okna: każde uruchomienie wykonuje polecenia Script-Fu z `-b` i kończy się dzięki `--quit`.
Start trwa około 2,2 s, więc GIMP opłaca się przy operacjach, których nie wyrażą `magick` ani `vips` (warstwy,
tryby mieszania, XCF, filtry GEGL, zaznaczenia, maski), i przy seriach plików w jednym procesie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gimp` → `/danaco-nexus/danaco-programs/bin/gimp` → `/usr/bin/gimp-3.2`; wariant bez GTK `gimp-console` |
| wersja | 3.2.2, komunikaty w locale pl_PL |
| interpreter | tylko `plug-in-script-fu-eval`; Python-Fu nie ładuje się (`No module named 'gi'`) |
| profil | `~/.config/GIMP/3.2`, przepisywany przy każdym starcie; inny katalog przez `GIMP3_DIRECTORY` |
| ekran | sesje agentów nie mają grupy `ekran`, więc okna nie używaj; wszystko wsadowo |
| pamięć i wątki | domyślnie 32 wątki i połowa RAM na kafelki; na wspólnym serwerze ograniczaj (`-w 4`) |

Kiedy co innego: skalowanie, kadrowanie, konwersja, napis na tle — `magick`; duże obrazy i miniatury — `vips`; setki
filtrów artystycznych — `gmic`; wywoływanie RAW — `darktable-cli`, `rawtherapee-cli`; powiększanie AI — `realesrgan`;
usuwanie tła — `rembg`; pliki PSD programowo — `python-druk`; pliki `.kra` — `krita`; wektory — `inkscape`.

## Zasady wsadu

1. Zawsze `-i`, `--batch-interpreter=plug-in-script-fu-eval` i `--quit`; bez `--quit` proces zostaje w tle (kod 124 z `timeout`).
2. `-f` (bez czcionek) skraca start, ale wyłącza tekst (`invalid resource ID (-1)`); `-d` wyłącza pędzle i gradienty.
3. Nazwy z GIMP 3: `file-png-export` zamiast `file-png-save`, `gimp-text-font` zamiast `gimp-text-fontname`, filtry przez
   `gimp-drawable-merge-new-filter "gegl:…"`. Tabela zamienników i kody wyjścia (0, 69, 70, 124) są w `references/pdb-and-diagnostics.md`.
4. Procedury wtyczek (`file-*-export`) przyjmują argumenty nazwane `#:run-mode … #:image … #:file …`; procedur wewnętrznych
   (`gimp-file-load`, `gimp-image-*`) nie wolno wołać z nazwanymi (`not authorized`, kod 70).
5. `load` pliku `.scm` i wywołanie funkcji muszą być w jednym `-b` (`(begin (load "/pełna/ścieżka.scm") (funkcja …))`).
6. Każdy obraz usuwaj `gimp-image-delete`; kolejne obrazy w pętli bez tego zostają w pamięci.
7. Szum w logu (`gi`, `gimp_wire_read`, `g_object_unref`) ignoruj; oceniaj kod wyjścia, linię `batch command executed
   successfully` i plik wynikowy. `scripts/gimp-wsad.sh` robi to za Ciebie.

## Przepisy

Obraz wejściowy powstaje `magick`-iem (bez zasobów zewnętrznych).

### Skalowanie z nazwanymi argumentami

```bash przepis
magick -size 640x400 gradient:'#1e3a8a-#f59e0b' we.png
$SKILL_DIR/scripts/gimp-wsad.sh '(let* ((i (car (gimp-file-load RUN-NONINTERACTIVE "we.png")))) (gimp-image-scale i 320 200) (file-png-export #:run-mode RUN-NONINTERACTIVE #:image i #:file "wy.png") (gimp-image-delete i))'
magick identify -format '%wx%h\n' wy.png
# oczekiwane: batch command executed successfully
# oczekiwane: 320x200
```

### Plansza z tekstem, cieniem GEGL, XCF i PNG

```bash przepis
$SKILL_DIR/scripts/gimp-wsad.sh -t "(begin (load \"$SKILL_DIR/scripts/kompozycja.scm\") (plansza \"Zażółć Danaco\" \"$PWD/plansza.xcf\" \"$PWD/plansza.png\"))"
magick identify -format '%wx%h\n' plansza.png
# oczekiwane: batch command executed successfully
# oczekiwane: 800x400
```

Tło, biały napis „Zażółć Danaco” z cieniem `gegl:dropshadow` i dwie warstwy w XCF (`napis`, `tlo`). Kod w `scripts/kompozycja.scm`.

### XCF do PNG i rozbicie na warstwy

```bash przepis
$SKILL_DIR/scripts/gimp-wsad.sh -t "(begin (load \"$SKILL_DIR/scripts/kompozycja.scm\") (plansza \"Warstwy\" \"$PWD/p.xcf\" \"$PWD/p.png\"))"
mkdir warstwy
$SKILL_DIR/scripts/gimp-wsad.sh "(begin (load \"$SKILL_DIR/scripts/warstwy.scm\") (warstwy-do-png \"$PWD/p.xcf\" \"$PWD/warstwy\"))"
ls warstwy
# oczekiwane: napis.png
# oczekiwane: tlo.png
```

W GIMP 3 `gimp-image-get-layers` zwraca wektor warstw w pierwszym elemencie wyniku (stąd `(vector->list (car wynik))`).

### Okrągły awatar z przezroczystością

```bash przepis
magick -size 300x200 gradient:'#0f766e-#fde68a' foto.png
$SKILL_DIR/scripts/gimp-wsad.sh "(begin (load \"$SKILL_DIR/scripts/awatar.scm\") (awatar \"$PWD/foto.png\" \"$PWD/awatar.png\" \"$PWD/awatar.gif\" 128))"
magick identify -format '%wx%h alfa=%[fx:p{0,0}.a]\n' awatar.png
# oczekiwane: 128x128 alfa=0
```

Bez `gimp-layer-add-alpha` czyszczenie wypełniłoby narożniki kolorem tła zamiast przezroczystości.

### Seria plików w jednym procesie

```bash przepis
mkdir wejscia wyniki
for n in 1 2 3; do magick -size 1200x800 plasma:fractal wejscia/p$n.png; done
$SKILL_DIR/scripts/gimp-wsad.sh "(begin (load \"$SKILL_DIR/scripts/partia.scm\") (partia \"$PWD/wejscia/*.png\" \"$PWD/wyniki\"))"
ls wyniki | wc -l
magick identify -format '%w\n' wyniki/p1.png.jpg
# oczekiwane: 3
# oczekiwane: 600
```

Jeden proces dla serii jest około trzy razy szybszy niż proces na plik (6 plików: 5,2 s wobec 17,3 s).

### Czy procedura istnieje w tej wersji

```bash przepis
$SKILL_DIR/scripts/gimp-wsad.sh "(let ((f (open-output-file \"$PWD/istnieje.txt\"))) (for-each (lambda (s) (write s f) (display (if (defined? s) \" TAK\" \" NIE\") f) (newline f)) '(file-png-export file-png-save gimp-text-font gimp-text-fontname plug-in-gauss)) (close-output-port f))"
cat istnieje.txt
# oczekiwane: file-png-export TAK
# oczekiwane: file-png-save NIE
# oczekiwane: gimp-text-font TAK
```

`gimp-pdb-query` i `gimp-pdb-dump` w tym Script-Fu nie istnieją, więc `defined?` to najprostszy sprawdzian nazw ze starych poradników.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces nie kończy się | brak `--quit` albo błąd przed `(gimp-quit 0)` | `--quit` i zewnętrzny `timeout` |
| `unbound variable: file-png-save` i podobne | nazwy z GIMP 2 | tabela w `references/pdb-and-diagnostics.md`, `defined?` |
| `Calling Internal PDB procedures with named arguments is not authorized` | `#:` przy procedurze wewnętrznej | nazwane argumenty tylko dla wtyczek |
| `invalid resource ID (-1)` przy tekście | `-f` albo zła nazwa czcionki | bez `-f` (`gimp-wsad.sh -t`), nazwa z `fc-list` |
| `unbound variable: plansza` po `load` | `load` w osobnym `-b` albo ścieżka względna | jeden `-b` z `begin` i pełna ścieżka |
| `unbound variable: last` | TinyScheme nie ma tej funkcji | `(car (reverse lista))` |
| narożniki awatara kolorowe | warstwa bez alfa | `gimp-layer-add-alpha` |
| `ma dokładność „u16-non-linear”, natomiast spodziewana … „u8-non-linear”` przy indeksowaniu | PNG 16-bitowy (np. z `magick`) | `(gimp-image-convert-precision img PRECISION-U8-NON-LINEAR)` przed `gimp-image-convert-indexed` |

Pełna diagnoza jest w `references/error-diagnosis.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/gimp-wsad.sh` | każde uruchomienie wsadu: wymusza flagi, `nice`, `timeout`, ocenia wynik; `-t` włącza czcionki, `-w N` ogranicza wątki |
| `scripts/kompozycja.scm` | plansza z tłem, tekstem (polskie znaki), cieniem GEGL, zapis XCF i PNG |
| `scripts/warstwy.scm` | każda warstwa XCF jako osobny PNG |
| `scripts/retusz.scm` | poziomy, wyostrzanie, rozmycie GEGL i JPEG z jakością |
| `scripts/awatar.scm` | kadr kwadratowy, maska elipsy, przezroczystość, PNG i GIF 16 kolorów |
| `scripts/partia.scm` | seria plików według wzorca w jednym procesie |
| `references/pdb-and-diagnostics.md` | opcje, kody wyjścia, nazwy PDB GIMP 3.2 i zamienniki z GIMP 2, `--quit`, `defined?`, ładowanie `.scm` |
| `references/image-recipes-extended.md` | opisy wyników i pułapki receptur: skalowanie, plansza, XCF, warstwy, retusz, awatar, partia |
| `references/profile-performance-integration.md` | profil `GIMP3_DIRECTORY`, limit wątków, pomiary czasu, współpraca z magick, vips, oxipng, gmic |
| `references/error-diagnosis.md` | tabela objaw, przyczyna, naprawa dla błędów wsadu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gimp` · danaco-id-0564 · plik `SKILL.md`
