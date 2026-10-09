---
name: soffice
description: Pakiet biurowy LibreOffice (26.2.5.2) w trybie bez okna — konwertuje dokumenty między formatami (docx/odt/pdf/txt, xlsx/ods/csv, pptx/odp), renderuje PDF z dokumentów Worda/Calc/Impress, i wsadowo przetwarza całe katalogi jednym poleceniem. Sięgaj po ten skill, gdy trzeba zamienić dokument biurowy na PDF (oferta, umowa, raport), zaimportować/wyeksportować arkusz CSV z poprawnymi separatorami polskimi, albo przetworzyć wiele plików Office naraz bez otwierania interfejsu graficznego.
---

# soffice (LibreOffice) — konwersja dokumentów biurowych bez okna

## 1. Do czego to służy

`soffice` w trybie `--headless` to pełny silnik LibreOffice (Writer, Calc, Impress, Draw) uruchomiony bez
interfejsu graficznego, sterowany z wiersza poleceń — głównie przez `--convert-to`. To standardowy sposób
zamiany dokumentów biurowych na PDF albo między formatami (Word↔ODF↔PDF, Excel↔ODS↔CSV,
PowerPoint↔ODP↔PDF) na serwerze bez środowiska graficznego.

Mocna strona: **wierność renderowania** — PDF wygenerowany z `.docx`/`.xlsx`/`.pptx` przez LibreOffice
wygląda tak, jak dokument otwarty w pełnym edytorze (fonty, tabele, style), nie jak uproszczony rendering
biblioteki konwertującej. Słaba strona: to **ciężki proces** (cały silnik biurowy startuje na każde
wywołanie) i — jak pokazuje przepis 8 — niektóre kombinacje format/zawartość potrafią się **zapętlić**,
zużywając CPU i miejsce na dysku bez końca. **Zawsze uruchamiaj z `timeout`.**

## 2. Kiedy NIE używać i czym zastąpić

- **Tylko wyciągnięcie tekstu z PDF** (nie konwersja formatu) → `pdftotext -layout` jest szybszy i
  bezpieczniejszy niż otwieranie PDF w LibreOffice.
- **Tylko wyciągnięcie tekstu/struktury z docx/xlsx/pptx bez renderowania** → `tika`/`docling` (osobne
  skille) czytają metadane i treść bezpośrednio z formatu pakietu Office, bez uruchamiania całego silnika
  biurowego — szybsze i bezpieczniejsze dla samego wydobycia tekstu.
- **Składanie dokumentu od zera z szablonu** (nie konwersja istniejącego) → `weasyprint`
  (HTML/CSS→PDF), `typst`/`tectonic` (LaTeX-podobny skład), `scribus` (DTP) — dają pełną kontrolę nad
  układem, `soffice` służy do **konwersji już istniejących** dokumentów.
- **Konwersja Markdown↔różne formaty dokumentów** → `pandoc` jest zwykle szybszy i bezpieczniejszy do
  Markdown/HTML/LaTeX; `soffice` dociągaj, gdy trzeba **wiernego renderu** formatowania Office (style
  akapitów, tabele przestawne w Calc) albo natywnego pliku `.docx`/`.xlsx` na wyjściu.
- **Ekstrakcja czystego tekstu z `.docx`** → **nie** używaj bezpośredniej konwersji `--convert-to
  txt:Text` (przepis 8 pokazuje realne zawieszenie procesu na naszym teście) — konwertuj do PDF i
  odczytaj `pdftotext`, albo użyj `pandoc`/`tika`.

## 3. Uruchamianie na serwerze Nexusa

### 3.1 Polecenie i wersja

```
soffice --version   →  LibreOffice 26.2.5.2 620(Build:2)
```
W PATH jako `/danaco-nexus/danaco-programs/bin/soffice` (alias: `libreoffice`, to samo polecenie). Program jest
zainstalowany z pakietów systemowych w `/usr/lib/libreoffice`; w skryptach wołaj polecenie `soffice`
albo `libreoffice` z PATH, nie ścieżkę instalacji.

### 3.2 Znany, nieszkodliwy komunikat na stderr

