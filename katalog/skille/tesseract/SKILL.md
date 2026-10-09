---
name: tesseract
description: "Tesseract 5.5 (LSTM, CPU) — OCR pojedynczych obrazów (PNG, JPG, TIFF) do czystego tekstu, hOCR, TSV z pewnością rozpoznania każdego słowa albo PDF z niewidoczną warstwą tekstu do wyszukiwania. Modele `pol`, `eng`, `osd` w `/usr/share/tesseract-ocr/5/tessdata` (znajdowane bez `TESSDATA_PREFIX`). Sięgaj po ten skill przy „odczytaj tekst ze skanu/zdjęcia\", „OCR faktury/dokumentu po polsku\", „zrób PDF przeszukiwalny z obrazu\", „wyciągnij tekst z fragmentu ekranu\", „TSV z pozycjami i pewnością słów\", „rozpoznaj orientację strony\", „zmierz jakość OCR (CER)\". Do OCR całych wielostronicowych PDF-ów łączy się z narzędziami PDF; do tekstu z PDF-a natywnie cyfrowego użyj `pdftotext`, nie OCR."
license: Tesseract — Apache-2.0 — bez ograniczeń użycia komercyjnego.
---

# tesseract — OCR po polsku: jakość zależy od obrazu, nie od flag

Tesseract 5.5.0 (Leptonica 1.86), pakiet systemowy; modele `pol`, `eng`, `osd` w
`/usr/share/tesseract-ocr/5/tessdata`. Sprawdzone 02.10.2026 na danaco-nexus: tekst umowy
(493 znaki, 37 polskich liter) złożony do PDF, zrasteryzowany w różnych rozdzielczościach,
z szumem, rozmyciem i obrotem; jakość mierzona CER/WER skryptem `references/cer.py`.

## 1. Co decyduje o jakości — zmierzone

| Obraz | CER | WER | Uwagi |
|---|---|---|---|
| czysty, 100 / 150 / 200 / 300 dpi | 0,2 / 0,2 / 0,6 / 0,4% | 1,3–2,6% | czysty druk czyta się dobrze już od 150 dpi |
| szum + rozmycie + obrót 1,5°, **150 dpi** | **15,2%** | 19,5% | **zgubione całe wiersze** (66 słów zamiast 77), brak 8 polskich liter |
| to samo, 300 dpi | 0,6% | 2,6% | rozdzielczość ratuje słaby skan |
| zaszumiony 150 dpi po `-deskew 40%` | 0,4% | 1,3% | **prostowanie usunęło prawie cały błąd** |
| po `-deskew` i powiększeniu 2× | 0,2% | 1,3% | |
| `-threshold 60%` (progowanie na sztywno) | 100% | 100% | obraz wyczyszczony do bieli — nie progój „na oko” |
| czysty 300 dpi, `-l eng` zamiast `pol` | 8,5% | 31,2% | wszystkie 37 polskich liter zgubione |
| dwie kolumny, `--psm 3/4/6` | 80–84% | 91–96% | **wiersze obu kolumn sklejone** w jeden wiersz |
| dwie kolumny, każda kolumna osobno | 0,6% | 2,6% | wycięcie kolumn przed OCR |

Wnioski:
1. **Skan: 300 dpi, odcienie szarości.** 150 dpi wystarcza tylko dla czystego wydruku.
2. **Prostowanie (deskew) przed OCR** — przekrzywienie nawet o 1–2° gubi wiersze.
3. **Język `pol`** zawsze dla polskiego (dla mieszanego `pol+eng`).
4. **Układ wielokolumnowy** Tesseract potrafi przeplatać — dziel obraz na kolumny albo użyj OCR
   z analizą układu (`paddleocr`, `python-dokumenty`/docling), dla PDF — `ocrmypdf`.
5. **Pewność słów nie wykrywa braków**: na obrazie z CER 15% średnia pewność słów wynosiła
   93,1 (tylko 2 słowa < 80), bo zgubione wiersze nie mają pewności. Kontroluj liczbę słów/znaków
   względem oczekiwanej (np. ze sąsiednich stron), nie tylko `conf`.
6. Typowe pomyłki na czystym druku: `o.o.` → `0.0.`, `z` → `Z` po kropce — sprawdzaj skróty i
   liczby w danych, które idą dalej (NIP, kwoty).

## 2. Przepis główny — skan do tekstu

```bash
magick skan.jpg -colorspace Gray -deskew 40% -statistic Median 3x3 -resize 200% przygotowany.png
tesseract przygotowany.png wynik -l pol --dpi 300            # → wynik.txt (0,3–0,4 s/stronę A4 300 dpi)
```
- `-statistic Median 3x3` usuwa drobny szum (stara opcja `-median` jest zastąpiona).
- `-resize 200%` tylko przy obrazach < 300 dpi; podaj wtedy `--dpi` równe rozdzielczości po
  powiększeniu (inaczej Tesseract zgaduje i ostrzega `Invalid resolution`).
