---
name: tika
description: Apache Tika 4.0.0 — wyciąga tekst, metadane i wykrywa typ pliku z ponad 1000 formatów dokumentów (Office, PDF, obrazy z OCR, archiwa, e-mail, kod źródłowy i inne) jednym poleceniem, bez otwierania dokumentu w jego natywnym programie. Sięgaj po ten skill, gdy trzeba wyciągnąć czysty tekst albo metadane (autor, data, liczba stron, język, typ MIME) z nieznanego lub różnorodnego zestawu plików, wykryć prawdziwy typ pliku niezależnie od rozszerzenia, albo odczytać tekst z obrazu przez wbudowane OCR bez osobnego wywołania Tesseracta.
---

# tika (Apache Tika) — ekstrakcja tekstu i metadanych z dokumentów

## 1. Do czego to służy

Apache Tika to biblioteka Javy (tu jako samodzielny plik `tika-app-4.0.0.jar`) rozpoznająca i parsująca
**ponad 1000 formatów plików** jednym spójnym interfejsem — od Office (`.docx`/`.xlsx`/`.pptx`) i PDF,
przez obrazy (z automatycznym OCR przez Tesseract, jeśli tekst jest w obrazie), po archiwa, e-mail, kod
źródłowy i pliki audio/wideo (same metadane, nie transkrypcja). Na tym serwerze dostępnych jest **87
parserów** (`--list-parser-names`), w tym `TesseractOCRParser`, `PDFParser`, parsery Microsoft/OOXML,
CSV, XML, e-mail i inne.

Silna strona: **jeden interfejs** do bardzo różnorodnego zestawu plików — nie trzeba wiedzieć z góry,
jakiego formatu jest plik ani pisać osobnej logiki na każdy typ; Tika **sama wykrywa** typ (`-d`) i
dobiera właściwy parser. Druga silna strona: **metadane** — liczba stron, autor, data utworzenia/edycji,
język treści, engine, którym dokument powstał — wszystko jednym poleceniem z pliku, bez otwierania go w
natywnym programie (Word, Acrobat…).

## 2. Kiedy NIE używać i czym zastąpić

- **Wierny render dokumentu do PDF/obrazu** (nie sama ekstrakcja tekstu) → to `soffice`/`pdftotext` do
  odczytu istniejącego PDF, albo `weasyprint`/`typst` do tworzenia nowego — `tika` **czyta** treść, nie
  renderuje wizualnie.
- **Transkrypcja mowy z pliku audio/wideo** → to `whisperx`, nie `tika` — Tika z plików audio/wideo
  wyciąga tylko **metadane** (czas trwania, kodek, tagi ID3), nie zamienia mowy na tekst.
- **Rozbudowana ekstrakcja struktury dokumentu do dalszej edycji** (tabele jako dane, nie tekst
  liniowy; hierarchia nagłówków) → `docling` daje bogatszą, strukturalną reprezentację (Markdown/JSON z
  zachowaną strukturą) — `tika` daje głównie liniowy tekst + metadane, wystarczające do wyszukiwania
  pełnotekstowego/klasyfikacji, słabsze do precyzyjnego odtworzenia struktury.
- **Tylko wykrycie sekretów/PII w treści** → to zadanie dla `gitleaks`/reguł `semgrep` na już
  wyekstrahowanym tekście — Tika sama nie klasyfikuje treści pod kątem wrażliwości.
- **Konwersja formatu z zachowaniem formatowania** (docx→pdf z wiernym wyglądem) → `soffice`, nie `tika`
  — Tika nie generuje dokumentów wyjściowych w formatach biurowych, tylko czyta i ekstrahuje.

## 3. Uruchamianie na serwerze Nexusa

### 3.1 Polecenie

Nakładka **`/danaco-nexus/danaco-programs/bin/tika`** istnieje (stan 01.10.2026; w poprzedniej wersji skilla opisana
jako usunięta przy porządkach `bin/`):
```sh
exec /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java -jar /danaco-nexus/danaco-programs/serwery/tika/tika-app-4.0.0.jar "$@"
```
`tika [opcje] [plik...]` i `java -jar /danaco-nexus/danaco-programs/serwery/tika/tika-app-4.0.0.jar …` są równoważne;
przepisy niżej używają jednego albo drugiego.

