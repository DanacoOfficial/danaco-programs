---
name: ocrmypdf
description: "Dokłada do zeskanowanego PDF albo obrazu niewidoczną warstwę tekstu OCR (OCRmyPDF 16.13, Tesseract pol+eng) i zapisuje wynik od razu jako PDF/A-2b: strona wygląda jak skan, ale tekst da się wyszukać, zaznaczyć i skopiować; opcjonalnie sam tekst do pliku (--sidecar), prostowanie i obracanie stron. Używaj zawsze, gdy pada: OCR PDF, przeszukiwalny PDF ze skanu, skan umowy lub faktury bez tekstu, archiwizacja skanów w PDF/A, nie da się zaznaczyć tekstu w PDF. Pismo odręczne i trudne zdjęcia odczytuje ocr-vlm, tabele i kwoty ze skanu docling albo paddleocr, sam obraz bez PDF tesseract."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pakiet systemowy, CPU, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0423
  program: ocrmypdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "16.13.0"
---

# ocrmypdf

OCRmyPDF bierze PDF, którego strony są obrazami (skan), rozpoznaje tekst silnikiem Tesseract
i wkłada go jako niewidoczną warstwę dokładnie pod obraz. Wygląd strony się nie zmienia, a plik
staje się przeszukiwalny i gotowy dla `pdftotext`, wyszukiwarek i modeli. Przyjmuje też obrazy
(PNG, JPG, TIFF) i robi z nich PDF.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ocrmypdf` → `/usr/bin/ocrmypdf` (pakiet systemowy) |
| wersja | 16.13.0+dfsg1; zależności: Tesseract, Ghostscript, qpdf |
| języki Tesseract | tylko `pol`, `eng`, `osd` (wykrywanie orientacji) |
| czas | strona A4 200 dpi: około 2 s; skan „brudny” z `--deskew --clean`: kilka razy dłużej |
| wynik domyślny | PDF/A-2b („Output file is a PDF/A-2b (as expected)”) |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| PDF ma już tekst (eksport z edytora) | `pdftotext` — OCR niepotrzebny |
| tabele, kwoty, struktura dokumentu ze skanu | `docling`, `paddleocr` — na tym samym skanie kwoty bez błędów |
| pismo odręczne, zdjęcie telefonem, formularz | `ocr-vlm` |
| tekst z pojedynczego obrazu bez PDF | `tesseract`, `rapidocr` |
| dokument po niemiecku i w innych językach | brak danych Tesseract — `paddleocr` albo `ocr-vlm` |

## Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-l pol` / `-l pol+eng` | język OCR (kod Tesseract); bez `pol` znikają polskie znaki |
| `--sidecar PLIK.txt` | dodatkowo sam tekst do pliku |
| `--skip-text` | pomija strony, które mają tekst (dokumenty mieszane) |
| `--redo-ocr` | wymienia tylko starą warstwę OCR, resztę zostawia |
| `--force-ocr` | rasteryzuje stronę i robi OCR od nowa (traci natywny tekst i wektory) |
| `--deskew`, `--clean` | prostowanie i czyszczenie obrazu dla silnika OCR |
| `--rotate-pages` | obrót stron według `osd` — tylko przy wystarczającej pewności |
| `--image-dpi N` | rozdzielczość obrazu wejściowego bez zapisanej DPI |
| `--output-type pdf` | zwykły PDF zamiast PDF/A (mniejszy, bez gwarancji archiwalnej) |
| `--optimize 0–3` | kompresja obrazów (3: JBIG2 dla czarno-białych) |
| `--jobs N`, `--pages 1-3` | strony równolegle (na serwerze 2–4), zakres stron |

## Przepisy

### Skan → przeszukiwalny PDF/A z tekstem obok

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Umowa najmu nr 42/2026" "Najemca: Zakład Usług Łódź" "Kwota: 3 500,00 zł miesięcznie"
ocrmypdf -l pol --jobs 2 --sidecar skan.txt skan.png skan-ocr.pdf 2>&1 | tail -n 1
pdftotext skan-ocr.pdf - | grep Najemca
grep Kwota skan.txt
# oczekiwane: Output file is a PDF/A-2b (as expected)
# oczekiwane: Najemca: Zakład Usług Łódź
# oczekiwane: Kwota: 3 500,00 zł miesięcznie
```

`pdftotext wynik.pdf -` to bramka: pusty wynik albo bezsensowny ciąg znaków oznacza, że OCR się
nie udał, nawet gdy kod wyjścia to 0.

### Plik z tekstem: kod 6 i dwa wyjścia

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Faktura VAT nr 7/10/2026"
ocrmypdf -l pol skan.png ocr.pdf > /dev/null 2>&1
ocrmypdf -l pol ocr.pdf ponownie.pdf > /dev/null 2> blad.txt || echo "kod=$?"
grep -o 'PriorOcrFoundError' blad.txt
ocrmypdf -l pol --skip-text ocr.pdf pominiete.pdf 2>&1 | grep -o 'skipping all processing'
# oczekiwane: kod=6
# oczekiwane: PriorOcrFoundError
# oczekiwane: skipping all processing
```

