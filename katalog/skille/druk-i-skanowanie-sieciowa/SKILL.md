---
name: druk-i-skanowanie-sieciowa
description: "Druk i skanowanie sieciowe bez sterowników producenta: scanimage i airscan-discover (SANE, skanery eSCL/AirScan i WSD), ipptool (IPP/IPP Everywhere: atrybuty drukarki, druk bezpośredni, diagnoza), lp/lpstat/lpoptions (klient CUPS) oraz wirtualny skaner SANE „test” i wirtualna drukarka ippeveprinter do prób na serwerze. Sięgaj po ten skill przy „zeskanuj dokument do PDF”, „jaką rozdzielczość skanu wybrać”, „wydrukuj na drukarce sieciowej”, „drukarka nie drukuje A4/dwustronnie”, „sprawdź, co obsługuje drukarka”, „przygotuj polecenia skanowania/druku dla klienta”. Serwer nie widzi urządzeń w sieci biurowej klienta – polecenia sprawdza się na urządzeniach wirtualnych, a u klienta podstawia się adres."
license: airscan-discover, scanimage (SANE, sane-airscan) – GPL-2.0-or-later; ipptool, lp, ippeveprinter (CUPS 2.4) – Apache-2.0. Bez ograniczeń użycia jako narzędzia wiersza poleceń.
---

# druk-i-skanowanie-sieciowa — skanowanie (SANE/eSCL) i druk (IPP/CUPS)

## 1. Co umiesz po przeczytaniu i czego nie zrobisz

Nowoczesne urządzenia wielofunkcyjne mówią dwoma otwartymi protokołami: **eSCL** (AirScan) do
skanowania i **IPP Everywhere** (AirPrint) do druku. Oba działają po HTTP bez sterownika producenta.
Na tym serwerze masz cały łańcuch:

| Zadanie | Narzędzie | Skąd |
|---|---|---|
| lista skanerów, skan do PNG/JPEG/TIFF/PDF, wsad z podajnika | `scanimage` (sane-backends 1.2.1) | `/usr/bin` |
| wykrycie skanerów eSCL/WSD w sieci lokalnej | `airscan-discover` (tylko `-h`, nie `--help`) | `/usr/bin` |
| rozmowa z drukarką protokołem IPP (atrybuty, druk, zadania) | `ipptool` (CUPS 2.4.16) + gotowe testy w `/usr/share/cups/ipptool/` | `/usr/bin` |
| wysyłka do kolejki serwera CUPS | `lp`, `lpstat`, `lpoptions` | `/usr/bin` |
| wirtualna drukarka IPP do prób | `ippeveprinter` | `/usr/sbin` |
| wirtualny skaner do prób | backend SANE `test` (włączany zmienną, bez zmian w `/etc`) | biblioteka SANE |
| skany → jeden PDF bez rekompresji | `img2pdf` | `/danaco-nexus/danaco-programs/bin` |

**Ograniczenie środowiska:** serwer stoi w centrum danych. `airscan-discover` i `scanimage -L` nie
znajdą tu żadnego fizycznego urządzenia, a lokalny scheduler CUPS nie działa (`lpstat -p` →
`Scheduler is not running`). Pracujesz więc tak: **składnię, atrybuty i przebieg sprawdzasz na
urządzeniach wirtualnych (sekcja 3)**, a klientowi oddajesz gotowe polecenia z miejscem na adres jego
urządzenia (sekcja 7). Nie udawaj wykonanego skanu ani wydruku na prawdziwym sprzęcie.

Kiedy sięgnąć po co innego:
- OCR zeskanowanego dokumentu → `ocrmypdf` (PDF z warstwą tekstu), `tesseract`, `paddleocr`.
- Poprawa obrazu skanu (prostowanie, kontrast, przycięcie) → `magick`, `vips`, `unpaper` jeśli jest.
- Przygotowanie pliku do druku (spady, CMYK, PDF/X) → `gs`, `pdfcpu`, `verapdf`; ten skill tylko wysyła.
- Administracja serwerem wydruku (kolejki wielu użytkowników, sterowniki PPD) → `cupsd` u klienta.