### 3.2 Wersja

```
java -jar tika-app-4.0.0.jar --version   →   Apache Tika 4.0.0
```
Wymaga JDK — na tym serwerze `/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java` (albo `jdk-21`, oba działają; Tika 4.x
wymaga Javy 11+).

### 3.3 Katalog

Program leży pod **`serwery/tika`**:
```bash
java -jar /danaco-nexus/danaco-programs/serwery/tika/tika-app-4.0.0.jar [opcje] [plik...]
```

### 3.4 Tryb pracy

Bez okna, CPU (parsowanie) + krótkotrwałe zużycie pamięci JVM (start maszyny wirtualnej Javy to główny
koszt czasowy przy pojedynczych, małych plikach — rzędu 2 s w naszych testach, sekcja 5). Dla
**niezaufanych/nieznanych** plików (np. przesłanych przez klienta) używaj trybu `--fork` z
`--task-timeout` (przepis 9) — izoluje parsowanie w osobnym procesie JVM, chroni przed awarią parsera,
przepełnieniem pamięci albo zawieszeniem na uszkodzonym pliku, bez ryzyka dla głównego procesu.

## 4. Przegląd opcji istotnych w praktyce

- `-t`/`--text` — czysty tekst treści dokumentu (domyślny wybór do dalszego przetwarzania/wyszukiwania).
- `--md` — treść jako Markdown (**domyślne** wyjście bez żadnej flagi trybu) — zachowuje nagłówki/listy
  jako składnię Markdown zamiast płaskiego tekstu.
- `-T`/`--text-main` — tylko „główna” treść (heurystyka boilerpipe, odsiewa nawigację/stopki — głównie
  przydatne przy parsowaniu stron HTML, nie dokumentów biurowych).
- `-m`/`--metadata` — same metadane, bez treści (tekst pomijany, szybciej na dużych plikach, gdy liczy
  się tylko np. liczba stron/autor).
- `-j`/`--json` — metadane jako JSON (przepis 5) — do przetwarzania programowego.
- `-d`/`--detect` — wykrycie typu MIME pliku niezależnie od rozszerzenia (przepis 3) — sprawdza sygnaturę
  binarną, nie ufa samej nazwie pliku.
- `-l`/`--language` — wykryty język treści (kod ISO, np. `pol`) (przepis 2).
- `--digest=<algorytm>` — suma kontrolna treści (md5/sha1/sha256/sha384/sha512) dołączona do metadanych
  JSON — przydatne do deduplikacji/weryfikacji integralności (przepis 6).
- `-J`/`--jsonRecursive` — metadane **i** treść z **wszystkich osadzonych plików** (załączniki e-mail,
  obrazy osadzone w docx, pliki w archiwum) w jednym wywołaniu, rekurencyjnie.
- `-z`/`--extract` (+ `--extract-dir`) — wypakowuje osadzone załączniki na dysk zamiast tylko je opisywać.
- `-f`/`--fork` + `--task-timeout=<ms>` + `--progress-timeout=<ms>` — **tryb izolowany**: parsowanie w
  osobnym procesie JVM z twardym budżetem czasu; chroni proces główny przed crashem/zawieszeniem/OOM na
  pojedynczym uszkodzonym pliku (przepis 9) — **zalecane dla plików spoza kontrolowanego źródła**.
- `--list-parsers` / `--list-parser-names` / `--list-parser-details` — przegląd dostępnych parserów i
  obsługiwanych typów MIME (przepis 7).
