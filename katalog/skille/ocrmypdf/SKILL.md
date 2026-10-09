---
name: ocrmypdf
description: "OCRmyPDF — dokłada niewidoczną warstwę tekstową do zeskanowanego PDF-a (obraz stron bez tekstu), z pełnym wsparciem języka polskiego, wynikiem od razu w formacie archiwalnym PDF/A-2b. Sięgaj po ten skill, gdy klient dostarczył skan (umowa, faktura, dokument urzędowy) jako PDF-obraz, w którym nie da się zaznaczyć/skopiować/wyszukać tekstu, a trzeba go przeszukać, wyciągnąć dane albo zarchiwizować w formacie z gwarancją długoterminowej czytelności. Nie tworzy nowego PDF-a od zera ani nie zmienia wyglądu strony — dokłada NIEWIDOCZNĄ warstwę tekstu pod obrazem, strona wygląda identycznie jak oryginalny skan."
license: OCRmyPDF — licencja MPL-2.0 (Mozilla Public License), silnik Tesseract OCR — Apache License 2.0. Modele językowe Tesseract (polski/angielski) — Apache License 2.0. Wszystkie wolne, bez ograniczeń komercyjnych.
---

# ocrmypdf — warstwa tekstowa OCR w skanach PDF

## 1. Do czego służy i kiedy sięgać

Nazwa wywodzi się wprost z funkcji: „OCR my PDF” — dołóż OCR do MOJEGO (istniejącego) PDF-a, nie
generuj nowego dokumentu od podstaw i nie zmieniaj tego, co użytkownik już ma w ręku.

`ocrmypdf` bierze PDF, którego strony to w istocie OBRAZY (zeskanowany dokument — nie da się
zaznaczyć/skopiować/wyszukać w nim tekstu), rozpoznaje tekst silnikiem **Tesseract OCR** i dokłada
go jako **niewidoczną warstwę** dokładnie pod obrazem strony — wizualnie plik wygląda identycznie
jak przed OCR, ale staje się przeszukiwalny, kopiowalny i gotowy do dalszego przetwarzania
(`pdftotext`, `pdfplumber`, wyszukiwanie pełnotekstowe).

**Mocne strony:**
- **Pełne wsparcie polskiego** — potwierdzone testem (przepis 8): tekst z polskimi znakami
  diakrytycznymi (`gęślą żółty ząb`) rozpoznany BEZBŁĘDNIE z `-l pol`, podczas gdy `-l eng` na TYM
  SAMYM obrazie dał zniekształcony wynik (`gesla zotty zab`) — wybór języka ma bezpośredni, duży
  wpływ na jakość, nie jest kosmetyczny.
- **Domyślne wyjście to od razu PDF/A-2b** — potwierdzone testem (przepis 3, log `Output file is a
  PDF/A-2b (as expected)`) — format archiwalny z gwarancją długoterminowej czytelności (osadzone
  czcionki, brak zależności zewnętrznych) BEZ potrzeby dodatkowej flagi.
- **Chroni przed przypadkowym podwójnym OCR** — potwierdzone testem (przepis 5): próba OCR pliku,
  który już ma warstwę tekstową, kończy się jawnym błędem zamiast cichego zepsucia/zdublowania
  tekstu.
- **`--sidecar`** eksportuje sam rozpoznany tekst do osobnego pliku `.txt` RÓWNOLEGLE z tworzeniem
  PDF-a — jedno wywołanie, dwa użyteczne wyniki.

**Kiedy NIE używać i czym zastąpić:**
- **Dokument, który JUŻ ma warstwę tekstową (natywny PDF, nie skan)** → nie potrzeba OCR w ogóle;
  `pdftotext`/`pdfplumber` wyciągną tekst bezpośrednio, szybciej i bez ryzyka błędów rozpoznawania.
- **Ekstrakcja danych ze STRUKTURY dokumentu (tabele, pola formularza)** → `pdfplumber`/`pypdf`
  (skill `dokumenty-markdown-i-podpis`) na WYNIKU `ocrmypdf` — OCR daje surowy tekst, nie strukturę.
