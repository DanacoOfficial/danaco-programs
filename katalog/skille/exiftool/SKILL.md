---
name: exiftool
description: "Odczytuje, zapisuje i usuwa metadane (EXIF, IPTC, XMP, GPS) w zdjęciach, PDF-ach, plikach wideo i audio — autor, prawa autorskie, opis, data, geolokalizacja, miniatura. Sięgaj po ten skill przy „wyczyść metadane przed publikacją„, „dodaj prawa autorskie/autora do zdjęć”, „sprawdź, skąd pochodzi zdjęcie klienta (GPS)„, „usuń dane lokalizacji”, „przemianuj pliki według daty zrobienia„, „skopiuj metadane z jednego zdjęcia na drugie”, „zmień datę/strefę czasową partii plików\". Kluczowe narzędzie prywatności przed wysyłką materiału na zewnątrz — surowe zdjęcia z telefonu/aparatu klienta często mają osadzone współrzędne GPS."
license: ExifTool (Phil Harvey) — Perl Artistic License / GPL (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# exiftool — odczyt i zapis metadanych plików

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`exiftool` czyta i zapisuje metadane w praktycznie każdym powszechnym formacie medialnym (JPEG, PNG,
TIFF, WebP, PDF, MP4, MOV, WAV, MP3, RAW aparatów) — standardy EXIF, IPTC, XMP, dane producenta aparatu,
GPS. To jedyne narzędzie na serwerze z **pełną kontrolą zapisu** metadanych; `ffprobe`, `magick identify`
i `pdfinfo` metadane tylko odczytują.

**Mocne strony na tym serwerze:**
- Zapis, a nie tylko odczyt — świadome dodawanie, usuwanie i zmiana metadanych.
- Operacje wsadowe rekurencyjne na całych katalogach jednym poleceniem (`-r`), z warunkami (`-if`).
- Przemianowanie i porządkowanie plików według metadanych (`-FileName<TAG`, `-d` format daty).
- Kopiowanie metadanych między plikami (`-TagsFromFile`), korekta dat i stref czasowych partii.
- Wyjście do JSON (`-j`) i CSV (`-csv`) do dalszej obróbki (`jq`, arkusz).

**Kiedy NIE używać i czym zastąpić:**
- **Sam odczyt techniczny wideo** (kodek, bitrate, klatki) → `ffprobe` jest do tego wygodniejszy;
  exiftool czyta metadane kontenera, nie analizuje strumienia.
- **Zmiana treści obrazu** (rozmiar, kadr, konwersja) → `magick`/`vips`; exiftool nie dotyka pikseli.
- **Metadane osadzone w strumieniu wideo/dźwięku** (tagi na poziomie ścieżki) → część z nich lepiej
  ustawić przez `ffmpeg -metadata`; exiftool działa na poziomie kontenera pliku.
- **Redakcja zawartości PDF** (tekst, strony) → narzędzia PDF; exiftool zmienia tylko metadane dokumentu.

**Zamienniki na serwerze:** `ffprobe` (odczyt techniczny AV), `magick identify`/`pdfinfo` (szybki
podgląd), `ffmpeg -metadata` (tagi strumieni), `jq` (obróbka wyniku `-j`).

**Dlaczego to narzędzie prywatności.** Surowe zdjęcie z telefonu klienta niesie zwykle: dokładne
współrzędne GPS miejsca zrobienia, model i numer seryjny aparatu, datę z dokładnością do sekundy, a
czasem miniaturę sprzed kadrowania (można w niej zobaczyć oryginał usuniętego fragmentu). Nagranie MP4
z telefonu ma GPS w kontenerze tak samo jak zdjęcie. Zanim taki materiał trafi na zewnątrz, przejście
`exiftool -all=` (albo przynajmniej `-gps:all=`) jest obowiązkowym krokiem — inne narzędzia serwera
tych danych nie usuwają, bo tylko je odczytują. To rozgraniczenie decyduje o wyborze exiftoola.

## 2. Ścieżki na serwerze

```
exiftool -ver        # 13.50
command -v exiftool    # /usr/bin/exiftool
```

`exiftool` to **pakiet systemowy** `/usr/bin/exiftool` (Perl), poza drzewem `/danaco-nexus/danaco-programs`, bez
nakładki w `/danaco-nexus/danaco-programs/bin`; migracja układu katalogów go nie dotyczy. Rejestr:
`/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, dział `obraz`, status „dziala", próba `exiftool -ver`.
Praca bez okna, wyłącznie CPU, bez danych zewnętrznych.

## 3. Pliki tymczasowe, kopie `_original` i cache

- exiftool **nie ma pamięci podręcznej**, ale ma pułapkę: **każdy zapis bez `-overwrite_original`
  tworzy kopię `plik.jpg_original`** obok pliku. Sprawdzono: `exiftool -Artist=A z.jpg` zostawia
  `z.jpg` i `z.jpg_original`. Przy operacji wsadowej to zasypuje katalog kopiami.
- Dodawaj `-overwrite_original` (nadpisuje w miejscu, bez kopii) albo `-overwrite_original_in_place`
  (wolniejsze, ale zachowuje uprawnienia/właściciela pliku), gdy nie chcesz kopii `_original`.
- Alternatywa nieniszcząca: `-o nowy.jpg` zapisuje wynik do **nowego pliku**, nie ruszając oryginału.
- Próby i pliki testowe trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
  Po testach wsadowych sprzątnij kopie: `rm -f *_original` (świadomie, we własnym katalogu prób).

## 4. Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-TAG` | odczyt konkretnego tagu (np. `-Artist -GPSPosition`) |
| `-TAG=WARTOŚĆ` | zapis tagu; `-TAG=` (pusta) usuwa jeden tag |
| `-all=` | usuń **wszystkie** metadane; `-gps:all=` tylko grupę GPS |
| `-overwrite_original` | nadpisz w miejscu, bez kopii `_original` |
| `-overwrite_original_in_place` | jak wyżej, zachowuje właściciela/uprawnienia (wolniej) |
| `-o PLIK` | zapisz wynik do nowego pliku, nie ruszaj oryginału |
| `-j` / `-json` | wyjście JSON (do `jq`) |
| `-csv` | wyjście CSV (nagłówek + wiersze) |
| `-r` | rekurencyjnie po katalogach |
| `-if 'WARUNEK'` | wykonaj tylko dla plików spełniających warunek (np. `$gpslatitude`) |
| `-p 'SZABLON'` | wypisz według szablonu (`$filename`, `$DateTimeOriginal`) |
| `-TagsFromFile ŹRÓDŁO` | kopiuj tagi z innego pliku |
| `-FileName<TAG`, `-d FORMAT` | przemianuj plik według tagu; `-d` formatuje datę |
| `-TAG+=`, `-TAG-=` | dodaj/odejmij (daty, listy) — np. korekta strefy czasowej |
| `-G`, `-s`, `-a`, `-u` | grupy tagów, nazwy krótkie, duplikaty, tagi nieznane |
| `-common_args`, `-@ plik` | wspólne argumenty / argumenty z pliku (wielkie wsady) |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Plik próbny: `foto.jpg` (`magick -size 64x64 xc:navy`) z dopisanymi `Artist`, `Copyright`,
`Description`, GPS i `DateTimeOriginal`.

### Przepis 1. Pełny odczyt metadanych
```bash
exiftool foto.jpg                 # wszystko, czytelnie
exiftool -G -s foto.jpg           # z nazwami grup i krótkimi nazwami tagów (do zapisu)
```
`-G` pokazuje grupę (`EXIF`, `XMP`, `IPTC`), `-s` krótką nazwę tagu — dokładnie tę, której użyjesz przy
zapisie. Bez tego łatwo nie trafić w prawidłową nazwę tagu.

### Przepis 2. Dopisanie autora, praw i opisu
```bash
exiftool -Artist="Jan Kowalski" -Copyright="(c) Danaco 2026" -Description="Opis" -overwrite_original foto.jpg
```
Sprawdzono: `1 image files updated`. `-overwrite_original` pomija kopię `_original`. Odczyt kontrolny:
`exiftool -Artist -Copyright foto.jpg` zwraca zapisane wartości. Polskie znaki działają (XMP jest w UTF-8).

### Przepis 3. GPS — zapis i pewne usunięcie (prywatność)
```bash
exiftool -GPSLatitude=52.23 -GPSLatitudeRef=N -GPSLongitude=21.01 -GPSLongitudeRef=E -overwrite_original foto.jpg
exiftool -GPSPosition foto.jpg     # 52 deg 13' 48.00" N, 21 deg 0' 36.00" E
exiftool -gps:all= -overwrite_original foto.jpg      # usuń CAŁĄ grupę GPS
```
Sprawdzono: po `-gps:all=` odczyt `-GPSPosition` jest pusty. **`-gps:all=` jest pewniejsze niż
kasowanie pojedynczych tagów** — GPS bywa zapisane w kilku miejscach (EXIF, XMP), a grupa łapie wszystkie.

### Przepis 4. Pełne czyszczenie metadanych przed publikacją
```bash
exiftool -all= -overwrite_original pub.jpg
```
Sprawdzono: po `-all=` odczyt `-Artist` jest pusty — usunięte wszystkie metadane (EXIF/IPTC/XMP, w tym
GPS i miniatura). To standardowy krok prywatności przed wysyłką materiału klienta na zewnątrz. Wersja
nieniszcząca: `exiftool -all= -o czysty.jpg foto.jpg` (tworzy nowy plik, sprawdzone: `1 image files created`).

### Przepis 5. Wynik JSON i CSV do dalszej obróbki
```bash
exiftool -j -Artist -Copyright foto.jpg | jq -c '.[0]'
exiftool -csv -Artist -Copyright foto.jpg
```
Sprawdzono: `-j` daje `[{"SourceFile":"foto.jpg","Artist":"Jan Kowalski","Copyright":"(c) Danaco 2026"}]`
(tablica obiektów, jeden na plik), a `-csv` nagłówek + wiersze. `-j | jq` to standardowy pomost do
skryptowej obróbki metadanych wielu plików (skill `jq`).

### Przepis 6. Kopiowanie metadanych z jednego pliku na drugi
```bash
exiftool -TagsFromFile src.jpg -Artist -Copyright -overwrite_original dst.jpg
exiftool -TagsFromFile src.jpg -all:all -overwrite_original dst.jpg     # wszystkie tagi
```
Sprawdzono: `-TagsFromFile src.jpg -Artist` przeniosło `Artist=Src` na `dst.jpg`. Wskaż konkretne tagi
albo `-all:all` dla kompletu — przydatne przy przenoszeniu opisów po konwersji formatu w innym narzędziu.

### Przepis 7. Przemianowanie pliku według daty z metadanych
```bash
exiftool '-FileName<DateTimeOriginal' -d '%Y%m%d_%H%M%S.%%e' do_rename.jpg
```
Sprawdzono: plik z `DateTimeOriginal=2026:09:29 14:30:00` został przemianowany na
`20260929_143000.jpg`. `%%e` to oryginalne rozszerzenie. Podstawowe narzędzie porządkowania zrzutów z
aparatu/telefonu w spójną, sortowalną nazwę. Z `-r` działa na całym katalogu.

### Przepis 8. Korekta daty i strefy czasowej partii plików
```bash
exiftool -AllDates+='0:0:0 2:0:0' -overwrite_original *.jpg     # dodaj 2 godziny
exiftool '-AllDates-=0:0:0 1:0:0' -overwrite_original *.jpg     # odejmij godzinę
```
`-AllDates` obejmuje `DateTimeOriginal`, `CreateDate` i `ModifyDate`. `+=`/`-=` przesuwa o podany
odstęp (`Y:M:D h:m:s`) — typowa naprawa, gdy aparat miał złą strefę czasową na całej sesji.

### Przepis 9. Operacja wsadowa rekurencyjna z warunkiem
```bash
exiftool -r -if '$gpslatitude' -Copyright="(c) Danaco" -overwrite_original katalog/
```
`-r` wchodzi w podkatalogi, `-if '$gpslatitude'` ogranicza zapis do plików faktycznie mających GPS.
Warunki `-if` łączą tagi i operatory Perla (`$iso > 800`, `$make eq "Canon"`).

### Przepis 10. Kontrola wsadowa przed wysyłką — lista plików z pozostałym GPS
```bash
exiftool -r -if '$gpslatitude' -p '$filename' katalog/ 2>/dev/null
```
Sprawdzono: exiftool wypisuje nazwy tylko tych plików, które **wciąż mają** współrzędne (reszta trafia
do „files failed condition"). To bramka prywatności: pusty wynik = żaden plik nie wynosi lokalizacji.

### Przepis 11. Wyciągnięcie miniatury i profilu ICC
```bash
exiftool -b -ThumbnailImage foto.jpg > miniatura.jpg     # -b = surowe dane binarne
exiftool -icc_profile -b foto.jpg > profil.icc
```
`-b` zwraca surową zawartość tagu binarnego. Przydatne, gdy chcesz osadzoną miniaturę albo profil
kolorów do dalszej pracy w `magick`/`gimp`, bez ponownego generowania.

### Przepis 12. Metadane wideo i PDF
```bash
exiftool film.mp4                                  # kontener MP4: daty, GPS z telefonu, model
exiftool -Title="Raport" -Author="Danaco" -overwrite_original dokument.pdf
```
exiftool czyta i zapisuje metadane MP4/MOV (w tym GPS z nagrań telefonu — ważne dla prywatności) oraz
`Title`/`Author`/`Subject`/`Keywords` w PDF. Do tagów wewnątrz strumienia wideo użyj `ffmpeg -metadata`.

### Przepis 13. Porównanie metadanych dwóch plików
```bash
diff <(exiftool -G -s -a plik1.jpg) <(exiftool -G -s -a plik2.jpg)
```
`-a` pokazuje też zduplikowane tagi. Zestawienie przez `diff` szybko uwidacznia, czym różnią się
metadane dwóch wersji pliku (np. przed i po obróbce w innym narzędziu).

### Przepis 14. Wielki wsad z pliku argumentów (`-@`)
```bash
printf -- '-Artist=Danaco\n-Copyright=(c) 2026\n-overwrite_original\n' > args.txt
exiftool -@ args.txt *.jpg
```
`-@ plik` czyta argumenty z pliku (po jednym w linii) — przydatne przy powtarzalnym, długim zestawie
tagów albo gdy wartości zawierają znaki kłopotliwe dla powłoki.

### Przepis 15. Zapis do nowego pliku bez ruszania oryginału (`-o`)
```bash
exiftool -all= -o "$TMPDIR/wyj/%f.%e" katalog/*.jpg
```
`-o` z szablonem (`%f` nazwa, `%e` rozszerzenie) tworzy oczyszczone kopie w osobnym katalogu, zostawiając
oryginały nietknięte — bezpieczny wariant czyszczenia przed publikacją, gdy oryginały muszą zostać.

### Przepis 16. Data pliku systemu z daty EXIF (i odwrotnie)
```bash
exiftool '-FileModifyDate<DateTimeOriginal' -overwrite_original *.jpg
```
Ustawia systemową datę modyfikacji pliku na datę zrobienia zdjęcia — porządkuje listowanie po dacie w
menedżerze plików. Odwrotnie `-DateTimeOriginal<FileModifyDate` uzupełnia brakujący EXIF z daty pliku.

### Przepis 17. Słowa kluczowe (IPTC/XMP, listy wielowartościowe)
```bash
exiftool -Keywords+=logo -Keywords+=produkt -overwrite_original foto.jpg
exiftool -Keywords foto.jpg          # Keywords: logo, produkt
exiftool -Keywords-=produkt -overwrite_original foto.jpg   # usuń jedno słowo
```
Sprawdzono: `Keywords` to tag **wielowartościowy** — `+=` dokłada, `-=` usuwa pojedynczy element, a
`=` nadpisałby całą listę. Słowa kluczowe (i `XMP:Subject`) porządkują biblioteki mediów i katalogi
zasobów CI; to standard opisowy zdjęć produktowych. Do zapisu wielu naraz powtórz `-Keywords+=` lub podaj listę.

### Przepis 18. Zewnętrzny plik metadanych (sidecar)
```bash
exiftool -Artist -Copyright -w %d%f.txt foto.jpg     # foto.txt obok pliku
exiftool -tagsfromfile @ -all:all -o %d%f.xmp foto.jpg   # sidecar XMP (nieniszczący dla RAW)
```
Sprawdzono: `-w %d%f.txt` tworzy `foto.txt` z wypisanymi tagami (`%d` katalog, `%f` nazwa bez
rozszerzenia). Sidecar XMP (`.xmp`) to sposób przechowywania metadanych obok plików RAW aparatu, których
wielu programów nie chce modyfikować w miejscu — zapisujesz opis/prawa obok, nie ruszając surowego pliku.

### Przepis 19. Filtr rozszerzeń i czytelny wsad wielu plików
```bash
exiftool -ext jpg -ext png -Artist="Danaco" -overwrite_original -r katalog/
exiftool -Artist foto.jpg src.jpg          # nagłówki ======== nazwa per plik
```
Sprawdzono: `-ext jpg -ext png` ogranicza wsad do wskazanych rozszerzeń (reszta pomijana), a przy wielu
plikach exiftool poprzedza wynik każdego linią `======== nazwa`. `-ext` chroni przed przypadkową zmianą
plików innego typu w mieszanym katalogu.

### Przepis 20. Wyjście XML i strukturalne XMP dla systemów zewnętrznych
```bash
exiftool -X foto.jpg > metadane.xml               # RDF/XML (np. do importu)
exiftool -struct -j -XMP:all foto.jpg | jq '.[0]' # zachowane struktury XMP w JSON
```
Sprawdzono: `-X` daje RDF/XML (`<IFD0:Artist>Jan Kowalski</IFD0:Artist>`), a `-struct` zachowuje
zagnieżdżone struktury XMP (regiony twarzy, hierarchie) zamiast je spłaszczać — istotne, gdy metadane
trafiają do systemu, który rozumie strukturę XMP. Do prostej obróbki wystarczy zwykłe `-j` (przepis 5).

### Przepis 21. Geotagowanie z zapisu trasy GPX
```bash
exiftool -geotag trasa.gpx '-Geotime<DateTimeOriginal' -overwrite_original *.jpg
```
`-geotag trasa.gpx` dopisuje współrzędne GPS do zdjęć, dopasowując czas zrobienia (`DateTimeOriginal`)
do punktów w zapisie trasy z GPS/telefonu. Odwrotność czyszczenia GPS — używane, gdy chcemy świadomie
oznaczyć lokalizacją materiał, dla którego trasa jest znana. Uwaga na zgodność stref czasowych zdjęć i GPX.

### Przepis 22. Tryb serwera dla wielkich wsadów (`-stay_open`)
```bash
exiftool -stay_open true -@ polecenia.txt
```
`-stay_open` uruchamia exiftool raz i czyta kolejne polecenia z pliku/potoku, zamiast startować
interpreter Perla przy każdym pliku. Przy dziesiątkach tysięcy plików to różnica między sekundami a
minutami (start Perla dominuje w krótkich operacjach). Do zwykłych wsadów wystarczy jedno polecenie z `-r`.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `jq` | `exiftool -j … | jq …` — skryptowa obróbka metadanych wielu plików (przepis 5) |
| `magick`/`vips` | zmiana pikseli/rozmiaru; exiftool osobno do metadanych (nie dotyka obrazu) |
| `ffmpeg`/`ffprobe` | `ffprobe` do odczytu technicznego AV; `ffmpeg -metadata` do tagów strumienia; exiftool do kontenera |
| `sd-cpp` | audyt/usuwanie parametrów generowania w PNG (`sd-cpp -M metadata`, a `exiftool -all=` czyści przed publikacją) |
| `gimp`/`inkscape` | edytory zwykle nie zachowują wszystkich metadanych; po eksporcie sprawdź i uzupełnij exiftoolem |
| `find`/pętla | `find . -name '*.jpg'` + exiftool, choć `-r` zwykle wystarcza bez zewnętrznej pętli |

exiftool nie jest narzędziem do kodu, więc `bramka` go nie dotyczy; jego naturalnym partnerem
skryptowym jest `jq` (obróbka wyniku `-j`).

## 7. Wydajność

- Wsad **100 plików JPEG** z zapisem tagu: **0,23 s** (`100 image files updated`). Dla typowych sesji
  (setki plików) czas jest pomijalny; exiftool jednak startuje interpreter Perla raz per wywołanie, więc
  **jedno polecenie na cały wsad** jest znacznie szybsze niż pętla powłoki wołająca exiftool per plik.
- Przy naprawdę dużych wsadach użyj `-stay_open` (tryb serwera exiftool) albo `-@ argfile`, żeby nie
  płacić startu Perla wielokrotnie.
- `-overwrite_original_in_place` jest wolniejsze od `-overwrite_original` (kopiuje zawartość, by
  zachować i-węzeł/uprawnienia) — używaj tylko, gdy właściciel/uprawnienia pliku muszą zostać nietknięte.
- Odczyt jest tani; najdroższe są zapisy przepisujące duże pliki (wideo) — tam licz się z czasem I/O.
- exiftool przy zapisie **przepisuje cały plik** (metadane bywają na początku i na końcu), więc koszt
  zapisu rośnie z rozmiarem pliku, nie z ilością zmienianych metadanych. Dla wielkich plików wideo
  (`-api LargeFileSupport=1` dla plików > 2 GB) to zauważalny czas kopiowania — planuj miejsce na dysku
  i wykonuj takie operacje w `$TMPDIR`, nie na sieciowym udziale.
- `-fast` i `-fast2` przyspieszają sam odczyt, pomijając wolne do wydobycia sekcje (np. dane po obrazie
  w JPEG) — użyteczne, gdy skanujesz tysiące plików tylko po kilka podstawowych tagów (data, GPS, model).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| obok plików pojawiły się `*_original` | zapis bez `-overwrite_original` | dodaj `-overwrite_original`; sprzątnij `rm -f *_original` |
| `Warning: Tag 'Xyz' is not defined` | zła/nieistniejąca nazwa tagu | `exiftool -G -s plik` pokaże poprawne nazwy (przepis 1) |
| GPS wciąż widoczny po usunięciu jednego tagu | współrzędne w kilku grupach (EXIF+XMP) | `-gps:all=` usuwa całą grupę (przepis 3) |
| polskie znaki „krzaczą się" | zapis do pola EXIF ograniczonego do ASCII | zapisuj do XMP (`-XMP:…`), które jest UTF-8 |
| wsad wolny przy tysiącach plików | exiftool wołany per plik w pętli | jedno polecenie na cały wsad; `-@`/`-stay_open` |
| `Error: File not found` / `nothing to do` | zły glob albo brak pasujących plików | sprawdź wzorzec; `-r` dla podkatalogów |
| zmiana daty nie zadziałała jak oczekiwano | użyto `=` zamiast `+=`/`-=` przy przesunięciu | do przesunięcia strefy `-AllDates+=`/`-=` (przepis 8) |
| PDF: metadane wróciły po edycji w innym programie | inny edytor nadpisał plik | ustaw metadane exiftoolem jako ostatni krok |

## 9. Checklista

- [ ] Przy zapisie dodaj `-overwrite_original` (albo `-o` do nowego pliku), żeby nie zostawiać `_original`.
- [ ] Prywatność przed wysyłką: `-all=` (pełne czyszczenie) albo `-gps:all=` (sama lokalizacja).
- [ ] Kontrola po czyszczeniu: `-r -if '$gpslatitude' -p '$filename'` musi dać pusty wynik.
- [ ] Nazwy tagów bierz z `-G -s`, nie z pamięci.
- [ ] Polskie znaki → pola XMP (UTF-8), nie wąskie pola EXIF.
- [ ] Duży wsad = jedno polecenie (`-r`/`-@`), nie pętla per plik.
- [ ] Wideo z telefonu: sprawdź GPS w kontenerze MP4 przed publikacją.
- [ ] Próby i pliki `_original` w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Odczyt (10 min).** Przepisy 1, 5: pełny odczyt, `-G -s` (nazwy tagów), `-j`/`-csv` do obróbki.
2. **Zapis i prywatność.** Przepisy 2–4: dopisanie autora/praw, GPS, `-all=`, pułapka `_original`.
3. **Wsad i warunki.** Przepisy 9–10, 14: `-r`, `-if`, `-@`; bramka prywatności przed wysyłką.
4. **Porządkowanie.** Przepisy 7–8, 16: przemianowanie wg daty, korekta stref, data pliku z EXIF.
5. **Między plikami.** Przepisy 6, 13: `-TagsFromFile`, porównanie metadanych przez `diff`.
6. **Opis i katalogowanie.** Przepisy 17–18: słowa kluczowe (listy `+=`/`-=`), sidecar TXT/XMP dla RAW.
7. **Wsad i systemy zewnętrzne.** Przepisy 19–22: `-ext`, `-X`/`-struct`, geotag z GPX, `-stay_open`.
8. **Formaty i integracja.** Przepisy 11–12, 15, sekcja 6: miniatura/ICC, wideo/PDF, `-o`, most do
   `jq`, rozgraniczenie z `ffprobe`/`magick`/`ffmpeg -metadata`.

## 11. Licencja

ExifTool (Phil Harvey) — do wyboru **Perl Artistic License** albo **GPL**: bez ograniczeń użycia
komercyjnego, dowolna modyfikacja i redystrybucja. Wersja 13.50 na tym serwerze obsługuje pełny zakres
formatów i tagów używanych w przepisach powyżej.