- `--password=X` — hasło do zaszyfrowanego dokumentu (PDF/Office z ochroną).
- `--encoding=X` — wymuszenie kodowania wyjścia, gdy autodetekcja zawiedzie.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/tika/proby/` (`dokument.docx`/`dokument.pdf` z wcześniejszych testów
`soffice`, `dane.csv`/`dane_pl.csv`, `tekst_obraz.png` wygenerowany `magick` z napisem).

### Przepis 1 — czysty tekst z dokumentu Word

```bash
java -jar tika-app-4.0.0.jar -t dokument.docx
```
Wynik: pełna treść dokumentu jako czysty tekst (nagłówki, listy punktowane jako `·`, komórki tabeli
oddzielone tabulatorami). Czas: `real 0m2.069s` (głównie start JVM — na kolejnych plikach w tym samym
procesie, np. przez `-J` na wielu plikach naraz, koszt na plik jest niższy).

### Przepis 2 — wykrycie języka treści

```bash
java -jar tika-app-4.0.0.jar -l dokument.docx    →   pol
```
Trafne wykrycie polskiego nawet na krótkim dokumencie testowym — przydatne do automatycznego
sortowania/routingu dokumentów wielojęzycznych bez ręcznego tagowania.

### Przepis 3 — wykrycie prawdziwego typu pliku (niezależnie od rozszerzenia)

```bash
java -jar tika-app-4.0.0.jar -d dokument.docx   → application/vnd.openxmlformats-officedocument.wordprocessingml.document
java -jar tika-app-4.0.0.jar -d dokument.pdf    → application/pdf
java -jar tika-app-4.0.0.jar -d dane.csv        → text/csv
```
Wykrywanie oparte o **sygnaturę zawartości** (magic bytes), nie samo rozszerzenie pliku — bezpieczniejsze
przy plikach od użytkowników, którzy mogli nadać błędne rozszerzenie.

### Przepis 4 — metadane jako JSON

```bash
java -jar tika-app-4.0.0.jar -j dokument.docx
```
Wynik (fragment): `"meta:word-count":"83"`, `"meta:page-count":"1"`, `"meta:character-count":"475"`,
`"dcterms:created":"2026-09-28T08:49:50Z"`, `"extended-properties:Application":"Microsoft Word 12.0.0"`
(dokument utworzony przez `pandoc`/`soffice` przedstawia się jako kompatybilny z Word), `"tk:parsed-by":
["…CompositeParser","…OOXMLParser","…XWPFEventBasedWordExtractor"]` (łańcuch parserów, który faktycznie
obsłużył plik — przydatne przy diagnozowaniu, dlaczego coś sparsowało się inaczej niż oczekiwano).

### Przepis 5 — suma kontrolna treści (digest)

```bash
java -jar tika-app-4.0.0.jar -j --digest=sha256 dane.csv
```
Wynik zawiera `"tk:digest:SHA-256":"018a44e4732dd993ecbef64762daff70a3c123b75e70103c0f70d06da65cb38a"`
— **suma z samej treści rozpoznanej przez parser**, nie z surowych bajtów pliku (różni się od
`sha256sum dane.csv` przy plikach, gdzie normalizacja/parsowanie zmienia reprezentację) — używaj do
deduplikacji **treści merytorycznej**, `sha256sum` do integralności **pliku** bit-po-bicie.

### Przepis 6 — wykrywanie kodowania: poprawne z prawdziwą treścią polską

```bash
printf 'nazwa;opis\nProdukt A;Zażółć gęślą jaźń\n' > dane_pl.csv
java -jar tika-app-4.0.0.jar -j dane_pl.csv | grep -o '"tk:detected-encoding":"[^"]*"'
```
Wynik: `"tk:detected-encoding":"UTF-8"` — poprawnie. **Uwaga poboczna**: na CSV zawierającym wyłącznie
znaki ASCII (bez polskich diakrytyków) detektor kodowania (`MojibusterEncodingDetector`) potrafi zgłosić
`windows-1252` zamiast `UTF-8` (oba kodowania dają identyczny wynik dla czystego ASCII, więc treść
odczytuje się poprawnie mimo „nietrafionej” etykiety) — jeśli metadana kodowania ma znaczenie
diagnostyczne (nie tylko sama poprawność odczytanego tekstu), testuj na próbce zawierającej realne znaki
spoza ASCII, inaczej etykieta bywa niejednoznaczna.

### Przepis 7 — przegląd dostępnych parserów

```bash
java -jar tika-app-4.0.0.jar --list-parser-names | wc -l    →  87
java -jar tika-app-4.0.0.jar --list-parser-names | grep -i -E "ocr|pdf"
```
Wynik: `org.apache.tika.parser.ocr.TesseractOCRParser  tesseract-ocr-parser`,
`org.apache.tika.parser.pdf.PDFParser  pdf-parser` — potwierdza, że OCR i PDF są obsługiwane od razu, bez
dodatkowej konfiguracji. Uruchom raz na początku pracy z nieznanym formatem, żeby sprawdzić, czy w ogóle
jest wspierany, zanim założysz błąd po stronie polecenia.

### Przepis 8 — automatyczne OCR obrazu (bez osobnego wywołania Tesseracta)

```bash
java -jar tika-app-4.0.0.jar -t tekst_obraz.png
```
Wynik: `Danaco Nexus` — Tika **sama** wykryła obraz, wywołała systemowy Tesseract (komunikat w logu:
„Tesseract is installed and is being invoked. This can add greatly to processing time”) i zwróciła
rozpoznany tekst, **bez** ręcznego wywoływania `tesseract` osobno. Czas: `0m1.879s`. Przydatne przy
przetwarzaniu partii plików mieszanych (część to PDF/docx, część to skany/zrzuty ekranu) jednym,
spójnym poleceniem zamiast rozgałęziania logiki po typie pliku.

### Przepis 9 — tryb izolowany z limitem czasu (bezpieczeństwo na serwerze produkcyjnym)

```bash
java -jar tika-app-4.0.0.jar -f --task-timeout=15000 -t dokument.pdf
```
Wynik: treść wyekstrahowana poprawnie (`real 0m3.433s` — nieco wolniej niż tryb zwykły, bo dochodzi
narzut drugiego procesu JVM), z twardym budżetem 15 s na plik. **Zalecane domyślnie dla plików od
klientów/spoza kontrolowanego źródła** — chroni przed crashem/zawieszeniem parsera (analogicznie do
pułapki opisanej w skillu „soffice” — pojedynczy uszkodzony plik nie powinien móc zawiesić całego
zadania wsadowego).

### Przepis 10 — archiwum i załączniki: rekurencyjny JSON (`-J`) w Tika 4 (sprawdzone 01.10.2026)

```bash
zip -q paczka.zip umowa.docx dane.xlsx a.txt
tika -J paczka.zip > rek.json                          # 2,3 s
jq -r '.[] | "\(.["tk:embedded-resource-path"] // "/") | \(.["Content-Type"]|split(";")[0]) | \((.["tk:content"] // "")|gsub("\\s+";" ")|.[0:40])"' rek.json
# / | application/zip | # umowa.docx # dane.xlsx # a.txt
# /umowa.docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document | []() # Umowa Zażółć gęślą jaźń – test do
# /dane.xlsx | application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | # dane |Produkt|Ilość|Cena| |---|---|---
# /a.txt | text/plain | Zażółć gęślą jaźń
```
**Zmiany w Tika 4 względem 2.x/3.x**: klucze metadanych mają przedrostek **`tk:`** (`tk:content`,
`tk:resource-name`, `tk:embedded-resource-path`) zamiast `X-TIKA:…` – skrypty pisane pod starsze
wersje (`.["X-TIKA:content"]`) dostaną puste wartości bez błędu. Treść w `-J` jest w formacie
**Markdown** (nagłówki `#`, tabele arkuszy `|Produkt|Ilość|Cena|`) – wygodne do dalszej obróbki przez
model językowy; czysty tekst – `-t`.

