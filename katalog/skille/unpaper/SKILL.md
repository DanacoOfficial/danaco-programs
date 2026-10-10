---
name: unpaper
description: "Czyści zeskanowane strony (unpaper 7.0.0): prostuje skos, wykrywa i usuwa czarne krawędzie skanera, plamy i szum, centruje stronę, dzieli skan dwóch stron na pojedyncze i przetwarza wsad z numerowanych plików. Używaj zawsze przed OCR i archiwizacją, gdy zlecenie dotyczy skanu z krzywą stroną, czarnymi brzegami, cieniem grzbietu albo szumem, także gdy użytkownik pisze tylko „wyprostuj skan”, „wyczyść skan”, „skan krzywo wchodzi do OCR”. Wynik jest zawsze w formacie PNM, więc PNG robi dopiero magick; strony z PDF renderuje najpierw pdftoppm, a przeszukiwalny PDF ze skanu daje ocrmypdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-1268"
  program: "unpaper"
  dziedzina: "dokumenty"
  plik: "SKILL.md"
  wersja-programu: "7.0.0"
---

# unpaper — czyszczenie skanów przed OCR

`unpaper` poprawia obraz strony zeskanowanej z papieru: prostuje skos (deskew), wycina czarne brzegi
skanera, usuwa plamy i szum, wyrównuje stronę na arkuszu i dzieli skan rozkładówki. Poprawia wejście
dla OCR i archiwum, ale niczego nie rozpoznaje: tekst z obrazu czyta `tesseract`, a przeszukiwalny PDF
składa `ocrmypdf`.