## 2. Wiedza, która decyduje o jakości skanu

### 2.1 Rozdzielczość – dobierz do celu, nie „na maksa”

| Cel skanu | Tryb | DPI | Format zapisu |
|---|---|---|---|
| dokument tekstowy do archiwum i OCR | Gray 8 bit | 300 | PNG/TIFF → PDF (`img2pdf`) → `ocrmypdf` |
| dokument z pieczątkami, podpisami w kolorze | Color | 300 | PNG lub JPEG q≥90 |
| szybka kopia do maila, tekst bez drobnego druku | Gray | 150–200 | JPEG/PDF |
| czysty tekst czarno-biały, minimalny rozmiar | Lineart (`--depth 1`) | 300 | PNG/TIFF G4 |
| zdjęcie, grafika do druku | Color | 600 | TIFF/PNG (bez strat) |
| drobny druk (umowy, ulotki leków) | Gray | 400–600 | PNG |

Dlaczego tak: OCR potrzebuje ok. 20–30 pikseli na wysokość wersalika. Sprawdzone 01.10.2026: polski
akapit 9 pt (faktura, kwota, NRB) zrasteryzowany i odczytany `tesseract -l pol` dał **CER 7,8% przy
100 dpi, 0,7% przy 200 dpi, 0% przy 150 i 300 dpi**. To czysty render; prawdziwy skan ma szum,
krzywiznę i szarość papieru, dlatego dla OCR przyjmij **300 dpi** jako standard, a 150 dpi tylko do
podglądu.

Rozmiar rośnie z kwadratem DPI. Sprawdzone 01.10.2026 na wirtualnym skanerze (siatka 200×200 mm,
Gray, PNG): 150 dpi → 1181×1181 px, 4,2 KB; 300 dpi → 2362×2362 px, 10,9 KB; 600 dpi → 4724×4724 px,
33,4 KB. Ten sam obszar w kolorze 300 dpi jako **nieskompresowany TIFF: 16,7 MB**, jako PNG: 0,49 MB,
w trybie Lineart PNG: 6,4 KB. Pełne A4 przy 300 dpi to 2480×3508 px, czyli ok. 26 MB surowego koloru
na stronę – dlatego wsad wielostronicowy zapisuj do PNG albo JPEG, nie do surowego TIFF.

### 2.2 Tryb koloru i format

- **Gray zamiast Color** dla dokumentów: trzy razy mniej danych, OCR i tak pracuje na szarości.
- **Lineart (1 bit)** tylko dla czystego, kontrastowego tekstu. Pieczątki, podpisy długopisem i
  jasny druk znikają lub zlewają się – przed wyborem obejrzyj jedną stronę.
- **JPEG** tylko dla zdjęć i skanów kolorowych do podglądu. Artefakty JPEG wokół liter pogarszają OCR;
  do OCR zapisuj PNG lub TIFF.
- **PDF z `scanimage --format=pdf`** to jedna strona bez warstwy tekstu. Wielostronicowy PDF składaj z
  PNG przez `img2pdf` (bez rekompresji, zachowuje DPI), a warstwę tekstu dokłada `ocrmypdf`.
- Plik PNG ze `scanimage` zapisuje gęstość (`118.11 px/cm` = 300 dpi). `img2pdf` i `ocrmypdf` biorą ją
  z pliku, więc strona ma prawdziwy rozmiar fizyczny.

### 2.3 Podajnik (ADF) i dwustronność

`--source "ADF"`/`"ADF Duplex"` (nazwy źródeł zależą od urządzenia – odczytaj je z `scanimage -d … -A`)
oraz `--batch=strona_%03d.png`. Wsad kończy się, gdy podajnik jest pusty: `sane_start: Document feeder
out of documents` to **normalny koniec**, nie błąd. Policz pliki i porównaj z liczbą kartek.