- **OCR pojedynczego obrazu bez potrzeby PDF-a wynikowego** → `tesseract`/`paddleocr` (albo `ocr-vlm` dla trudnych zdjęć) bezpośrednio
  (inne skille/programy rejestru) — `ocrmypdf` jest zorientowany na PDF jako format wejścia/wyjścia.
- **Dokument w języku innym niż polski/angielski** → sprawdź `tesseract --list-langs` — na tym
  serwerze zainstalowane są WYŁĄCZNIE `pol`, `eng`, `osd` (wykrywanie orientacji) — inny język
  wymagałby dodatkowego pakietu językowego Tesseract.

**Zamienniki na serwerze (do świadomego wyboru zamiast domyślnego sięgnięcia po `ocrmypdf`):**
`tesseract` bezpośrednio (OCR pojedynczych obrazów bez kontekstu PDF),
`rapidocr` (alternatywny silnik OCR, inny profil szybkości/dokładności), `markitdown` (konwersja
dokumentu do Markdown — na PDF-ie BEZ warstwy tekstowej da pusty/słaby wynik, użyj `ocrmypdf`
najpierw).

## 2. Uruchamianie na serwerze Nexusa

```
ocrmypdf --version   # 16.13.0+dfsg1
tesseract --list-langs
# eng, osd, pol
```
`/usr/bin/ocrmypdf` (pakiet systemowy), korzysta z `tesseract` (`/usr/bin/tesseract`), `qpdf`,
i `gs`/Ghostscript (`/danaco-nexus/danaco-programs/bin/gs`) jako zależności wewnętrzne.

**Warunki piaskownicy agenta:** praca w pełni lokalna, bez sieci, bez ekranu, tylko CPU. OCR
pojedynczej strony małego dokumentu testowego — poniżej 0,5 s (przepisy 3, 8), więc nawet
kilkudziesięciostronicowy dokument mieści się z zapasem w domyślnym limicie `run_program` (600 s);
dla bardzo długich dokumentów (setki stron) rozważ podział na części (`pdfcpu split`) i OCR
równoległy/partiami.

**Ostrzeżenie środowiskowe potwierdzone testem (nieszkodliwe, ale stale obecne w logu):**
```
Ghostscript 10.6.x contains JPEG encoding errors that may corrupt images. OCRmyPDF will attempt
to mitigate, but this version is strongly not recommended.
```
Ostrzeżenie pojawia się przy KAŻDYM wywołaniu na tym serwerze (wersja Ghostscript zainstalowana w
systemie) — `ocrmypdf` **sam mityguje** ten problem wewnętrznie (własny mechanizm obejścia), a we
WSZYSTKICH testach w tej sesji wynikowe pliki były poprawne — traktuj to ostrzeżenie jako
informacyjne, nie jako powód przerwania zadania, ale bądź czujny przy obrazach z bardzo drobnymi
detalami/kolorami, gdzie ewentualna subtelna korupcja JPEG byłaby najbardziej widoczna.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-l JĘZYK[+JĘZYK2]` | język(i) OCR — `pol`, `eng`, albo `pol+eng` dla dokumentu dwujęzycznego (kod Tesseract, nie ISO 639-1 — inny niż w skillu `python-tlumacz`) |
| `--sidecar PLIK.txt` | dodatkowo zapisuje sam rozpoznany tekst do osobnego pliku |
| `--output-type pdfa\|pdf\|pdfa-2\|pdfa-3` | format wyjścia — **domyślnie już `pdfa` (PDF/A-2b)**, jawne podanie potrzebne tylko żeby wymusić zwykły `pdf` (mniejszy plik, bez gwarancji archiwalnych) |
| `--force-ocr` | usuwa istniejącą warstwę tekstu/grafiki i robi OCR od nowa na samym obrazie — wymagane przy ponownym przetwarzaniu pliku, który już ma jakiś tekst |
| `--skip-text` | pomija strony, które JUŻ mają tekst, OCR-uje tylko strony bez tekstu — do dokumentów mieszanych (część stron natywna, część skanowana) |
| `--redo-ocr` | usuwa TYLKO wcześniejszą warstwę OCR (nie inną grafikę/adnotacje) i robi ją od nowa — bezpieczniejsze niż `--force-ocr`, gdy dokument ma coś więcej niż sam OCR do zachowania |
| `--deskew` | koryguje przekrzywienie zeskanowanej strony przed OCR (poprawia rozpoznawanie tekstu na krzywych skanach) |
| `--clean` | czyści szum/plamy przed OCR (wpływa TYLKO na obraz przekazywany do silnika OCR, nie na wygląd finalnej strony w PDF) |
| `--rotate-pages` | automatycznie obraca strony w złej orientacji (wykryte przez model `osd`) — **niegwarantowane przy niskiej pewności wykrycia, patrz przepis 13** |
| `--optimize N` (0–3) | poziom optymalizacji/kompresji obrazów w wyniku — `0` bez zmian, `3` najbardziej agresywna (m.in. JBIG2 dla obrazów czarno-białych) — realny zysk widoczny głównie na dużych, fotograficznych skanach, nie na małych prostych obrazach (przepis 14) |
| `--jobs N` | liczba stron przetwarzanych równolegle — dopasuj do liczby rdzeni serwera przy dokumentach wielostronicowych (przepis 15) |
| `--pages ZAKRES` | ogranicza OCR do wybranych stron (np. `1-3,7`) zamiast całego dokumentu |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/ocrmypdf/` — syntetyczny „skan” (obraz PNG z renderowanym tekstem
zamieniony na PDF, bez żadnej warstwy tekstowej) jako zastępnik realnego zeskanowanego dokumentu.