**Każde** wywołanie wypisuje długi ślad stosu C++ zaczynający się od:
```
I/O warning : failed to load "/usr/share/liblangtag/language-subtag-registry.xml": No such file or directory
```
To potwierdzone w `CLAUDE.md` jako nieszkodliwe: **„o wyniku świadczy kod 0 i plik wynikowy”**, nie
obecność tego ostrzeżenia. Potwierdzone też w naszych testach — konwersja kończy się poprawnie (kod `0`,
plik wynikowy obecny i poprawny) mimo kilkudziesięciu linii tego backtrace'u na stderr. W skryptach
automatyzacji **przekierowuj stderr do `/dev/null`** albo filtruj po kodzie wyjścia i istnieniu pliku
wynikowego, nie po pustym stderr.

### 3.3 Tryb pracy

Bez okna (`--headless` zawsze), CPU-bound (start silnika biurowego to główny koszt czasowy — po starcie
sama konwersja małych dokumentów jest szybka, sekcja 5). **Zawsze używaj własnego, dedykowanego katalogu
profilu** przez `-env:UserInstallation=file://ŚCIEŻKA` (sekcja 6) i **zawsze `timeout`** — przepis 8
pokazuje udokumentowany przypadek zawieszenia z niekontrolowanym wzrostem pliku tymczasowego (3+ GB w
ciągu ok. 2 minut) na serwerze z dyskiem bliskim limitu.

## 4. Przegląd opcji istotnych w praktyce

- `--headless` — bez okna (obowiązkowe na serwerze).
- `--norestore` — nie proponuj przywrócenia dokumentów po (rzekomej) awarii — zapobiega dialogom
  blokującym tryb bezobsługowy.
- `--convert-to <format>[:<filtr>[:<opcje_json>]]` — główna forma konwersji. `<format>` to rozszerzenie
  (`pdf`, `docx`, `xlsx`, `csv`, `txt`…), opcjonalny `:<filtr>` wymusza konkretny filtr eksportu (np.
  `pdf:writer_pdf_Export`), opcjonalne `:{opcje JSON}` dostrajają filtr (przepis 4 — wersja PDF/A).
- `--outdir <katalog>` — katalog wyjściowy; bez tego plik ląduje obok źródła.
- `--infilter=<filtr>[:<tokeny>]` — **wymusza filtr wejścia** — kluczowe dla CSV z polskim separatorem
  (`;` zamiast domyślnego `,`), patrz przepisy 2–3, najważniejsza pojedyncza pułapka w tym skillu.
- `-env:UserInstallation=file://<ścieżka>` — **osobny profil użytkownika** na proces/zadanie; zapobiega
  konfliktom przy wielu równoległych konwersjach na współdzielonym serwerze (sekcja 6).
- Wiele plików na końcu polecenia (`soffice --convert-to pdf --outdir X *.docx`) — konwersja wsadowa
  całego zestawu w jednym uruchomieniu procesu (przepis 5) — **znacznie** taniej niż osobny proces na
  plik, bo koszt startu silnika ponosi się raz.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/soffice/proby/` (`dokument.docx` wygenerowany z Markdown przez `pandoc`,
`dane.csv` z polskim separatorem `;` i przecinkiem dziesiętnym).

### Przepis 1 — konwersja docx → PDF

```bash
timeout 60 soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profil \
  --convert-to pdf --outdir . dokument.docx 2>/dev/null
```
Wynik: `convert … as a Writer document -> …/dokument.pdf using filter : writer_pdf_Export`, kod `0`.
Czas: `real 0m0.354s`. Sprawdzenie: `pdftotext -layout dokument.pdf -` odtwarza treść z polskimi znakami
(„Danaco Nexus — dokument testowy”, „zażółć gęślą jaźń” — poprawne kodowanie) i strukturę tabeli.

### Przepis 2 — pułapka: domyślny import CSV miesza kolumny na polskich danych

```bash
soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profil2 \
  --convert-to xlsx --outdir wyjscie dane.csv
```
`dane.csv` (separator `;`, przecinek dziesiętny): `nazwa;cena;ilosc` / `Produkt A;10,50;3`. Wynik **bez**
`--infilter`: arkusz łamie dane na przecinku (błędny separator) — komórki wychodzą jako
`"Produkt A;10"`, `"50;3"` zamiast trzech osobnych kolumn `nazwa`/`cena`/`ilość` — **dane numeryczne
rozjechane w dwie różne komórki**, potwierdzone odczytem `xl/sharedStrings.xml` w wynikowym pliku.

### Przepis 3 — naprawa: jawny filtr importu CSV z separatorem `;`

```bash
soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profil3 \
  --infilter='Text - txt - csv (StarCalc):59,34,UTF8' \
  --convert-to xlsx --outdir wyjscie_dobrze dane.csv
