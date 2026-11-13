---
name: docling
description: "Docling 2.129 (IBM, CPU, modele z dysku) zamienia PDF, skany, DOCX, PPTX, XLSX, HTML, EPUB, e-maile i obrazy na ustrukturyzowany Markdown, JSON, HTML, tekst, DocTags albo DocLang: rozpoznaje układ strony, kolejność czytania, listy i tabele (także ze scalonymi komórkami), skany czyta przez OCR (domyślnie RapidOCR), dzieli dokument na fragmenty do RAG (--to chunks), a przez API daje tabele jako pandas DataFrame. Używaj zawsze, gdy pada: PDF do Markdown z tabelami, odczytaj skan oferty lub cennika, przygotuj dokumenty do wyszukiwarki lub RAG, tabela z PDF do Excela, DOCX lub PPTX do Markdown. Sam tekst z PDF szybciej da pdftotext, przeszukiwalny PDF ocrmypdf, tabele bez linii camelot."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, modele w /danaco-nexus/danaco-programs/models/docling, bez sieci); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0392
  program: docling
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.129.0"
---

# docling

Docling składa dokument w `DoclingDocument`: nagłówki, akapity, listy, tabele, rysunki z podpisami
i kolejność czytania. W PDF rozpoznaje układ modelem `docling-layout-heron` i tabele TableFormerem;
DOCX, PPTX, XLSX i HTML czyta bez modeli układu — szybciej i wierniej.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `docling` (= `docling convert`) w środowisku `dokumenty/python-dokumenty/srodowisko` (Python 3.13, torch CPU) |
| wersje | Docling 2.129.0, Core 2.97.1, IBM Models 4.0.3, Parse 7.20.0 |
| modele | `DOCLING_ARTIFACTS_PATH=/danaco-nexus/danaco-programs/models/docling`, `HF_HUB_OFFLINE=1` — czego nie ma na dysku, kończy się błędem zamiast pobierania |
| czas | strona A4 z warstwą tekstu: 15–50 s łącznie ze startem modeli (zależnie od obciążenia); skan 200 dpi: ok. 40 s |
| szum na stderr | `Preset 'granite_vision_v4' already registered…`, pasek `Loading weights` — informacyjne |

Kiedy co innego: sam tekst z PDF z warstwą tekstu — `pdftotext -layout` (milisekundy); przeszukiwalny
PDF ze skanu — `ocrmypdf`; tabela bez linii — `camelot -flavor stream`; DOCX z formatowaniem,
przypisami i śledzonymi zmianami — `pandoc`; prosty Markdown z pakietu Office — `markitdown`;
pismo odręczne — `ocr-vlm`; ponowny zapis gotowego JSON w innym formacie — `docling-serialize`.

## Najważniejsze opcje

| Opcja | Decyzja |
|---|---|
| `--to md\|json\|html\|text\|doctags\|doclang\|chunks` | `md` do czytania i LLM; zawsze dołóż `json` — z niego `docling-serialize` zrobi inne formaty bez ponownej analizy |
| `--output KATALOG` | wynik `KATALOG/<nazwa wejścia>.<rozszerzenie>` |
| `--no-ocr` | PDF z warstwą tekstu: około dwa razy szybciej, ten sam wynik |
| `--force-ocr`, `--ocr-mode full_page` | warstwa tekstu zepsuta (śmieci w `pdftotext`) |
| `--ocr-engine rapidocr\|tesserocr\|easyocr`, `--ocr-lang` | zostaw domyślny RapidOCR (porównanie w `references/ocr-i-jakosc.md`) |
| `--table-mode fast\|accurate`, `--no-tables` | `accurate` dla gęstych tabel finansowych; bez tabel szybciej |
| `--page-range 1-4` | próba na kilku stronach przed całym dokumentem |
| `--image-export-mode placeholder\|embedded\|referenced` | rysunki jako znacznik, base64 albo osobne PNG |
| `--pdf-password`, `--document-timeout S`, `--abort-on-error` | hasło; wsady bez zawieszeń |
| `--num-threads N`, `--page-batch-size N` | wątki (razem z `OMP_NUM_THREADS`), pamięć |
| `--chunks-type hierarchical\|hybrid`, `--chunks-tokenizer`, `--chunks-max-tokens` | podział do RAG |
| `--enrich-formula`, `--enrich-picture-classes` | wzory do LaTeX, klasy rysunków (wolniej) |
| `--pipeline vlm` | wymaga modelu VLM, którego nie ma na dysku — kończy się błędem |

## Przepisy

### PDF z warstwą tekstu: Markdown z listą i tabelą

```bash przepis
printf -- '---\nlang: pl-PL\n---\n# Oferta dla klienta\n\nZakres prac:\n\n- analiza wymagań,\n- wdrożenie.\n\n| Pakiet | Cena netto |\n|---|---|\n| Podstawowy | 1 200,00 zł |\n| Rozszerzony | 2 400,00 zł |\n' > o.md
pandoc o.md -o oferta.pdf --pdf-engine=typst
OMP_NUM_THREADS=4 docling convert oferta.pdf --no-ocr --to md --to json --output wynik --num-threads 4 -q 2>/dev/null
ls wynik | paste -sd' '
grep -E 'analiza|Podstawowy' wynik/oferta.md
# oczekiwane: oferta.json oferta.md
# oczekiwane: - analiza wymagań,
# oczekiwane: | Podstawowy  | 1 200,00 zł  |
# limit: 600
```

