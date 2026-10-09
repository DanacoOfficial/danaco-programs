---
name: tesseract-dane
description: "Modele językowe (.traineddata) silnika OCR Tesseract na serwerze — tylko polski (pol), angielski (eng) i orientacja strony (osd), wariant fast (sam LSTM, bez silnika legacy). To zasób danych, nie program. Sięgaj po ten skill, gdy trzeba ustalić, jakie języki OCR są dostępne, zdiagnozować „Error opening data file”, niedziałające --oem 0 albo brak polskich ogonków w wyniku, podpiąć własny katalog tessdata (--tessdata-dir, TESSDATA_PREFIX) lub użyć białej listy znaków, słownika użytkownika i konfiguracji hocr/tsv/digits. Samo OCR opisuje skill tesseract, przeszukiwalne PDF — ocrmypdf."
---

# tesseract-dane — modele językowe silnika OCR Tesseract

## 1. Do czego to jest i kiedy po to sięgać

To nie jest polecenie do uruchomienia, tylko katalog plików danych (`.traineddata`), z których korzysta
program `tesseract` (rozpoznawanie tekstu z obrazu/skanu) oraz wszystko, co go wywołuje pod spodem —
przede wszystkim `ocrmypdf`. Pozycja jest wydzielona w rejestrze programów serwera
(pozycja `tesseract-dane` w katalogu programów), bo dane
mają własne pochodzenie, wersję, licencję i ograniczenia niezależne od wersji samego silnika. Silnik
jest w wersji 5.5.0, a dane — z roku 2017 (Tesseract 4.00 alpha); to rozróżnienie wyjaśnia kilka
nieoczywistych zachowań opisanych niżej.

Sięgaj po ten skill, gdy:
- trzeba odpowiedzieć „czy na serwerze da się zrobić OCR po niemiecku/ukraińsku/…” — odpowiedź: nie
  tym silnikiem bez dodatkowych danych (sekcja 3 i 7);
- OCR kończy się komunikatem `Error opening data file …/XXX.traineddata`;
- `--oem 0` (silnik legacy) zwraca `components are not present`;
- polskie litery z ogonkami wychodzą jako „a”, „e”, „z” albo „é” — prawie zawsze brakuje `-l pol`;
- trzeba ograniczyć rozpoznawane znaki (numery faktur, kwoty, NIP), dodać słownik nazw własnych
  albo wybrać format wyjścia przez gotowy plik konfiguracyjny (`hocr`, `tsv`, `alto`, `pdf`, `digits`);
- chcesz podpiąć własny, dodatkowy model (np. `tessdata_best`) tylko dla jednego zadania, bez
  ruszania katalogu systemowego.

### Kiedy NIE sięgać (i co wybrać zamiast tego)

| Potrzeba | Lepsze narzędzie na serwerze | Dlaczego |
|---|---|---|
| Sam OCR obrazu: tryby `--psm`, obróbka, formaty wyjścia | skill `tesseract` | Ten skill opisuje tylko dane i to, jak silnik je znajduje. |
| Przeszukiwalny PDF ze skanu (PDF/A) | `ocrmypdf` (`/usr/bin/ocrmypdf`, 16.13.0) | Sam dzieli strony, prostuje, składa warstwę tekstową. |
| Pismo odręczne, formularze z dopiskami | `ocr-vlm` (`/danaco-nexus/danaco-programs/bin/ocr-vlm`) | Model wizyjno-językowy; Tesseract nie czyta pisma odręcznego. |
| Tabele, wydruki list, układ strony | `paddleocr` (pp_structurev3), `docling` | Rozpoznają strukturę, nie tylko wiersze tekstu. |
| Trudne zdjęcia, tekst na tle, wiele języków | `rapidocr`, `paddleocr` | Nowsze sieci, lepiej znoszą perspektywę i szum; w próbie 02.10.2026 te same znaki co Tesseract poza „Źdźbło” → „Żdźbło”. `easyocr` (polecenie) wycofany — rozbijał wiersze i gubił ogonki. |
| Stare druki i rękopisy | `kraken` (7.1.1) | Własne modele HTR; do współczesnego polskiego druku — nie. |
| Odręczny wiersz | `ocr-vlm` | `trocr` wycofany 02.10.2026: bez polskich znaków, zmyślał słowa; `ocr-vlm` przeczytał „Proszę o zwrot kosztów podróży” bezbłędnie (12 s, 6 GB). Krój „odręczny” (np. Caveat) Tesseract czyta dobrze — prawdziwe pismo nie. |