```
`59` = kod ASCII `;` (separator pól), `34` = kod ASCII `"` (separator tekstu), `UTF8` = kodowanie. Wynik:
trzy poprawne kolumny (`nazwa`, `cena`, `ilosc`) i wartości w osobnych komórkach (`Produkt A` | `10,50` |
`3`) — potwierdzone odczytem `sharedStrings.xml` wynikowego `.xlsx`. **Zawsze podawaj `--infilter` jawnie
przy imporcie CSV z danymi polskimi** (separator `;`, przecinek jako separator dziesiętny) — domyślny
filtr zakłada separator `,`, typowy dla danych anglosaskich.

### Przepis 4 — eksport do PDF/A (archiwizacja/zgodność długoterminowa)

```bash
soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profil4 \
  --convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"1"}}' \
  --outdir wyjscie_pdfa dokument.docx
```
Wynik: PDF z osadzonym strumieniem metadanych XMP i znacznikami struktury (`pdfinfo`: `Metadata Stream:
yes`, `Tagged: yes`) — zgodne z wymogami PDF/A dla archiwizacji/druku. `SelectPdfVersion` sterowany
wartością JSON pozwala też na inne warianty (np. `"2"` dla PDF/A-2) — pełna lista właściwości filtru
`writer_pdf_Export` w dokumentacji LibreOffice (`UNO API`, `PDFExportFilter`).

### Przepis 5 — konwersja wsadowa całego katalogu jednym poleceniem

```bash
soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profil5 \
  --convert-to pdf --outdir wsad_pdf wsad/*.docx
```
Wynik (2 pliki): obie konwersje w jednym uruchomieniu procesu — `real 0m0.368s` **łącznie** dla obu
plików (porównywalne z czasem pojedynczej konwersji w przepisie 1) — koszt startu silnika biurowego
ponosi się raz, nie za każdy plik. **Zawsze grupuj wiele plików w jedno wywołanie**, jeśli to możliwe,
zamiast pętli powłoki wywołującej `soffice` osobno na każdy plik.

### Przepis 6 — profil per zadanie przy pracy równoległej

```bash
soffice --headless -env:UserInstallation=file://$TMPDIR/A --convert-to pdf --outdir /tmp/A dok.docx &
soffice --headless -env:UserInstallation=file://$TMPDIR/B --convert-to pdf --outdir /tmp/B dok.docx &
wait
```
Na tym serwerze dwa **równoległe** procesy **dzielące ten sam** `-env:UserInstallation` również zakończyły
się poprawnie w naszym teście (oba kod `0`, oba pliki wynikowe poprawne) — ale to zachowanie nie jest
oficjalnie gwarantowane przez LibreOffice (klasyczne ryzyko: blokada profilu, „another instance is
running”). **Mimo udanego testu, nadal dawaj każdemu równoległemu zadaniu własny, osobny katalog
`UserInstallation`** — to tani, jednoznacznie bezpieczny nawyk, nie polegaj na przypadkowo bezkonfliktowym
zachowaniu zaobserwowanym raz.

### Przepis 7 — sprawdzenie wyniku po konwersji

```bash
pdfinfo dokument.pdf | head -10
pdftotext -layout dokument.pdf -
```
Standardowa weryfikacja: `pdfinfo` potwierdza liczbę stron/rozmiar/producenta bez otwierania całego
pliku, `pdftotext -layout` potwierdza, że tekst (w tym polskie znaki) wyekstrahował się poprawnie — dobry
szybki test „czy PDF nie jest pusty/uszkodzony” bez wizualnego podglądu.

### Przepis 8 — PUŁAPKA POWAŻNA: zawieszenie i niekontrolowany wzrost pliku tymczasowego