## Kiedy `unpaper`, a kiedy inny program

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| prostowanie, czarne brzegi, szum, cień grzbietu skanu | `unpaper` | filtry zaprojektowane pod skany |
| strony z PDF do obrazów | `pdftoppm -gray`, potem `unpaper` | `unpaper` nie czyta PDF |
| tekst ze skanu | `tesseract` po `unpaper` | `unpaper` nie robi OCR |
| przeszukiwalny PDF ze skanu | `ocrmypdf` | sam prostuje (`--deskew`) i czyści, gdy trzeba |
| prosty obrót o znany kąt, kadr, kontrast | `magick` | jedna operacja bez filtrów skanu |
| zdjęcie dokumentu aparatem z perspektywą | `magick -distort` albo skaner w telefonie | `unpaper` zakłada skan płaski |
| konwersja wyniku do PNG | `magick` | `unpaper` zapisuje tylko PNM |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `unpaper` → `/danaco-nexus/danaco-programs/bin/unpaper` → `/usr/bin/unpaper` (pakiet systemowy) |
| wersja | `unpaper 7.0.0` |
| wejście | PNG, PGM, PBM, PPM i inne formaty rozpoznawane przez bibliotekę; nie PDF |
| wyjście | zawsze PNM (PBM, PGM albo PPM wg danych), także gdy plik nazywa się `.png` |
| czas | strona 1000 × 1400 pikseli: 0,4 s; A4 w 150 DPI: 0,5 s |
| tryb | CPU, jedna strona po drugiej, bez okna |

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-v` | wypisuje etapy: wykryty kąt, maskę, filtry (na stdout) |
| `--overwrite` | pozwala zastąpić istniejący plik wyjściowy |
| `--layout single\|double\|none` | układ arkusza: jedna strona, dwie strony obok siebie, bez układu |
| `--output-pages 1\|2` | liczba stron wyjściowych z arkusza |
| `--dpi N` | rozdzielczość skanu (domyślnie wynika z danych) |
| `--sheet-size a4` | rozmiar arkusza wyjściowego |
| `-dv KĄT`, `--deskew-scan-deviation` | największy skos w stopniach, który wolno poprawić (domyślnie 1) |
| `--no-deskew` | bez prostowania |
| `--no-blackfilter` | bez usuwania czarnych krawędzi |
| `--no-noisefilter`, `--no-grayfilter` | bez filtra szumu, bez filtra szarych obszarów |
| `--no-border` | bez wykrywania ramki skanera |
| `--pre-rotate 90\|-90` | obrót o ćwierć obrotu przed obróbką |
| `-t pbm\|pgm\|ppm` | format wyjścia zamiast wywiedzionego z danych |
| `-q` | cisza |
| `wzorzec%03d.pgm` | numer strony we wzorcu nazwy wejścia i wyjścia (wsad) |

Kody wyjścia: 0 sukces; 1 błąd wywołania albo istniejący plik wyjściowy bez `--overwrite`.

## Zasady

1. **Zawsze `--overwrite` w skryptach.** Bez niego powtórne uruchomienie kończy się komunikatem
   `output file … already present` i kodem 1.
2. **Wynik jest PNM, nie PNG.** Plik `wynik.png` zapisany przez `unpaper` ma w środku PGM. Zapisuj jako `.pgm`
   i konwertuj `magick wynik.pgm wynik.png`; program wczytujący po rozszerzeniu nie otworzy fałszywego PNG.
3. **Odczytaj kąt z `-v`.** Linia `rotation average: 0.019199` to średnia z wykrytych skosów lewej i prawej
   krawędzi w radianach (0,019 rad ≈ 1,1°). Linia `rotate (…)` pokazuje poprawkę faktycznie zastosowaną.
   Bez `-v` nie wiesz, czy prostowanie zadziałało.
4. **Skos większy niż 1° wymaga `-dv`.** Skan pochylony o 3° kończy się komunikatem
   `out of deviation range - NO ROTATING`, a strona zostaje krzywa. `-dv 3.5` pozwala poprawić skos do 3,5°.
   Nie podnoś `-dv` bez potrzeby: przy szerszym zakresie program łatwiej myli wykrycie z fałszywym kątem.
5. **Wynik prostowania sprawdzaj oczami i drugim przebiegiem.** Wykrycie opiera się na krawędziach
   strony, więc skan bez wyraźnego brzegu albo z kompresją stratną (JPEG w PDF) może dać kąt mylący
   albo zerowy. Po `-v` obejrzyj stronę; gdy poprawka jest błędna, popraw kąt `magick -rotate` ręcznie
   i uruchom `unpaper` z `--no-deskew`.
6. **Dla szumu strój filtry, nie wyłączaj ich na ślepo.** Silny szum potrafi wyzerować wykrywanie kąta,
   bo filtr szarości usuwa miliony pikseli; spróbuj `--no-grayfilter`, a potem `-gt` i `-gs` z `man unpaper`.
7. **Skan w odcieniach szarości jest najlepszym wejściem.** Z PDF: `pdftoppm -r 300 -gray`, a wynik `.pgm`
   przechodzi do `unpaper` bez konwersji.

## Przepisy

Przepisy używają skryptu paczki `scripts/skan-probny.sh`, który tworzy próbny skan: białą stronę z 24
wierszami tekstu obróconą o zadany kąt na czarnym tle.

### 1. Prostowanie skanu i format wyniku

```bash przepis
# opcja-spoza-pomocy: --overwrite — man unpaper
sh "$SKILL_DIR/scripts/skan-probny.sh" skan.png 1.5
unpaper -v --overwrite skan.png wynik.pgm > log.txt 2>&1
grep -o 'rotation average: [-0-9.]*' log.txt
magick identify -format '%m\n' wynik.pgm
cp wynik.pgm udaje.png
magick identify -format 'udaje.png to %m\n' udaje.png
# oczekiwane: rotation average: 0.019199
# oczekiwane: PGM
# oczekiwane: udaje.png to PGM
```

Skos 1,5° program wykrył jako 0,019 rad (1,1°). Plik nazwany `.png` nadal jest PGM — `magick identify`
ocenia format po zawartości, nie po rozszerzeniu.

### 2. Istniejący plik wyjściowy i konwersja do PNG

```bash przepis
# opcja-spoza-pomocy: --overwrite — man unpaper
sh "$SKILL_DIR/scripts/skan-probny.sh" skan.png 1.5
unpaper skan.png wynik.pgm > /dev/null
unpaper skan.png wynik.pgm 2>&1 || echo "kod=$?"
unpaper --overwrite skan.png wynik.pgm > /dev/null && echo "nadpisano"
magick wynik.pgm wynik.png
magick identify -format '%m %wx%h\n' wynik.png
# oczekiwane: already present
# oczekiwane: kod=1
# oczekiwane: nadpisano
# oczekiwane: PNG 1000x1400
```

### 3. Skos większy niż 1° i opcja -dv

```bash przepis
# opcja-spoza-pomocy: --overwrite — man unpaper
sh "$SKILL_DIR/scripts/skan-probny.sh" skos.png -3
unpaper -v --overwrite skos.png bez.pgm 2>&1 | grep -c 'NO ROTATING' || true
unpaper -v --overwrite -dv 3.5 skos.png z.pgm > log.txt 2>&1
grep -o 'rotate ([0-9,]*): [-0-9.]*' log.txt
# oczekiwane: 1
# oczekiwane: rotate (500,700): -0.021817
```

Domyślny zakres 1° odrzuca skos −3°. Z `-dv 3.5` program obraca o −0,0218 rad (−1,25°); skos jest poprawiony
tylko częściowo, bo kąt jest średnią z dwóch krawędzi. Zawsze sprawdź wynik i przy potrzebie dokończ obrót
`magick -rotate`.

### 4. Wsad numerowanych stron

```bash przepis
# opcja-spoza-pomocy: --overwrite — man unpaper
# opcja-spoza-pomocy: --layout — man unpaper
for i in 1 2 3; do sh "$SKILL_DIR/scripts/skan-probny.sh" "skan00$i.png" "$i"; done
unpaper --overwrite --layout single skan%03d.png czysty%03d.pgm > /dev/null
ls czysty*.pgm
# oczekiwane: czysty001.pgm
# oczekiwane: czysty002.pgm
# oczekiwane: czysty003.pgm
```

Wzorzec `%03d` wstawia licznik; wejście i wyjście muszą mieć ten sam zapis. Bez `--layout single`
`unpaper` sam zgaduje układ arkusza, co przy pojedynczych stronach bywa mylące.

### 5. Wyłączanie filtrów

```bash przepis
# opcja-spoza-pomocy: --overwrite — man unpaper
# opcja-spoza-pomocy: --no-grayfilter — man unpaper
sh "$SKILL_DIR/scripts/skan-probny.sh" skan.png 1.5
unpaper -v --overwrite skan.png a.pgm 2>&1 | grep -c 'gray-filter' || true
unpaper -v --overwrite --no-grayfilter skan.png b.pgm 2>&1 | grep -c 'gray-filter' || true
# oczekiwane: 1
# oczekiwane: 0
```

### 6. PDF ze skanem do czystych PNG (skrypt paczki)

```bash przepis
sh "$SKILL_DIR/scripts/skan-probny.sh" skan.png 1.5
magick skan.png -density 150 skan.pdf
DPI=150 sh "$SKILL_DIR/scripts/czysc-skan.sh" skan.pdf wyniki 2> /dev/null
magick identify -format '%m %wx%h\n' wyniki/strona-1.png
# oczekiwane: wyniki/strona-1.png
# oczekiwane: PNG 1000x1400
```

## Łańcuch od skanu do przeszukiwalnego tekstu

1. `pdftoppm -r 300 -gray skan.pdf strona` — strony jako `.pgm`.
2. `unpaper -v --overwrite -dv 3.5 strona-1.pgm czysta-1.pgm` — prostowanie, krawędzie, szum.
3. `magick czysta-1.pgm czysta-1.png` — format dla OCR.
4. `tesseract czysta-1.png - -l pol` — tekst; cały PDF z warstwą tekstu: `ocrmypdf` na oryginale.

`scripts/czysc-skan.sh` wykonuje kroki 1–3 dla PDF albo pojedynczego obrazu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `output file … already present`, kod 1 | plik wyjściowy istnieje | `--overwrite` |
| `no input or output files given` | podano tylko wejście | dodaj plik wyjściowy |
| wynik `.png` nie otwiera się w programie | w środku jest PNM | zapisuj `.pgm` i konwertuj `magick` |
| `out of deviation range - NO ROTATING` | skos większy niż `-dv` (domyślnie 1°) | `-dv 3.5` |
| brak poprawki skosu, kąt 0 | silny szum albo skan bez wyraźnego brzegu | `--no-grayfilter`, tło czarne, własny `magick -rotate` |
| strona obcięta lub przesunięta | maska krawędzi źle wykryła brzeg | `--no-border`, `--no-blackfilter`, sprawdź `-v` |
| dwie strony na jednym obrazie | skan rozkładówki | `--layout double --output-pages 2` |
| nazwy `skan%03d` bez numerów | wzorzec tylko po jednej stronie | ten sam wzorzec na wejściu i wyjściu |

## Pliki paczki

- `scripts/skan-probny.sh` — uruchom, gdy potrzebujesz powtarzalnego skosu do prób prostowania bez prawdziwego
  dokumentu; przyjmuje kąt i kolor tła.
- `scripts/czysc-skan.sh` — uruchom, gdy PDF ze skanem albo obraz ma trafić do OCR jako czyste PNG;
  renderuje, czyści i konwertuje w jednym kroku.

## Powiązane programy

`pdftoppm` (strony PDF do obrazów), `magick` (konwersja z PNM i obrót), `tesseract` (OCR), `ocrmypdf`
(przeszukiwalny PDF), `pdfimages` (rozdzielczość skanu w PDF), `pdftotext` (tekst z PDF z warstwą tekstu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unpaper` · danaco-id-1268 · plik `SKILL.md`