## 3. Próby na urządzeniach wirtualnych (bez zmian w systemie)

### 3.1 Wirtualny skaner SANE `test`

Backend `test` jest zainstalowany, ale wyłączony w `/etc/sane.d/dll.conf`. Nie edytuj `/etc` –
wskaż własny katalog konfiguracji:

```bash
D=$TMPDIR/skan; mkdir -p $D/sane && echo test > $D/sane/dll.conf
export SANE_CONFIG_DIR=$D/sane
scanimage -L                       # test:0, test:1 – "Noname frontend-tester virtual device"
scanimage -d test:0 -A             # wszystkie opcje urządzenia (tak samo czytasz opcje prawdziwego skanera)
```

Sprawdzone 01.10.2026: lista w 0,001 s. Opcje urządzenia `test`: `--mode Gray|Color`,
`--depth 1|8|16`, `--resolution 1..1200dpi`, `--source Flatbed|Automatic Document Feeder`,
`--test-picture "Solid black|Solid white|Color pattern|Grid"`, obszar `-l -t -x -y` w mm (0–200).

### 3.2 Wirtualna drukarka IPP Everywhere

```bash
mkdir -p $D/spool
ippeveprinter -p 13000 -n localhost -r off -d $D/spool -k -2 \
  -f application/pdf,image/jpeg,image/pwg-raster "Testowa" > $D/ipp.log 2>&1 &
ss -ltnp | grep ':13000 '          # nasłuch 127.0.0.1 i [::1]
URI=ipp://localhost:13000/ipp/print
```

Sprawdzone 01.10.2026. Dwie pułapki uruchomienia: bez `-r off` program kończy się błędem Avahi
(`avahi_entry_group_add_service_strlst: Assertion 'group' failed`), a z `-n 127.0.0.1` – błędem
`Unable to create IPv6 listener`. Działa `-n localhost -r off`. `-k` zostawia przyjęte pliki w `spool/`
(widzisz, co faktycznie dotarło), `-2` włącza obsługę dwustronną. Po próbie zatrzymaj proces po PID
z `ss -ltnp` (`kill PID`); nie używaj `pkill -f`.

## 4. Przepisy – skanowanie

### Przepis 1. Dokument do OCR: szarość 300 dpi, PNG

```bash
scanimage -d "$SKANER" --mode Gray --resolution 300 --format=png -o strona.png
magick identify -format "%wx%h %[colorspace] %x %U\n" strona.png
```
Na skanerze `test` (obszar 200×200 mm): `2362x2362 Gray 118.11 PixelsPerCentimeter`, 0,02 s.
Kontrola wyniku: wymiar w pikselach = mm / 25,4 × DPI. Jeśli wyszło mniej, urządzenie przycięło obszar.

### Przepis 2. Obszar większy niż szyba jest przycinany po cichu

Sprawdzone: `-x 210 -y 297` na skanerze o maksimum 200 mm dało obraz 200×200 mm, bez ostrzeżenia
i z kodem 0. Przed skanem A4 odczytaj zakresy z `scanimage -d "$SKANER" -A` (wiersze `-x 0..XXXmm`,
`-y 0..YYYmm`), a po skanie sprawdź wymiary pliku.

### Przepis 3. Wsad z podajnika do jednego PDF

```bash
scanimage -d "$SKANER" --source "Automatic Document Feeder" --mode Gray --resolution 300 \
  --format=png --batch=adf_%03d.png
ls adf_*.png | wc -l                         # porównaj z liczbą kartek
img2pdf adf_*.png -o skan.pdf && pdfinfo skan.pdf | grep Pages
ocrmypdf -l pol --output-type pdfa skan.pdf skan-ocr.pdf
```
Sprawdzone na `test`: 10 stron, potem `Document feeder out of documents` i `Batch terminated, 10 pages
scanned`; `img2pdf` złożył 10 stron w 0,07 s. Bez podajnika ogranicz wsad: `--batch-count=3`
(sprawdzone: 3 pliki `w_01.tif … w_03.tif`). `--batch-prompt` czeka na Enter między stronami szyby.

