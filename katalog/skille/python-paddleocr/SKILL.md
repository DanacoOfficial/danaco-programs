---
name: python-paddleocr
description: "Interpreter Pythona 3.13 z PaddleOCR 3.7 i PaddlePaddle 3.3 (CPU) do własnych skryptów OCR: klasy PaddleOCR (PP-OCRv6, tekst z pewnością i ramką, obrót strony) i PPStructureV3 (dokument do Markdown, tabele do XLSX), modele z dysku, jedno ładowanie modeli na wiele plików; gotowy skrypt OCR katalogu i PDF z kolejnością czytania, plikami .txt i .json oraz JSONL. Używaj zawsze, gdy pada: OCR wielu plików w pętli, skrypt wyciągający pola z faktur, OCR z dalszą obróbką w Pythonie, tekst z ramkami do anonimizacji. Jednorazowy OCR z wiersza poleceń robi paddleocr, szybki i lekki rapidocr, przeszukiwalny PDF ocrmypdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-paddleocr (CPU, modele z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0441
  program: python-paddleocr
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "Python 3.13, paddleocr 3.7.0, paddlepaddle 3.3.1"
---

# python-paddleocr

`python-paddleocr` to interpreter środowiska `dokumenty/paddleocr/srodowisko` uruchamiany przez
nakładkę, która — jak przy `paddleocr` — tworzy `$TMPDIR/paddlex-cache` z dowiązaniami do modeli
i ustawia czcionkę DejaVu do obrazów wynikowych. Wywołujesz go jak `python3`. Przewaga nad
poleceniem `paddleocr`: modele ładujesz raz (około 10 s), a potem wołasz `predict()` dla dowolnej
liczby plików.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-paddleocr` → `dokumenty/paddleocr/srodowisko/bin/python` |
| pakiety | `paddleocr 3.7.0`, `paddlepaddle 3.3.1` (CPU), PaddleX 3.7.2, python-docx |
| modele | `modele/dokumenty/paddleocr/official_models/` — PP-OCRv6 medium, obrót strony, UVDoc, układ, tabele, wzory |
| czas | dwa obrazy przez `scripts/ocr_tekst.py` przy obciążonym serwerze: około 2–3 min; na wolnym — kilkanaście sekund |

## API

```python
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang="pl", enable_mkldnn=False, use_doc_unwarping=False, cpu_threads=4)
for wynik in ocr.predict("skan.png"):            # obraz, PDF (strona po stronie) albo katalog
    dane = wynik.json["res"]
    print(dane["doc_preprocessor_res"]["angle"], dane["rec_texts"], dane["rec_scores"])
    wynik.save_to_json("wynik")                   # jak --save_path; save_to_img() rysuje ramki
```

- `enable_mkldnn=False` obowiązkowo — z oneDNN `NotImplementedError (Unimplemented)`.
- `use_doc_unwarping=False` dla płaskich skanów; w API, inaczej niż w CLI, nie wyłącza to wykrywania
  obrotu strony.
- `cpu_threads=4` — bez tego biblioteka zajmuje kilka razy więcej rdzeni niż `OMP_NUM_THREADS`.
- Pola wyniku: `rec_texts`, `rec_scores`, `rec_boxes` (`[x1,y1,x2,y2]`), `rec_polys`,
  `doc_preprocessor_res.angle`, `model_settings`; z `return_word_box=True` także `text_word`
  i `text_word_boxes`.

Dokument do Markdown:

```python
from paddleocr import PPStructureV3
p = PPStructureV3(text_detection_model_name="PP-OCRv6_medium_det",
                  text_recognition_model_name="PP-OCRv6_medium_rec",
                  enable_mkldnn=False, use_doc_unwarping=False, use_formula_recognition=False,
                  use_seal_recognition=False, use_chart_recognition=False)
for r in p.predict("faktura.png"):
    r.save_to_markdown("wynik"); r.save_to_xlsx("wynik")
