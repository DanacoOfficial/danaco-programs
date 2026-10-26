---
skill: paddleocr
danaco-id: danaco-id-0425
program: paddleocr
plik: references/pp-structurev3.md
temat: "PP-StructureV3 i doc2md: skan dokumentu do Markdown, DOCX i XLSX tabel; opcje, czasy, pułapki"
---

# PP-StructureV3 i doc2md

## Kiedy czytać ten plik

Sięgnij tu, gdy skan albo PDF ma zostać dokumentem z nagłówkami i tabelami (Markdown, DOCX, XLSX),
gdy potrzebujesz tabeli ze skanu do arkusza albo gdy zamieniasz DOCX, XLSX, PPTX na Markdown
poleceniem `doc2md`.

## Wywołanie po polsku

```bash
# opcja-spoza-pomocy: --enable_mkldnn — pomoc podpolecenia: paddleocr pp_structurev3 --help
# opcja-spoza-pomocy: --use_doc_unwarping — pomoc podpolecenia: paddleocr pp_structurev3 --help
# opcja-spoza-pomocy: --save_path — pomoc podpolecenia: paddleocr pp_structurev3 --help
V6="--text_detection_model_name PP-OCRv6_medium_det --text_recognition_model_name PP-OCRv6_medium_rec"
paddleocr pp_structurev3 -i faktura.png --enable_mkldnn False $V6 --use_doc_unwarping False --save_path wynik
```

Bez `$V6` potok bierze domyślny PP-OCRv5_server (chiński i angielski), który gubi polskie znaki:
„Zrodlana”, „todz”, „Lyzeczki”, „Sp.z 0.o.”, „llosć”, „89,00 z”.

## Co zapisuje `--save_path`

| Plik | Zawartość |
|---|---|
| `<nazwa>.md` | Markdown: nagłówki `#`, akapity, tabele jako HTML, wzory jako LaTeX |
| `<nazwa>.docx`, `<nazwa>.tex` | ten sam dokument w Wordzie i LaTeX |
| `<nazwa>_table_N.html`, `<nazwa>_table_N.xlsx` | każda rozpoznana tabela osobno |
| `<nazwa>_res.json` | pełny wynik: bloki układu, kolejność czytania, OCR |
| `<nazwa>_layout_det_res.png`, `_layout_order_res.png`, `_overall_ocr_res.png` | obrazy kontrolne układu, kolejności i OCR |
| `imgs/` | wycinki obrazów z dokumentu |

PDF daje pliki z numerem strony (`faktura_0.md`, `faktura_1.md`).

## Opcje

| Opcja | Działanie |
|---|---|
| `--use_table_recognition`, `--use_formula_recognition`, `--use_seal_recognition`, `--use_chart_recognition` | etapy tabel, wzorów, pieczęci, wykresów (True/False) |
| `--use_region_detection` | wykrywanie regionów strony |
| `--layout_threshold` | próg pewności bloków układu |
| `--use_doc_orientation_classify`, `--use_doc_unwarping`, `--use_textline_orientation` | wstępna obróbka jak w `ocr` |
| `--format_block_content` | formatowanie treści bloków |

Wyłączenie wzorów, pieczęci i wykresów skraca przetwarzanie o około 30%; wzór wychodzi wtedy jako
zwykły tekst („Wzór: E = mc²”), co dla dokumentów bez matematyki jest nawet lepsze.

## Czasy (danaco-nexus, CPU)

| Wejście | Czas |
|---|---|
| mała faktura z tabelą, tryb bez wzorów, 4 wątki, obciążony serwer (10.10.2026) | 63 s |
| ta sama, pełny potok (28.09.2026) | 21,5 s (przetwarzanie 15 s) |
| strona A4 150 dpi | 34 s (przetwarzanie 25,5 s) |
| gęsta strona z kilkoma tabelami | do około 50 s |

RAM: kilka GB (wiele modeli naraz) — uruchamiaj pojedynczo.

## Tabele

- Tabela w ramkach: komórki poprawne, osobny `_table_1.xlsx`. W Markdown tabela jest w HTML;
  czysty GFM: `pandoc wynik/faktura.md -f markdown -t html | pandoc -f html -t gfm` (usuń pusty
  wiersz nagłówka). Samo `-f markdown+raw_html -t gfm` zostawia HTML.
- Tabela bez obramowania wychodzi jako tekst: nagłówek `### Lp. Nazwa towaru Ilość Cena netto`,
  wiersze jako akapity ze sklejonymi liczbami („1Kawa ziarnista 1 kg 289,00 zł”), bez
  `_table_*.html`. Zamiast tego `docling` albo ramki słów z `ocr --return_word_box True`
  i złożenie kolumn według współrzędnej x.

## doc2md

`paddleocr doc2md -i plik.docx -o plik.md` — DOCX, XLSX, PPTX (`--formats`) bez OCR, 2–3 s.
Opcje: `--sheet-name`, `--max-rows` (XLSX), `--no-drawings`, `--no-headers-footers` (DOCX).

- DOCX z LibreOffice albo Worda: poprawny Markdown, „Źródlana” bez błędu (nie ma OCR).
- XLSX: liczby tracą format („89,00” → `89`, „4,50” → `4.5`) — kwoty czytaj `markitdown` albo
  `duckdb`.
- DOCX wygenerowany przez pandoc: kod 1, „Conversion failed: … unsupported operand type(s) for -:
  'NoneType' and 'NoneType'” — użyj `pandoc plik.docx -t gfm` albo `markitdown`.
- ODT i DOC nie są obsługiwane — najpierw `libreoffice --headless --convert-to docx`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `paddleocr` · danaco-id-0425 · plik `references/pp-structurev3.md`
