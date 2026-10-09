---
name: python-dokumenty
description: "Docling 2.129 (środowisko python-dokumenty) – zamiana PDF, skanów, DOCX, PPTX, XLSX, HTML i obrazów na ustrukturyzowany Markdown/JSON: nagłówki, listy, tabele (także ze scalonymi komórkami), OCR po polsku (RapidOCR, Tesseract, EasyOCR), podział na fragmenty do RAG (--to chunks), tabele do pandas przez API. Polecenia docling, docling-serialize, docling-view, doclang; w tym samym środowisku EasyOCR i Faker (osobne skille easyocr i faker). Sięgaj po ten skill przy „wyciągnij treść i tabele z PDF do Markdown”, „przygotuj dokumenty do wyszukiwarki/RAG”, „odczytaj skan oferty/cennika”, „zamień DOCX/PPTX na Markdown”, „tabela z PDF do Excela”."
---

# python-dokumenty — Docling: dokument → struktura

## 1. Co daje Docling i kiedy wybrać coś innego

Docling rozpoznaje **układ strony** (model `docling-layout-heron`), **strukturę tabel** (TableFormer),
w razie potrzeby robi **OCR**, i składa wynik w `DoclingDocument`: nagłówki, akapity, listy, tabele,
rysunki z podpisami, kolejność czytania. Z tego zapisuje Markdown, JSON, HTML, tekst, DocTags albo
fragmenty do RAG. Formaty natywne (DOCX, PPTX, XLSX, HTML) czyta bez modeli układu – szybciej i
wierniej niż PDF.

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| PDF/skan → Markdown z tabelami i listami | **docling** | układ + tabele + OCR w jednym |
| tylko płaski tekst z PDF, szybko | `pdftotext -layout` | milisekundy, bez modeli |
| DOCX/PPTX/XLSX → Markdown, prosto i szybko | `markitdown` (skill `dokumenty-markdown-i-podpis`) lub `pandoc` | bez ML; docling też dobry |
| tabela bez linii (sama typografia) | `camelot -flavor stream` (skill `python-biuro`), `pdftotext -layout` | docling może jej nie wykryć (sekcja 4) |
| przeszukiwalny PDF ze skanu | `ocrmypdf` | docling nie zapisuje warstwy tekstu w PDF |
| pismo odręczne, formularze | `ocr-vlm`, `paddleocr` | lepsze modele do tych przypadków |
| sam OCR z ramkami słów | `paddleocr`, `tesseract` (EasyOCR tylko jako silnik docling, skill `easyocr`) | |
| dane testowe po polsku | `faker` (osobny skill) | |

## 2. Uruchamianie

- `docling` → `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/docling` (Python 3.13,
  `torch 2.14.0+cpu`, Docling 2.129.0, Docling Core 2.97.1, IBM Models 4.0.3, Parse 7.20.0).
  Interpreter do skryptów: `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python`.
- Modele lokalnie: `DOCLING_ARTIFACTS_PATH=/danaco-nexus/danaco-programs/modele/docling` (układ heron, tabele,
  RapidOCR PP-OCRv6, EasyOCR, klasyfikator rysunków, CodeFormula). `HF_HUB_OFFLINE=1` jest ustawione
  globalnie – wszystko, czego nie ma na dysku, kończy się błędem zamiast pobierania (sekcja 3, chunks).
- Pozostałe polecenia: `docling-serialize plik.json --to markdown|html|doctags|text` (ponowny zapis
  zapisanego dokumentu bez ponownej analizy), `docling-view plik.json` (podgląd w przeglądarce – na
  serwerze bez ekranu nieprzydatny), `doclang validate|pack` (format DocLang), `docling-tools models`.
- Zasoby: OCR dokumentu 12 stron zajął **2,1 GB RAM** i 8 wątków; ciężkie zadanie – jedno naraz,
  `nice -n 19`, `OMP_NUM_THREADS=8`, `--num-threads 8`, `timeout`.
