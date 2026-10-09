---
name: easyocr
description: "EasyOCR 1.7.2 (PyTorch, CPU) jako biblioteka i opcjonalny silnik OCR w docling (`docling convert --ocr-engine easyocr`), w środowisku python-dokumenty, modele w /danaco-nexus/danaco-programs/modele/docling/EasyOcr. Polecenie `easyocr` wycofano z rejestru 02.10.2026: w próbie porównawczej był słabszy od rapidocr, paddleocr i tesseract (rozbijał wiersze, „Z 0.0.”, „Swiętokrzyska”, 1 GB RAM). Sięgaj po ten skill, gdy w kodzie lub konfiguracji docling pojawia się EasyOCR, gdy trzeba zdecydować o silniku OCR w docling albo utrzymać stary skrypt `import easyocr`. Nowy OCR obrazu → rapidocr / tesseract / paddleocr; pismo odręczne → ocr-vlm; dokument ze strukturą → docling (domyślnie RapidOCR)."
---

# easyocr — biblioteka i silnik OCR w docling (polecenie wycofane 02.10.2026)

EasyOCR (JaidedAI): detektor **CRAFT** znajduje obszary tekstu, sieć **latin_g2** (alfabet łaciński
z polskimi znakami) albo **english_g2** czyta każdy obszar; wynik to lista `(ramka, tekst, pewność)`.
Na serwerze żyje w środowisku `python-dokumenty` razem z `docling`, który może go użyć jako silnika OCR.

## 1. Stan od 02.10.2026 i czym zastąpić

Wpis rejestru polecenia `easyocr` zdjęto (audyt programów, próba 4.1). Biblioteka i modele **zostają**,
bo `docling` umie z nich korzystać. Nie pisz nowych przepisów z poleceniem `easyocr`.

Próba audytu 02.10.2026 — polski druk o znanej treści (5 wierszy z „Zażółć gęślą jaźń”, kwotą, adresem):

| Program | Czas czysty / trudny skan | RAM | Wynik |
|---|---|---:|---|
| `tesseract -l pol+eng` | 0,18 s / 0,16 s | 59 MB | bezbłędnie poza „z o.o.” → „z 0.0.” |
| `rapidocr` | 1,59 s / 1,42 s | 440 MB | bezbłędnie poza „Źdźbło” → „Żdźbło” |
| `paddleocr` (PP-OCRv6) | 8,08 s / 5,91 s | 1,16 GB | tekst jak `rapidocr` (te same modele), 4–5× wolniej |
| `easyocr` | 3,88 s / 3,66 s | 1,0 GB | rozbija wiersze, „Z 0.0.”, „90-916”, „Swiętokrzyska”, „zŁ”; pismo odręczne — zła kolejność |
| `ocr-vlm` (szybki) | 11,98 s (odręczne) | 6,05 GB | „Proszę o zwrot kosztów podróży” — bezbłędnie |

| Zadanie | Zamiast EasyOCR |
|---|---|
| tekst z obrazu, zrzutu, banera; wiele plików | `rapidocr` (skill `paddleocr`, „Kiedy NIE używać”) albo `tesseract -l pol` |
| polskie dokumenty, faktury, tabele, PDF | `paddleocr`, `docling`, `ocrmypdf` (PDF z warstwą tekstu) |
| pismo odręczne | `ocr-vlm` |
| drugi, niezależny silnik do kontroli krzyżowej | `tesseract -l pol` (inna architektura niż PP-OCR) |
| opis zawartości zdjęcia | `florence2`, `moondream` |

## 2. EasyOCR w docling — kiedy i jak (sprawdzone 02.10.2026)

`docling convert` domyślnie (`--ocr-engine auto`) wybiera **RapidOCR** z modelami
`/danaco-nexus/danaco-programs/modele/docling/RapidOcr/PP-OCRv6_*` (w logu `-v`: „Nemotron cannot be used… Using
engine_name: onnxruntime”). EasyOCR działa tylko na żądanie. Próba na obrazie faktury
(`proby/faktura-test.png`, `docling convert --to md`):

| `--ocr-engine` | Czas | RAM | Tekst |
|---|---:|---:|---|
| `auto` = `rapidocr` | 5,1 s | 1,6 GB | „Faktura nr FV/2026/09/123 Sprzedawca: Danaco Sp. z o.o. NIP: 123-456-78-90 Kwota: 1 234,56 zł” — bezbłędnie |
| `tesseract --ocr-lang pol` | 5,2 s | 1,3 GB | „FvV/2026…”, „Sp. zo.o.”, kwota w osobnych akapitach |
| `easyocr --ocr-lang pl,en` | 7,2 s | 1,6 GB | „Danaco Z 0.0.”, „Sp.” przeniesione na koniec — **zła kolejność i błąd w nazwie firmy** |