### Przepis 4. Kolor do podglądu, mały plik

```bash
scanimage -d "$SKANER" --mode Color --resolution 200 --format=jpeg -o podglad.jpg
```
Sprawdzone: 629×787 px przy domyślnym obszarze 80×100 mm, 196 KB.

### Przepis 5. Skaner sieciowy bez wykrywania (stały adres)

Wykrywanie mDNS/WS-Discovery trwa sekundy i zawodzi między podsieciami/VLAN-ami. Gdy znasz adres IP,
opisz urządzenie wprost:

```bash
mkdir -p $D/sane2 && echo airscan > $D/sane2/dll.conf
cat > $D/sane2/airscan.conf <<'EOF'
[devices]
"Biuro MFP" = http://192.168.1.50/eSCL, eSCL
[options]
discovery = disable
EOF
SANE_CONFIG_DIR=$D/sane2 scanimage -L
SANE_CONFIG_DIR=$D/sane2 scanimage -d 'airscan:e0:Biuro MFP' --resolution 300 --format=png -o s.png
```
Sprawdzone 01.10.2026 z adresem 127.0.0.1:13001 (port zamknięty): lista w 0,005 s
(`device 'airscan:e0:Biuro MFP' is a eSCL Biuro MFP ip=127.0.0.1`), skan → `open of device … failed:
Error during device I/O`, kod 1. Dla porównania pełne wykrywanie trwało 5–9 s i nic nie znalazło.
WSD zamiast eSCL: `, WSD` i adres usługi WSD urządzenia.

### Przepis 6. Odczyt komunikatów błędów

| Komunikat `scanimage` | Znaczenie | Co dalej |
|---|---|---|
| `No scanners were identified` | brak urządzeń w zasięgu wykrywania | stały adres (przepis 5), ta sama podsieć |
| `open of device X failed: Invalid argument` | zła nazwa urządzenia | skopiuj nazwę dokładnie z `scanimage -L` |
| `open of device X failed: Error during device I/O` | urządzenie nie odpowiada | ping, port 80/443, eSCL włączone w panelu drukarki |
| `Document feeder out of documents` | koniec kartek w podajniku | normalne zakończenie wsadu |
| `Output format is not set, using pnm` | brak `--format` | zawsze podawaj `--format` |

## 5. Przepisy – druk przez IPP

### Przepis 7. Co drukarka naprawdę obsługuje – zawsze najpierw

```bash
ipptool -tv "$URI" get-printer-attributes.test | grep -E '^\s+(printer-state|printer-state-reasons|printer-is-accepting-jobs|document-format-supported|media-ready|media-supported|sides-supported|print-color-mode-supported|printer-resolution-supported|ipp-versions-supported) '
```
Sprawdzone 01.10.2026 na drukarce wirtualnej (0,005 s, `[PASS]`): `printer-state = idle`,
`printer-state-reasons = none`, `document-format-supported = …application/pdf,image/jpeg,
image/pwg-raster`, `sides-supported = one-sided,two-sided-long-edge,two-sided-short-edge`,
`media-supported = …iso_a4_210x297mm…`, ale **`media-ready = na_letter_8.5x11in,…`** – w podajniku
leży Letter, nie A4.

Jak czytać:
- `printer-state`: `idle` gotowa, `processing` drukuje, `stopped` zatrzymana – wtedy przyczyna jest w
  `printer-state-reasons` (`media-empty`, `media-jam`, `toner-low`, `door-open`, `offline`).
- `document-format-supported`: wysyłaj tylko format z listy. Bez `application/pdf` (tanie drukarki
  znają tylko `image/pwg-raster`/`image/urf`) PDF trzeba zrasteryzować przez CUPS u klienta.
- `media-ready` vs `media-supported`: drukarka może znać A4, ale mieć w podajniku Letter. Polskie
  dokumenty na Letter obcinają dół strony albo się skalują.