```bash
soffice --headless --norestore -env:UserInstallation=file://$TMPDIR/profilX \
  --convert-to txt:Text --outdir . dokument.docx
```
**Wynik w naszym teście**: proces wypisał komunikat `convert … using filter : Text`, po czym **zawiesił
się** przy 98% CPU **bez końca** (przerwany ręcznie po ok. 2 minutach) — plik `dokument.txt` **nigdy nie
powstał**, za to w katalogu roboczym narósł plik tymczasowy `lu<PID>*.tmp` do **3,07 GB** w tym czasie
(potwierdzone `ls -la` przed usunięciem). Na serwerze z dyskiem zajętym w ~91–92% to realne ryzyko
zapełnienia dysku, nie tylko utrata czasu. **Wnioski praktyczne, obowiązkowe dla tego polecenia**:
1. **Zawsze owijaj wywołania `soffice --convert-to` w `timeout -k 3 …`** (np. `timeout -k 3 60`) – sam
   `timeout 60` nie zabija zawieszonego procesu (przepis 9).
2. **Unikaj `--convert-to txt:Text` dla `.docx`** — użyj zamiast tego przepisu z sekcji 2 (PDF +
   `pdftotext`, albo `pandoc`/`tika`).
3. Po każdym zawieszonym/przerwanym zadaniu **sprawdź katalog roboczy pod kątem plików `*.tmp`** i
   wielkości (`du -sh`), zanim uznasz sprzątanie za zakończone — ten rodzaj śladu nie jest oczywisty z
   samej listy plików wynikowych.

### Przepis 9 — ponowna próba zawieszenia (01.10.2026, LibreOffice 26.2.5.2): `timeout` BEZ `-k` nie wystarcza

```bash
P="-env:UserInstallation=file://$PWD/profil"
timeout 25 soffice --headless --norestore $P --convert-to txt:Text --outdir . umowa.docx
# po 25 s: soffice.bin <defunct>, oosplash wisi dalej, timeout czeka bez końca; lu…tmp = 1,21 GB
timeout -k 3 8 soffice --headless --norestore $P --convert-to txt:Text --outdir . umowa.docx
# kod 137 po 11 s (SIGKILL po 3 s od SIGTERM); lu…tmp = 370 MB, procesy zakończone
timeout -k 3 30 soffice … --convert-to "txt:Text (encoded):UTF8" …     # też wisi: kod 124, lu…tmp = 1,45 GB
```
Problem nadal występuje w aktualnej wersji i dotyczy też filtra „Text (encoded)”. **Sam `timeout N` nie
chroni**: po `SIGTERM` proces `soffice.bin` staje się zombie, a `oosplash` (rodzic) nie kończy się –
`timeout` czeka na niego w nieskończoność, a plik `lu*.tmp` zdążył urosnąć do 1,2 GB w 25 s. Zawsze
**`timeout -k 3 N`** (po 3 s SIGKILL) i po każdym przerwaniu `rm -f lu*.tmp .~lock.*` w katalogu
wyjściowym. Tekst z `.docx` wyciągaj bez LibreOffice:
```bash
pandoc umowa.docx -t plain | head -3        # Umowa / Zażółć gęślą jaźń – test dokumentu.   (0,012 s)
soffice … --convert-to pdf … && pdftotext -layout umowa.pdf -      # gdy potrzebny układ strony
```

### Przepis 10 — CSV ↔ XLSX z polskimi ustawieniami (separator `;`, przecinek dziesiętny)

```bash
printf 'Produkt;Ilość;Cena\nKubek;2;39,99\nZeszyt;10;4,50\n' > dane.csv
timeout -k 3 60 soffice --headless --norestore $P --infilter="CSV:59,34,76,1,,1045" --convert-to xlsx --outdir . dane.csv
timeout -k 3 60 soffice --headless --norestore $P \
  --convert-to 'csv:Text - txt - csv (StarCalc):59,34,76,1,,1045' --outdir wyj dane.xlsx
cat wyj/dane.csv      # Produkt;Ilość;Cena / Kubek;2;39,99 / Zeszyt;10;4,5
```
Parametry filtra: `59` = separator `;`, `34` = cudzysłów `"`, `76` = kodowanie UTF-8, `1` = od pierwszej
linii, puste = format kolumn domyślny, `1045` = język polski (przecinek dziesiętny przy imporcie i
eksporcie). Liczby przechodzą jako liczby – „4,50” wraca jako „4,5” (format komórki nie jest zapamiętany
w CSV); kwoty z dwoma miejscami ustaw w arkuszu albo eksportuj z formatem w kolumnie tekstowej.