### Przepis 11 — wypakowanie załączników (`-z`)

```bash
tika -z --extract-dir=wyp paczka.zip          # 2,9 s
ls -R wyp
# wyp/paczka.zip.json  wyp/paczka.zip-embed/00000001.docx  00000002.xlsx  00000003.bin
file wyp/paczka.zip-embed/00000003.bin         # Unicode text, UTF-8 text (to był a.txt)
```
Załączniki dostają numery zamiast oryginalnych nazw (oryginały są w `paczka.zip.json` w
`tk:resource-name`), a plik tekstowy rozszerzenie `.bin` – do odtworzenia nazw połącz kolejność z JSON.
Dla poczty (`.eml`, `.msg`, `.pst`) to najprostszy sposób na wydobycie wszystkich załączników.

### Przepis 12 — cały katalog naraz (tryb potokowy) zamiast pliku po pliku

```bash
mkdir -p we wy        # 20× .docx + .pdf + .xlsx w we/
tika we wy            # 2,9 s: „Successfully finished processing 22 files in 2575 ms”
ls wy | wc -l         # 22 – dok1.docx.json … (metadane + tk:content dla każdego pliku)
```
Pojedyncze wywołanie kosztuje ok. 2,2 s (start JVM), więc 22 pliki osobno to ok. 50 s, a w trybie
katalogowym – 2,9 s. Tryb katalogowy uruchamia parsowanie w procesach potomnych z limitem czasu (jak
`--fork` z przepisu 9 – uszkodzony plik nie zatrzyma całości). Ostrzeżenia `progressTimeoutMillis (120000)
>= totalTaskTimeoutMillis (30000)` są informacyjne. Duże zbiory (tysiące plików, S3, bazy) – plik
konfiguracji `--config tika-config.json` z liczbą procesów i limitami.