## 2. Instalacja i ścieżki na serwerze

Dane są zainstalowane pakietami systemowymi (sprawdzone `dpkg -l | grep tesseract`):

| Pakiet | Wersja | Zawartość |
|---|---|---|
| `tesseract-ocr` | 5.5.0-1build1 | program `/usr/bin/tesseract`, `pdf.ttf`, `configs/`, `tessconfigs/` |
| `libtesseract5` | 5.5.0-1build1 | biblioteka (używają jej też wiązania Pythona) |
| `tesseract-ocr-pol` | 1:4.1.0-2build1 | `pol.traineddata` |
| `tesseract-ocr-eng` | 1:4.1.0-2build1 | `eng.traineddata` |
| `tesseract-ocr-osd` | 1:4.1.0-2build1 | `osd.traineddata` |

Katalog danych: **`/usr/share/tesseract-ocr/5/tessdata/`** (właściciel `root`, tylko do odczytu dla kont).

| Plik / katalog | Rozmiar | Co to jest |
|---|---|---|
| `pol.traineddata` | 4 765 518 B (4,7 MB) | Polski: sieć LSTM + słowniki (dawg) słów, liczb i interpunkcji. |
| `eng.traineddata` | 4 113 088 B (4,1 MB) | Angielski, ta sama budowa. |
| `osd.traineddata` | 10 562 727 B (10,6 MB) | Orientation and Script Detection — model legacy do wykrywania obrotu strony i pisma; nie służy do transkrypcji. |
| `pdf.ttf` | 572 B | Niewidoczny font zastępczy warstwy tekstowej w wyjściu `pdf`. |
| `configs/` | 26 plików | Gotowe zestawy zmiennych: `txt`, `hocr`, `pdf`, `tsv`, `alto`, `digits`, `quiet`, `lstmbox`, `makebox`, … |
| `tessconfigs/` | 6 plików | Konfiguracje historyczne (`batch`, `nobatch`, `segdemo`…), praktycznie nieużywane. |

Narzędzia pakietu do pracy z samymi danymi (wszystkie w `/usr/bin`): `combine_tessdata` (rozkład i
składanie pliku `.traineddata`), `lstmtraining`, `text2image` (douczanie i generowanie danych
treningowych). Nie ma nakładki w `/danaco-nexus/danaco-programs/bin` — `tesseract` jest wywoływany bezpośrednio z
`/usr/bin` i sam znajduje katalog danych; **zmienna `TESSDATA_PREFIX` nie jest ustawiona i nie jest
potrzebna** (potwierdza to wpis rejestru: „tesseract znajduje je sam, bez TESSDATA_PREFIX”).

Szybki sprawdzian stanu:
```bash
. /danaco-nexus/danaco-programs/katalog/sciezki.sh
tesseract --version | head -1          # tesseract 5.5.0
tesseract --list-langs                 # List of available languages in "/usr/share/tesseract-ocr/5/tessdata/" (3): eng osd pol
test -f /usr/share/tesseract-ocr/5/tessdata/pol.traineddata && echo OK   # próba z rejestru
```

## 3. Najważniejsze fakty o tych danych

### 3.1. Dostępne są TYLKO trzy „języki”, z czego do tekstu — dwa
`tesseract --list-langs` zwraca `eng`, `osd`, `pol`. OCR tekstu działa więc wyłącznie po polsku i
angielsku; `osd` służy tylko do orientacji strony. Próba innego języka (sprawdzone na serwerze):
```
$ tesseract skan.png - -l deu
Error opening data file /usr/share/tesseract-ocr/5/tessdata/deu.traineddata
Please make sure the TESSDATA_PREFIX environment variable is set to your "tessdata" directory.
Failed loading language 'deu'
Tesseract couldn't load any languages!
Could not initialize tesseract.
```
Kod wyjścia to 1. Podpowiedź o `TESSDATA_PREFIX` jest myląca: zmienna jest w porządku, po prostu nie
ma pliku `deu.traineddata`. Uwaga na kody: Tesseract używa trzyliterowych kodów ISO 639-2 (`pol`,
`eng`, `deu`, `ukr`), nie dwuliterowych (`pl`, `de`) — `-l pl` też da ten sam błąd.

