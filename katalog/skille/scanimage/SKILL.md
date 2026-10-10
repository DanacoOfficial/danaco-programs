---
name: scanimage
description: "scanimage (SANE 1.2.1 z backendem sane-airscan) skanuje ze skanerów USB i sieciowych eSCL/AirScan i WSD do PNG, JPEG, TIFF, PNM lub jednostronicowego PDF: wybór urządzenia -d, tryb Gray/Color, rozdzielczość, obszar w mm, wsad z podajnika --batch z numeracją, dupleks ręczny; lista urządzeń -L, opcje urządzenia -A, wirtualny skaner test do prób. Używaj, gdy pada: zeskanuj dokument, skan do OCR albo do PDF, jaką rozdzielczość wybrać, wsad z podajnika, skaner nie odpowiada, polecenia skanowania dla klienta. Wykrywanie skanerów w sieci to airscan-discover, OCR ocrmypdf i tesseract, składanie stron w PDF img2pdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (w centrum danych tylko skaner wirtualny test i adresy przez VPN); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0451
  program: scanimage
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.2.1 (sane-backends)"
---

# scanimage

`scanimage` to wiersz poleceń SANE: otwiera urządzenie, ustawia jego opcje i zapisuje obraz.
Skanery sieciowe z ostatniej dekady mówią protokołem eSCL (AirScan) albo WSD — backend `airscan`
obsługuje je bez sterownika producenta.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scanimage` → `/usr/bin/scanimage`, sane-backends 1.2.1 |
| urządzenia | w centrum danych brak skanerów; próby na wirtualnym `test` (wyłączony w `/etc/sane.d/dll.conf`) |
| konfiguracja własna | `SANE_CONFIG_DIR=katalog` z własnym `dll.conf` i `airscan.conf` — bez zmian w `/etc` |
| składanie PDF | `img2pdf` (bez rekompresji), OCR `ocrmypdf -l pol` |

Kiedy co innego: wykrycie skanerów w sieci lokalnej — `airscan-discover`; gotowy plik skanu do
tekstu — `ocrmypdf`, `tesseract`, `paddleocr`; prostowanie i kontrast — `magick`, `vips`; druk —
`ipptool`, `lp`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-L` | lista urządzeń; nazwę z apostrofów kopiuj dosłownie do `-d` |
| `-d NAZWA` | urządzenie, np. `test:0`, `airscan:e0:Biuro MFP` |
| `-A` | wszystkie opcje urządzenia z zakresami (tryby, DPI, źródła, obszar) |
| `--format=png\|jpeg\|tiff\|pnm\|pdf` | format; bez niego PNM i ostrzeżenie |
| `-o PLIK` | plik wyniku; bez niego obraz idzie na stdout |
| `--mode`, `--resolution`, `--source` | opcje urządzenia (nazwy wartości z `-A`) |
| `-l -t -x -y` | obszar w mm: lewy górny róg i szerokość, wysokość |
| `--batch=wzor_%03d.png` | wsad; `--batch-count=N`, `--batch-start`, `--batch-increment`, `--batch-double` |
| `--batch-prompt` | czeka na Enter przed każdą stroną z szyby |
| `-p` | postęp skanowania |

## Przepisy

Przepisy włączają wirtualny skaner `test` własnym `SANE_CONFIG_DIR`. Na prawdziwym urządzeniu
zamień `test:0` na nazwę z `scanimage -L`, a nazwy źródeł i trybów na wartości z `-A`.

### Dokument do OCR: szarość 300 dpi, wymiar zgodny z obszarem

```bash przepis
# opcja-spoza-pomocy: --mode — opcja urządzenia, scanimage -d test:0 -A
# opcja-spoza-pomocy: --resolution — opcja urządzenia, scanimage -d test:0 -A
# opcja-spoza-pomocy: --source — opcja urządzenia, scanimage -d test:0 -A
mkdir -p sane && echo test > sane/dll.conf && export SANE_CONFIG_DIR=$PWD/sane
scanimage -L
scanimage -d test:0 --mode Gray --resolution 300 --format=png -o strona.png
python3 -c "import struct; d=open('strona.png','rb').read(); print('%dx%d' % struct.unpack('>II', d[16:24]))"
# oczekiwane: device `test:0' is a Noname frontend-tester virtual device
# oczekiwane: 944x1181
```

Domyślny obszar urządzenia `test` to 80 × 100 mm: 80 / 25,4 × 300 = 944 px. Gdy wymiar wyszedł
mniejszy niż z rachunku, urządzenie przycięło obszar.

### Obszar większy niż szyba jest zaokrąglany do maksimum

```bash przepis
# opcja-spoza-pomocy: --resolution — opcja urządzenia, scanimage -d test:0 -A
mkdir -p sane && echo test > sane/dll.conf && export SANE_CONFIG_DIR=$PWD/sane
scanimage -d test:0 -x 210 -y 297 --resolution 100 --format=png -o a4.png 2>&1
python3 -c "import struct; d=open('a4.png','rb').read(); print('%dx%d' % struct.unpack('>II', d[16:24]))"
# oczekiwane: rounded value of br-x from 210 to 200
# oczekiwane: 787x787
```

Kod wyjścia jest 0 — jedynym śladem jest komunikat na stderr. Przed skanem A4 odczytaj zakresy
`-x` i `-y` z `scanimage -d URZĄDZENIE -A`.

### Wsad z podajnika do jednego PDF

```bash przepis
# opcja-spoza-pomocy: --mode — opcja urządzenia, scanimage -d test:0 -A
# opcja-spoza-pomocy: --resolution — opcja urządzenia, scanimage -d test:0 -A
# opcja-spoza-pomocy: --source — opcja urządzenia, scanimage -d test:0 -A
mkdir -p sane && echo test > sane/dll.conf && export SANE_CONFIG_DIR=$PWD/sane
scanimage -d test:0 --source "Automatic Document Feeder" --mode Gray --resolution 75 \
  --format=png --batch=adf_%03d.png 2>&1 | tail -2