- Wyniki w katalogu projektu lub `$TMPDIR`; `--output KATALOG` (domyślnie bieżący).

## 3. Najważniejsze opcje `docling convert`

| Opcja | Znaczenie i decyzja |
|---|---|
| `--to md\|json\|html\|text\|doctags\|chunks` | `md` do czytania i LLM, `json` zachowuje wszystko (pozycje, poziomy, pochodzenie) – zapisz go, gdy będzie dalsza obróbka |
| `--no-ocr` | PDF z warstwą tekstu: **2× szybciej**, ten sam wynik (sprawdzone) |
| `--ocr-mode full_page` | OCR całej strony mimo warstwy tekstu (zepsuta warstwa, „krzaki” w `pdftotext`) |
| `--ocr-engine rapidocr\|tesseract\|easyocr` + `--ocr-lang` | domyślny RapidOCR wypadł najlepiej (sekcja 5) |
| `--table-mode fast\|accurate` | na testach wynik identyczny; `accurate` dla gęstych tabel finansowych |
| `--no-tables` | szybciej, gdy tabel nie potrzebujesz |
| `--page-range 1-4` | próba na kilku stronach przed całym dokumentem |
| `--image-export-mode placeholder\|embedded\|referenced` | rysunki: znacznik, base64 w pliku albo osobne PNG |
| `--pdf-password` | PDF z hasłem |
| `--document-timeout SEK`, `--abort-on-error` | wsady bez zawieszeń |
| `--enrich-formula`, `--enrich-picture-classes` | wzory do LaTeX, klasy rysunków (wolniej) |
| `--chunks-type hybrid\|hierarchical`, `--chunks-tokenizer`, `--chunks-max-tokens` | podział do RAG |

## 4. Co wychodzi dobrze, a co trzeba poprawić – sprawdzone 01.10.2026

Dokument testowy: oferta z listą punktowaną, listą numerowaną i tabelą 3×4 (typst → PDF).

- **PDF z warstwą tekstu**: listy, tabela (`1 200,00 zł`) i polskie znaki bezbłędnie; 6,1 s łącznie
  z ładowaniem modeli (konwersja 2,2 s).
- **Ten sam dokument jako skan 200 dpi** (obraz w PDF, `pdftotext` pusty): wynik identyczny, 9,3 s.
- **Tabela ze scalonymi nagłówkami** (`rowspan`, `colspan`, komórka dwuwierszowa): poprawna, nagłówki
  spłaszczone do `I półrocze - Q1`, komórka `Południe – oddział Kraków i Katowice` sklejona w jeden
  wiersz. W API kolumny DataFrame: `I półrocze.Q1`.
- **Tabela bez linii** (sama typografia) – **nie wykryta**: zapisana jako jeden akapit
  `Produkt Ilość Wartość Kawa ziarnista 1 kg 12 1 440,00 zł …`. Takie tabele wyciągaj `camelot` w
  trybie stream albo `pdftotext -layout`.
- **Typografia normalizowana**: półpauza `–` i pauza `—` wyszły jako `-`, pogrubienia zniknęły. Do
  wiernego przeniesienia tekstu z formatowaniem użyj DOCX/HTML źródłowego albo `pandoc`.
- **Poziomy nagłówków spłaszczone w Markdownie**: nagłówki poziomu 1 i 2 z PDF wyszły jako `##`;
  z DOCX (z pandoca) jako `###`. Hierarchię odczytasz z JSON albo z API (`level` – sekcja 6).
- **12 stron**: 24,3 s z OCR, 12,8 s z `--no-ocr` (wynik identyczny), DOCX 1 strona 4,8 s (głównie
  start).

## 5. Skany: który silnik OCR

Skan 150 dpi, obrót 1,2°, szum, JPEG q70 (sprawdzone 01.10.2026):