### 3.2. To wariant „fast”: tylko sieć LSTM, bez silnika legacy
Rozkład pliku poleceniem `combine_tessdata -d` (sprawdzone):
```
Version:4.00.00alpha:pol:synth20170629:[1,36,0,1Ct3,3,16Mp3,3Lfys64Lfx96Lrx96Lfx128O1c1]
17:lstm:size=300918
18:lstm-punc-dawg   19:lstm-word-dawg:size=4452754   20:lstm-number-dawg
21:lstm-unicharset  22:lstm-recoder  23:version
```
Wnioski:
- plik zawiera wyłącznie składniki LSTM (numery 17–23); brak `inttemp`, `pffmtable`, `normproto`
  silnika klasycznego. Dlatego `tesseract … --oem 0` kończy się błędem
  `Error: Tesseract (legacy) engine requested, but components are not present in …/pol.traineddata!!`.
  Używaj domyślnego `--oem 1`/`--oem 3` (w praktyce zawsze LSTM);
- sama sieć ma ~300 KB, a większość rozmiaru pliku (4,4 MB) to słownik słów polskich. To cecha
  zestawu **`tessdata_fast`** (sieci całkowitoliczbowe, szybkie), z którego budowane są pakiety
  dystrybucji. Pełny `tessdata` ma dodatkowo silnik legacy (~15 MB na język), a `tessdata_best` —
  dokładniejsze sieci zmiennoprzecinkowe (kilkanaście MB);
- `osd.traineddata` jest odwrotnie: to model legacy („Version: Pre-4.0.0”, składniki `inttemp`,
  `normproto`). Działa, bo OSD zawsze korzysta z klasycznego mechanizmu.

Praktycznie: dla czystych skanów i zrzutów ekranu dokładność jest bardzo dobra (w teście na
wygenerowanym obrazie „Zażółć gęślą jaźń 2026” zostało rozpoznane bezbłędnie w 0,06 s). Na trudnych
skanach zyski daje najpierw obróbka obrazu, potem inny silnik (sekcja 1), a dopiero na końcu model
`best` (sekcja 7).

### 3.3. `-l pol` jest obowiązkowe dla polskiego tekstu
Domyślnym językiem jest `eng`. Ten sam obraz rozpoznany bez `-l pol` (sprawdzone):
```
-l eng:  Zazoté gesla jazn 2026
-l pol:  Zażółć gęślą jaźń 2026
```
Model angielski nie zna liter z ogonkami, więc zamienia je na najbliższe znane. Brak ogonków w
wyniku to niemal zawsze pominięte `-l pol`, a nie wada skanu.

### 3.4. Łączenie języków
`-l pol+eng` ładuje oba modele; silnik wybiera lepsze dopasowanie wiersz po wierszu. Kolejność ma
znaczenie — pierwszy język jest główny. Dla polskich dokumentów z angielskimi wtrąceniami używaj
`pol+eng`; dla czysto polskich sam `pol` jest szybszy i rzadziej „angielszczy” słowa.

## 4. Pliki tymczasowe i pamięć podręczna

