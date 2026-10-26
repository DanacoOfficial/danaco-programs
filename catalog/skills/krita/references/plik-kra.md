---
skill: krita
danaco-id: danaco-id-0575
program: krita
plik: references/plik-kra.md
temat: "Budowa pliku .kra, podgląd bez Krity i naprawa uszkodzonych nazw warstw"
---

# Budowa pliku .kra, podgląd bez Krity i naprawa uszkodzonych nazw warstw

## Kiedy czytać ten plik

Czytaj go, gdy dostajesz `.kra` od grafika i chcesz sprawdzić warstwy, tryby mieszania lub profil barw bez uruchamiania Krity,
gdy potrzebujesz samego podglądu spłaszczonego obrazu, gdy Krita zgłasza `Błąd analizy składni w root` albo gdy kontrolujesz,
czy plik w ogóle się otwiera.

## Spis treści

- Budowa archiwum
- Podgląd bez uruchamiania Krity
- Drzewo warstw i metadane
- Kontrola integralności pliku od grafika
- PSD z ImageMagick: nazwy warstw z bajtami NUL

## Budowa archiwum

`.kra` to ZIP: `mimetype`, `maindoc.xml` (drzewo warstw), `documentinfo.xml`, `preview.png` (miniatura), `mergedimage.png` (spłaszczony obraz
z ostatniego zapisu), katalog warstw (`Nienazwany/layers/layer2` i profil `.icc`). Uszkodzony plik zdradza brak wyniku eksportu albo błąd otwarcia w dzienniku.

## Podgląd bez uruchamiania Krity

```bash
unzip -p projekt.kra mergedimage.png > podglad.png
unzip -p projekt.kra preview.png > miniatura.png
```

To ułamek sekundy i bez Xvfb. Pełny render przez Kritę rób, gdy liczy się zgodność z aktualnym stanem warstw i efektów, bo `mergedimage.png`
powstał przy ostatnim zapisie pliku.

## Drzewo warstw i metadane

```bash
python3 $SKILL_DIR/scripts/warstwy-kra.py warstwy.kra
unzip -p projekt.kra documentinfo.xml | tr '>' '>\n' | grep -o '<[a-z-]*>[^<]\+'
```

Wynik: `obraz: 400x300 RGBA16 profil=sRGB-elle-V2-g10.icc` i warstwy (`'Tlo'`, `'Kolo'`, `'Prostokat'`, `typ=paintlayer widoczna=1 krycie=255 tryb=normal`);
z `documentinfo.xml` m.in. `initial-creator`, `editing-cycles`, `date`, `creation-date`. Tak sprawdzisz ukryte warstwy, tryby mieszania i profil barw w ułamku sekundy.

## Kontrola integralności pliku od grafika

```bash
$SKILL_DIR/scripts/eksport-krita.sh projekt.kra kontrola.png
magick compare -metric AE oryginal.png kontrola.png null:
```

Plik jest zdrowy, gdy eksport się udaje, a obraz zgadza się z oczekiwanym (w próbie 0 różnych pikseli względem obrazu, z którego powstał `.kra`).

## PSD z ImageMagick: nazwy warstw z bajtami NUL

`magick` zapisuje w PSD nazwy warstw dopełnione bajtami NUL. Eksport PSD do `.kra` się udaje, ale Krita nie odczyta potem własnego pliku:
`krita.general: Could not load "…kra": "Błąd analizy składni w root w wierszu 6, kolumna 172 …"`, kod 1. Przyczyna widoczna w XML:

```bash
unzip -p warstwy.kra maindoc.xml | sed -n 6p | cat -v | grep -o 'name="[^"]*"'    # name="Kolo^@^@^@"
python3 $SKILL_DIR/scripts/napraw-kra.py warstwy.kra naprawiony.kra
$SKILL_DIR/scripts/eksport-krita.sh naprawiony.kra x.png
```

`napraw-kra.py` przepisuje archiwum bez znaków sterujących w `maindoc.xml`. PSD z Photoshopa tego problemu w próbach nie miały (nie było ich na serwerze,
niesprawdzone); przy PSD z generatorów sprawdzaj powrót `.kra` do PNG, zanim oddasz plik grafikowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita` · danaco-id-0575 · plik `references/plik-kra.md`