ls adf_*.png | wc -l
img2pdf adf_*.png -o skan.pdf && pdfinfo skan.pdf | grep Pages
# oczekiwane: Document feeder out of documents
# oczekiwane: Batch terminated, 10 pages scanned
# oczekiwane: 10
# oczekiwane: Pages:           10
```

`Document feeder out of documents` to normalny koniec wsadu. Warstwę tekstu dokłada potem
`ocrmypdf -l pol --output-type pdfa skan.pdf skan-ocr.pdf`.

### Dupleks ręczny: przody, potem tyły od końca

```bash przepis
# opcja-spoza-pomocy: --resolution — opcja urządzenia, scanimage -d test:0 -A
mkdir -p sane && echo test > sane/dll.conf && export SANE_CONFIG_DIR=$PWD/sane
scanimage -d test:0 --resolution 50 --format=png --batch=s_%02d.png --batch-double --batch-count=3 2>/dev/null
scanimage -d test:0 --resolution 50 --format=png --batch=s_%02d.png --batch-start=6 --batch-increment=-2 --batch-count=3 2>/dev/null
ls s_*.png | paste -sd' '
# oczekiwane: s_01.png s_02.png s_03.png s_04.png s_05.png s_06.png
```

Pierwszy przebieg numeruje przody 1, 3, 5, drugi (stos odwrócony) tyły 6, 4, 2 — sortowanie nazw
daje właściwą kolejność stron dla `img2pdf`.

### Skaner sieciowy pod stałym adresem i błędy otwarcia

```bash przepis
mkdir -p sane && echo airscan > sane/dll.conf && export SANE_CONFIG_DIR=$PWD/sane
printf '[devices]\n"Biuro MFP" = http://127.0.0.1:1/eSCL, eSCL\n[options]\ndiscovery = disable\n' > sane/airscan.conf
scanimage -L
scanimage -d 'airscan:e0:Biuro MFP' --format=png -o s.png 2>&1 || true
scanimage -d 'airscan:e9:Brak' --format=png -o s.png 2>&1 || true
# oczekiwane: device `airscan:e0:Biuro MFP' is a eSCL Biuro MFP ip=127.0.0.1
# oczekiwane: Error during device I/O
# oczekiwane: Invalid argument
```

Stały adres omija wykrywanie (5–9 s, zawodzi między podsieciami). `Error during device I/O` —
urządzenie nie odpowiada (sieć, port, eSCL wyłączone w panelu); `Invalid argument` — nazwa
urządzenia inna niż w `scanimage -L`. Dla WSD wpis kończy się `, WSD` i adresem usługi WSD.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No scanners were identified` | brak urządzeń w zasięgu wykrywania | stały adres w `airscan.conf` |
| plik PNM i komunikat `Output format is not set` | brak `--format` | zawsze `--format` |
| terminal zalany danymi binarnymi | brak `-o` | `-o plik` |
| OCR myli „ł/l”, cyfry w kwotach | 100–150 dpi albo JPEG | 300 dpi, Gray, PNG |
| podpis i pieczątka zniknęły | Lineart | Gray |
| skan za mały | obszar przycięty do szyby | zakresy z `-A`, kontrola wymiaru |
| zmiana `/etc/sane.d/airscan.conf` | konfiguracja systemowa | `SANE_CONFIG_DIR`; `/etc` tylko na polecenie właściciela |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/rozdzielczosc-i-formaty.md` | przy wyborze DPI, trybu i formatu do celu oraz gdy plik jest za duży albo OCR słabo czyta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scanimage` · danaco-id-0451 · plik `SKILL.md`