Tesseract nie tworzy własnego cache ani plików ukrytych w `~`; zapisuje tylko to, co wskażesz jako
wyjście. Zasady serwera:
- robocze obrazy (przycięte, zbinaryzowane, strony PDF zamienione na PNG) trzymaj w
  `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (sprzątane po 2 dniach bezczynności), np.
  `mkdir -p "$TMPDIR/ocr-faktury"`; nigdy w `~` (konto nie może tam zakładać plików — `Permission
  denied`) ani w katalogu projektu, jeśli to nie są wyniki;
- sesje uruchomione przez stary serwer aplikacji Claude mogą mieć `TMPDIR=~/tmp` — to też jest w
  porządku, ale wynik trwały i tak przenieś do katalogu projektu;
- własny katalog danych (sekcja 7) trzymaj w `$TMPDIR` dla jednorazowej próby albo w katalogu
  projektu, jeśli ma przetrwać. `ocrmypdf` sam tworzy swoje pliki pośrednie w `$TMPDIR`.

## 5. Przegląd opcji związanych z danymi

| Opcja / zmienna | Działanie | Uwagi z serwera |
|---|---|---|
| `-l pol`, `-l eng`, `-l pol+eng` | wybór modelu | domyślnie `eng` |
| `--list-langs` | lista modeli w bieżącym katalogu danych | z `--tessdata-dir` pokazuje inny katalog |
| `--tessdata-dir KATALOG` | katalog danych dla jednego wywołania | ma pierwszeństwo przed `TESSDATA_PREFIX` |
| `TESSDATA_PREFIX=KATALOG` | to samo przez zmienną środowiskową | w Tesseract 5 wskazuje sam katalog `tessdata` |
| `--oem 1` / `--oem 3` | silnik LSTM / domyślny | na tych danych oba = LSTM |
| `--oem 0`, `--oem 2` | legacy / legacy+LSTM | **nie działają** — brak składników legacy |
| `--psm 0` | tylko orientacja i pismo (używa `osd`) | nie rozpoznaje tekstu |
| `--psm 1` | automatyczna segmentacja z OSD | wymaga `osd.traineddata` — jest |
| `--user-words PLIK` | dodatkowe słowa (po jednym w wierszu) | wspiera słownik przy nazwach własnych |
| `--user-patterns PLIK` | wzorce (np. `\d\d-\d\d\d`) | tylko podpowiedź dla słownika; do twardego ograniczenia znaków służy biała lista |
| `-c tessedit_char_whitelist=…` | tylko wskazane znaki | działa z LSTM od 4.1 (sprawdzone) |
| `-c tessedit_char_blacklist=…` | wykluczone znaki | |
| `-c load_system_dawg=0` | wyłącza słownik słów języka | przy kodach, numerach seryjnych |
| `-c preserve_interword_spaces=1` | zachowuje wielokrotne spacje | przy tabelach tekstowych |
| `--dpi N` | rozdzielczość, gdy brak jej w obrazie | usuwa ostrzeżenie „Invalid resolution 0 dpi” |
| `--print-parameters` | wypisuje wszystkie zmienne z opisami | ~600 zmiennych, filtruj `grep` |
| `OMP_THREAD_LIMIT=1` | jeden wątek na proces | przy wsadach równoległych |

Pliki w `configs/` dopisuje się na końcu polecenia, po nazwie wyjścia (sprawdzone ich treści):

| Konfiguracja | Zawartość | Efekt |
|---|---|---|
| `txt` | `tessedit_create_txt 1` | wynik `.txt` (domyślny) |
| `hocr` | `tessedit_create_hocr 1`, `hocr_font_info 0` | `.hocr` z pozycjami słów |
| `pdf` | `tessedit_create_pdf 1` | PDF z niewidoczną warstwą tekstu |
| `tsv` | `tessedit_create_tsv 1` | tabela: poziom, pozycja, pewność `conf`, tekst |
| `alto` | `tessedit_create_alto 1` | XML ALTO (biblioteki cyfrowe) |
| `digits` | `tessedit_char_whitelist 0123456789-.` | tylko cyfry, minus i kropka |
| `quiet` | `debug_file /dev/null` | wycisza komunikaty diagnostyczne |
| `lstmbox`, `makebox`, `wordstrbox` | pliki `.box` | tylko do douczania modeli |

Kilka konfiguracji naraz: `tesseract skan.png wynik -l pol txt hocr pdf` tworzy `wynik.txt`,
`wynik.hocr` i `wynik.pdf` (sprawdzone). Istnieje też `tessedit_create_page_xml` (PAGE XML) — bez
gotowego pliku, przez `-c tessedit_create_page_xml=1`.

## 6. Przepisy krok po kroku

Wszystkie polecenia sprawdzone na serwerze na obrazie testowym wygenerowanym przez `magick`.
Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` i `mkdir -p "$TMPDIR/ocr" && cd "$TMPDIR/ocr"`.