- `sides-supported`: `two-sided-long-edge` to dwustronnie jak książka (pionowo), `short-edge` – jak
  notes (poziomo).

### Przepis 8. Druk bezpośredni PDF z atrybutami (bez CUPS)

Gotowy test `print-job.test` wysyła plik z `copies 1`. Do realnej pracy napisz własny:

```
{
    NAME "Druk A4 dwustronnie"
    OPERATION Print-Job
    GROUP operation-attributes-tag
    ATTR charset attributes-charset utf-8
    ATTR naturalLanguage attributes-natural-language pl
    ATTR uri printer-uri $uri
    ATTR name requesting-user-name $user
    ATTR mimeMediaType document-format application/pdf
    ATTR name job-name "oferta-2026"
    GROUP job-attributes-tag
    ATTR integer copies 2
    ATTR keyword sides two-sided-long-edge
    ATTR keyword media iso_a4_210x297mm
    FILE $filename
    STATUS successful-ok
    STATUS successful-ok-ignored-or-substituted-attributes
    EXPECT job-id
}
```
```bash
ipptool -tv -f oferta.pdf "$URI" druk-a4-dwustronnie.test
```
Sprawdzone 01.10.2026: `[PASS]`, `job-id = 2`, `job-state = pending`, plik trafił do `spool/`.

### Przepis 9. `[PASS]` nie znaczy, że wydrukowano tak, jak chciałeś

Ten sam test z `media iso_a3_297x420mm` (drukarka nie zna A3) dał `[PASS]` i `status-code =
successful-ok (Unsupported media keyword value.)`, a atrybut wrócił w grupie nieobsługiwanych.
Zadanie przyjęto – wydruk pójdzie na domyślnym papierze. Zawsze czytaj `status-message` i grupę
`unsupported-attributes` w wyniku `-tv`. W bramce automatycznej usuń wiersz
`STATUS successful-ok-ignored-or-substituted-attributes`, żeby takie zadanie dawało `[FAIL]`.

### Przepis 10. Drukarka zajęta

Drugie `Print-Job` wysłane w trakcie pierwszego dostało `server-error-busy (Currently printing another
job.)` i `[FAIL]` (sprawdzone). To zachowanie prostych drukarek bez kolejki. Odczekaj i ponów
(`sleep 5` w pętli z limitem prób) albo sprawdzaj `printer-state` przed wysyłką. Serwer CUPS u klienta
kolejkuje zadania sam – tam problem nie występuje.

### Przepis 11. Stan zadań

```bash
ipptool -tv "$URI" get-jobs.test                          # zadania oczekujące
ipptool -tv -d which-jobs=completed "$URI" get-jobs.test  # zakończone
```
Kolejne testy w `/usr/share/cups/ipptool/`: `get-job-attributes.test`, `cancel-current-job.test`,
`create-job.test` (Create-Job + Send-Document, dla wielu plików w jednym zadaniu),
`identify-printer.test` (drukarka mruga/piszczy – potwierdzenie, że to ta fizyczna maszyna),
`ipp-everywhere.test` (pełna kontrola zgodności przed wdrożeniem).

### Przepis 12. Druk przez serwer CUPS (`lp`) – tylko z działającym schedulerem