Decyzja: zostaw domyślne `auto`. EasyOCR w docling wybieraj tylko, gdy RapidOCR zawiedzie na
konkretnym, nietypowym materiale (np. jasny tekst na ciemnym gradiencie) — i porównaj wynik z `auto`
na tej samej stronie, zanim przyjmiesz go do potoku.

```bash
docling convert --ocr-engine easyocr --ocr-lang pl,en --to md --output wynik skan.png   # tylko świadomie
docling convert --to md --output wynik skan.png                                           # domyślnie RapidOCR
```

`--ocr-lang` dla EasyOCR przyjmuje kody EasyOCR (`pl`, `en`); dla Tesseracta kody `traineddata`
(`pol`). Na dysku są tylko modele `latin_g2` i `english_g2` — cyrylica, greka, CJK nie zadziałają.

## 3. Biblioteka w Pythonie — utrzymanie starych skryptów

Interpreter: `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python` (`easyocr` 1.7.2,
torch 2.14.0+cpu). Modele (tylko do odczytu): `/danaco-nexus/danaco-programs/modele/docling/EasyOcr/` —
`craft_mlt_25k.pth` (83 MB), `latin_g2.pth`, `english_g2.pth` (po 15 MB).

```python
import easyocr
r = easyocr.Reader(['pl', 'en'], gpu=False,
                   model_storage_directory='/danaco-nexus/danaco-programs/modele/docling/EasyOcr',
                   user_network_directory='.easyocr-siec', download_enabled=False)
for ramka, tekst, pewnosc in r.readtext('obraz.png', paragraph=False):
    print(round(pewnosc, 2), tekst)
```

Pułapki (sprawdzone wcześniej na tym serwerze, zostają ważne dla biblioteki):
- bez `model_storage_directory` EasyOCR pobiera 98 MB modeli z GitHuba do `$HOME/.EasyOCR/model`;
  `user_network_directory` zawsze wskaż w katalogu roboczym — inaczej powstaje `$HOME/.EasyOCR`
  (przy zamkniętym `~` kończy się `PermissionError`);
- w dawnym CLI flagi logiczne miały `type=bool`, więc `--download_enabled False` znaczyło `True` —
  w API Pythona problem nie występuje;
- PNG 16-bit/1-bit → `cv2.error` albo pusty wynik: `magick in.png -depth 8 -type TrueColor PNG24:out.png`;
- `rotation_info` nie czyta tekstu pionowego — obróć obraz `magick -rotate`;
- wysokość wiersza ≥ 25–30 px (drobny druk: `magick -resize 200%`), `canvas_size` 2560 px — większe
  obrazy tnij na kafle;
- linie rozbijane na fragmenty („Kwota:” | „1 234,56 zł”) — `paragraph=True` albo sklejanie po y.

Gotowy skrypt wsadowy (jedno wczytanie modeli na wiele obrazów, `.txt`/JSONL, nic w `$HOME`):
`scripts/easyocr_tekst.py PLIK_LUB_KATALOG [--jezyki pl en] [--akapity] [--jsonl] [--wyjscie KATALOG]`.
Przy przenoszeniu starego skryptu na `rapidocr` pamiętaj, że jego wynik to obiekt Pythona — tekst
wyciągnij z pól wyniku, nie z `print(wynik)`.

## 4. Sprawdzanie wyniku OCR (niezależnie od silnika)

- liczby, kwoty, NIP, daty — zawsze drugi silnik albo reguła (suma kontrolna NIP, `biala-lista-vat`);
- typowe pomyłki EasyOCR: `o`↔`0`, `z`↔`Z`↔`2`, `ł`→`l`, `Ś`→`S`, gubione ogonki w drobnym druku;
- słowa spoza słownika: `aspell -l pl list < tekst.txt`;
- różnice dwóch silników: `difft a.txt b.txt` — miejsca różnic obejrzyj na obrazie (Read).

## 5. Licencja

EasyOCR 1.7.2 — Apache-2.0; modele `latin_g2`, `english_g2` — Apache-2.0 (wydania projektu);
detektor `craft_mlt_25k.pth` — CRAFT (NAVER Clova AI, MIT). PyTorch — BSD-3-Clause, OpenCV — Apache-2.0.
docling — MIT. Użycie komercyjne dozwolone.