### Przepis 1. Sprawdź, czy język jest dostępny, zanim przyjmiesz zadanie
```bash
jezyk=deu
if tesseract --list-langs 2>/dev/null | grep -qx "$jezyk"; then echo "jest $jezyk"; else echo "BRAK $jezyk"; fi
```
Wynik „BRAK” oznacza: albo inny silnik (`rapidocr`, `paddleocr`, `ocr-vlm` znają więcej języków), albo własny
katalog danych (przepis 9), albo zgłoszenie potrzeby operatorowi serwera.

### Przepis 2. Obraz testowy z polskimi znakami (kontrola, że `pol` działa)
```bash
magick -size 1200x300 xc:white -font DejaVu-Sans -pointsize 48 -fill black \
  -annotate +30+100 'Zażółć gęślą jaźń 2026' -annotate +30+200 'Faktura nr 17/09/2026' test.png
tesseract test.png - -l pol       # Zażółć gęślą jaźń 2026 / Faktura nr 17/09/2026
tesseract test.png - -l eng       # Zazoté gesla jazn 2026 — tak wygląda pominięte -l pol
```
Wyjście `-` oznacza standardowe wyjście; komunikat `Estimating resolution as 463` idzie na stderr.

### Przepis 3. Orientacja strony z `osd`
```bash
magick test.png -rotate 90 obrocony.png
tesseract obrocony.png - --psm 0
# Orientation in degrees: 90 / Rotate: 270 / Orientation confidence: 2.10 / Script: Latin
```
`Rotate: 270` to kąt, o jaki trzeba obrócić obraz, żeby tekst stał prosto:
```bash
kat=$(tesseract obrocony.png - --psm 0 2>/dev/null | awk -F': ' '/^Rotate/{print $2}')
magick obrocony.png -rotate "$kat" prosty.png && tesseract prosty.png - -l pol
```
Na obrazie testowym z dwoma wierszami pewność wyniosła tylko 2,10 — im mniej tekstu, tym niższa pewność,
a przy bardzo krótkim tekście OSD odmawia (`Too few characters. Skipping this page`, sprawdzone). `ocrmypdf --rotate-pages` robi to
samo automatycznie dla PDF.

### Przepis 4. Tylko numer faktury — biała lista znaków i jeden wiersz
```bash
magick test.png -crop 600x100+0+160 +repage wiersz.png
tesseract wiersz.png - -l pol --psm 7 -c tessedit_char_whitelist='0123456789/'
# 17/09/2026
```
`--psm 7` traktuje obraz jako jeden wiersz. Bez przycięcia biała lista „wciska” litery w cyfry —
konfiguracja `digits` na całym obrazie testowym dała `2026` i `1770972026` (litery zniknęły, cyfry
się skleiły). Najpierw wytnij obszar, potem zawężaj znaki.

### Przepis 5. Słownik nazw własnych klienta
```bash
printf 'Danaco\nWólczańska\nKZP-Kraków\n' > slowa.txt
tesseract skan.png - -l pol --user-words slowa.txt
```
Słowa użytkownika zwiększają szansę wyboru poprawnej formy, ale nie zastąpią czytelnego skanu. Przy
kodach i numerach seryjnych odwrotnie — wyłącz słownik: `-c load_system_dawg=0`.

### Przepis 6. Pewność rozpoznania słowo po słowie (TSV)
```bash
tesseract skan.png wynik -l pol tsv
awk -F'\t' 'NR>1 && $1==5 && $11<80 {print $11"\t"$12}' wynik.tsv   # słowa z pewnością < 80
```
Kolumny: `level page_num block_num par_num line_num word_num left top width height conf text`;
poziom 5 to słowo, `conf` = -1 dla wierszy strukturalnych. Pusty wynik `awk` oznacza, że wszystkie
słowa mają pewność ≥ 80 (tak było na obrazie testowym).

