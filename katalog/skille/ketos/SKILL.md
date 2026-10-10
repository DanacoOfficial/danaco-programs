---
name: ketos
description: "Trenuje, douczana i ocenia modele OCR i HTR dla kraken (ketos 7.1): ocena dokładności modelu na wierszach z transkrypcją (CER, WER, klasy znaków), kompilacja PAGE-XML i ALTO do zbioru .arrow, douczanie gotowego modelu na próbkach klienta z rozszerzeniem alfabetu (np. o polskie znaki), trening segmentacji i od zera. Używaj zawsze, gdy pada: doucz model OCR na naszych skanach, model nie zna polskich znaków, oceń dokładność OCR na próbce, przygotuj dane treningowe z PAGE-XML, własny model do rękopisów. Samo rozpoznawanie tekstu robi kraken, współczesny druk tesseract, pismo odręczne bez treningu ocr-vlm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0407
  program: ketos
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "7.1.1"
---

# ketos

`ketos` to narzędzie treningowe pakietu Kraken: przygotowuje dane, douczana i ocenia modele, które
potem czyta `kraken ocr -m` albo `kraken segment -i`. To jedyna droga na serwerze, żeby nauczyć
OCR konkretnego kroju, charakteru pisma albo alfabetu klienta — pozostałe silniki (`tesseract`,
`paddleocr`, `ocr-vlm`) mają modele zamknięte.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ketos` → `dokumenty/kraken/srodowisko/bin/ketos` |
| wersja | `ketos, version 7.1.1` (ten sam pakiet co `kraken`) |
| modele bazowe | `/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo/`: `…/blla.mlmodel` (segmentacja), `…/catmus-print-fondue-large.mlmodel` (rozpoznawanie) |
| zmienna modeli | nakładka `ketos` nie ustawia `KRAKEN_MODELE` — podawaj pełne ścieżki |
| wynik treningu | katalog `-o` z `checkpoint_*.ckpt` i `best_<wynik>.safetensors` — ten plik podajesz `kraken -m` |
| czas | `test` 2 wierszy: 13 s; `compile` 1 strony: 9 s; douczanie 4 wierszy, 2 epoki: 1 min 18 s |

## Podpolecenia

| Podpolecenie | Do czego | Na serwerze |
|---|---|---|
| `test -m MODEL -f path obrazy…` | ocena rozpoznawania: dokładność znaków i słów, błędy, klasy Unicode | szybkie |
| `compile -f page\|alto -o zbior.arrow pliki.xml` | PAGE-XML albo ALTO z transkrypcją → zbiór binarny do treningu | szybkie |
| `train -i MODEL --resize union …` | douczanie modelu rozpoznawania (także nowe znaki) | minuty na kilka wierszy, godziny na prawdziwy zbiór |
| `train` bez `-i` | trening od zera | wymaga tysięcy wierszy, godziny–dni CPU |
| `segtrain`, `segtest` | trening i ocena segmentacji | ciężkie; `segtest` na jednej stronie pada (niżej) |
| `pretrain`, `convert` | uczenie wstępne bez transkrypcji, konwersja punktów kontrolnych | rzadko |

Format danych `-f`: `path` — obraz wiersza i obok plik `.gt.txt` o tej samej nazwie (transkrypcja);
`page`, `alto` — strony z liniami i `TextEquiv`; `binary` — zbiór `.arrow` z `compile`. Opcje
globalne `--threads N` i `--workers N` stawiaj przed podpoleceniem.

## Przepisy

### Ocena modelu na wierszach z transkrypcją

```bash przepis
R=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel
bash "$SKILL_DIR/scripts/wiersz_proba.sh" en.png "Please confirm the delivery date." > /dev/null
bash "$SKILL_DIR/scripts/wiersz_proba.sh" pl.png "Zażółć gęślą jaźń." > /dev/null
printf 'Please confirm the delivery date.' > en.gt.txt
printf 'Zażółć gęślą jaźń.' > pl.gt.txt
nice -n 10 ketos --threads 4 test -m "$R" -f path en.png 2>&1 | grep 'Character Accuracy$'
nice -n 10 ketos --threads 4 test -m "$R" -f path pl.png 2>&1 | grep 'Character Accuracy$'
# oczekiwane: 100.00%	Character Accuracy
# oczekiwane: 33.33%	Character Accuracy
# limit: 600
```

Raport (`=== report ===`) podaje też dokładność słów, wstawienia, usunięcia, zamiany i tabelę klas
Unicode (`Latin`, `Common`) oraz listę pomyłek „błędne — poprawne”. Model bazowy czyta angielski
wiersz bezbłędnie, a polski w jednej trzeciej — brak ogonków w alfabecie. Komunikaty PyTorch
Lightning (`GPU available: False`, podpowiedzi `litlogger`) są nieszkodliwe.

### PAGE-XML z transkrypcją → zbiór treningowy

```bash przepis
bash "$SKILL_DIR/scripts/wiersz_proba.sh" wiersz.png "Please confirm the delivery date." > /dev/null
cp "$SKILL_DIR/assets/wiersz-gt.xml" wiersz-gt.xml
nice -n 10 ketos compile -f page -o zbior.arrow wiersz-gt.xml 2>&1 | tail -n 1
/danaco-nexus/danaco-programs/dokumenty/kraken/srodowisko/bin/python -c "
import pyarrow as pa
t = pa.ipc.open_file(pa.memory_map('zbior.arrow')).read_all()
print(t.num_rows, t.column('lines')[0].as_py()['text'])"
# oczekiwane: Output file written to zbior.arrow
# oczekiwane: 1 Please confirm the delivery date.
# limit: 300
```

`compile` wycina obraz każdej linii według `Coords` i `Baseline`, łączy go z `<Unicode>`
i zapisuje alfabet zbioru w metadanych. Sprawdzaj liczbę rekordów — zła ścieżka obrazu albo pusta
transkrypcja daje cicho mniej wierszy. Transkrypcje w praktyce pochodzą z ręcznej adnotacji
(eScriptorium używa tego samego PAGE-XML) albo z poprawionego wyniku `kraken`.

### Douczanie modelu o polskie znaki

```bash przepis
R=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel
i=0
for z in "Zażółć gęślą jaźń." "Łódź, dnia 14 maja." "Pan Józef Żółkiewski." "Świadek złożył zeznanie."; do
  i=$((i+1)); bash "$SKILL_DIR/scripts/wiersz_proba.sh" w$i.png "$z" > /dev/null; printf '%s' "$z" > w$i.gt.txt
