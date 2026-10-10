---
name: kraken
description: "Rozpoznaje tekst dokumentów historycznych, starych druków i rękopisów (Kraken 7.1): segmentacja strony na linie bazowe modelem blla, rozpoznawanie wymiennym modelem (na serwerze catmus-print-fondue-large), wynik jako tekst, PAGE-XML, ALTO albo hOCR, wejście z obrazów i PDF. Używaj zawsze, gdy pada: odczytaj stary druk, archiwalny skan, rękopis historyczny, podziel stronę na wiersze, PAGE-XML lub ALTO dla biblioteki cyfrowej, transkrypcja zbioru archiwalnego. Współczesny druk po polsku czytają tesseract i ocrmypdf, współczesne pismo odręczne ocr-vlm; własny model na danych klienta trenuje i ocenia ketos."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, modele z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0409
  program: kraken
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "7.1.1"
---

# kraken

Kraken to silnik OCR i HTR zaprojektowany pod materiał historyczny. Działa w dwóch krokach:
`segment` wykrywa linie bazowe tekstu niezależnie od nachylenia i kolumn, a `ocr` rozpoznaje każdą
linię modelem dobranym do materiału. Modele są wymienne — tę samą stronę można przeczytać innym
modelem albo modelem douczonym przez `ketos` na próbkach klienta.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/kraken` → `dokumenty/kraken/srodowisko/bin/kraken`; nakładka ustawia `KRAKEN_MODELE` |
| wersja | `kraken, version 7.1.1` |
| model segmentacji | `$KRAKEN_MODELE/42866901-073f-59aa-bd97-39d36e2ae556/blla.mlmodel` (druk i pismo, wiele pism) |
| model rozpoznawania | `$KRAKEN_MODELE/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel` (druk diachroniczny, wielojęzyczny) |
| czas | jeden wiersz bez segmentacji: 5–12 s; segmentacja małej strony: 17 s – 1,5 min przy obciążonym serwerze; prawdziwa strona listu 200 dpi przy `--threads 1`: 2 min 24 s |
| PDF na wejściu | `-f pdf` działa od 10.10.2026 (doinstalowany `pyvips`); wynik każdej strony ma nazwę pliku wejściowego z przyrostkiem `_000000`, `_000001`… |

## Kiedy co innego

| Materiał | Program |
|---|---|
| współczesny druk po polsku | `tesseract -l pol`, `ocrmypdf`, `docling` — model kraken gubi polskie znaki |
| współczesne pismo odręczne, formularze | `ocr-vlm` |
| szybki OCR wielojęzycznego skanu | `rapidocr`, `paddleocr` |
| trening, douczanie i ocena modeli | `ketos` (ten sam pakiet) |

## Składnia i kolejność flag

`kraken [flagi globalne] -i WEJŚCIE WYJŚCIE [-i …] podpolecenie [opcje] [podpolecenie …]`

| Flaga globalna | Działanie |
|---|---|
| `-i WE WY`, `-I 'wzorzec*'` | pary plików albo wsad |
| `-f image\|pdf\|xml\|page\|alto` | typ wejścia (`xml` — wznowienie z gotowej segmentacji) |
| `-x`, `-a`, `-h`, `-y`, `-n` | wynik PAGE-XML, ALTO, hOCR, abbyyXML, natywny |
| `--threads N` | wątki (domyślnie 1); przy segmentacji 4 przyspiesza o 15–20%, przy pojedynczym wierszu nic |
| `-d cpu`, `-r` | urządzenie; pełny wyjątek przy błędzie |

| Podpolecenie | Kluczowe opcje |
|---|---|
| `segment` | `-bl` (zawsze z modelem neuronowym), `-i MODEL`, `-d` kierunek tekstu |
| `ocr` | `-m MODEL` (wymagany, pełna ścieżka), `-s`/`--no-segmentation` (cały obraz = jeden wiersz) |
| `binarize` | progowanie adaptacyjne skanu o nierównym tle |
| `list`, `show`, `get` | repozytorium modeli (wymaga sieci) |

**Flagi formatu wyniku (`-x`, `-a`, `-h`) stawiaj przed `-i`.** `segment` ma własne `-x`
(`--boxes`, stary segmenter): `kraken -i we.png wy.xml segment -bl -i blla.mlmodel -x` daje tylko
ostrzeżenie „Forcing to -bl” i plik, który nie jest PAGE-XML. Poprawnie:
`kraken -x -i we.png wy.xml segment -bl -i blla.mlmodel`.

## Przepisy

### Wiersz bez segmentacji, także z PDF

```bash przepis
M=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo
R="$M/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel"
bash "$SKILL_DIR/scripts/wiersz_proba.sh" wiersz.png "Please confirm the delivery date."
nice -n 10 kraken --threads 4 -i wiersz.png wiersz.txt ocr -m "$R" --no-segmentation > /dev/null 2>&1
cat wiersz.txt; echo
weasyprint <(printf '<style>@page{size:120mm 18mm;margin:6mm}body{font:16pt "Liberation Serif"}</style><p>The shipment will arrive soon.</p>') wiersz.pdf 2>/dev/null
nice -n 10 kraken --threads 4 -f pdf -i wiersz.pdf pdf.txt ocr -m "$R" --no-segmentation > /dev/null 2>&1
cat wiersz.pdf_000000
# oczekiwane: Please confirm the delivery date.
# oczekiwane: The shipment will arrive soon.
# limit: 600
```

Na czystym wierszu model rozpoznawania jest praktycznie bezbłędny. Gdy wiersze są już wycięte
(ręcznie albo z PAGE-XML), `--no-segmentation` omija najdroższy i najbardziej zawodny krok.

### Polskie znaki: model bez douczenia ich nie zna

```bash przepis
M=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo
R="$M/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel"
bash "$SKILL_DIR/scripts/wiersz_proba.sh" pl.png "Zażółć gęślą jaźń"
nice -n 10 kraken --threads 4 -i pl.png pl.txt ocr -m "$R" --no-segmentation > /dev/null 2>&1
cat pl.txt
# oczekiwane: gesla
# limit: 600
```

Wynik to „Zazólé gesla jazn” — model nie ma ogonków w alfabecie. Polski materiał historyczny wymaga
douczenia modelu przez `ketos` na transkrypcjach klienta; współczesny polski druk czytaj
`tesseract -l pol`.

### Segmentacja strony do PAGE-XML, potem rozpoznawanie i ALTO

```bash przepis
M=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo
S="$M/42866901-073f-59aa-bd97-39d36e2ae556/blla.mlmodel"
R="$M/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel"
ROZMIAR="160mm 40mm" bash "$SKILL_DIR/scripts/wiersz_proba.sh" strona.png "This letter confirms receipt of your order." "The shipment will arrive within five days."
nice -n 10 kraken -x --threads 4 -i strona.png strona.xml segment -bl -i "$S" > /dev/null 2>&1
[ "$(grep -c '<TextLine' strona.xml)" -gt 0 ] && echo "linie wykryte"
nice -n 10 kraken -a --threads 4 -f xml -i strona.xml strona.alto.xml ocr -m "$R" > /dev/null 2>&1
grep -o 'alto/ns-v4' strona.alto.xml | head -1
# oczekiwane: linie wykryte
# oczekiwane: alto/ns-v4
# limit: 900
```

Dwa kroki zamiast jednego (`segment … ocr …` w jednym poleceniu też działa) pozwalają obejrzeć
i poprawić segmentację, zanim zapłacisz za rozpoznawanie. Sprawdzaj zawsze liczbę `<TextLine>`
względem liczby wierszy widocznych na stronie.

## Nadmierna segmentacja

Na czystych, syntetycznych stronach `blla` dzieli wiersze na fragmenty: 3 zdania dały 14, 19 albo
44 linie zależnie od układu, a dodanie szumu i rozmycia „jak w skanie” — 199 linii i ostrzeżenie
„Polygonizer failed … TopologyException”. Rozpoznawanie każdego fragmentu osobno gubi kontekst
(„vour”, „Dusiness”). Przyczyna nie jest ustalona; `blla` uczono na prawdziwych skanach.
Postępowanie: porównaj liczbę `<TextLine>` z oceną wzrokową; przy rozbieżności popraw PAGE-XML
(np. w eScriptorium) albo wytnij wiersze i użyj `--no-segmentation`. Szczegóły eksperymentu:
`references/segmentacja.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik „PAGE-XML” bez linii, ostrzeżenie „Forcing to -bl” | `-x` po `segment` | flagi formatu przed `-i` |
| „No model path … found” | sama nazwa modelu | pełna ścieżka z `$KRAKEN_MODELE` |
| polskie znaki zgubione | model bez polskich znaków | `ketos` (douczenie) albo `tesseract -l pol` |
| wiersze pocięte na fragmenty | nadmierna segmentacja `blla` | kontrola `<TextLine>`, poprawa XML, `--no-segmentation` |
| wynik z PDF „nie powstał” | nazwa to plik wejściowy z przyrostkiem strony | szukaj `skan.pdf_000000`; przyrostek rozszerzenia daje `-o .txt` |
| minuty na stronę | segmentacja na CPU, `--threads 1` | `--threads 4`, `nice`, partie stron |
| `list`, `get` nie działają | brak sieci | pracuj na dwóch modelach z dysku |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wiersz_proba.sh` | obraz PNG z jednym albo kilkoma wierszami tekstu do próby modelu i segmentacji |
| `references/segmentacja.md` | gdy segmentacja daje za dużo linii: pełny zapis eksperymentu z układem strony i szumem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kraken` · danaco-id-0409 · plik `SKILL.md`
