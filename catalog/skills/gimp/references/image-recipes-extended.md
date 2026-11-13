---
skill: gimp
danaco-id: danaco-id-0564
program: gimp
plik: references/image-recipes-extended.md
temat: "Receptury obrazu GIMP: plansza z tekstem, XCF, retusz, awatar, partia"
---

# Receptury obrazu GIMP: plansza z tekstem, XCF, retusz, awatar, partia

## Kiedy czytać ten plik

Czytaj go, gdy zadanie wymaga warstw, tekstu z cieniem, odczytu i zapisu XCF, rozbicia warstw, retuszu filtrami GEGL,
okrągłego awatara z przezroczystością albo seryjnego przetwarzania plików w jednym uruchomieniu. Kod każdej receptury
leży w `scripts/*.scm`; wywołanie ładuje plik pełną ścieżką i funkcję w tym samym `-b`. Zmienna `G` w przykładach to
`gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval` (dla tekstu bez `-f`). Log GIMP-a ma stały szum
(`ModuleNotFoundError: No module named 'gi'`, `gimp_wire_read(): unexpected EOF`, `g_object_unref: assertion`), więc
oceniaj wynik po kodzie wyjścia, linii `batch command executed successfully` i pliku wynikowym.

## Spis treści

- Skalowanie i eksport
- Plansza z tekstem, cieniem GEGL, XCF i PNG
- XCF do PNG
- Każda warstwa XCF jako osobny PNG
- Retusz zdjęcia
- Okrągły awatar i GIF
- Wiele plików w jednym uruchomieniu

## Skalowanie i eksport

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

## Plansza z tekstem, cieniem GEGL, XCF i PNG



```bash
gimp-console -i -d --batch-interpreter=plug-in-script-fu-eval \
  -b "(begin (load \"$SKILL_DIR/scripts/kompozycja.scm\") (plansza \"Zażółć Danaco\" \"plansza.xcf\" \"plansza.png\"))" --quit
```

Wynik: 3,0 s, `plansza.png` 800×400 z białym napisem „Zażółć Danaco” z cieniem na granatowym tle
(obejrzane), `plansza.xcf` 64 KB z warstwami `napis` i `tlo`. Dwie pułapki po drodze: z `-f` —
`runtime: invalid resource ID (-1)` (czcionka nie istnieje, bo `-f` wyłącza czcionki); `"opacity" 1.2` —
`argument 12 … has value 1,200000 out of range: 0,000000 to 1,000000` (GIMP ogranicza krycie cienia do 0–1).
Parametry filtra podaje się parami `"nazwa" wartość` po stałych `0 LAYER-MODE-REPLACE 1.0`.

## XCF do PNG

```bash
$G -b "(let* ((i (car (gimp-file-load RUN-NONINTERACTIVE \"plansza.xcf\")))) (gimp-image-flatten i) (file-png-export #:run-mode RUN-NONINTERACTIVE #:image i #:file \"z-xcf.png\") (gimp-image-delete i))" --quit
magick compare -metric AE z-xcf.png plansza.png null:        # 0
magick plansza.xcf -background none -layers flatten z-magick.png
magick compare -metric AE z-magick.png plansza.png null:      # 49602 (15,5%)
```

Wynik: spłaszczenie w GIMP-ie jest identyczne z `plansza.png` z przepisu „Plansza z tekstem, cieniem GEGL, XCF i PNG” (0 różnych pikseli). ImageMagick też
czyta XCF i wizualnie dał podobną planszę, ale różną w 49 602 pikselach (15,5%). Gdy XCF ma być
odtworzony wiernie (tryby mieszania, filtry, maski) — GIMP.

## Każda warstwa XCF jako osobny PNG



```bash
mkdir -p warstwy && $G -b "(begin (load \"$SKILL_DIR/scripts/warstwy.scm\") (warstwy-do-png \"plansza.xcf\" \"warstwy\"))" --quit
```

Wynik: `warstwy/napis.png` 640×136 (warstwa tekstu z miejscem na cień) i `warstwy/tlo.png` 800×400.
`gimp-image-get-layers` zwraca w GIMP 3 **jeden** element — wektor warstw (bez licznika jak w GIMP 2),
stąd `(vector->list (car wynik))`. Nazwy plików biorą się z nazw warstw — przed eksportem usuń z nich
`/` i spacje, jeśli trzeba.

## Retusz zdjęcia



Wynik na zdjęciu 1200×1198: `foto-retusz.jpg` w oryginalnym rozmiarze z jakością 85 (`magick identify -format '%Q'`),
rozmycie σ = 8 obniżyło odchylenie standardowe laplasjanu (miara ostrości) z 0,0125 do 0,0005; oba
w jednym uruchomieniu, 6,7 s. Filtry GEGL działają przez `gimp-drawable-merge-new-filter` (od razu
wtapiane w piksele) — dawne `plug-in-gauss` i `plug-in-unsharp-mask` nie istnieją.

## Okrągły awatar i GIF



Wynik (rozmiar 256): `awatar.png` 256×256 RGBA, piksel narożnika `alfa=0`; `awatar.gif` 17 kolorów
(16 + przezroczysty), narożnik przezroczysty; 3,6 s. Bez `gimp-layer-add-alpha` czyszczenie
wypełniłoby narożniki kolorem tła zamiast przezroczystości.

## Wiele plików w jednym uruchomieniu



```bash
$G -b "(begin (load \"$SKILL_DIR/scripts/partia.scm\") (partia \"partia/*.png\" \"wyniki-partii\"))" --quit
```

Wynik: 6 plików 1200×800 → 6 JPEG w 5,2 s; ta sama praca z osobnym `gimp-console` na każdy plik
(pętla powłoki) — 17,3 s. Katalog wyjściowy musi istnieć (`mkdir -p`). `gimp-image-delete` w pętli
zwalnia pamięć — bez niego każdy obraz zostaje do końca procesu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gimp` · danaco-id-0564 · plik `references/image-recipes-extended.md`