```

Bez modeli PP-OCRv6 potok bierze PP-OCRv5_server i gubi polskie znaki.

## Przepisy

### Katalog i PDF do tekstu w kolejności czytania

```bash przepis
cp "$SKILL_DIR/assets/skan-krzywy.jpg" "$SKILL_DIR/assets/faktura-ramki.png" .
OMP_NUM_THREADS=4 nice -n 10 python-paddleocr "$SKILL_DIR/scripts/ocr_tekst.py" skan-krzywy.jpg faktura-ramki.png --wyjscie teksty 2>/dev/null
ls teksty
# oczekiwane: == skan-krzywy ==
# oczekiwane: Sprzedawca: Danaco Sp. z o.o.
# oczekiwane: 2 Łyżeczki mosiężne 12 4,50 zł
# oczekiwane: faktura-ramki.txt
# oczekiwane: skan-krzywy.json
# limit: 900
```

Skrypt ładuje modele raz, sortuje linie w wiersze (komórki tabeli sklejone w jeden wiersz),
zapisuje `.txt` i `.json` na plik albo stronę PDF (`nazwa_s1`). Opcje: `--prog 0.5` (minimalna
pewność), `--szybko` (bez wykrywania obrotu), `--prostuj` (UVDoc dla wygiętych kartek),
`--jsonl`, `--watki 4`.

### Linie z ramkami jako JSONL

```bash przepis
cp "$SKILL_DIR/assets/skan-krzywy.jpg" .
OMP_NUM_THREADS=4 nice -n 10 python-paddleocr "$SKILL_DIR/scripts/ocr_tekst.py" skan-krzywy.jpg --jsonl 2>/dev/null > linie.jsonl
jq -r 'select(.tekst|test("NIP")) | "\(.tekst) \(.ramka|length)"' linie.jsonl
# oczekiwane: NIP:123-456-78-90 4
# limit: 900
```

Rekord: `{"plik", "tekst", "pewnosc", "ramka": [x1,y1,x2,y2]}` — podstawa do wyciągania pól
(NIP, kwota) wyrażeniami regularnymi i do zaczerniania danych na obrazie
(`magick in.png -fill black -draw "rectangle x1,y1 x2,y2" out.png`).

### Własny kod: obiekt raz, pętla po plikach

```bash przepis
cp "$SKILL_DIR/assets/skan-krzywy.jpg" a.jpg
cp "$SKILL_DIR/assets/skan-krzywy.jpg" b.jpg
OMP_NUM_THREADS=4 nice -n 10 python-paddleocr -c "
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang='pl', enable_mkldnn=False, use_doc_unwarping=False, cpu_threads=4)
for plik in ['a.jpg', 'b.jpg']:
    for w in ocr.predict(plik):
        d = w.json['res']
        print(plik, d['rec_texts'][-1], round(min(d['rec_scores']), 2) > 0.9)
" 2>/dev/null
# oczekiwane: a.jpg Kwota: 1 234,56 zł True
# oczekiwane: b.jpg Kwota: 1 234,56 zł True
# limit: 900
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NotImplementedError (Unimplemented)` | oneDNN | `enable_mkldnn=False` |
| serwer obciążony ponad `OMP_NUM_THREADS` | biblioteka ma własną pulę wątków | `cpu_threads=4` |
| polskie znaki zgubione w PPStructureV3 | domyślny PP-OCRv5_server | modele PP-OCRv6 w konstruktorze |
| pierwsza linia skanu znika | UVDoc na płaskim skanie | `use_doc_unwarping=False` |
| `PermissionError … locks/…lock` | etap potoku żąda modelu spoza dysku | wyłącz ten etap |
| ładowanie modeli przy każdym pliku | obiekt tworzony w pętli | twórz `PaddleOCR` raz |
| „Ź” odczytane jako „Ż” | ograniczenie modelu | kontrola nazw własnych |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/ocr_tekst.py` | OCR wielu obrazów i stron PDF jednym ładowaniem modeli: tekst w kolejności czytania, `.txt`, `.json`, JSONL z ramkami |
| `assets/skan-krzywy.jpg`, `assets/faktura-ramki.png` | próba skryptu i własnego kodu na zaszumionym skanie i fakturze z tabelą |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-paddleocr` · danaco-id-0441 · plik `SKILL.md`