### Skan bez warstwy tekstu: OCR i kontrola kwot

```bash przepis
printf -- '---\nlang: pl-PL\n---\n# Cennik\n\n| Usługa | Cena |\n|---|---|\n| Przegląd | 350,00 zł |\n' > c.md
pandoc c.md -o c.pdf --pdf-engine=typst && pdftoppm -r 200 -png c.pdf s && img2pdf s-1.png -o skan.pdf
pdftotext skan.pdf - | wc -w
OMP_NUM_THREADS=4 docling convert skan.pdf --to md --output wynik --num-threads 4 -q 2>/dev/null
grep Przegląd wynik/skan.md
grep -c -E '\bzt\b|2ł|z/' wynik/skan.md || true
# oczekiwane: 0
# oczekiwane: | Przegląd | 350,00 zł |
# limit: 600
```

Zero słów z `pdftotext` znaczy, że to skan — wtedy OCR jest potrzebny; z warstwą tekstu dodawaj
`--no-ocr`. Ostatnie polecenie liczy typowe pomyłki OCR w kwotach (`zł` → `zt`); oczekiwane 0.

### Fragmenty do RAG bez sieci

```bash przepis
printf '# Regulamin\n\n## Płatności\n\nFaktura jest płatna w 14 dni.\n\n## Reklamacje\n\nReklamację rozpatrujemy w 30 dni.\n' > r.md
pandoc r.md -o r.pdf --pdf-engine=typst
OMP_NUM_THREADS=4 docling convert r.pdf --no-ocr --to chunks --chunks-type hierarchical --output fr --num-threads 4 -q 2>/dev/null
python3 -c "import json; [print(json.loads(w)['headings'], json.loads(w)['text'].splitlines()[-1]) for w in open('fr/r.chunks.jsonl')]"
# oczekiwane: ['Reklamacje'] Reklamację rozpatrujemy w 30 dni.
# limit: 600
```

Każdy fragment niesie nagłówek sekcji (`headings`) i stronę (`page_numbers`). Domyślny `hybrid`
bez `--chunks-tokenizer` próbuje pobrać tokenizer z huggingface.co i kończy się błędem — używaj
`hierarchical` albo `hybrid --chunks-tokenizer bert-base-uncased` (jest w pamięci podręcznej HF).

### Tabele jako DataFrame i CSV (API)

```bash przepis
printf '# Raport\n\n## Sprzedaż\n\n| Region | Q1 | Q2 |\n|---|---|---|\n| Północ | 10 500 | 11 200 |\n| Południe | 9 800 | 12 100 |\n' > t.md
pandoc t.md -o t.pdf --pdf-engine=typst
OMP_NUM_THREADS=4 "$SKILL_DIR/scripts/tabele.py" t.pdf csv 2>/dev/null
cat csv/tabela-1.csv
# oczekiwane: tabela 1: 2x3 kolumny=['Region', 'Q1', 'Q2']
# oczekiwane: Północ;10 500;11 200
# limit: 600
```

Liczby są tekstem; przed obliczeniami usuń spacje i zamień przecinek na kropkę. Poziomy nagłówków
z PDF są spłaszczone (`Raport` i `Sprzedaż` mają oba poziom 1).

## Polecenia pakietu (aliasy)

| Polecenie | Do czego |
|---|---|
| `docling-tools models download …` | pobieranie modeli; na serwerze tylko konto `danaco-official` z siecią, modele idą do `modele/docling` |
| `docling-view plik.json` | podgląd w przeglądarce — na serwerze bez ekranu użyj `docling-serialize plik.json --to html -s` |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `couldn't connect to 'https://huggingface.co'` | model albo tokenizer spoza dysku (`--to chunks` z `hybrid`, `--pipeline vlm`) | `hierarchical`, tokenizer z pamięci podręcznej; brakujący model — właściciel |
| długi czas na zwykłym PDF | OCR niepotrzebnie | `--no-ocr` |
| tabela jako jeden akapit liczb | tabela bez linii | `camelot -flavor stream`, `pdftotext -layout` |
| `zł` → `zt`, `2ł` | OCR słabego skanu | lepszy skan (300 dpi, prosto), korekta, kontrola kwot |
| wszystkie nagłówki `##` | spłaszczanie poziomów | hierarchia z numeracji albo dokumentu źródłowego |
| półpauzy zamienione na `-` | normalizacja tekstu | źródło DOCX lub HTML przez `pandoc` |
| ponad 2 GB RAM | duży dokument z OCR | `--page-range`, `--page-batch-size 2`, jeden proces naraz |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/tabele.py` | gdy tabele z PDF mają trafić do pandas, CSV albo arkusza i potrzebne są nagłówki z poziomami |
| `references/ocr-i-jakosc.md` | przy skanach, wyborze silnika OCR, ograniczeniach rozpoznawania i kontroli jakości przed oddaniem wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docling` · danaco-id-0392 · plik `SKILL.md`