done
nice -n 10 ketos --threads 4 train -f path -i "$R" --resize union -q fixed -N 2 -B 1 -o douczony w1.png w2.png w3.png w4.png > trening.log 2>&1
ls douczony | grep -o 'best_.*safetensors'
nice -n 10 kraken --threads 4 -i w1.png wynik.txt ocr -m douczony/best_*.safetensors --no-segmentation > /dev/null 2>&1; echo "kraken kod=$?"
# oczekiwane: best_
# oczekiwane: .safetensors
# oczekiwane: kraken kod=0
# limit: 900
```

`-i` wczytuje model bazowy, `--resize union` dokłada do jego alfabetu znaki ze zbioru (ą, ę, ł…),
`-q fixed -N 2` wymusza dwie epoki. Bez `-q fixed` obowiązuje `-q early`: trening trwa do braku
poprawy przez 10 ocen niezależnie od `-N`. Cztery wiersze to demonstracja mechaniki — wynik w
próbie: „Zał geelą jaźn.” zamiast „Zażółć gęślą jaźń.”. Użyteczny model wymaga setek–tysięcy
wierszy z materiału klienta i trwa godziny; uruchamiaj go jako zadanie w tle z `nice` i `--threads`.

### Trening segmentacji i ocena segmentacji

```bash przepis-bez-uruchomienia
# powód: segtrain to godziny CPU na zbiorze stron; segtest na jednej stronie kończy się IndexError (10.10.2026)
ketos --threads 8 segtrain -f page -i /danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo/42866901-073f-59aa-bd97-39d36e2ae556/blla.mlmodel -o segmentacja strony/*.xml
ketos --threads 8 segtest -m segmentacja/best_*.safetensors -f page -e test/*.xml
```

`segtest` ma sens tylko ze złotym standardem (ręcznie poprawione linie bazowe), nie z wynikiem tego
samego modelu. Na jednej stronie z jedną linią przerwał się po 4 minutach błędem
`IndexError: list index out of range` w tabeli klas pikseli — oceniaj na większym zbiorze.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trening trwa dłużej niż `-N` | domyślne `-q early` | `-q fixed -N liczba` |
| polskie znaki nadal gubione po douczeniu | za mało przykładów, brak `--resize union` | więcej wierszy, `--resize union` |
| „No model path … found” | brak `KRAKEN_MODELE` w nakładce `ketos` | pełna ścieżka modelu |
| `ValueError: image has wrong mode` w `compile` | obraz 16-bitowy | konwersja do 8 bitów (`magick we.png -depth 8 wy.png`) |
| mniej rekordów w `.arrow` niż linii | zła `imageFilename` albo pusty `TextEquiv` | popraw XML, licz rekordy |
| `segtest` kończy się `IndexError` | zbiór z jedną stroną i jedną klasą | większy zbiór testowy |
| serwer obciążony | trening zajmuje więcej rdzeni niż `--threads` (ładowanie danych) | `nice -n 10`, `--workers 1` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wiersz_proba.sh` | obraz wiersza z zadanym tekstem do próby `test`, `compile` i `train` |
| `assets/wiersz-gt.xml` | wzór PAGE-XML z jedną linią, geometrią i transkrypcją do `ketos compile` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ketos` · danaco-id-0407 · plik `SKILL.md`