### Przepis 13 — zaszyfrowane dokumenty: wykrycie i hasło

```bash
qpdf --encrypt haslo haslo 256 -- umowa.pdf zaszyfrowany.pdf
tika -t zaszyfrowany.pdf; echo $?
# Exception in thread "main" org.apache.tika.exception.EncryptedDocumentException: Unable to process: document is encrypted
# Caused by: org.apache.pdfbox.pdmodel.encryption.InvalidPasswordException: Cannot decrypt PDF, the password is incorrect
# kod 1
tika -J zaszyfrowany.pdf            # pusty wynik, kod 0 (!) – w trybie JSON błąd nie zmienia kodu wyjścia
tika -t --password=haslo zaszyfrowany.pdf      # Umowa … – kod 0
```
Hasło w wierszu poleceń jest widoczne w liście procesów i historii – przy dokumentach klientów podawaj je
tylko na czas jednego wywołania i nie zapisuj w skryptach (zmienna środowiska `TIKA_PASSWORD` nie jest
obsługiwana – sprawdzone: pusty wynik). W trybie `-J` pusty wynik przy kodzie 0 oznacza błąd – sprawdzaj
długość wyjścia, nie tylko kod.

## 6. Jakość, wydajność, limity, pułapki

- **Wydajność**: start JVM + parsowanie małego pliku — ok. 2 s ściennie na pojedyncze wywołanie (koszt
  startu maszyny wirtualnej dominuje przy małych plikach). Dla **wielu** plików preferuj `-J`
  (rekurencyjne JSON na cały zestaw) albo `-a`/tryb serwera/async zamiast osobnego procesu JVM na każdy
  plik w pętli powłoki — analogicznie do zasady „grupuj w jedno wywołanie” z innych skilli tego zlecenia.
- **OCR jest wolniejszy niż zwykłe parsowanie tekstu** — komunikat ostrzegawczy Tiki wprost o tym mówi
  („can add greatly to processing time”); dla dużych partii obrazów rozważ selektywne stosowanie OCR
  tylko tam, gdzie faktycznie potrzebne (nie każdy plik binarny wymaga próby OCR).
- **Pułapka digest vs suma pliku** (przepis 5) — `tk:digest` liczy się z **wyekstrahowanej treści**, nie
  z surowych bajtów; nie miesz tych dwóch pojęć przy budowaniu systemu deduplikacji.
- **Pułapka detekcji kodowania na czystym ASCII** (przepis 6) — nieszkodliwa dla poprawności odczytu, ale
  myląca, jeśli metadana ma trafić do raportu/decyzji automatycznej.
- **Limit rekursji osadzonych plików**: `--maxEmbeddedDepth`/`--maxEmbeddedCount` (widoczne w `--help`) —
  ustaw świadomie przy `-J`/`-z` na plikach z nieznaną, potencjalnie głęboką strukturą zagnieżdżenia
  (archiwum w archiwum, dokument w dokumencie) — bez limitu ekstrakcja może być nieoczekiwanie długa.
- **`--fork` ma własny narzut**: dodatkowy proces JVM to wolniejszy start (przepis 9 — ok. 65% dłużej niż
  bez fork na naszym teście) — używaj świadomie (pliki niezaufane/wsad bez nadzoru), nie jako domyślny
  tryb dla każdego pojedynczego, zaufanego pliku wewnętrznego.
- **Tika nie edytuje ani nie tworzy dokumentów** — czysto odczytowe narzędzie; próba użycia go do zapisu
  czegokolwiek to zadanie dla innego programu (sekcja 2).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`docling`** (skill `python-dokumenty`) – gdy z PDF/DOCX potrzebna jest struktura (tabele, nagłówki,
  układ) wysokiej jakości; Tika – szybka, szeroka ekstrakcja z setek formatów i archiwów.