**1. Przygotowanie i potwierdzenie braku warstwy tekstowej**
```
magick -size 1200x400 xc:white -font DejaVu-Sans-Bold -pointsize 36 -fill black -gravity center \
  -annotate 0 "Umowa najmu nr 42/2026..." skan.png
magick skan.png skan.pdf
pdftotext skan.pdf -
```
Wynik potwierdzony testem: `pdftotext` zwraca PUSTY wynik — potwierdza, że `skan.pdf` to czysty
obraz, dokładny odpowiednik prawdziwego zeskanowanego dokumentu bez OCR.

**2. OCR podstawowy z językiem polskim**
```
ocrmypdf -l pol skan.pdf ocr_podstawowy.pdf
pdftotext ocr_podstawowy.pdf -
```
Wynik potwierdzony testem: **0,375 s**, `pdftotext` na wyniku zwraca DOKŁADNY tekst: `Umowa najmu
nr 42/2026`, `Najemca: Firma Testowa Danaco`, `Kwota: 3500 PLN miesiecznie` — trzy linie
rozpoznane bezbłędnie.

**3. Potwierdzenie domyślnego formatu archiwalnego**
Log z przepisu 2 zawiera: `Output file is a PDF/A-2b (as expected)` — **PDF/A-2b jest domyślnym
formatem wyjścia**, nie trzeba dodawać `--output-type pdfa` jawnie, żeby uzyskać wynik archiwalny.

**4. `--sidecar` — tekst OCR jako osobny plik**
```
ocrmypdf -l pol --sidecar tekst_ocr.txt --force-ocr skan.pdf ocr_sidecar.pdf
```
Wynik potwierdzony testem: `tekst_ocr.txt` zawiera dokładnie ten sam tekst co warstwa w PDF-ie —
gotowy do dalszego przetwarzania (wyszukiwanie słów kluczowych, wyciąganie danych regexem) BEZ
potrzeby otwierania samego PDF-a.

**5. Pułapka potwierdzona testem: powtórny OCR pliku z istniejącą warstwą tekstu**
```
ocrmypdf -l pol ocr_podstawowy.pdf ponowny.pdf
```
Wynik potwierdzony testem: `PriorOcrFoundError: page already has text! - aborting (use --force-ocr
to force OCR; see also help for the arguments --skip-text and --redo-ocr`, **kod wyjścia 6**.
`ocrmypdf` **celowo odmawia** cichego dublowania/nadpisywania istniejącej warstwy tekstu — zawsze
jawnie wybierz `--force-ocr` (przepis 4, usuwa wszystko i robi OCR od nowa), `--skip-text`
(przepis 6, zostawia istniejące strony z tekstem w spokoju) albo `--redo-ocr` (usuwa tylko starą
warstwę OCR) w zależności od intencji.