### Przepis 11 — PDF/A-2b i PDF z tagami przez opcje JSON eksportu

```bash
timeout -k 3 60 soffice --headless --norestore $P \
  --convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"},"UseTaggedPDF":{"type":"boolean","value":"true"}}' \
  --outdir pdfa umowa.docx
pdfinfo pdfa/umowa.pdf | grep -E 'Tagged|PDF version'     # Tagged: yes / PDF version: 1.7
exiftool -s -XMP-pdfaid:all pdfa/umowa.pdf                 # Part: 2 / Conformance: B   (PDF/A-2b)
```
Opcje eksportu w JSON (LibreOffice ≥ 7.4) pozwalają ustawić to, co w oknie „Eksportuj jako PDF”:
`SelectPdfVersion` (1 = PDF/A-1b, 2 = PDF/A-2b, 3 = PDF/A-3b), `UseTaggedPDF` (dostępność), `PageRange`
(`{"type":"string","value":"1-2"}`), `Quality`/`ReduceImageResolution` (rozmiar). Zgodność PDF/A
potwierdzaj walidatorem, a nie tylko metadanymi: `verapdf --format text pdfa/umowa.pdf` →
`PASS …/umowa.pdf 2b` (0,56 s; skill `verapdf`).

### Przepis 12 — prezentacja: PDF i obrazy wszystkich slajdów

```bash
pandoc pr.md -o prezentacja.pptx                   # 2 slajdy z Markdown (przykład)
timeout -k 3 60 soffice --headless --norestore $P --convert-to pdf --outdir . prezentacja.pptx   # 0,36 s
pdfinfo prezentacja.pdf | grep -E 'Pages|Page size'     # Pages: 2 / Page size: 720 x 405 pts (16:9)
pdftoppm -png -r 50 prezentacja.pdf slajd               # slajd-1.png, slajd-2.png – każdy slajd osobno
timeout -k 3 60 soffice … --convert-to png --outdir png prezentacja.pptx                         # TYLKO prezentacja.png
```
`--convert-to png` dla prezentacji zapisuje **wyłącznie pierwszy slajd** – wszystkie slajdy: przez PDF i
`pdftoppm` (rozdzielczość `-r`, format `-png`/`-jpeg`). Tak powstają miniatury do strony, podglądy do
akceptacji klienta i klatki do wideo (`ffmpeg -framerate 1/5 -i slajd-%d.png …`).

## 6. Jakość, wydajność, limity, pułapki

- **Wydajność**: pojedyncza konwersja docx→PDF małego dokumentu — ok. 0,35 s ściennie (silnik startuje
  szybko przy pierwszym wywołaniu w danym profilu na tym serwerze; realny koszt startu bywa wyższy przy
  zimnym cache systemu plików po restarcie usługi). Wsad wielu plików w jednym wywołaniu — koszt na plik
  spada, bo start silnika liczy się raz (przepis 5).
- **Poziom jakości**: renderowanie LibreOffice odwzorowuje style/fonty/tabele wiernie względem źródła
  Office — jakość „studyjna” zależy tu głównie od **jakości samego dokumentu źródłowego** (fonty
  osadzone, poprawne style), nie od ustawień `soffice` — sprawdzaj font fallback przy dokumentach z
  niestandardowymi krojami (LibreOffice podstawi zamiennik, jeśli oryginalnego kroju brak na serwerze).
- **Pułapka CSV/locale** (przepisy 2–3) — najczęstsza praktyczna pułapka na danych polskich; zawsze
  `--infilter` jawny dla CSV.
- **Pułapka zawieszenia na `txt:Text`** (przepis 8) — najpoważniejsza pułapka w tym skillu, potwierdzona
  namacalnie (3 GB pliku tymczasowego); zawsze `timeout` + unikaj tego konkretnego filtru dla docx.
- **Ślad `liblangtag` na stderr** (sekcja 3.2) — nieszkodliwy, ale rozwlekły (kilkadziesiąt linii) —
  filtruj/przekierowuj w automatyzacji, żeby nie zaśmiecać logów/kontekstu agenta.