### Przepis 7. Kilka formatów naraz: tekst, hOCR i PDF z warstwą
```bash
tesseract skan.png wynik -l pol txt hocr pdf
ls wynik.*        # wynik.hocr  wynik.pdf  wynik.txt
```
PDF używa `pdf.ttf` z katalogu danych; jeśli ten plik zniknie, powstanie błąd przy tworzeniu PDF.

### Przepis 8. Wiele stron jednym wywołaniem
```bash
ls strony/*.png > lista.txt
tesseract lista.txt calosc -l pol txt pdf     # jeden calosc.txt i wielostronicowy calosc.pdf
```
Plik wejściowy z rozszerzeniem `.txt` jest traktowany jako lista obrazów (po jednym w wierszu).
Wielostronicowy TIFF działa bezpośrednio: `tesseract skan.tif wynik -l pol`. Obraz ze
standardowego wejścia: `cat skan.png | tesseract stdin - -l pol`.

### Przepis 9. Własny katalog danych dla jednego zadania (np. dodatkowy język lub model `best`)
Nie da się dopisać pliku do `/usr/share/tesseract-ocr/5/tessdata/` bez uprawnień roota. Obejście na
czas zadania — katalog w `$TMPDIR` z dowiązaniami do danych systemowych plus nowy plik:
```bash
mkdir -p "$TMPDIR/tessdata"
ln -sf /usr/share/tesseract-ocr/5/tessdata/*.traineddata "$TMPDIR/tessdata/"
ln -sf /usr/share/tesseract-ocr/5/tessdata/{configs,pdf.ttf} "$TMPDIR/tessdata/"
# tu: skopiuj pobrany np. deu.traineddata do "$TMPDIR/tessdata/"
tesseract --tessdata-dir "$TMPDIR/tessdata" --list-langs
tesseract --tessdata-dir "$TMPDIR/tessdata" skan.png - -l deu
```
Dowiązania do `configs` i `pdf.ttf` są potrzebne, bo w innym katalogu przestałyby działać
konfiguracje `pdf`, `tsv` itp. Pobieranie danych z sieci (repozytoria `tesseract-ocr/tessdata_fast`,
`tessdata_best` na GitHubie, licencja Apache 2.0) wykonuj tylko, gdy zadanie tego wymaga, a
trwałe dołożenie języka zgłoś operatorowi — to nie jest stan serwera, tylko obejście na jedno zadanie.

### Przepis 10. `ocrmypdf` z tymi samymi danymi
```bash
magick test.png test.pdf
ocrmypdf -l pol --force-ocr test.pdf test-ocr.pdf     # „Output file is a PDF/A-2b (as expected)”
pdftotext test-ocr.pdf - | head -2                    # Zażółć gęślą jaźń 2026
```
`ocrmypdf` wywołuje `/usr/bin/tesseract`, więc widzi te same trzy języki; `-l pol+eng` działa, `-l deu`
kończy się błędem braku języka. Z własnym katalogiem: `TESSDATA_PREFIX="$TMPDIR/tessdata" ocrmypdf -l deu …`.

### Przepis 11. Rozkład pliku `.traineddata` (diagnoza „co to za model”)
```bash
combine_tessdata -d /usr/share/tesseract-ocr/5/tessdata/pol.traineddata
```
Szukaj w wyniku: `lstm` (jest sieć neuronowa), `inttemp` (jest silnik legacy), wiersz `Version`
(data i architektura). Pobrany z internetu plik sprawdzaj tak samo, zanim go użyjesz — plik z
repozytorium `tessdata` (pełnego) będzie miał i `inttemp`, i `lstm`.

### Przepis 12. Wsad wielu plików na wielu rdzeniach
```bash
ls skany/*.png | OMP_THREAD_LIMIT=1 parallel -j 16 'tesseract {} wyniki/{/.} -l pol quiet'
```
Tesseract sam używa kilku wątków OpenMP na jeden obraz; przy wsadzie lepiej wyłączyć to
(`OMP_THREAD_LIMIT=1`) i uruchamiać wiele procesów naraz. Serwer ma 32 wątki; zostaw zapas dla
innych zadań.