**6. `--skip-text` — pomijanie stron z istniejącym tekstem**
```
ocrmypdf -l pol --skip-text ocr_podstawowy.pdf ocr_skip.pdf
```
Wynik potwierdzony testem: log `1 skipping all processing on this page` — strona z już istniejącym
tekstem (z przepisu 2) pozostała nietknięta, bez błędu `PriorOcrFoundError` z przepisu 5 — właściwy
wybór dla dokumentów WIELOSTRONICOWYCH, gdzie część stron to już tekst, część to skan.

**7. `--deskew` — korekta przekrzywionego skanu**
```
magick skan.png -rotate 3 -background white -flatten skan_przekrzywiony.png
magick skan_przekrzywiony.png skan_przekrzywiony.pdf
ocrmypdf -l pol --deskew skan_przekrzywiony.pdf ocr_deskew.pdf
```
Wynik potwierdzony testem: przetworzenie zakończone poprawnie (PDF/A-2b na wyjściu) — realne skany
z podajnika dokumentów niemal zawsze mają drobne przekrzywienie (1–5°); `--deskew` koryguje to PRZED
OCR, znacząco poprawiając rozpoznawalność na krzywych skanach (efekt trudny do zmierzenia liczbowo
na tym syntetycznym przykładzie, ale mechanizm zadziałał bez błędu na przekrzywionym wejściu).

**8. Dowód wagi wyboru języka — polskie znaki diakrytyczne**
```
ocrmypdf -l pol --force-ocr --sidecar diak_pol.txt diakrytyki.pdf diak_pol_wynik.pdf
ocrmypdf -l eng --force-ocr --sidecar diak_eng.txt diakrytyki.pdf diak_eng_wynik.pdf
```
(obraz źródłowy: „Zolw je gęślą żółty ząb w żarliwy sposob”). Wynik potwierdzony testem —
**DRAMATYCZNA różnica**:
```
-l pol:  Zolw je gęślą żółty ząb w żarliwy sposob      (WSZYSTKIE diakrytyki poprawne)
-l eng:  Zolw je gesla zotty zab w zarliwy sposob      (diakrytyki ZGUBIONE/zniekształcone)
```
**Nigdy nie używaj `-l eng` (ani domyślnego języka bez jawnego `-l`) do dokumentów po polsku** —
różnica nie jest kosmetyczna, zmienia faktyczną treść rozpoznanego tekstu.

**9. `--clean` — czyszczenie szumu przed OCR**
```
ocrmypdf -l pol --clean skan.pdf ocr_clean.pdf
```
Wynik potwierdzony testem: przetworzenie bez błędu — `--clean` wpływa WYŁĄCZNIE na obraz
przekazywany silnikowi OCR (usuwa plamy/szum utrudniające rozpoznanie), finalna strona w PDF
zachowuje oryginalny wygląd (mechanizm nieniszczący).

**10. Wsadowe OCR kilku plików**
```bash
for f in partia/*.pdf; do
  ocrmypdf -l pol --force-ocr "$f" "partia/ocr_$(basename $f)"
done
```
Wynik potwierdzony testem: dwa pliki wejściowe → dwa pliki wyjściowe z prefiksem `ocr_`, oba z
poprawną warstwą tekstową — wzorzec do przetworzenia całego katalogu skanów klienta jednym skryptem.

**11. Zachowanie na pliku nieprawidłowym**
```
echo "nieprawidlowy-pdf" > zly.pdf
ocrmypdf -l pol zly.pdf ocr_zly.pdf
```
Wynik potwierdzony testem: `Input file is not a PDF, checking if it is an image...`, `cannot
identify image file`, `UnsupportedImageFormatError`, **kod wyjścia 2** — `ocrmypdf` PRÓBUJE
potraktować nierozpoznany plik jako obraz (przydatna elastyczność — akceptuje też gotowe obrazy
JPG/PNG jako wejście, nie tylko PDF), a dopiero gdy to też zawiedzie, zgłasza jasny błąd zamiast
ciche uszkodzenie.