Program celowo nie dubluje warstwy tekstu. Wybierz świadomie: `--skip-text` (dokument mieszany),
`--redo-ocr` (poprawa starego OCR) albo `--force-ocr` (wszystko od nowa).

### Język decyduje o polskich znakach

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Najemca: Zakład Usług Łódź"
ocrmypdf -l eng --sidecar eng.txt skan.png eng.pdf > /dev/null 2>&1
ocrmypdf -l pol --sidecar pol.txt skan.png pol.pdf > /dev/null 2>&1
cat eng.txt pol.txt
ocrmypdf -l deu skan.png deu.pdf > /dev/null 2>&1 || echo "deu kod=$?"
# oczekiwane: Zaktad Ustug
# oczekiwane: Zakład Usług Łódź
# oczekiwane: deu kod=3
```

Bez `-l pol` „Łódź” staje się „£6dz”, a „ł” — „t”. Język spoza `pol` i `eng` kończy się kodem 3
(„does not have language data”); doinstalowanie danych Tesseract wymaga zgody właściciela.

### Obrót: niska pewność oznacza brak obrotu

```bash przepis
OBROT=90 bash "$SKILL_DIR/scripts/skan_proba.sh" obrocony.png "Umowa najmu nr 42/2026" "Najemca: Zakład Usług Łódź"
ocrmypdf -l pol --rotate-pages obrocony.png wynik.pdf 2>&1 | grep -o 'confidence too low to rotate'; echo "kod=${PIPESTATUS[0]}"
# oczekiwane: confidence too low to rotate
# oczekiwane: kod=0
```

`--rotate-pages` przy niskiej pewności nie obraca strony, a kod wyjścia to 0. W pracy wsadowej
szukaj w logu frazy `confidence too low` i obracaj takie strony ręcznie przed OCR
(`pdfcpu rotate`, `magick -rotate`).

## Jakość na prawdziwych dokumentach (pomiar 01.10.2026)

Oferta z listą, tabelą cen i warunkami jako skan czysty (200 dpi) i „brudny” (150 dpi, obrót 1,2°,
szum, JPEG q70); miara: słowa wzorca nieobecne w wyniku, bez kary za inną kolejność komórek tabeli:
`python3 -c "import sys,collections as c; w=c.Counter(open(sys.argv[1]).read().split()); b=w-c.Counter(open(sys.argv[2]).read().split()); print(sum(b.values()), '/', sum(w.values()), list(b)[:6])" wzor.txt skan.txt`.

| Wariant | Brakujące słowa | Czas |
|---|---|---|
| czysty, `-l pol` | 11/55 | 0,8 s |
| brudny, `-l pol` | 7/55 | 1,6 s |
| brudny, `--deskew --clean` | 10/55 | 3,7 s |
| brudny, `--deskew --clean --oversample 300` | 12/55 | 10,0 s |

Błędy dotyczą głównie punktorów (`•` → `*`), linii tabel (`|`) i **kwot** (`4 900,00 zł` →
`4900,00zł`); słowa w akapitach i polskie znaki są poprawne. `--deskew`, `--clean` i `--oversample`
przy lekkim przekrzywieniu nie pomogły, a wydłużyły czas do sześciu razy — włączaj je dla skanów
wyraźnie krzywych (powyżej 2–3°) albo bardzo zabrudzonych i sprawdzaj na próbce. Kwoty po OCR
zawsze sprawdź: `grep -nE '[0-9],[0-9]{2}zł|[0-9]{4},[0-9]{2}' skan.txt`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PriorOcrFoundError`, kod 6 | PDF ma już tekst | `--skip-text`, `--redo-ocr` albo `--force-ocr` |
| polskie znaki zniekształcone | brak `-l pol` | `-l pol` albo `-l pol+eng` |
| kod 3, „does not have language data” | język inny niż pol, eng | `paddleocr`, `ocr-vlm` |
| tekst bez sensu, kod 0 | strona obrócona, „confidence too low to rotate” | obrót ręczny przed OCR |
| odmowa konwersji obrazu | obraz bez zapisanej DPI | `--image-dpi 300` |
| `UnsupportedImageFormatError`, kod 2 | plik nie jest PDF ani obrazem | sprawdź plik (`file`) |
| ostrzeżenie o Ghostscript 10.6 i JPEG | znany błąd wersji systemowej; program go łagodzi | informacyjne; przy drobnych detalach obejrzyj wynik |
| kwoty bez spacji | OCR skleja `zł` z liczbą | kontrola wyrażeniem regularnym albo `docling` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/skan_proba.sh` | gdy potrzebny jest obraz udający skan A4 (także obrócony) do próby ustawień OCR |

Typowy łańcuch archiwizacji partii skanów: `pdftotext plik.pdf -` (czy już ma tekst) →
`ocrmypdf -l pol --skip-text --jobs 4 plik.pdf archiwum/plik.pdf` → kontrola logu (`confidence too
low`) i `pdftotext` wyniku → zgodność PDF/A sprawdza `verapdf`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `SKILL.md`