## 7. Dodatkowe języki i modele — zasady

- Katalog systemowy jest tylko do odczytu; nie używaj `sudo` i nie instaluj pakietów
  `tesseract-ocr-*` samodzielnie. Trwałe dołożenie języka to decyzja operatora serwera.
- Do jednorazowego zadania stosuj przepis 9 (`--tessdata-dir` albo `TESSDATA_PREFIX`).
- Wybór zestawu: `tessdata_fast` — jak obecne pliki, szybkie; `tessdata_best` — dokładniejsze, kilka
  razy wolniejsze, tylko LSTM; `tessdata` (pełny) — potrzebny wyłącznie, gdy chcesz silnika legacy
  (`--oem 0`), np. dla bardzo starych, zdegradowanych wydruków.
- Plik `.traineddata` z Tesseract 3.x (tylko legacy) nie zadziała z domyślnym `--oem`; wymaga
  `--oem 0`.
- Przed wdrożeniem nowego modelu porównaj wynik na próbce 10–20 prawdziwych stron klienta, licząc
  błędy (np. `diff` z ręcznie poprawionym tekstem), a nie „na oko”.

## 8. Integracja z innymi programami serwera

- **`magick`/`vips`/`unpaper`** — obróbka przed OCR: skala szarości, podniesienie rozdzielczości
  do ~300 dpi, binaryzacja, usunięcie ramek skanera (`unpaper`). Przykład:
  `magick skan.jpg -colorspace Gray -resize 200% -threshold 60% czysty.png`.
- **`pdftoppm`** (poppler) — strony PDF do PNG przed OCR: `pdftoppm -r 300 -png plik.pdf "$TMPDIR/ocr/str"`.
- **`ocrmypdf`** — przeszukiwalne PDF/A; używa tych danych; `--deskew`, `--rotate-pages` (OSD).
- **`pdftotext`** — kontrola warstwy tekstowej po OCR.
- **`aspell -l pl list`**, **`languagetool`** — wyłapanie słów błędnie rozpoznanych po OCR.
- **`rapidocr`, `paddleocr`, `ocr-vlm`, `docling`** — gdy Tesseract zawodzi (sekcja 1).
- **`parallel`** — wsady (przepis 12).
- **Python** — `pytesseract` i podobne wiązania wywołują ten sam program i te same dane; `--tessdata-dir`
  podaje się w parametrze `config`.

## 9. Wydajność

- Rozpoznanie obrazu 1200×300 z dwoma wierszami: ~0,06 s. Pełna strona A4 w 300 dpi: zwykle
  0,5–2 s na rdzeń. Model `fast` jest najszybszym wariantem; `best` bywa 3–5 razy wolniejszy.
- Łączenie języków (`pol+eng`) spowalnia rozpoznanie w przybliżeniu proporcjonalnie do liczby modeli.
- Największy wpływ na czas i jakość ma rozdzielczość: tekst powinien mieć ~20–40 pikseli wysokości
  wersalika; zbyt mały → błędy, zbyt duży (>600 dpi) → wolniej bez zysku.