| Silnik | Czas | Wynik |
|---|---|---|
| `rapidocr` (domyślny, PP-OCRv6) | 7 s | tabela poprawna; `zł` → `zt` w 2 z 3 komórek; jeden punkt listy przed akapitem wstępu |
| `tesseract --ocr-lang pol` | 9 s | tekst poprawny, **tabela rozbita** na śmieci (`&#124;`, `z1 ani`) |
| `easyocr --ocr-lang pl,en` | 10 s | błędy liter (`podstawovy`, `Płatnaść`, `2ł`), pusta komórka ceny, zgubione punkty listy |

Wniosek: zostaw RapidOCR; po OCR **zawsze** sprawdź kwoty i jednostki (`grep -n 'zt\b\|2ł\|z/' wynik.md`)
oraz kolejność list. Na dobrym skanie (200–300 dpi, prosto) błędów nie było. Najpierw popraw obraz
(prostowanie, kontrast – `magick … -deskew 40% -normalize`), dopiero potem OCR.

## 6. Przepisy

### Przepis 1. PDF z warstwą tekstu → Markdown
```bash
pdftotext dokument.pdf - | head -c 300        # jest tekst? → --no-ocr
OMP_NUM_THREADS=8 nice -n 19 timeout 900 docling dokument.pdf --no-ocr --to md --to json --output wynik -q
```

### Przepis 2. Skan → Markdown z kontrolą błędów
```bash
OMP_NUM_THREADS=8 nice -n 19 timeout 1800 docling skan.pdf --to md --output wynik --num-threads 8 -q
grep -n -E '\bzt\b|2ł|z/|[0-9]O[0-9]' wynik/skan.md      # typowe pomyłki OCR w kwotach
```

### Przepis 3. Tabele do pandas/Excel (API)
`references/docling_api.py` (sprawdzony 01.10.2026):
```python
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
opcje = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
konw = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opcje)})
dok = konw.convert("tabela.pdf").document
for tab in dok.tables:
    df = tab.export_to_dataframe(doc=dok)       # potem df.to_excel(...) / df.to_csv(...)
for elem, _ in dok.iterate_items():
    if elem.label.value in ("title", "section_header"):
        print(getattr(elem, "level", None), elem.text)   # poziomy nagłówków, których nie ma w .md
```
Wynik: `status: SUCCESS`, `tabela 1: 4x5`, kolumny `['Region.', 'I półrocze.Q1', …]`, 3,4 s. Liczby
w DataFrame są tekstem (`10 500`, `1 200,00 zł`) – przed obliczeniami usuń spacje, zamień przecinek
na kropkę i sprawdź sumy z wierszem „Razem”.

### Przepis 4. Fragmenty do RAG
```bash
docling dok.pdf --no-ocr --to chunks --chunks-type hierarchical --output fragmenty -q
docling dok.pdf --no-ocr --to chunks --chunks-tokenizer bert-base-uncased --chunks-max-tokens 256 --output fragmenty -q
```
Wynik: `dok.chunks.jsonl`, pola `text`, `raw_text`, `num_tokens`, `headings`, `captions`,
`doc_items`; każdy fragment zaczyna się od nagłówka sekcji, a tabela zamienia się w zdania
`Podstawowy, Cena netto = 1 200,00 zł. …` – dobre do wyszukiwania. **Domyślny chunker `hybrid` bez
`--chunks-tokenizer` kończy się błędem** `couldn't connect to 'https://huggingface.co'` (tokenizera
domyślnego nie ma na dysku). Działa `hierarchical` albo `hybrid` z tokenizerem z
`/danaco-nexus/danaco-cache/huggingface/hub` (sprawdzony `bert-base-uncased`). Limit tokenów ustaw zgodnie z
modelem osadzeń, którego użyjesz.

### Przepis 5. DOCX/PPTX/XLSX klienta
```bash
docling oferta.docx --to md --output wynik -q
```
Szybko i wiernie (bez modeli układu). Gdy potrzebujesz zachować pogrubienia, przypisy i śledzone
zmiany – `pandoc` (skill `pandoc`) radzi sobie z tym lepiej.