- Obrót o 90/180°: `tesseract obraz.png - -l osd --psm 0` → `Rotate: 270`, potem
  `magick obraz.png -rotate 270 …` (sprawdzone na stronie obróconej o 90°: `Orientation in degrees: 90`).
  `--psm 0` z `-l pol` kończy się `OSD requires a model for the legacy engine` — używaj `-l osd`.

## 3. Formaty wyniku i tryby

```bash
tesseract obraz.png wynik -l pol txt pdf tsv hocr             # kilka formatów w jednym przebiegu
tesseract obraz.png - -l pol --psm 7                          # jedna linia (pole, etykieta)
tesseract obraz.png - -l pol --psm 6                          # jeden blok tekstu (bez analizy układu)
tesseract obraz.png - --psm 7 -c tessedit_char_whitelist=0123456789-   # tylko cyfry i kreska (NIP, kod)
tesseract obraz.png wynik -l pol alto                          # ALTO XML (biblioteki, archiwa)
```
- `pdf` — obraz z niewidoczną warstwą tekstu (przeszukiwalny), jedna strona na obraz; wiele
  stron: plik listy obrazów (`tesseract lista.txt wynik -l pol pdf`) albo lepiej `ocrmypdf`.
- `tsv` — słowa z pozycją (`left top width height`), numerem bloku/akapitu/wiersza i `conf`
  (0–100, −1 dla elementów struktury) — do wycinania pól z formularza i do kontroli pewności.
- `--psm`: 3 (domyślny, automatyczny układ), 4 (jedna kolumna różnej wielkości), 6 (jednolity
  blok), 7 (linia), 8 (słowo), 11 (tekst rozrzucony, bez kolejności) — 11 dla paragonów i etykiet.

Fragment obrazu (pole formularza, kwota na fakturze):
```bash
magick faktura.png -crop 600x80+1200+340 +repage pole.png && tesseract pole.png - -l pol --psm 7
```

## 4. Mierzenie jakości — `references/cer.py`

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/tesseract/references/cer.py wzorzec.txt wynik.txt [--bez-wielkosci] [--bez-interpunkcji]
# CER 0.41%  WER 1.30%  znakow 493  polskich liter 37, brakuje 0
```
Gdy zlecenie dotyczy wielu podobnych dokumentów (np. 500 faktur jednego dostawcy): przepisz ręcznie
2–3 strony jako wzorzec, zmierz CER dla kilku wariantów przygotowania obrazu i dopiero
najlepszy uruchom na całości. Progi: CER < 1% — dobry; 1–3% — poprawny do wyszukiwania; > 5% —
popraw obraz (rozdzielczość, prostowanie, kolumny) albo inny silnik (`paddleocr`, `ocr-vlm`).

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak polskich liter | `-l eng` (domyślnie) | `-l pol` |
| zgubione wiersze, wysoka pewność reszty | przekrzywienie, niska rozdzielczość | `-deskew 40%`, 300 dpi |
| wiersze z dwóch kolumn sklejone | analiza układu łączy kolumny | wytnij kolumny (`magick -crop 50%x100%`) |
| pusty wynik po obróbce | zbyt agresywne progowanie | bez `-threshold`; szarość + mediana |
| `Invalid resolution 0 dpi` | obraz bez metadanych DPI | `--dpi N` |
| `OSD requires a model for the legacy engine` | `--psm 0` z `-l pol` | `-l osd` |
| `0.0.` zamiast `o.o.`, cyfra zamiast litery | podobne kształty | słownik/regex po OCR, whitelist dla pól liczbowych |
| tekst z PDF cyfrowego przez OCR | zbędny OCR | `pdftotext` (diagnoza: skill `pdftotext`) |

## 6. Łączenie z innymi programami

- `ocrmypdf` — OCR całych PDF (prostowanie, warstwa tekstu, PDF/A) — pierwszy wybór dla skanów PDF.
- `pdftoppm -r 300 -gray` — strony PDF do obrazów; `magick` — przygotowanie obrazu.
- `paddleocr`, `ocr-vlm` — trudne układy, zdjęcia, pismo odręczne; `python-dokumenty` (docling) — struktura.
- `languagetool`, `hunspell -d pl_PL -l` — wychwycenie zniekształconych słów po OCR.
- `python-biuro` (camelot) — tabele z PDF po OCR.

Licencja: Tesseract — Apache-2.0; modele tessdata — Apache-2.0.
