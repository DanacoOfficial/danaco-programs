---
name: paddleocr
description: "Odczytuje tekst ze skanów, zdjęć dokumentów, faktur, banerów i PDF modelami PP-OCRv6 na CPU (PaddleOCR 3.7), z pewnością i ramką każdej linii, automatycznym obrotem strony i najlepszymi polskimi znakami na serwerze; potok pp_structurev3 zamienia skan na Markdown, DOCX i XLSX tabel, doc2md — DOCX, XLSX, PPTX na Markdown. Używaj zawsze, gdy pada: odczytaj tekst ze skanu lub zdjęcia, OCR faktury po polsku, tekst z obrazu z pozycjami linii, skan do Markdown albo Worda z tabelą, tabela ze skanu do Excela. Szybki OCR wielu obrazów robi rapidocr, przeszukiwalny PDF ocrmypdf, pismo odręczne ocr-vlm, własne skrypty python-paddleocr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, modele z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0425
  program: paddleocr
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.7.0"
---

# paddleocr

PaddleOCR to kilka potoków na jednym silniku: `ocr` (linie tekstu z obrazu albo PDF z pewnością
i ramką), `pp_structurev3` (cały dokument z układem, tabelami i wzorami do Markdown, DOCX, XLSX)
oraz `doc2md` (dokumenty biurowe do Markdown bez OCR). Na polskim druku to najdokładniejszy OCR na
serwerze: „Sp. z o.o.”, „Łyżeczki mosiężne”, „Świętokrzyska” poprawnie tam, gdzie `tesseract`
myli ogonki.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/paddleocr` (nakładka) → `dokumenty/paddleocr/srodowisko/bin/paddleocr` |
| wersja | `paddleocr 3.7.0` (PaddleX 3.7.2, PaddlePaddle 3.3.1 CPU) |
| modele | `/danaco-nexus/danaco-programs/modele/dokumenty/paddleocr/official_models/` (1,9 GB, tylko do odczytu, 15 modeli) |
| czas `ocr` | 13–21 s na obraz przy obciążonym serwerze (ładowanie modeli przy każdym wywołaniu); 3–4 s na wolnym |
| nakładka | dowiązania modeli w `$TMPDIR/paddlex-cache`, czcionka DejaVu do obrazów wynikowych, bez pobierania |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| sam tekst z wielu obrazów, szybko i lekko | `rapidocr` (te same modele PP-OCR w ONNX) |
| skan PDF → PDF z warstwą tekstu | `ocrmypdf -l pol` |
| PDF z tekstem | `pdftotext -layout`; układ i tabele: `docling` |
| pismo odręczne | `ocr-vlm`; rękopisy historyczne: `kraken` |
| wiele plików w jednym procesie, własna logika | `python-paddleocr` |
| alfabety niełacińskie | brak modeli PP-OCRv6 na dysku |

## Ustawienia obowiązkowe

```bash
R="--lang pl --enable_mkldnn False --use_doc_orientation_classify True --use_doc_unwarping False"
```

- `--enable_mkldnn False` zawsze — z oneDNN predyktor pada: `NotImplementedError: (Unimplemented)
  ConvertPirAttribute2RuntimeAttribute …`, kod 1.
- `--use_doc_unwarping False` dla skanów, zrzutów i PDF — prostowanie UVDoc na lekko przekrzywionym
  skanie ucina pierwszą linię. Włączaj tylko dla zdjęć wygiętych kartek.
- `--use_doc_orientation_classify True` podawaj jawnie: w CLI samo `--use_doc_unwarping False`
  wyłącza cały blok wstępnej obróbki razem z wykrywaniem obrotu.
- `--lang pl` i `en` ładują ten sam łaciński PP-OCRv6.
- Na współdzielonym serwerze: `--cpu_threads 4` i `OMP_NUM_THREADS=4`.

## Opcje `ocr`

| Opcja | Działanie |
|---|---|
| `-i PLIK\|KATALOG\|PDF` | obrazy, PDF (strony od 0), cały katalog jednym poleceniem |
| `--save_path KATALOG` | `<nazwa>_res.json` i obraz kontrolny `<nazwa>_ocr_res_img.png` |
| `--text_rec_score_thresh 0.x` | odrzuca linie o niższej pewności |
| `--text_det_limit_side_len 960 --text_det_limit_type min` | drobny druk (6 razy wolniej, poprawia ogonki) |
| `--text_det_box_thresh 0.4` | blady druk |
| `--return_word_box True` | tokeny `text_word` i ramki `text_word_boxes` |
| `--use_textline_orientation False` | tryb najszybszy razem z wyłączoną orientacją strony |

Wynik bierz z `--save_path` (`rec_texts`, `rec_scores`, `rec_boxes` `[x1,y1,x2,y2]`,
`doc_preprocessor_res.angle`). Wypis na ekran to słownik Pythona z tablicami numpy — nie parsuj go.
Pojedyncze modele: `paddleocr text_detection` i `text_recognition --model_name PP-OCRv6_medium_rec`.

## Przepisy

### Tekst z obrazu do JSON

```bash przepis
cp "$SKILL_DIR/assets/tekst-pl.png" .
R="--lang pl --enable_mkldnn False --use_doc_orientation_classify True --use_doc_unwarping False"
OMP_NUM_THREADS=4 nice -n 10 paddleocr ocr -i tekst-pl.png $R --cpu_threads 4 --save_path wynik > /dev/null 2>&1
jq -r '.rec_texts[]' wynik/tekst-pl_res.json
jq '.rec_scores[0] > 0.9' wynik/tekst-pl_res.json
# oczekiwane: Zażółć gęślą jaźń 2026
# oczekiwane: true
# limit: 600
```

### Przekrzywiony, zaszumiony skan faktury

```bash przepis
cp "$SKILL_DIR/assets/skan-krzywy.jpg" .
R="--lang pl --enable_mkldnn False --use_doc_orientation_classify True --use_doc_unwarping False"
OMP_NUM_THREADS=4 nice -n 10 paddleocr ocr -i skan-krzywy.jpg $R --cpu_threads 4 --save_path wynik > /dev/null 2>&1
jq -r '.rec_texts[]' wynik/skan-krzywy_res.json
# oczekiwane: Faktura nr FV/2026/09/123
# oczekiwane: Sprzedawca: Danaco Sp. z o.o.
# oczekiwane: Kwota: 1 234,56 zł
# limit: 600
```

Z domyślnym prostowaniem UVDoc ta sama faktura traci pierwszą linię, a „z o.o.” staje się
„z 0.0.”. Spacja po dwukropku bywa gubiona („NIP:123-456-78-90”) — normalizuj przed porównaniem.

### Błąd z domyślnym oneDNN

```bash przepis
cp "$SKILL_DIR/assets/tekst-pl.png" .
OMP_NUM_THREADS=4 nice -n 10 paddleocr ocr -i tekst-pl.png --lang pl > log.txt 2>&1 || echo "kod=$?"
grep -o 'NotImplementedError: (Unimplemented)' log.txt | head -1
# oczekiwane: kod=1
# oczekiwane: NotImplementedError: (Unimplemented)
# limit: 600
```

### Skan faktury do Markdown z tabelą i XLSX

```bash przepis
cp "$SKILL_DIR/assets/faktura-ramki.png" .
V6="--text_detection_model_name PP-OCRv6_medium_det --text_recognition_model_name PP-OCRv6_medium_rec"
OMP_NUM_THREADS=4 nice -n 10 paddleocr pp_structurev3 -i faktura-ramki.png --enable_mkldnn False $V6 --use_doc_unwarping False --use_formula_recognition False --use_seal_recognition False --use_chart_recognition False --cpu_threads 4 --save_path wynik > /dev/null 2>&1
head -1 wynik/faktura-ramki.md
grep -o '<td>Łyżeczki mosiężne</td>' wynik/faktura-ramki.md
ls wynik | grep table_1
# oczekiwane: # Faktura VAT nr FV/2026/09/123
# oczekiwane: <td>Łyżeczki mosiężne</td>
# oczekiwane: faktura-ramki_table_1.xlsx
# limit: 900
```

Bez modeli `$V6` potok gubi polskie znaki. Szczegóły potoku, plików wynikowych, tabel bez ramek
i `doc2md`: `references/pp-structurev3.md`.

### DOCX do Markdown bez OCR

```bash przepis
cp "$SKILL_DIR/assets/faktura.docx" .
nice -n 10 paddleocr doc2md -i faktura.docx -o faktura.md 2>/dev/null
head -3 faktura.md
# oczekiwane: # Faktura VAT nr FV/2026/09/123
# oczekiwane: ul. Źródlana 5
# limit: 300
```

## Jakość

- Wejście 150–300 dpi, linia co najmniej około 20 px; drobny druk — `--text_det_limit_side_len 960`.
- „Ź” bywa czytane jako „Ż” („Źródlana” → „Żródlana”) we wszystkich trybach — sprawdzaj nazwy
  własne.
- Linie z pewnością poniżej 0,9, kwoty, NIP i daty kontroluj drugim silnikiem (`tesseract`;
  `rapidocr` ma te same modele, więc nie jest niezależny) albo regułą (suma kontrolna NIP,
  `biala-lista-vat`).
- Tabele z `pp_structurev3` sprawdzaj w `_table_N.xlsx` i na obrazie `_layout_det_res.png`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NotImplementedError … ConvertPirAttribute2RuntimeAttribute` | oneDNN | `--enable_mkldnn False` |
| brak pierwszej linii, „z 0.0.” | prostowanie UVDoc na płaskim skanie | `--use_doc_unwarping False` |
| strona do góry nogami daje śmieci | CLI wyłączyło orientację razem z prostowaniem | `--use_doc_orientation_classify True` |
| polskie znaki zgubione w `pp_structurev3` | domyślny PP-OCRv5_server | modele `$V6` |
| `PermissionError … locks/…lock` | potok żąda modelu, którego nie ma na dysku | wyłącz ten etap; katalog modeli jest tylko do odczytu |
| kilkanaście sekund na każdy plik | modele ładowane przy każdym wywołaniu | katalog w `-i` albo `python-paddleocr` |
| podpolecenie `api` | chmura Baidu | nie wysyłaj tam dokumentów klientów |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/pp-structurev3.md` | skan albo PDF do Markdown, DOCX i XLSX tabel; tabele bez ramek; `doc2md` dla DOCX, XLSX, PPTX |
| `assets/tekst-pl.png`, `assets/skan-krzywy.jpg` | próba ustawień OCR: polskie znaki, przekrzywiony skan faktury |
| `assets/faktura-ramki.png`, `assets/faktura-bez-ramek.png` | próba `pp_structurev3` na tabeli z ramkami i bez |
| `assets/faktura.docx`, `assets/cennik.xlsx` | próba `doc2md` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `paddleocr` · danaco-id-0425 · plik `SKILL.md`