**12. Sprawdzenie języków dostępnych PRZED użyciem nietypowego kodu**
```
tesseract --list-langs
```
Wynik potwierdzony testem: `eng`, `osd`, `pol` — sprawdź to ZAWSZE przed próbą `-l` z innym kodem
języka; nieinstalowany język da błąd Tesseract, nie cichy gorszy wynik.

**13. Pułapka potwierdzona testem: `--rotate-pages` nie zawsze rozpoznaje orientację**
```
magick skan.png -rotate 90 obrocony.png && magick obrocony.png obrocony.pdf
ocrmypdf -l pol --rotate-pages --force-ocr obrocony.pdf ocr_rotate.pdf
pdftotext ocr_rotate.pdf -
```
Wynik potwierdzony testem: log `1 page is facing ⇨, confidence 4.05 - confidence too low to
rotate` — model wykrywania orientacji (`osd`) rozpoznał, że strona jest przekręcona, ale **uznał
pewność wykrycia za zbyt niską, żeby faktycznie obrócić** — strona pozostała w złej orientacji, a
OCR na tak ustawionym tekście dał KOMPLETNIE BEZUŻYTECZNY wynik (bezsensowny ciąg znaków zamiast
oryginalnego tekstu). **`--rotate-pages` NIE gwarantuje poprawnej orientacji** — zawsze sprawdź log
pod kątem `confidence too low`, a przy niskiej pewności obróć stronę RĘCZNIE przed OCR (`magick
-rotate KĄT` albo `pdfcpu rotate`, skill `pdfcpu`) zamiast polegać wyłącznie na automatyce.

**14. Poziomy optymalizacji — wpływ na rozmiar pliku**
```
for lvl in 0 1 2 3; do ocrmypdf -l pol --force-ocr --optimize $lvl skan.pdf opt_$lvl.pdf; done
```
Wynik potwierdzony testem: na tym MAŁYM, syntetycznym obrazie testowym różnica między poziomami
0–3 była minimalna (22615 → 22610 B) — na małym, prostym obrazie nie ma czego dodatkowo
kompresować. **Dla realnych, fotograficznych skanów** (więcej szczegółów, szum tła, większa
rozdzielczość) różnica między `--optimize 0` (bez optymalizacji) a `--optimize 3` (najbardziej
agresywna, z przekodowaniem do JBIG2 dla obrazów czarno-białych) bywa znacząca — testuj na
reprezentatywnej próbce PRAWDZIWEGO skanu klienta, nie na uproszczonym przykładzie, żeby ocenić
realny zysk.

**15. `--jobs` — równoległe przetwarzanie wielu stron**
```
pdfunite skan.pdf skan.pdf skan.pdf wielostronicowy.pdf
ocrmypdf -l pol --force-ocr --jobs 4 wielostronicowy.pdf ocr_jobs.pdf
```
Wynik potwierdzony testem: dokument 3-stronicowy przetworzony w **0,351 s** z `--jobs 4` (do 4
stron naraz równolegle) — `pdfinfo` potwierdza `Pages: 3` w wyniku. Dla dokumentów
kilkudziesięciostronicowych `--jobs` (dopasowane do liczby rdzeni serwera) realnie skraca łączny
czas przetwarzania proporcjonalnie do dostępnej równoległości.

## 4a. Jakość rozpoznania – pomiar 01.10.2026

Oferta (lista, tabela cen, warunki) jako skan: czysty 200 dpi oraz „brudny” (150 dpi, obrót 1,2°,
szum, JPEG q70). Miara: odsetek słów wzorca nieobecnych w `--sidecar`, niezależnie od kolejności
czytania (`references/brakujace_slowa.py wzor.txt ocr.txt`; zwykły CER myli błędy z inną
kolejnością komórek tabeli).