- **`pandoc`** – konwersja DOCX/ODT → Markdown/HTML z zachowaniem struktury; **`pdftotext -layout`** –
  tekst z PDF z zachowaniem układu kolumn.
- **`qpdf`** – odszyfrowanie (`--decrypt --password=…`) i naprawa PDF przed ekstrakcją.
- **`duckdb`/`jq`** – zbiorcza analiza wyników trybu katalogowego (`wy/*.json`): liczba stron, autorzy, daty,
  wykryte języki w całym zbiorze dokumentów.

- **`tika -d` → routing dalszego przetwarzania**: wykryty typ MIME jako pierwszy krok pipeline'u, który
  decyduje, czy dalej woła `pdftotext`/`docling`/`rembg`/inne — jeden punkt prawdy o typie pliku zamiast
  polegania na rozszerzeniu z nazwy.
- **`tika -t` (OCR) → weryfikacja przez porównanie z oczekiwanym tekstem**: przy przetwarzaniu skanów w
  pipeline, porównaj długość/obecność kluczowych fraz wyekstrahowanego tekstu jako prosty test „czy OCR
  w ogóle coś przeczytał”, zanim wynik trafi dalej.
- **`tika -j --digest=sha256` → deduplikacja treści** w bazie/magazynie dokumentów, niezależnie od
  drobnych różnic w opakowaniu pliku (np. dwa PDF-y z tą samą treścią, różnym producentem/metadanymi).
- **`tika` → `whisperx`/`docling`**: gdy `tika` wykryje plik audio/wideo (metadane, nie transkrypcja),
  przekaż do `whisperx`; gdy potrzebna bogatsza struktura niż liniowy tekst — do `docling`.
- **Weryfikacja wyniku**: kod wyjścia `0` + niepusty tekst/JSON to podstawowy sygnał; dla metadanych
  sprawdzaj obecność oczekiwanych pól (`Content-Type`, `meta:page-count`) — ich brak zwykle znaczy, że
  parser rozpoznał plik inaczej, niż zakładano (dobry sygnał do uruchomienia najpierw `-d`, żeby
  potwierdzić rzeczywisty typ przed dalszą obróbką).

## Checklista

- [ ] Wiele plików → tryb katalogowy (`tika we/ wy/`), pojedyncze → `tika -t`/`-J`; nieznane pliki → izolacja (`--fork`, przepis 9).
- [ ] Skrypty czytają klucze Tika 4 (`tk:content`, `tk:resource-name`), nie `X-TIKA:…`.
- [ ] Język i kodowanie sprawdzone (`-l`, przepis 6) przed dalszym przetwarzaniem polskich tekstów.
- [ ] Skany: OCR (przepis 8) tylko gdy potrzebny – wolny; dla PDF z warstwą tekstu wystarcza ekstrakcja.
- [ ] Załączniki (`-z`) odtworzone z nazwami z JSON; poczta i archiwa przetwarzane rekurencyjnie (`-J`).
- [ ] Wyniki zawierają dane klientów – katalog zadania, nie katalogi współdzielone; po pracy sprzątnięte.

## Ścieżka nauki

1. Przepisy 1–5 – tekst, język, typ pliku, metadane, sumy kontrolne.
2. Przepisy 6–8 – kodowanie, parsery, OCR.
3. Przepisy 9, 12 – izolacja i przetwarzanie całych katalogów.
4. Przepisy 10–11, 13 – archiwa, poczta, załączniki w Tika 4, dokumenty zaszyfrowane.

Zasada: Tika rozpoznaje plik po zawartości, nie po rozszerzeniu – ufaj `Content-Type` z Tiki, a nie
nazwie pliku, i zawsze sprawdzaj, czy tekst faktycznie wyszedł (pusty `tk:content` = skan bez OCR albo
plik zaszyfrowany).

## 8. Licencja

Apache Tika jest open source na licencji **Apache License 2.0** — bez ograniczeń użycia komercyjnego.
Silnik OCR wywoływany pod spodem (systemowy Tesseract) ma własną licencję **Apache 2.0** — spójną,
bez dodatkowych ograniczeń. Same parsowane dokumenty (treść klienta) nie niosą żadnej licencji narzuconej
przez Tikę — to tylko narzędzie odczytu.
