---
name: rapidocr
description: "Szybki OCR obrazów na procesorze (RapidOCR 3.9, ONNX Runtime) modelami PP-OCRv6 small z dysku: około 1,5 s na obraz z ładowaniem, tekst z pewnością i ramką linii, opcjonalnie ramki słów i obraz z zaznaczonymi wynikami; czyta polskie znaki. Ten sam silnik jest domyślnym OCR w docling. Używaj zawsze, gdy pada: szybko odczytaj tekst z obrazu, OCR zrzutu ekranu, OCR wielu zdjęć dokumentów, tekst z pozycjami do skryptu, lekki OCR bez ładowania ciężkiego potoku. Modele medium i model cyrylicy są w katalogu models/docling/RapidOcr, a ONNX Runtime dla Bun w documents/rapidocr. Najwyższą dokładność po polsku, obrót strony i tabele daje paddleocr, przeszukiwalny PDF ocrmypdf, pismo odręczne ocr-vlm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, modele z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0446
  program: rapidocr
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.9.2 (onnxruntime 1.30.0)"
---

# rapidocr

RapidOCR uruchamia modele PaddleOCR (PP-OCRv6 small) przez ONNX Runtime — bez PaddlePaddle, więc
startuje w ułamku czasu `paddleocr` i zużywa kilka razy mniej pamięci. Nie ma układu dokumentu,
tabel ani wykrywania obrotu strony; do tego jest `paddleocr`.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/rapidocr` — skrypt środowiska `dokumenty/python-dokumenty/srodowisko` |
| wersja | rapidocr 3.9.2, onnxruntime 1.30.0 |
| interpreter do skryptów | `/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python` |
| czas | 1,6 s na obraz w API z 4 wątkami; CLI 4 s, ale zajmuje wszystkie rdzenie (27 s czasu CPU) |
| modele | w pakiecie `rapidocr/models` środowiska — nic się nie pobiera |
| dodatkowe modele | `/danaco-nexus/danaco-programs/models/docling/RapidOcr`: `PP-OCRv6_det_medium.onnx` i `PP-OCRv6_rec_medium.onnx` (pismo łacińskie, większe od small) oraz `cyrillic_PP-OCRv5_rec_mobile.onnx` (cyrylica); wskazanie: `Det.model_path` i `Rec.model_path` |
| ONNX Runtime dla Bun | `/danaco-nexus/danaco-programs/documents/rapidocr/onnxruntime-node` (onnxruntime-node 1.23.2 dla linux-x64, linux-arm64, darwin-x64, darwin-arm64 i windows-x64) |

## Wiersz poleceń

| Opcja | Działanie |
|---|---|
| `-img OBRAZ` | obraz do rozpoznania (PDF nie jest przyjmowany) |
| `--text_score PRÓG` | minimalna pewność fragmentu |
| `-word` | ramki i pewności pojedynczych słów (`word_results`) |
| `-vis --vis_save_dir KATALOG --font_path KRÓJ.ttf` | obraz z zaznaczonymi wynikami |
| `--lang_type` | rodzina modeli rozpoznawania |
| `check` | kontrola instalacji („Success! rapidocr is installed correctly!”) |

Wynik CLI to zrzut obiektu Pythona (`boxes=array(…)`, `txts=(…)`, `scores=(…)`), nie tekst ani
JSON — w skryptach używaj API albo `scripts/ocr_jsonl.py`.

## API

```python
from rapidocr import RapidOCR
silnik = RapidOCR(params={"EngineConfig.onnxruntime.intra_op_num_threads": 4})
wynik = silnik("skan.png")          # ścieżka, bajty albo tablica numpy
print(wynik.txts, wynik.scores, wynik.boxes.shape)   # boxes: (linie, 4 punkty, x i y)
```

Obraz bez tekstu daje `wynik.txts is None` — sprawdzaj przed iteracją.

## Przepisy

### Linie z ramkami jako JSONL

```bash przepis
cp "$SKILL_DIR/assets/skan-krzywy.jpg" "$SKILL_DIR/assets/tekst-pl.png" .
PY=/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python
nice -n 10 $PY "$SKILL_DIR/scripts/ocr_jsonl.py" skan-krzywy.jpg tekst-pl.png 2>/dev/null > linie.jsonl
jq -r '.tekst' linie.jsonl
jq -r 'select(.tekst|test("NIP")) | .ramka | length' linie.jsonl
# oczekiwane: Faktura nr FV/2026/09/123
# oczekiwane: Sprzedawca: Danaco Sp. z o.o.
# oczekiwane: Kwota: 1 234,56 zł
# oczekiwane: Zażółć
# oczekiwane: 4
# limit: 300
```

Fragmenty bywają dzielone inaczej niż wiersze („Zażółć” | „gęślą jaźń 2” | „2026”) — do tekstu
w kolejności czytania sortuj po współrzędnych ramek.

### Wiersz poleceń, ramki słów i kontrola instalacji

```bash przepis
cp "$SKILL_DIR/assets/tekst-pl.png" .
nice -n 10 rapidocr -img tekst-pl.png 2>/dev/null | grep -o "txts=([^)]*)"
nice -n 10 rapidocr -img tekst-pl.png -word 2>/dev/null | grep -o "'Zażółć', 0.9"
rapidocr check 2>&1 | tail -n 1
# oczekiwane: txts=('Zażółć'
# oczekiwane: 'Zażółć', 0.9
# oczekiwane: Success! rapidocr is installed correctly!
# limit: 300
```

### Obraz z zaznaczonymi wynikami

```bash przepis
cp "$SKILL_DIR/assets/tekst-pl.png" .
mkdir -p podglad
nice -n 10 rapidocr -img tekst-pl.png -vis --vis_save_dir podglad --font_path /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf > /dev/null 2>&1
ls podglad
# oczekiwane: tekst-pl_vis.png
# limit: 300
```

Bez `--font_path` program próbuje pobrać krój do katalogu instalacji tylko do odczytu i kończy się
`PermissionError … FZYTK.TTF`. Katalog `--vis_save_dir` musi istnieć — inaczej program wypisuje
„The vis result has saved in …”, ale pliku nie ma.

### Cyrylica i modele medium

```bash przepis
printf '#set page(width: 16cm, height: auto, margin: 8mm)\n#set text(size: 14pt)\nПривіт, світе! Привет, мир.\n' > c.typ
typst compile --ignore-system-fonts c.typ c.png --ppi 300
cat > cyrylica.py <<'EOF'
import sys
from rapidocr import RapidOCR
M = "/danaco-nexus/danaco-programs/models/docling/RapidOcr/"
params = {"Det.model_path": M + "PP-OCRv6_det_medium.onnx", "Rec.model_path": M + "cyrillic_PP-OCRv5_rec_mobile.onnx", "EngineConfig.onnxruntime.intra_op_num_threads": 4}
print(" | ".join(RapidOCR(params=params)(sys.argv[1]).txts))
EOF
PY=/danaco-nexus/danaco-programs/documents/python-dokumenty/srodowisko/bin/python
nice -n 10 $PY cyrylica.py c.png 2>/dev/null
# oczekiwane: Привіт, світе! Привет, мир.
# limit: 300
```

Model domyślny rozpoznaje pismo łacińskie, więc cyrylica daje pojedyncze znaki interpunkcji; `Rec.model_path` z modelem
cyrylicy czyta rosyjski i ukraiński (także z polskimi znakami w tym samym obrazie, np. „café”). Para
`PP-OCRv6_det_medium.onnx` i `PP-OCRv6_rec_medium.onnx` to modele medium pisma łacińskiego (wolniejsze od small, np.
1,7 s wobec 0,8 s na obrazie próbnym).

### ONNX Runtime dla Bun

```bash przepis
cat > modele.cjs <<'EOF'
const ort = require("/danaco-nexus/danaco-programs/documents/rapidocr/onnxruntime-node/node_modules/onnxruntime-node");
const M = "/danaco-nexus/danaco-programs/models/docling/RapidOcr/";
(async () => {
  for (const plik of ["PP-OCRv6_det_medium.onnx", "cyrillic_PP-OCRv5_rec_mobile.onnx"]) {
    const sesja = await ort.InferenceSession.create(M + plik);
    console.log(plik, sesja.inputNames.join(","), "->", sesja.outputNames.join(","));
  }
})();
EOF
bun modele.cjs 2>&1 | grep -v device_discovery
# oczekiwane: PP-OCRv6_det_medium.onnx x -> fetch_name_0
# oczekiwane: cyrillic_PP-OCRv5_rec_mobile.onnx x -> fetch_name_0
```

Pakiet w `documents/rapidocr/onnxruntime-node` zawiera biblioteki ONNX Runtime wszystkich pięciu celów Danaco Code CLI
(`bin/napi-v6/<system>/<architektura>`); na tym serwerze działa cel linux-x64. Ostrzeżenie `device_discovery` o braku
karty graficznej jest nieszkodliwe — przepis je pomija.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cyrylica daje `, ! , .` | model domyślny czyta pismo łacińskie | `Rec.model_path` z `cyrillic_PP-OCRv5_rec_mobile.onnx` |
| serwer zwalnia przy kilku procesach | CLI zajmuje wszystkie rdzenie | API z `intra_op_num_threads` albo jeden proces na raz |
| wynik nie do sparsowania | CLI wypisuje obiekt Pythona | `scripts/ocr_jsonl.py` albo API |
| `PermissionError … FZYTK.TTF` | `-vis` bez kroju | `--font_path /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` |
| „vis result has saved”, a pliku brak | katalog wyników nie istnieje | `mkdir -p` przed wywołaniem |
| PDF nie działa | tylko obrazy | `pdftoppm -r 200 -png plik.pdf strona` |
| strona obrócona daje śmieci | brak wykrywania obrotu strony | `paddleocr` z orientacją albo obrót przed OCR |
| `txts` to `None` | obraz bez tekstu | sprawdzaj przed pętlą |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/ocr_jsonl.py` | OCR wielu obrazów jednym ładowaniem modeli: rekord JSON na linię z pewnością i ramką, limit wątków |
| `assets/skan-krzywy.jpg`, `assets/tekst-pl.png` | próba: zaszumiony skan faktury i polskie znaki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rapidocr` · danaco-id-0446 · plik `SKILL.md`