### Przepis 6. Wsad katalogu
```bash
for f in wejscie/*.pdf; do
  OMP_NUM_THREADS=8 nice -n 19 timeout 900 docling "$f" --no-ocr --to md --to json \
    --document-timeout 600 --output wynik -q || echo "BŁĄD: $f" >> bledy.txt
done
```
Docling przyjmuje też katalog jako wejście, ale pętla daje dziennik błędów per plik. Pliki bez
warstwy tekstu (pusty `pdftotext`) przetwarzaj osobno z OCR.

## 7. Kontrola jakości wyniku

| Sprawdzenie | Jak | Próg |
|---|---|---|
| kompletność tekstu | porównaj liczbę słów: `pdftotext -layout we.pdf - \| wc -w` vs `wc -w wynik.md` | różnica < 5% (poza nagłówkami stron) |
| tabele | liczba tabel `grep -c '^|---' wynik.md` vs oczekiwana; wiersze i sumy kontrolne | 100% wierszy |
| kwoty po OCR | `grep` na `zt`, `2ł`, `O` zamiast `0` | 0 trafień |
| tabele bez linii | szukaj w `.md` długich akapitów z liczbami | przenieś na `camelot stream` |
| hierarchia | poziomy z JSON/API, nie z `#` w Markdownie | |
| kolejność czytania | przy dwóch kolumnach i ramkach przeczytaj początek każdej strony | |

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `couldn't connect to 'https://huggingface.co'` przy `--to chunks` | domyślny tokenizer niedostępny offline | `--chunks-type hierarchical` lub `--chunks-tokenizer bert-base-uncased` |
| długi czas na zwykłym PDF | OCR wykonywany niepotrzebnie | `--no-ocr` |
| tabela jako jeden akapit | tabela bez linii | `camelot -flavor stream`, `pdftotext -layout` |
| `zł` → `zt`, `2ł` | OCR na słabym skanie | lepszy skan, korekta wyszukiwaniem, kontrola kwot |
| wszystkie nagłówki `##` | Markdown spłaszcza poziomy | poziomy z JSON/API |
| myślniki zamienione na `-` | normalizacja tekstu | źródło DOCX/HTML lub `pandoc` |
| proces zajmuje > 2 GB RAM | duży dokument z OCR | `--page-range`, `--page-batch-size 2`, jeden proces naraz |
| `Preset 'granite_vision_v4' already registered…` na starcie | komunikat informacyjny biblioteki | ignoruj |

## 9. EasyOCR i Faker w tym środowisku

- **EasyOCR** 1.7.2 – szczegóły w skillu `easyocr`. Pliki modeli są w
  `/danaco-nexus/danaco-programs/modele/docling/EasyOcr/`; przy samodzielnym `easyocr` podawaj
  `--model_storage_directory` z tą ścieżką, bo domyślnie szuka w `~/.EasyOCR` (katalog domowy jest
  zamknięty do zapisu).
- **Faker** 40.39.0 – dane testowe `Faker('pl_PL')`, skill `faker`.
- **Ninja** w `srodowisko/bin/ninja` – zależność budowania, bez związku z dokumentami.

## 10. Łańcuchy

- `docling … --to md` → `copy-redakcja`/`languagetool` → `pandoc` (DOCX/PDF klienta).
- `docling … --to chunks` → model osadzeń → baza wektorowa.
- `docling` (API, tabele) → pandas → `xlsx` (skill `python-formaty`) albo wykres.
- Skan → `ocrmypdf` (PDF z tekstem do archiwum) + `docling --no-ocr` (struktura z warstwy OCR).

## 11. Licencje

Docling i Docling Core – MIT; model układu `docling-layout-heron` – Apache-2.0, modele tabel
`docling-models` – CDLA-Permissive-2.0 (karty modeli w `/danaco-nexus/danaco-programs/modele/docling/*/README.md`); RapidOCR – Apache-2.0; EasyOCR – Apache-2.0; Faker – MIT.