```bash
lp -h serwer-cups:631 -d Kolejka -n 2 -o media=A4 -o sides=two-sided-long-edge -o fit-to-page plik.pdf
lpoptions -h serwer-cups:631 -d Kolejka -l       # opcje obsługiwane przez tę kolejkę
```
`lp` rozmawia z serwerem CUPS, nie z gołą drukarką. Sprawdzone: `lp -h localhost:13000 -d print`
wobec `ippeveprinter` → `The printer or class does not exist.` Do drukarki bez CUPS używaj
`ipptool` (przepis 8). Rozróżniaj komunikaty `lp`: `No default destination` (nie podano `-d` i brak
domyślnej kolejki) oraz `The printer or class does not exist` (zła nazwa kolejki albo cel nie jest
serwerem CUPS); oba mają kod 1. Treść ze standardowego wejścia: `echo tekst | lp -d Kolejka`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| OCR myli „ł/l”, „ó/o”, cyfry w kwotach | skan 100–150 dpi lub JPEG | 300 dpi, Gray, PNG |
| podpis i pieczęć zniknęły | Lineart 1 bit | Gray 8 bit |
| PDF ze skanów waży setki MB | surowy TIFF/Color 600 dpi | Gray 300 dpi PNG, `img2pdf`, ewentualnie `ocrmypdf --optimize 2` |
| strona w PDF ma zły rozmiar fizyczny | obraz bez DPI w metadanych | zapisuj PNG ze `scanimage` lub `img2pdf --imgsize 300dpi` |
| dół strony A4 obcięty na wydruku | w podajniku Letter (`media-ready`) | `media iso_a4_210x297mm` lub zmiana papieru |
| wydruk jednostronny mimo prośby | `sides` nieobsługiwany lub podstawiony | `sides-supported`, `status-message` |
| zadanie przyjęte, nic nie wyszło | `printer-state = stopped` | `printer-state-reasons` |
| `server-error-busy` | drukarka bez kolejki drukuje | ponów po chwili |
| `airscan-discover --help` → `Invalid argument` | program zna tylko `-h` | `airscan-discover -h` |
| wykrywanie trwa 5–9 s i nic nie zwraca | mDNS nie przechodzi między sieciami | stały adres w `airscan.conf` (przepis 5) |

## 7. Materiał dla klienta (gdy urządzenie jest tylko u niego)

1. Polecenia z przepisów 1, 3, 7, 8 z jedną zmienną do podstawienia (`SKANER`, `URI`) i komentarzem,
   skąd ją wziąć: `scanimage -L` / `airscan-discover` (skaner), adres IP z panelu drukarki
   (`ipp://ADRES/ipp/print`, przy TLS `ipps://`).
2. Plik `.test` z przepisu 8 dopasowany do zadania (papier, dwustronność, liczba kopii).
3. Kolejność diagnozy: ping → `ipptool … get-printer-attributes.test` (stan, papier, formaty) →
   wydruk testowy → dopiero potem konfiguracja aplikacji. Szczegóły protokołów eSCL/WSD i checklista
   wdrożenia: `references/protokoly-i-wdrozenie-u-klienta.md`.
4. Wszystko wcześniej przećwiczone na `test` i `ippeveprinter` – napisz klientowi, że składnię
   sprawdzono na urządzeniach wirtualnych, a wynik na jego sprzęcie trzeba potwierdzić.

## 8. Kontrola wyniku – checklista

- [ ] Skan: wymiary w px zgodne z obszarem i DPI, tryb (Gray/Color) zgodny z celem, DPI zapisane w pliku.
- [ ] Wsad: liczba plików = liczba kartek; `pdfinfo … | grep Pages` po `img2pdf`.
- [ ] OCR: `pdftotext skan-ocr.pdf - | head` daje czytelny polski tekst (kwoty, NIP, nazwy).
- [ ] Druk: przed wysyłką `printer-state`, `media-ready`, `document-format-supported`.
- [ ] Po wysyłce: `job-id` jest, `status-message` bez „Unsupported”, brak grupy `unsupported-attributes`.
- [ ] Urządzenia wirtualne zatrzymane (`ss -ltnp | grep :PORT` pusty), pliki próbne usunięte przez `rm`.

## 9. Łączenie z innymi programami

- `scanimage` → `img2pdf` → `ocrmypdf -l pol` → `verapdf` (archiwum PDF/A z warstwą tekstu).
- `scanimage` → `tesseract`/`paddleocr` (sam tekst lub dane z faktury) → `hunspell` (literówki OCR).
- `typst`/`pandoc`/`weasyprint` (dokument) → `pdfcpu validate` → `ipptool` Print-Job (druk).
- `magick`/`vips` – prostowanie, przycięcie, normalizacja jasności przed OCR.