- **Profil użytkownika**: zawsze `-env:UserInstallation=file://<dedykowana_ścieżka>` per zadanie/proces
  równoległy — tani nawyk zapobiegawczy (sekcja 5, przepis 6), nawet jeśli w pojedynczym teście awarii nie
  zaobserwowano.
- **Limit pamięci/CPU na serwerze produkcyjnym**: `soffice` to pełny pakiet biurowy — nie uruchamiaj wielu
  równoległych instancji bez potrzeby; dla wsadu wielu plików preferuj jedno wywołanie z listą plików
  (przepis 5) zamiast N równoległych procesów.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`pandoc` → `soffice`**: `pandoc` tworzy `.docx`/`.odt` z Markdown, `soffice` renderuje go wiernie do
  PDF — dwuetapowy łańcuch użyty w naszych testach (przepis 1), dobry wzorzec dla ofert/raportów
  generowanych z szablonu tekstowego.
- **`soffice` → `pdftotext`/`pdfinfo`/`exiftool`**: standardowa weryfikacja wyniku PDF (przepis 7) —
  liczba stron, obecność tekstu, metadane producenta/wersji.
- **`soffice` → `qpdf`/`gs`**: dalsza obróbka PDF wygenerowanego przez `soffice` (linearyzacja,
  konwersja profilu barw CMYK do druku) — `soffice` daje wierny render, `qpdf`/`gs` domykają wymogi
  produkcyjne druku.
- **CSV z `psql`/eksportu bazy → `soffice` → xlsx**: standardowy łańcuch raportowy — pamiętaj o
  `--infilter` (przepis 3), jeśli eksport bazy używa polskiego formatu liczb/separatora.
- **Weryfikacja wyniku**: kod wyjścia `0` **i** obecność pliku wynikowego o niezerowym, sensownym
  rozmiarze (nie tylko kod wyjścia — sekcja 3.2/przepis 8 pokazują, że sam komunikat „convert …” na
  stdout nie gwarantuje sukcesu, jeśli proces potem się zawiesza); dla PDF dodatkowo `pdfinfo`
  (liczba stron zgodna z oczekiwaniem) i `pdftotext` (tekst faktycznie się wyekstrahował, nie jest pusty).

## Checklista

- [ ] Każde wywołanie: `timeout -k 3 N soffice --headless --norestore -env:UserInstallation=file://<katalog zadania>/profil`.
- [ ] Osobny profil na równoległe zadanie; wyjście do `--outdir` w katalogu projektu.
- [ ] CSV: jawny filtr importu/eksportu z separatorem, UTF-8 (`76`) i językiem `1045`.
- [ ] PDF do archiwum: opcje JSON (`SelectPdfVersion`, `UseTaggedPDF`) + walidacja `verapdf`.
- [ ] Tekst z dokumentów: `pandoc`/`pdftotext`/`tika`, nie `--convert-to txt` (zawiesza się).
- [ ] Po przerwaniu lub błędzie: brak procesów `oosplash`/`soffice.bin` zadania, usunięte `lu*.tmp` i `.~lock.*`.
- [ ] Wynik sprawdzony: `pdfinfo`, `pdftotext` (polskie znaki), liczba stron, podgląd (`pdftoppm -png -r 60 -f 1 -l 1`).

## Ścieżka nauki

1. Przepisy 1, 7 – konwersja do PDF i jej kontrola.
2. Przepisy 2–3, 10 – CSV i arkusze z polskimi danymi.
3. Przepisy 4, 11–12 – PDF/A, opcje eksportu, prezentacje i obrazy slajdów.
4. Przepisy 5–6, 8–9 – praca wsadowa i równoległa, zawieszenia i sprzątanie.

Zasada: LibreOffice bez okna to potężny (dokumenty, arkusze, prezentacje, PDF/A), ale kapryśny konwerter – zawsze z limitem czasu i własnym
profilem, a wynik weryfikuj osobnym narzędziem.

## 8. Licencja

LibreOffice jest open source na licencji **MPL 2.0** (Mozilla Public License) — bez ograniczeń użycia
komercyjnego, w tym konwersji dokumentów klienckich na serwerze produkcyjnym. Brak modeli AI ani danych
z osobną licencją w tym programie — samo przetwarzanie jest deterministyczne i lokalne.