- Przy wsadach: `OMP_THREAD_LIMIT=1` i równoległe procesy (przepis 12), konfiguracja `quiet`, pliki
  pośrednie w `$TMPDIR`, nie na dysku projektu.

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error opening data file …/deu.traineddata` | brak modelu języka | `--list-langs`; inny silnik albo przepis 9 |
| ten sam błąd przy `-l pl` | kod dwuliterowy | kody trzyliterowe: `pol`, `eng` |
| `Tesseract (legacy) engine requested, but components are not present` | `--oem 0`/`2` na danych `fast` | usuń `--oem` albo `--oem 1` |
| Brak ogonków: „Zazoté gesla” | domyślny `eng` | dodaj `-l pol` |
| `Warning. Invalid resolution 0 dpi` | obraz bez metadanych DPI | `--dpi 300` albo zapisz DPI w `magick -density 300` |
| `--list-langs` pokazuje inny katalog i 0 języków | ustawione `TESSDATA_PREFIX` na zły katalog | `unset TESSDATA_PREFIX` albo popraw ścieżkę |
| Konfiguracja `pdf`/`tsv` „nie działa” przy własnym katalogu | brak `configs/`, `pdf.ttf` w nim | dowiąż je (przepis 9) |
| Cyfry sklejone, litery zniknęły | biała lista na całej stronie | wytnij obszar, `--psm 7` (przepis 4) |
| Poprawne słowo zamienione na podobne słownikowe (kody, NIP) | słownik języka | `-c load_system_dawg=0` |
| `--psm 0` zwraca `Too few characters` | za mało tekstu dla OSD | większy wycinek, OSD na całej stronie |
| `Permission denied` przy zapisie wyniku | zapis w `~` lub w katalogu tylko do odczytu | wyniki w projekcie, pośrednie w `$TMPDIR` |
| `ocrmypdf` zgłasza brak języka | te same dane co `tesseract` | jak wyżej; `TESSDATA_PREFIX` dla własnego katalogu |

## 11. Checklista przed zadaniem OCR

- [ ] `tesseract --list-langs` zawiera wymagany język (tylko `pol`, `eng`; `osd` do orientacji).
- [ ] Każde wywołanie dla polskiego tekstu ma `-l pol` (lub `pol+eng`).
- [ ] Nie używam `--oem 0`/`--oem 2`.
- [ ] Obraz ma sensowną rozdzielczość (~300 dpi) albo podaję `--dpi`.
- [ ] Pliki pośrednie są w `$TMPDIR`, wyniki w katalogu projektu, nic w `~`.
- [ ] Dla numerów/kodów: wycinek + `--psm 7` + biała lista, ewentualnie `load_system_dawg=0`.
- [ ] Sprawdzam pewność (`tsv`, kolumna `conf`) przy danych, które idą dalej automatycznie.
- [ ] Przy wymaganiu innego języka: decyzja — inny silnik, katalog tymczasowy albo zgłoszenie operatorowi.
- [ ] Po OCR: kontrola pisowni (`aspell -l pl list`) na próbce.

## 12. Ścieżka nauki

1. **Podstawy (15 min):** `tesseract --list-langs`, przepis 2 — zobacz różnicę `pol` vs `eng`.
2. **Orientacja strony:** przepis 3; zrozum, że `osd` to osobny model legacy.
3. **Formaty wyjścia:** przepis 7, przejrzyj pliki w `configs/` (`cat /usr/share/tesseract-ocr/5/tessdata/configs/tsv`).
4. **Kontrola jakości:** przepis 6 — pewność słów w TSV, próg akceptacji.
5. **Zawężanie:** przepisy 4 i 5 — biała lista, `--psm 7`, słownik użytkownika, `load_system_dawg`.
6. **Budowa modelu:** przepis 11 — `combine_tessdata -d`, różnice `fast`/`best`/pełny, dlaczego `--oem 0` nie działa.
7. **Wsady i PDF:** przepisy 8, 10, 12 — listy plików, `ocrmypdf`, równoległość.
8. **Zaawansowane:** własny katalog danych (przepis 9), porównanie modeli na próbce klienta,
   douczanie (`text2image`, `lstmtraining` — dostępne w `/usr/bin`, ale to praca na dni i wymaga
   danych treningowych; najpierw rozważ inny silnik z sekcji 1).

## 13. Licencja i pochodzenie

Pliki `.traineddata` projektu Tesseract są udostępnione na licencji **Apache License 2.0** (wolna,
permisywna, bez ograniczeń komercyjnych) — tak samo jak sam silnik. Bezpieczne do użycia
produkcyjnego w materiałach klientów Danaco. Dane pochodzą z oficjalnych pakietów dystrybucji
(`tesseract-ocr-pol`, `tesseract-ocr-eng`, `tesseract-ocr-osd`, wersja 1:4.1.0-2build1), znacznik
treningu `synth20170629`. Dodatkowe modele z repozytoriów `tesseract-ocr/tessdata*` mają tę samą
licencję; modele społeczności (np. do pisma Fraktur) sprawdzaj osobno.