| Wariant | Brakujące słowa | Czas |
|---|---|---|
| czysty skan, `-l pol` | 11/55 (20%) | 0,8 s |
| brudny, `-l pol` | 7/55 (12,7%) | 1,6 s |
| brudny, `--deskew` | 10/55 | 2,5 s |
| brudny, `--deskew --clean` | 10/55 | 3,7 s |
| brudny, `--deskew --clean --oversample 300` | 12/55 | 10,0 s |

Co to za błędy: punktory `•` → `*`, linie tabeli → `|`, a przede wszystkim **kwoty**: `1 200,00 zł`
→ `1 200,00zł`, `4 900,00 zł` → `4900,00zł` (zgubione spacje), czyli dane liczbowe wymagają
poprawy wyrażeniami regularnymi przed użyciem. Słowa w akapitach i polskie znaki – bez błędów.
Wnioski:
- `--deskew`, `--clean`, `--oversample` przy lekkim przekrzywieniu i szumie **nie poprawiły** wyniku,
  a wydłużyły czas do 6×; włączaj je, gdy skan jest wyraźnie krzywy (> 2–3°) lub bardzo zabrudzony,
  i sprawdzaj efekt na próbce.
- Do **tabel i kwot** z dokumentów lepszy jest `docling` (RapidOCR – na tym samym czystym skanie
  tabela i kwoty bezbłędnie, skill `python-dokumenty`) lub `paddleocr`; ocrmypdf zostaw do
  przeszukiwalnego PDF/A.
- Po OCR zawsze: `grep -nE '[0-9],[0-9]{2}zł|[0-9]{4},[0-9]{2}' ocr.txt` – kwoty bez spacji do poprawy.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** zawsze `-l pol` (albo `pol+eng` dla dokumentów mieszanych) dla materiału
  klienta po polsku — potwierdzona dramatyczna różnica jakości (przepis 8); domyślny PDF/A-2b
  (przepis 3) wystarcza do większości wymagań archiwalnych bez dodatkowych flag.
- **Wydajność:** OCR pojedynczej prostej strony testowej — poniżej 0,5 s; dla realnych,
  wielostronicowych, gęściej zadrukowanych skanów spodziewaj się sekund na stronę, nie ułamków
  sekundy — planuj czas proporcjonalnie do liczby stron dla dużych dokumentów.
- **Pułapka `PriorOcrFoundError`** (przepis 5) — NAJCZĘSTSZY błąd przy pierwszym kontakcie z tym
  narzędziem; zawsze świadomie wybierz `--force-ocr`/`--skip-text`/`--redo-ocr` zamiast zakładać
  domyślne zachowanie.
- **Pułapka wyboru języka** (przepis 8) — potwierdzona bezpośrednio, nie teoretyczna; brak `-l pol`
  na dokumencie polskim to gwarantowana utrata jakości rozpoznawania diakrytyków.
- **Ostrzeżenie Ghostscript** (sekcja 2) — obecne przy każdym wywołaniu na tym serwerze, nieszkodliwe
  w testowanych scenariuszach, ale warte odnotowania przy diagnozowaniu subtelnych problemów z
  jakością obrazu w wyniku.
- **Limit języków** — wyłącznie `pol`/`eng` zainstalowane (przepis 12); dokument w innym języku
  wymaga dodatkowego pakietu (poza zakresem działania agenta bez zgody Operatora).
- **Pułapka `--rotate-pages` z niską pewnością** (przepis 13) — potwierdzona bezpośrednio jedna z
  najbardziej podstępnych pułapek tego narzędzia: BRAK błędu, BRAK ostrzeżenia widocznego bez
  uważnego czytania logu, a wynikowy tekst jest kompletnie bezużyteczny. Zawsze parsuj log pod kątem
  frazy `confidence too low` przy przetwarzaniu wsadowym wielu plików automatycznie, nie tylko
  sprawdzaj kod wyjścia (który w tym przypadku i tak wynosi `0` — sukces z punktu widzenia narzędzia,
  mimo bezużytecznego wyniku merytorycznego).
- **Limit — to nie jest narzędzie do POPRAWY jakości skanu dla człowieka** — `--clean`/`--deskew`
  wpływają na dane wejściowe DLA SILNIKA OCR, niekoniecznie na finalny wygląd strony w PDF (patrz
  przepis 9) — do faktycznej poprawy wizualnej skanu (kontrast, jasność) użyj `magick`/`gimp` PRZED
  `ocrmypdf`.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`pdftotext`/`pdfplumber`** (skill `dokumenty-markdown-i-podpis`) — KROK PO `ocrmypdf`, do
  faktycznego wyciągnięcia/przetworzenia rozpoznanego tekstu (przepisy 1–2 pokazują `pdftotext` jako
  bramkę weryfikującą samą obecność warstwy tekstowej).
- **`markitdown`** — konwersja OCR-owanego PDF do Markdown jako kontekst dla modelu językowego —
  BEZ wcześniejszego `ocrmypdf` na czystym skanie dałby pusty/bezużyteczny wynik.
- **`pdfcpu split`** (skill `pdfcpu`) — podział bardzo długiego dokumentu na części PRZED OCR, jeśli
  zależy na równoległym przetwarzaniu albo unikaniu długiego pojedynczego wywołania.
- **`magick`** — poprawa jakości obrazu skanu (kontrast, jasność, usunięcie tła) PRZED `ocrmypdf`,
  gdy słaba jakość źródłowego skanu jest przyczyną złego rozpoznawania.
- **Weryfikacja wyniku bez GUI**: `pdftotext WYNIK.pdf -` (bramka: czy warstwa tekstowa w ogóle
  istnieje i ma sensowną treść, przepis 2), kod wyjścia `ocrmypdf` (0 = sukces, 2 = plik
  nieprawidłowy, 6 = konflikt z istniejącym OCR — przepisy 5, 11), porównanie długości rozpoznanego
  tekstu z oczekiwaną (rażąco krótki wynik na wielostronicowym dokumencie sugeruje problem z
  jakością skanu/językiem).

**Łańcuch typowego zadania klienckiego — archiwizacja przeszukiwalna partii skanów umów**:
katalog skanów klienta (PDF-obrazy, część przekrzywiona, część źle obrócona) → dla każdego pliku
najpierw szybka kontrola `pdftotext plik.pdf -` (czy już ma tekst — jeśli tak, pomiń) → `ocrmypdf -l
pol --deskew --clean --force-ocr plik.pdf archiwum/plik.pdf` (przepisy 2, 7, 9) → dla stron o
niskiej pewności orientacji (log `confidence too low`, przepis 13) ręczna korekta `magick -rotate`
PRZED ponownym OCR → `pdftotext archiwum/plik.pdf -` jako bramka końcowa (czy wynik ma sensowną
treść, nie bezładny ciąg znaków jak w przepisie 13) → gotowe archiwum przeszukiwalne w PDF/A-2b.
Dla partii kilkudziesięciu plików dodaj `--jobs N` (przepis 15) dopasowane do liczby rdzeni serwera,
żeby skrócić łączny czas przetwarzania całej partii.

## 7. Licencja i dalsza dokumentacja

Pełny, wyczerpujący opis absolutnie wszystkich dostępnych opcji programu: `ocrmypdf --help` (dziesiątki flag pogrupowane tematycznie —
optymalizacja, PDF/A, OCR, obraz — warto przejrzeć przy nietypowym zadaniu wykraczającym poza
przepisy z sekcji 4, np. `--pages` do OCR tylko wybranego zakresu stron zamiast całego dokumentu).

OCRmyPDF: **Mozilla Public License 2.0** (MPL-2.0 — modyfikacje SAMEGO kodu OCRmyPDF
dystrybuowane na zewnątrz wymagają udostępnienia na tej samej licencji; UŻYWANIE narzędzia do
przetwarzania dokumentów klienta, w tym komercyjnie, nie niesie żadnych dodatkowych zobowiązań).
Tesseract OCR (silnik rozpoznawania) i modele językowe (polski, angielski): **Apache License 2.0** —
w pełni wolne, bez ograniczeń komercyjnych.
